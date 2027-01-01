"""Animated shots of a water-cooled engine, cut open. engine.py <shot> <a:b> [scale] [samples]
Shots: hook, heat, fire, melt, walls, warp, close. Frames go to frames/<shot>_NNNN.png, with points for labels in frames/<shot>_a.json."""
import sys,os,json,math,random,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(H))
SHOT=sys.argv[1];F0,F1=map(int,sys.argv[2].split(':'));PCT=float(sys.argv[3]) if len(sys.argv)>3 else .75;SPP=int(sys.argv[4]) if len(sys.argv)>4 else 16
NF=json.load(open(H+'/frames.json'))[SHOT];MULTI=SHOT in('hook','warp','close');WET=SHOT in('hook','fire','walls','close')
os.makedirs('frames',exist_ok=True);argv=sys.argv
src=open(H+'/cylinder.py').read().replace('D(64)','D(52)');cfg=json.dumps(dict(r=11,deg=0));sys.argv=['cylinder','x.png',cfg];OTHER=[]
if MULTI:
    ns={};exec(compile(src.replace('PX=.0 if DI else VX','PX=9'),'whole','exec'),ns)
    import bpy
    roots=[o for o in bpy.data.objects if o.parent is None]
    def dup(o,par=None):
        q=o.copy();bpy.context.collection.objects.link(q);q.parent=par
        for c in o.children:dup(c,q)
        return q
    sets=[roots]+[[dup(o) for o in roots] for k in(2,3)]
    for k,S_ in enumerate(sets):
        for o in S_:o.location.x-=k+1
        g={n:next(o for o in S_ if o.type=='EMPTY' and o.name.split('.')[0]==n) for n in('piston','rod','crank')};OTHER.append((g,-(k+1),(180,180,0)[k]))
    src=src.replace('reset()','',1)
exec(compile(src,'cylinder','exec'))
ez=lambda u:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,u)));sm=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)));mix=lambda a,b,u:[x+(y-x)*u for x,y in zip(a,b)]
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
# valve train that follows the crank
vf=material('valveface',(.50,.53,.57),.80,.36)
for o in list(bpy.data.objects):
    if o.name.startswith('valve') and (not MULTI or o.matrix_world.translation.x>-.6):cut(o,box((2,4,8),(PX+1.003,0,2)),vf)
LO=lobe();VA=[]
for o in list(bpy.data.objects):
    if o.type=='EMPTY' and o.name.startswith('ax') and o.location.x>-.5 and any(c.name.startswith('valve') for c in o.children):
        w=-1 if o.rotation_euler.x>0 else 1
        VA.append((w,[c for c in o.children if c.name.startswith(('valve','bucket','retainer'))],[c for c in o.children if c.name.startswith('spring')],[c for c in o.children if c.name.startswith('cam')][0]))
MV=[K,Rd,CR]+[q for v in VA for q in v[1]+v[2]+[v[3]]]+[o for g,_,_ in OTHER for o in g.values()]
def slide(th):a=D(th);py,pz=-TH*math.sin(a),TH*math.cos(a);return py,pz,pz+math.sqrt(ROD**2-py*py)
def place3(k,r,c,x,th):
    py,pz,h=slide(th);k.location=(x,0,h);r.location=(x,py,pz);r.rotation_euler=(math.asin(py/ROD),0,0);c.rotation_euler=(D(th),0,0);return h
def pose(th):
    """th 0 = top between exhaust and intake, 360 = firing"""
    h=place3(K,Rd,CR,0,th)
    for g,x,d in OTHER:place3(g['piston'],g['rod'],g['crank'],x,th+d)
    for w,sl,sp,cm in VA:
        ph=D(180+(th-(110 if w<0 else 610))/2);cm.rotation_euler=(ph,0,0);L=max(0,-min(y*math.sin(ph)+z*math.cos(ph) for y,z in LO)-.107)
        for o in sl:o.location=(0,0,-L)
        s=1-L/.235
        for o in sp:o.scale=(1,1,s);o.location=(0,0,.515*(1-s))
    return h+CH
def key(f):
    for o in MV:
        for p in('location','rotation_euler','scale'):o.keyframe_insert(p,frame=f)
# gas in the chamber: the flame grows from the spark, then fills the cylinder
R2=E_-.010;G1=chev(0,1,R2,'gas',None);cut(G1,box((2,4,8),(PX+1.0005,0,0)),None);GF=[(v.co.x,v.co.y,-abs(v.co.y)*TN,v.co.z+abs(v.co.y)*TN>.5) for v in G1.data.vertices]
gm=bpy.data.materials.new('gas');gm.use_nodes=True;t=gm.node_tree;t.nodes.clear();N_=lambda k:t.nodes.new('ShaderNode'+k);L_=t.links.new
ou,em,tr,mx,geo,nz,ra,ds,ad,dv=[N_(k) for k in('OutputMaterial','Emission','BsdfTransparent','MixShader','NewGeometry','TexNoise','ValToRGB','VectorMath','Math','Math')]
nz.noise_dimensions='4D';nz.inputs['Scale'].default_value=6;nz.inputs['Detail'].default_value=5;L_(geo.outputs['Position'],nz.inputs['Vector']);ds.operation='DISTANCE';ds.inputs[1].default_value=(.2,0,RZ-.02);L_(geo.outputs['Position'],ds.inputs[0])
ad.operation='MULTIPLY_ADD';L_(nz.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.5;sb=N_('Math');sb.operation='SUBTRACT';L_(ds.outputs['Value'],sb.inputs[0]);sb.inputs[1].default_value=.25;L_(sb.outputs[0],ad.inputs[2]);dv.operation='DIVIDE';L_(ad.outputs[0],dv.inputs[0]);L_(dv.outputs[0],ra.inputs[0])
cr=ra.color_ramp;cr.elements[0].position=.15;cr.elements[0].color=(1,.66,.22,1);cr.elements[1].position=1;cr.elements[1].color=(.55,.02,0,1);q=cr.elements.new(.5);q.color=(1,.24,.02,1)
al=N_('ValToRGB');al.color_ramp.elements[0].position=.85;al.color_ramp.elements[0].color=(1,1,1,1);al.color_ramp.elements[1].position=1;al.color_ramp.elements[1].color=(.12,.12,.12,1);L_(dv.outputs[0],al.inputs[0]);am=N_('Math');am.operation='MULTIPLY';L_(al.outputs[0],am.inputs[0]);L_(am.outputs[0],mx.inputs[0])
L_(ra.outputs[0],em.inputs[0]);L_(tr.outputs[0],mx.inputs[1]);L_(em.outputs[0],mx.inputs[2]);L_(mx.outputs[0],ou.inputs[0]);G1.data.materials.clear();G1.data.materials.append(gm);G1.visible_shadow=False
def gas(th,top,t):
    c=th%720;z0,z1=top+.002,RZ-.002;G1.data.vertices.foreach_set('co',[v for x,y,b,u in GF for v in(x,y,b+(z1 if u else z0))]);G1.data.update();nz.inputs['W'].default_value=t*.35
    on=352<=c<700;G1.hide_render=not on
    if on:dv.inputs[1].default_value=.05+.95*sm((c-352)/45);am.inputs[1].default_value=.88*(1-sm((c-480)/170))**1.3;em.inputs[1].default_value=1.75-.9*sm((c-400)/160)
# water: cold blue at the bottom, hot orange in the head
COLD=(.02,.22,1.);WARM=(1.,.27,.02);MIDC=(.62,.50,.52);P2=lambda a,b,u:tuple(mix(a,b,min(1,max(0,u))));hc=lambda u:P2(COLD,MIDC,u*2) if u<.5 else P2(MIDC,WARM,u*2-1)
WZ0,WZ1=Z0+.16,DECK+.20;DOTS=[]
if WET:
    m=bpy.data.materials.new('water');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N_=lambda k:t.nodes.new('ShaderNode'+k);L_=t.links.new
    o_,e,g,s,mr,nw,rw,a1,m1=[N_(k) for k in('OutputMaterial','Emission','NewGeometry','SeparateXYZ','MapRange','TexNoise','ValToRGB','Math','Math')];nw.noise_dimensions='4D';nw.inputs['Scale'].default_value=7;m1.operation='MULTIPLY_ADD';m1.inputs[1].default_value=.35;m1.inputs[2].default_value=-.175
    L_(g.outputs['Position'],s.inputs[0]);L_(g.outputs['Position'],nw.inputs['Vector']);L_(s.outputs['Z'],mr.inputs[0]);mr.inputs[1].default_value=WZ0;mr.inputs[2].default_value=WZ1;L_(nw.outputs[0],m1.inputs[0]);L_(mr.outputs[0],a1.inputs[0]);L_(m1.outputs[0],a1.inputs[1]);L_(a1.outputs[0],rw.inputs[0]);c=rw.color_ramp
    c.elements[0].color=(*[x*.45 for x in COLD],1);c.elements[1].color=(*[x*.75 for x in WARM],1);q=c.elements.new(.5);q.color=(.36,.29,.31,1);L_(rw.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.25;L_(e.outputs[0],o_.inputs[0]);half=lambda o:cut(o,box((2,4,8),(PX+1-.004,0,0)),m);e_=.0015
    half(lathe([(.475+e_,WZ0+e_),(.565-e_,WZ0+e_),(.565-e_,DECK-.10-e_),(.475+e_,DECK-.10-e_),(.475+e_,WZ0+e_)],mat=m,name='water',n=128))
    for w in(-1,1):
        half(prism([(w*y,DECK+z) for y,z in((.447,.057),(.573,.057),(.583,.077),(.583,.183),(.57,.197),(.502,.162),(.447,.098))],1.5,'x',at=(-.30,0,0),mat=m));half(prism(circle(.034,w*.128,DECK+.40,24),1.5,'x',at=(-.30,0,0),mat=m))
    BALL=[]
    for k in range(13):
        c=hc(k/12);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);d=add(bm,'ball',None);q=material(f'd{k}',c,0,.3);glow(q,tuple(x**1.3 for x in c),1.);d.data.materials.append(q);BALL.append(d.data);d.hide_render=True
    rnd=random.Random(4)
    def new(**k):o=bpy.data.objects.new('dot',BALL[0]);bpy.context.collection.objects.link(o);o.visible_shadow=False;DOTS.append((o,k))
    ya,yb=math.sqrt(.475**2-PX*PX)+.018,math.sqrt(.565**2-PX*PX)-.018
    for w in(-1,1):
        for i in range(32):new(w=w,s=i/32,y=mix([ya],[yb],rnd.random())[0],r=.009+.004*rnd.random(),v=.30)
        for i in range(10):new(w=w,s=i/10,y=None,z=DECK+.072+.03*rnd.random(),r=.009+.003*rnd.random(),v=.55)
def water(t):
    for o,k in DOTS:
        s=(k['s']+t*k['v'])%1
        if k['y'] is None:y=.462+.10*s;z=k['z']+.05*s
        else:y=k['y']+.006*math.sin(9*s+k['s']*40);z=WZ0+.018+s*(DECK-.10-WZ0-.036)
        o.location=(PX+.004,k['w']*y,z);o.data=BALL[round(12*min(1,max(0,(z-WZ0)/(WZ1-WZ0))))];o.scale=[max(1e-4,k['r']*min(1,s*12,(1-s)*12))]*3
# walls glow near the fire
hot=dict(heat=.35,melt=.4,fire=.3,warp=.3).get(SHOT,.25);NEAR=[]
for m,k in((face,1),(bore,.8)):
    t=m.node_tree;p=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeNewGeometry');d=t.nodes.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(.2,0,RZ-.10);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.34;mr.inputs[2].default_value=.66;mr.inputs[3].default_value=k*hot;mr.inputs[4].default_value=0
    t.links.new(g.outputs['Position'],d.inputs[0]);t.links.new(d.outputs['Value'],mr.inputs[0]);t.links.new(mr.outputs[0],p.inputs['Emission Strength']);p.inputs['Emission Color'].default_value=(1,.045,0,1);NEAR.append((mr,k))
# head that bows up in the middle (exaggerated)
BEND=[]
if SHOT=='warp':
    for o in list(bpy.data.objects):
        if o.name.startswith('pt'):bpy.data.objects.remove(o)
    pose(330);bpy.context.view_layer.update();xa,xb=-3.5,PX;mid,hl=(xa+xb)/2,(xb-xa)/2
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o is G1:continue
        M=o.matrix_world.copy();zs=[(M@v.co).z for v in o.data.vertices]
        if min(zs)<DECK-.02 and not o.name.startswith('valve'):continue
        o.data=o.data.copy();Mi=M.inverted();xs=[(M@v.co).x for v in o.data.vertices]
        if max(xs)-min(xs)>.3:
            bm=bmesh.new();bm.from_mesh(o.data)
            for i in range(1,8):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Mi@Vc((min(xs)+(max(xs)-min(xs))*i/8,0,0)),plane_no=(1,0,0))
            bm.to_mesh(o.data);bm.free()
        BEND.append((o,Mi,[M@v.co for v in o.data.vertices]))
def bend(a):
    for o,Mi,V in BEND:
        o.data.vertices.foreach_set('co',[c for p in V for c in Mi@Vc((p.x,p.y,p.z+a*max(0,1-((p.x-mid)/hl)**2)))]);o.data.update()
setup(1080,1240,SPP,.34);T=(0,0,1.7);light((6,-6,6),(4,4),620,(1,.97,.92),T);light((5,7,3),(1.4,5),460,(.75,.86,1),T);light((-3,0,8),(6,4),420,target=T);light((7,0,-1),(5,2),170,(.8,.9,1),T)
if MULTI:light((-1.5,7,3),(5,5),500,(1,.97,.92),(-1.5,0,1.7));light((-1.5,-7,3),(5,5),300,(.8,.9,1),(-1.5,0,1.7))
S=bpy.context.scene;S.render.resolution_percentage=int(PCT*100);S.view_settings.look='AgX - Punchy';S.render.motion_blur_position='START';S.render.motion_blur_shutter=1;S.render.image_settings.compression=30
c_=S.cycles;c_.max_bounces=4;c_.glossy_bounces=3;c_.diffuse_bounces=1;c_.transparent_max_bounces=12;c_.adaptive_threshold=.05;c_.caustics_reflective=c_.caustics_refractive=False;c_.seed=3
cam=camera((6,0,2),(0,0,1.6),78);cam.data.clip_start=.01
def aim(c,x=0):
    az,el,d,ty,tz=c;az,el=D(az),D(el);t=Vc((.1+x,ty,tz));cam.location=t+Vc((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))*d;cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
# crank angle, degrees per frame, camera
def plan(i):
    t=i/30;u=i/max(1,NF-1);e=ez(u)
    if SHOT=='hook':
        r=40;f=lambda x:200+30*x+(97-30)*(x*x/(2*r) if x<r else x-r/2);return f(i),f(i+1)-f(i),mix([27,12,7.6,0,1.66],[18,9,5.6,0,1.74],e),0
    if SHOT=='heat':return 356+3.2*i,3.2,mix([-22,8,5.3,0,1.62],[-12,6,4.5,0,1.64],e),0
    if SHOT=='fire':return 338+66*ez((t-.1)/4.2)+.18*i,.9,mix([15,6,3.5,0,1.74],[8,4,2.2,0,1.84],e),0
    if SHOT=='melt':return 372+.35*i,.35,mix([12,5,2.7,.14,1.80],[5,3,2.05,.32,1.80],e),0
    if SHOT=='walls':return 380+1.6*i,1.6,mix([14,5,3.5,.20,1.72],[22,6,2.5,.40,1.66],e),0
    if SHOT=='warp':return 330,0,mix([74,8,8.0,0,1.93],[84,5,6.2,0,1.87],e),-1.6
    return 250+9*i,9,mix([16,7,4.4,0,1.72],[26,13,7.6,0,1.64],ez((u-.1)/.85)),0
PTS={};t0=time.time()
for i in range(F0,min(F1,NF)):
    th,st,c,x=plan(i);top=pose(th);gas(th,top,i/30)
    if WET:water(i/30+1)
    if SHOT=='warp':G1.hide_render=True;bend(.09*ez((i/30-.35)/2.0))
    aim(c,x);b=st>2;S.render.use_motion_blur=b
    if b:
        pose(th-st*.22);key(1);pose(th+st*.22);key(2);S.frame_set(1)
    bpy.context.view_layer.update();PTS[i]=dict(roof=project((PX,0,RZ)),wR=project((PX,.50,Z0+.45)),hR=project((PX,.52,DECK+.12)),gap=project((-1.65,W2,DECK+.02)))
    render(f'frames/{SHOT}_{i:04d}.png');json.dump(PTS,open(f'frames/{SHOT}_{F0}.json','w'))
    if b:
        for o in MV:o.animation_data_clear()
    print('T',SHOT,i,round(time.time()-t0,1),flush=True)
