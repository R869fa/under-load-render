"""Valvula com e sem mola, em corte. desmo.py job.json ; job = lista de {out,size,spp,cam:[pos,alvo,lente],deg (came, 0=pico),kind:'desmo'|'spring',x (abertura da valvula, sobrepoe), hide:[...],arrows}"""
import sys,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit import *
import kit,cams,os
from cams import CZ,PY,PZ,R0,RP,RF
def scene(kind):
    reset();G={}
    steel=material('steel',(.68,.69,.71),1,.2,brushed=True);valve=material('valve',(.80,.80,.80),1,.16,brushed=True);rockm=material('rocker',(.95,.42,.04),.75,.30,bump=.06,bump_scale=60);shaft=material('shaft',(.42,.43,.46),1,.28,brushed=True)
    copen=material('copen',(.06,.32,.85),.75,.24);cclose=material('cclose',(.95,.42,.04),.75,.24);cast=material('cast',(.34,.37,.41),.85,.5,bump=.3,bump_scale=70);face=material('face',(.46,.52,.60),.3,.42,bump=.10,bump_scale=90);bronze=material('bronze',(.62,.38,.16),1,.3);pipe=material('pipe',(.52,.53,.55),1,.34,bump=.1);seatm=material('seat',(.82,.74,.58),1,.25);springm=material('spring',(.60,.62,.66),1,.2);capm=material('cap',(.72,.73,.75),1,.2)
    def weld(o):
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
    FR=lambda o,m=face:cut(weld(o),box((4,8,8),(2+(0 if o.name.startswith("head") else .004),0,0)),m)
    # cabecote com duto e galeria de agua
    X=.95;cx=-X/2+.0
    M_=lambda P:[(-a,b) for a,b in P][::-1]
    head=prism(M_([(-.62,.012),(.92,.012),(.92,.80),(.40,.80),(.18,.79),(-.62,.79)]),1.0,'x',at=(-.5+.4,0,0),name='head',mat=cast,bevel=.012)
    def cat(P,n=14):
        P=[P[0]]+P+[P[-1]];o=[]
        for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
            for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        return o+[P[-2]]
    pt=tube(cat([Vector(p) for p in((0,0,-.25),(0,0,.0),(0,-.05,.16),(0,-.20,.32),(0,-.45,.41),(0,-.80,.43),(0,-1.4,.44))]),.205,sides=16)
    dep=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(pt.evaluated_get(dep));bpy.data.objects.remove(pt);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);pt=add(bm,'pt',pipe)
    print('head0',len(head.data.vertices));cut(weld(head),pt,pipe);print('head1',len(head.data.vertices))
    for P in([(-.54,.10),(-.30,.10),(-.27,.34),(-.17,.60),(-.17,.68),(-.54,.68)],[(.52,.08),(.86,.08),(.86,.17),(.62,.17)],[(.30,.67),(.86,.70),(.86,.74),(.36,.73)]):cut(head,prism(M_(P),1.6,'x',at=(-.1,0,0),mat=cast),cast)
    cut(head,cylinder(.093,.9,(0,0,.85),'z',n=64),cast);print('head2',len(head.data.vertices));FR(head);print('head3',len(head.data.vertices))
    st=lathe([(.205,.004),(.262,.004),(.262,.055),(.215,.055),(.205,.03),(.205,.004)],name='seat',mat=seatm);FR(st,seatm)
    g=lathe([(.040,.42),(.09,.46),(.092,.79),(.040,.79),(.040,.42)],name='guide',mat=bronze);FR(g,bronze)
    # manga que guia o copo (28 na patente) / assento da mola
    if kind=='desmo':
        sl=lathe([(.0885,.70),(.093,.70),(.093,.80),(.22,.80),(.22,.835),(.142,.845),(.135,1.09),(.0885,1.09),(.0885,.70)],name='sleeve',mat=shaft);FR(sl,capm)
        for y in(-.18,.18):bolt((-.05,y,.835),'z',.028,steel)
    else:
        sl=lathe([(.045,.79),(.21,.79),(.21,.82),(.045,.82),(.045,.79)],name='sleeve',mat=shaft);FR(sl,capm)
    # valvula inteira (nao cortada), origem no assento
    v=empty('v');G['v']=v
    prof=[(0,0),(.250,0),(.250,.020),(.232,.040),(.15,.062),(.085,.105),(.052,.17),(.040,.26),(.040,.78),(.040,1.16)]
    if kind=='desmo':
        prof=prof[:-1]+[(.040,.80),(.062,.86),(.062,1.150),(.042,1.150),(.042,1.232),(.062,1.232),(.062,1.300),(.055,1.306),(0,1.306)]
        lathe(prof,name='valve',mat=valve,parent=v)
        cp=lathe([(0,1.306),(.066,1.306),(.066,.94),(.087,.94),(.087,1.285),(.165,1.300),(.165,1.325),(.150,CZ-R0),(0,CZ-R0)],name='cup',mat=capm,parent=v)
        # janela por onde o garfo passa
        weld(cp);cut(cp,box((.5,.4,.21),(0,.2,1.165)),capm);cut(cp,box((.5,.8,.8),(.25+.0,0,.98+.31-.4)),capm)
    else:
        prof=prof[:-1]+[(.040,1.20),(0,1.20)];lathe(prof,name='valve',mat=valve,parent=v)
        lathe([(.041,1.13),(.06,1.13),(.10,1.165),(.215,1.165),(.215,1.20),(.041,1.20)],name='ret',mat=shaft,parent=v)
        cp=lathe([(0,1.202),(.235,1.202),(.235,1.03),(.250,1.03),(.250,CZ-R0-.012),(.238,CZ-R0),(0,CZ-R0)],name='bucket',mat=capm,parent=v);FR(cp,capm)
    # comando
    cs=empty('cs',at=(0,0,CZ));G['cs']=cs;p1,p2=cams.profiles()
    c1=prism(p1,.13,'x',(0,0,0),'c1',copen,cs,bevel=.008)
    if kind=='desmo':c2=prism(p2,.11,'x',(-.155,0,0),'c2',cclose,cs,bevel=.008)
    cylinder(.112,1.0,(-.36,0,0),'x','shaft',shaft,cs,bevel=.01);cut(cs.children[-1],cylinder(.045,2,(0,0,0),'x',n=40),shaft) if 0 else None
    cylinder(.05,.012,(.143,0,0),'x','ctr',material('hole',(.02,.02,.03),.2,.5),cs)
    # balancim em L
    if kind=='desmo':
        r=empty('r',at=(0,PY,PZ));G['r']=r
        import numpy as np
        A=cams.P0;ux=lambda a:(math.cos(a),math.sin(a))
        # braco de cima: face curva (raio RP) voltada para o came
        a0=math.atan2(-cams._d[1],-cams._d[0]);arc=[(A[0]+RP*ux(a0+t)[0],A[1]+RP*ux(a0+t)[1]) for t in [math.radians(q) for q in range(-52,53,4)]]
        tip=arc[0];hub=.118
        out=arc[::1];up=out if out[0][1]>out[-1][1] else out[::-1]
        pts=up+[(-.085,.082),(0,-.02),(.112,.036),(.075,.20),(up[0][0]+.075,up[0][1]-.05),(up[0][0]+.045,up[0][1]+.018),(up[0][0]+.018,up[0][1]+.022)]
        prism(pts,.11,'x',(-.155,0,0),'arm29',rockm,r,bevel=.012)
        F=cams.F0
        for x in(-.066,.066):
            q=[(F[0]+RF*math.cos(t),F[1]+RF*math.sin(t)) for t in [math.radians(b) for b in range(60,271,15)]]
            prism(q+[(-.16,-.01),(-.075,-.09),(0,-.02),(.02,.10),(-.09,.165)],.045,'x',(x,0,0),'fork',rockm,r,bevel=.010)
        cylinder(hub,.36,(-.055,0,0),'x','hub',rockm,r,bevel=.012);cylinder(.070,.40,(-.05,0,0),'x','ecc',bronze,r,bevel=.006);cylinder(.045,.44,(-.05,0,0),'x','pin',steel,r,bevel=.006)
        prism([(PY-.13,.80),(PY+.20,.80),(PY+.10,PZ+.06),(PY,PZ+.13),(PY-.10,PZ+.04)],.10,'x',(-.33,0,0),'brk',cast,None,bevel=.012)
    G['springm']=springm;G['steel']=steel;G['mats']=dict(copen=copen,cclose=cclose,rock=rockm,valve=valve);return G
def coil(G,z0,z1,R=.150,wire=.019,turns=6.0,n=36):
    P=[];N=int(turns*n)
    for i in range(N+1):
        u=i/N;s=u+.0;w=min(1,max(0,(u*turns-.8)/(turns-1.6)));t=2*PI*turns*u;P.append((R*math.cos(t),R*math.sin(t),z0+wire+(z1-z0-2*wire)*w))
    return tube(P,wire,'coil',G['springm'],sides=6)
def pose(G,kind,deg,x=None):
    th=math.radians(deg);h=cams.lift(th);G['cs'].rotation_euler=(th,0,0);vx=h if x is None else x;G['v'].location=(0,0,-vx)
    if kind=='desmo':G['r'].rotation_euler=(cams.rock(h),0,0)
    else:
        for o in [o for o in bpy.data.objects if o.name.startswith('coil')]:bpy.data.objects.remove(o)
        coil(G,.82,1.165-vx);coil(G,.82,1.165-vx,.098,.014,7.5)
def lights():
    light((4,-3.2,4.6),(2.6,2.6),190,(1,.97,.92),(0,.1,.8));light((3.2,4.2,1.6),(1.6,3.2),95,(.62,.78,1),(0,.1,.8));light((-2.5,1,4.2),(3,1),150,(.75,.86,1),(0,0,1));light((5,.2,-.6),(2,1),35,(1,.9,.8),(0,.1,.6))
if __name__=='__main__':
    J=json.load(open(sys.argv[1]));cur=None
    for j in J:
        k=j.get('kind','desmo')
        if k!=cur:G=scene(k);lights();cur=k;kit.setup(*j['size'],j['spp'],.35);cam=camera((5,0,1),(0,0,1))
        s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=j['size'];s.cycles.samples=j['spp'];p,t,l=j['cam'];cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=l
        pose(G,k,j['deg'],j.get('x'));os.makedirs(os.path.dirname(j['out']),exist_ok=True);render(j['out'])
