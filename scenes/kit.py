"""Shared pieces for the realistic models: materials, shapes, light and render settings.

To redraw anything here: python3 -m venv env, env/bin/pip install bpy==5.2.6, then env/bin/python <model>.py.
One unit is 100 mm in every model. All shapes are built here; no one else's 3D file is used."""
import math
import bpy  # first: it brings bmesh and mathutils with it
import bmesh
from mathutils import Matrix, Vector

PI = math.pi


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color, metallic=1.0, rough=0.3, bump=0.0, bump_scale=60.0, emit=0.0, coat=0.0, transmission=0.0, brushed=False):
    """Principled surface. bump gives the sandy skin of a casting; brushed gives machining marks."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    p = nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Transmission Weight"].default_value = transmission
    if emit:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = emit
    if bump:
        place, noise, b = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.02
        links.new(place.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], b.inputs["Height"])
        links.new(b.outputs["Normal"], p.inputs["Normal"])
    if brushed:
        place, noise, ramp = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeMapRange")
        noise.inputs["Scale"].default_value = 9
        noise.inputs["Detail"].default_value = 8
        ramp.inputs["To Min"].default_value = rough * 0.7
        ramp.inputs["To Max"].default_value = rough * 1.5
        links.new(place.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        links.new(ramp.outputs["Result"], p.inputs["Roughness"])
    return m


def add(mesh_or_bm, name, mat=None, parent=None, smooth=35, bevel=0.0, segments=3):
    if isinstance(mesh_or_bm, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name)
        mesh_or_bm.to_mesh(me)
        mesh_or_bm.free()
    else:
        me = mesh_or_bm
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, segments, "ANGLE", math.radians(40)
        bake(o)
    if smooth:
        me = o.data
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    if parent:
        o.parent = parent
    return o


def bake(o):
    """Turns the modifiers of an object into plain geometry."""
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
    o.modifiers.clear()
    o.data = me


def empty(name, parent=None, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = at
    o.parent = parent
    return o


def box(size, at=(0, 0, 0), name="box", mat=None, parent=None, bevel=0.0, segments=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(at) @ Matrix.Diagonal((*size, 1)))
    return add(bm, name, mat, parent, bevel=bevel, segments=segments)


AXES = {"x": Matrix.Rotation(PI / 2, 4, "Y"), "y": Matrix.Rotation(-PI / 2, 4, "X"), "z": Matrix.Identity(4)}


def cylinder(radius, length, at=(0, 0, 0), axis="z", name="cylinder", mat=None, parent=None, bevel=0.0, n=64, top=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=radius, radius2=radius if top is None else top, depth=length, matrix=Matrix.Translation(at) @ AXES[axis])
    return add(bm, name, mat, parent, bevel=bevel)


def prism(points, depth, axis="x", at=(0, 0, 0), name="prism", mat=None, parent=None, bevel=0.0, holes=(), segments=3):
    """Outline drawn on a plane and pushed along an axis. For x the outline is (y, z), for y it is (x, z), for z it is (x, y)."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.fill_mode, curve.extrude = "2D", "BOTH", depth / 2
    for loop in (points, *holes):
        s = curve.splines.new("POLY")
        s.points.add(len(loop) - 1)
        for p, (a, b) in zip(s.points, loop):
            p.co = (a, b, 0, 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(o)
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dep))
    bpy.data.objects.remove(o)
    turn = {"z": Matrix.Identity(4), "y": Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), "x": Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))}[axis]
    me.transform(Matrix.Translation(at) @ turn)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add(bm, name, mat, parent, bevel=bevel, segments=segments)


def lathe(profile, axis="z", at=(0, 0, 0), name="lathe", mat=None, parent=None, n=96, smooth=30):
    """Turned part. The profile is a list of (radius, height)."""
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), h)) for i in range(n)] if r > 1e-6 else [bm.verts.new((0, 0, h))] for r, h in profile]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            face = [a[i], a[j], b[j], b[i]] if len(a) > 1 and len(b) > 1 else [a[0], b[j], b[i]] if len(a) == 1 and len(b) > 1 else [a[i], a[j], b[0]] if len(a) > 1 else None
            if face:
                bm.faces.new(face)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.transform(Matrix.Translation(at) @ AXES[axis])
    return add(bm, name, mat, parent, smooth=smooth)


def tube(points, radius, name="tube", mat=None, parent=None, closed=False, sides=6):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", radius, sides, True
    s = curve.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
    s.use_cyclic_u = closed
    o = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(o)
    if mat:
        curve.materials.append(mat)
    s.use_smooth = True
    o.parent = parent
    return o


def join(objects, name="joined"):
    bm = bmesh.new()
    for o in objects:
        me = o.data.copy()
        me.transform(o.matrix_basis)
        bm.from_mesh(me)
    out = add(bm, name, None, objects[0].parent, smooth=0)
    for m in objects[0].data.materials:
        out.data.materials.append(m)
    for o in objects:
        bpy.data.objects.remove(o)
    return out


def cut(target, cutters, face=None, op="DIFFERENCE", smooth=35):
    """Removes the cutters from the target. With face, the freshly cut surface is painted in that material, as on a museum cutaway."""
    for c in cutters if isinstance(cutters, (list, tuple)) else [cutters]:
        if face:
            c.data.materials.clear()
            c.data.materials.append(face)
        m = target.modifiers.new("cut", "BOOLEAN")
        m.object, m.operation, m.solver = c, op, "EXACT"
        if face:
            m.material_mode = "TRANSFER"
        bpy.context.view_layer.update()
        bake(target)
        bpy.data.objects.remove(c)
    target.data.shade_smooth()
    target.data.set_sharp_from_angle(angle=math.radians(smooth))
    return target


def rounded(w, h, r, n=8, cx=0.0, cy=0.0):
    out = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 3 * PI / 2)):
        for i in range(n + 1):
            a = start + i / n * PI / 2
            out.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return out


def circle(r, cx=0.0, cy=0.0, n=48):
    return [(cx + r * math.cos(2 * PI * i / n), cy + r * math.sin(2 * PI * i / n)) for i in range(n)]


def bolt(at, axis="z", r=0.07, mat=None, parent=None, way=1):
    """Hex head with a washer."""
    d = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0)), "z": Vector((0, 0, 1))}[axis] * way
    p = Vector(at)
    cylinder(r * 1.45, 0.025, p + d * 0.012, axis, "washer", mat, parent, n=32)
    cylinder(r, r * 1.1, p + d * (0.025 + r * 0.55), axis, "bolt", mat, parent, bevel=r * 0.12, n=6)


def light(at, size, power, color=(1, 1, 1), target=(0, 0, 0)):
    d = bpy.data.lights.new("light", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", size[0], size[1], power, color
    o = bpy.data.objects.new("light", d)
    bpy.context.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o


def camera(at, target, lens=70):
    c = bpy.data.cameras.new("camera")
    c.lens = lens
    o = bpy.data.objects.new("camera", c)
    bpy.context.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def setup(width, height, samples=32, ambient=0.35):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CPU", samples, True
    s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, 0.03
    s.cycles.max_bounces, s.cycles.glossy_bounces, s.cycles.diffuse_bounces, s.cycles.transmission_bounces = 6, 4, 2, 4
    s.cycles.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = width, height, 100
    s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("world")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = ambient


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def project(point):
    """Where a point lands in the picture, as shares of its width and height from the top left."""
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(point))
    return round(v.x, 4), round(1 - v.y, 4)


def lens():
    """Three rows that turn a point (x, y, z, 1) into (across * depth, down * depth, depth), as shares of the picture. Scenes use it to draw on the model."""
    s, c = bpy.context.scene, bpy.context.scene.camera
    bpy.context.view_layer.update()
    m = c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=s.render.resolution_x, y=s.render.resolution_y) @ c.matrix_world.inverted()
    row = lambda a, k, b: [round(k * p + b * q, 6) for p, q in zip(m[a], m[3])]
    return [row(0, 0.5, 0.5), row(1, -0.5, 0.5), row(3, 1, 0)]


