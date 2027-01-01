"""Animated cutaways of cooling parts. parts.py <shot> <a:b> [scale] [samples]
Shots: pump, rad, fan, cold, wax, cap. Frames go to frames/<shot>_NNNN.png, points for labels to frames/<shot>_a.json. 1 unit = 10 mm (fan: 100 mm)."""
import sys,os,json,math,random,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(H))
SHOT=sys.argv[1];F0,F1=map(int,sys.argv[2].split(':'));PCT=float(sys.argv[3]) if len(sys.argv)>3 else .75;SPP=int(sys.argv[4]) if len(sys.argv)>4 else 16
NF=json.load(open(H+'/frames.json'))[SHOT];PC='thermo' if SHOT in('cold','wax') else SHOT;os.makedirs('frames',exist_ok=True);Q=dict(t=0,spin=0,lift=0)
ez=lambda u:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,u)));sm=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)));mix=lambda a,b,u:[x+(y-x)*u for x,y in zip(a,b)]
from kit import *
D=math.radians;Vc=Vector;reset();rnd=random.Random(3)
steel=material('steel',(.66,.67,.69),1,.22,brushed=True);zinc=material('zinc',(.62,.55,.38),1,.30,brushed=True);brass=material('brass',(.80,.52,.18),1,.25,brushed=True);capm=material('capm',(.47,.49,.52),.9,.32);alu=material('alu',(.70,.72,.74),1,.30,brushed=True);cast=material('cast',(.40,.42,.45),.85,.45,bump=.3,bump_scale=14);face=material('face',(.50,.54,.60),.35,.40,bump=.08,bump_scale=20);rubber=material('rubber',(.025,.025,.03),0,.5);black=material('black',(.045,.048,.055),.1,.36,bump=.12,bump_scale=40);hub=material('hub',(.30,.31,.33),1,.35)
def glow(m,c,k):
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=k;return m
COLD=(.02,.22,1.);WARM=(1.,.27,.02)
def lerp(a,b,u):u=max(0,min(1,u));return tuple(x+(y-x)*u for x,y in zip(a,b))
MIDC=(.62,.50,.52)
def hc(u):return lerp(COLD,MIDC,u*2) if u<.5 else lerp(MIDC,WARM,u*2-1)
def flat(c,k=1,al=1):
    m=bpy.data.materials.new('f');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;e=N('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=k;o=N('ShaderNodeOutputMaterial')
    if al<1:x=N('ShaderNodeMixShader');x.inputs[0].default_value=al;t.links.new(N('ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
    else:t.links.new(e.outputs[0],o.inputs[0])
    return m
BALL=[]
for k in range(13):
    c=hc(k/12);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);o=add(bm,'ball',None);o.data.materials.append(glow(material(f'd{k}',c,0,.25),tuple(x**1.3 for x in c),.9));BALL.append(o.data);o.hide_render=True
DOTS=[]
def dot(f,r):
    """f(t) gives (position, warmth 0-1, size 0-1)"""
    o=bpy.data.objects.new('dot',BALL[0]);bpy.context.collection.objects.link(o);o.visible_shadow=False;DOTS.append((o,f,r))
def dots(t):
    for o,f,r in DOTS:
        p,u,k=f(t);o.hide_render=k<.02
        if k>=.02:o.location=p;o.data=BALL[round(12*min(1,max(0,u)))];o.scale=[r*k]*3
ends=lambda s,k=10:min(1,s*k,(1-s)*k)
def cat(P,n=16):
    P=[Vc(p) for p in P];P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-2]]
def flow(path,n,r=.10,j=.5,jx=.4,v=.2,on=lambda t:1,warm=lambda t:0):
    P=cat(path)
    for i in range(n):
        q=Vc((-abs(rnd.gauss(0,jx)),rnd.uniform(-j,j),rnd.uniform(-j,j)))
        def f(t,s0=i/n,q=q):
            s=(s0+t*v)%1;x=s*(len(P)-1);k=min(len(P)-2,int(x));return P[k].lerp(P[k+1],x-k)+q,warm(t),ends(s)*on(t)
        dot(f,r*rnd.uniform(.75,1.2))
def arr(a,b,c,r=.12,k=1.1):
    a,b=Vc(a),Vc(b);d=b-a;L=d.length;h=r*3.4;m=flat(c,k)
    o=cylinder(r,L-h,(0,0,(L-h)/2),'z',mat=m,n=24);q=cylinder(r*2.1,h,(0,0,L-h/2),'z',mat=m,n=32,top=.001)
    e=empty('arrow',at=a);e.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for z in(o,q):z.parent=e;z.visible_shadow=False
    return e
def half(o,m=None):cut(o,box((20,40,40),(10,0,0)),m or face);return o
def coil(r,w,z0,z1,turns,mat,corte=False):
    if not corte:return tube([(r*math.cos(t),r*math.sin(t),z0+(z1-z0)*t/(2*PI*turns)) for t in [2*PI*turns*i/220 for i in range(221)]],w,'mola',mat,sides=4)
    n=int(turns+1.5);f=lambda t:(r*math.cos(t),r*math.sin(t),z0+(z1-z0)*t/(2*PI*turns))
    for k in range(n):
        a=[2*PI*k+PI/2+PI*i/40 for i in range(41)];a=[t for t in a if 0<=t<=2*PI*turns]
        if len(a)>2:tube([f(t) for t in a],w,'mola',mat,sides=4)
T=(0,0,0)
if PC=='thermo':
    wet=glow(material('wet',(0,0,0),0,.4),COLD,.16)
    lo=box((7.4,7.6,5.2),(0,0,-2.72),'carc',cast,bevel=.25);cut(lo,cylinder(3.0,4.1,(0,0,-2.0),'z',n=96),wet);cut(lo,cylinder(.95,3,(0,0,-5),'z',n=64),wet);cut(lo,cylinder(1.15,3,(0,-3.6,-2.3),'y',n=64),wet);half(lo)
    up=lathe([(3.75,.16),(3.75,.75),(3.0,.95),(2.55,1.9),(2.15,2.7),(2.0,3.6),(2.0,5.2),(1.62,5.2),(1.62,3.6),(1.75,2.75),(2.2,1.8),(2.55,.9),(2.55,.16),(3.75,.16)],mat=cast,name='tampa');half(up)
    hose=lathe([(2.03,3.9),(2.5,3.9),(2.5,7),(2.03,7),(2.03,3.9)],mat=rubber);half(hose);cl=lathe([(2.5,4.35),(2.6,4.35),(2.6,4.85),(2.5,4.85),(2.5,4.35)],mat=steel);half(cl,steel)
    g=lathe([(2.45,-.10),(3.1,-.10),(3.1,.15),(2.45,.15),(2.45,-.10)],mat=rubber);half(g,rubber)
    fl=lathe([(1.45,.50),(1.62,.58),(1.95,.40),(2.15,.10),(2.85,.10),(2.85,-.02),(2.08,-.02),(1.85,.28),(1.60,.42),(1.45,.38),(1.45,.50)],mat=zinc,name='flange');half(fl,zinc)
    def strap(P,w,m):
        o=tube([(0,y,z) for y,z in P],.5,'fita',m);bpy.data.objects.remove(o);a=[(y,z) for y,z in P];n=[]
        for i in range(len(a)):
            p,q=a[max(0,i-1)],a[min(len(a)-1,i+1)];dx,dz=q[0]-p[0],q[1]-p[1];l=math.hypot(dx,dz);n.append((-dz/l*.055,dx/l*.055))
        return prism([(y+u,z+v) for (y,z),(u,v) in zip(a,n)]+[(y-u,z-v) for (y,z),(u,v) in list(zip(a,n))[::-1]],w,'x',mat=m,bevel=.01)
    strap([(-1.72,.45),(-1.45,1.1),(-.42,2.25),(-.22,2.35),(.22,2.35),(.42,2.25),(1.45,1.1),(1.72,.45)],.62,zinc)
    strap([(-2.2,0),(-2.12,-.7),(-1.75,-1.75),(-1.45,-2.0),(-.86,-2.0)],.75,zinc);strap([(2.2,0),(2.12,-.7),(1.75,-1.75),(1.45,-2.0),(.86,-2.0)],.75,zinc)
    r_=lathe([(.80,-2.06),(1.45,-2.06),(1.45,-1.94),(.80,-1.94),(.80,-2.06)],mat=zinc);half(r_,zinc)
    cylinder(.34,.26,(0,0,2.45),'z',mat=zinc,n=40,bevel=.03);cylinder(.17,2.42-(-.95),(0,0,(2.42-.95)/2),'z',mat=material('pino',(.85,.86,.88),1,.15),n=40)
    wax=material('wax',(.95,.78,.38),0,.45);MOVE=[]
    def state(t):
        """lift 0-1, melt 0-1, water warmth 0-1"""
        return (0,.0,.05+.25*sm(t/4.5)) if SHOT=='cold' else (ez((t-4.0)/2.2),sm((t-2.3)/1.5),.45+.5*sm(t/3.2))
    def rebuild(t):
        for o in MOVE:
            m=o.data;bpy.data.objects.remove(o)
            if m and m.users==0:(bpy.data.meshes if isinstance(m,bpy.types.Mesh) else bpy.data.curves).remove(m)
        MOVE.clear();old=set(bpy.data.objects);lf,mm,wt=state(t);L=.80*lf
        K=empty('K');K.location=(0,0,-L);a=[]
        a.append(half(lathe([(.72,.36),(1.1,.36),(1.56,.30),(1.56,.16),(1.1,.20),(.72,.20),(.72,.36)],mat=brass),brass))
        a.append(half(lathe([(1.40,.38),(1.66,.34),(1.66,.16),(1.56,.14),(1.56,.31),(1.40,.34),(1.40,.38)],mat=rubber),rubber))
        a.append(half(lathe([(.20,.75),(.52,.75),(.60,.62),(.72,.40),(.72,-2.05),(.62,-2.25),(.20,-2.25),(.20,-2.0),(.56,-2.0),(.56,.25),(.20,.45),(.20,.75)],mat=capm,name='caps'),capm))
        tp=-.95+L-.12
        sl=half(lathe([(.18,.44),(.54,.24),(.54,.10),(.34,.0),(.34,tp-.05),(.24,tp-.20),(0,tp-.22),(0,tp),(.18,tp+.02),(.18,.44)],mat=rubber,name='luva'),rubber);a.append(sl)
        wx=lerp((.95,.78,.38),(1.,.40,.02),mm);wm=glow(wax,wx,.25+.75*mm);p=wax.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*wx,1);p.inputs['Roughness'].default_value=.45-.3*mm
        a.append(half(lathe([(0,tp-.24),(.25,tp-.22),(.355,tp-.05),(.355,.0),(.545,.08),(.545,-1.99),(0,-1.99),(0,tp-.24)],mat=wm,name='cera'),wm))
        a.append(cylinder(.16,1.1,(0,0,-2.75),'z',mat=steel,n=32));a.append(lathe([(0,-3.23),(1.12,-3.23),(1.18,-3.18),(1.18,-3.10),(.5,-3.04),(0,-3.04)],mat=zinc))
        for o in a:o.parent=K
        coil(1.02,.085,-1.88,.10-L,4.5,steel,True);sc=coil(.55,.05,-3.02,-2.3,3,steel);sc.parent=K
        MOVE.extend(o for o in bpy.data.objects if o not in old);glow(wet,hc(wt),.16);wet.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[x*.25 for x in hc(wt)],1)
    w_=lambda t:state(t)[2];op=lambda t:sm(state(t)[0]*1.6-.2);cl=lambda t:1-op(t)
    flow([(-.9,-3.9,-2.3),(-.9,-2.4,-2.0),(-.9,-2.35,-.9),(-.9,-1.95,-.25),(-.9,-1.35,.9),(-.9,-.9,2.4),(-.9,-.6,6)],60,.11,.32,on=op,warm=w_);flow([(-.9,-2.6,-2.6),(-.9,0,-3.0),(-.9,2.4,-2.2),(-.9,2.3,-.9),(-.9,1.95,-.25),(-.9,1.35,.9),(-.9,.9,2.4),(-.9,.6,6)],70,.11,.32,on=op,warm=w_)
    flow([(-.9,-3.9,-2.3),(-.9,-2.4,-2.4),(-.9,-1.9,-3.1),(-.9,-1.3,-3.55),(-.9,-.45,-3.9),(-.9,-.2,-5.4)],55,.11,.25,on=cl,warm=w_);flow([(-.9,-2.6,-2.2),(-1.6,-1.6,-1.2),(-1.9,1.6,-1.2),(-.9,2.3,-2.2),(-.9,1.5,-3.5),(-.9,.45,-3.9),(-.9,.2,-5.4)],60,.11,.28,on=cl,warm=w_)
    def step(t,i,u):rebuild(t);dots(t);return mix([16,6,25.5,0,-.2],[11,4,20,0,-.9],ez(u)) if SHOT=='cold' else mix(mix([12,4,15,0,-.9],[12,3,11,0,-.9],ez((t-.2)/2.4)),[16,6,19,0,.1],ez((t-4.2)/2.6))
elif PC=='rad':
    N=7;PT=1.15;Ly=11.5;zt=lambda i:(i-(N-1)/2)*PT
    def wm(y):return hc(.96-.92*y)
    gm=bpy.data.materials.new('grad');gm.use_nodes=True;t=gm.node_tree;t.nodes.clear();n_=t.nodes.new;l_=t.links.new;g=n_('ShaderNodeNewGeometry');s=n_('ShaderNodeSeparateXYZ');mr=n_('ShaderNodeMapRange');ra=n_('ShaderNodeValToRGB');e=n_('ShaderNodeEmission');o=n_('ShaderNodeOutputMaterial');l_(g.outputs['Position'],s.inputs[0]);l_(s.outputs['Y'],mr.inputs[0]);mr.inputs[1].default_value=-4.6;mr.inputs[2].default_value=4.4;l_(mr.outputs[0],ra.inputs[0]);l_(ra.outputs[0],e.inputs[0]);l_(e.outputs[0],o.inputs[0]);e.inputs[1].default_value=1.0
    ra.color_ramp.elements[0].color=(*[x*.8 for x in WARM],1);ra.color_ramp.elements[1].color=(*[x*.6 for x in COLD],1);q=ra.color_ramp.elements.new(.5);q.color=(.40,.32,.34,1)
    for i in range(N):
        z=zt(i);o=box((4.4,Ly,.34),(-.0,0,z),'tubo',alu,bevel=.15);cut(o,box((4.16,Ly+1,.20),(0,0,z),bevel=.09),alu);half(o,alu)
        w=box((2.0,Ly+.6,.19),(-1.08,0,z),'agua',gm);
        for k in range(26):
            def f(t,s0=k/26,z=z+rnd.uniform(-.03,.03)):s=(s0+.13*t)%1;y=-Ly/2+.2+s*(Ly-.3);return (-.06,y,z),.96-.92*(y/9+.5),ends(s,20)
            dot(f,.062)
    fin=material('fin',(.74,.76,.78),1,.28)
    for i in range(N-1):
        z0,z1=zt(i)+.17,zt(i+1)-.17;p=[];k=0;y=-Ly/2+.25
        while y<Ly/2:p.append((y,z0 if k%2 else z1));y+=.19;k+=1
        th=.022;prism([(a+th,b) for a,b in p]+[(a-th,b) for a,b in p[::-1]],2.15,'x',at=(-1.1,0,0),mat=fin,name='aleta')
    yL=-Ly/2;H=N*PT+1.2;tk=box((5.2,2.6,H),(0,yL-1.15,0),'caixa',black,bevel=.35);cut(tk,box((4.6,2.1,H-.6),(0,yL-1.15,0),bevel=.25),black);half(tk,black)
    hd=box((5.2,.16,H),(0,yL+.12,0),'chapa',alu);half(hd,alu);box((2.2,2.05,H-.65),(-1.25,yL-1.15,0),'agua2',flat(tuple(x*.8 for x in WARM),1.0))
    for k in range(60):
        def f(t,y=yL-1.15+rnd.uniform(-.9,.9),s0=rnd.random()):s=(s0+.10*t)%1;return (-.12,y+.06*math.sin(9*s),(H/2-.45)-(H-.9)*s),.96,ends(s)
        dot(f,.085)
    AIR=[]
    for i in range(0,N-1,2):
        for y in((-3.4,-.6,2.2) if i%4==0 else (-2.0,.8)):AIR.append((arr((3.0,y,(zt(i)+zt(i+1))/2),(.1,y,(zt(i)+zt(i+1))/2),(.55,.80,1),.065,1.3),rnd.random()))
    def step(t,i,u):
        dots(t)
        for e,s0 in AIR:s=(s0+.75*t)%1;k=max(1e-3,ends(s,5));e.location.x=5.2-4.0*s;e.scale=(k,k,1)
        return mix([48,18,22,-1.2,0],[34,13,15.5,-2.0,.2],ez(u))
elif PC=='pump':
    TH=[2*PI*i/120 for i in range(121)];sp=lambda t:2.35+.95*t/(2*PI)
    sh=[(sp(t)*math.cos(t),sp(t)*math.sin(t)) for t in TH]
    inn=[(2.35*math.cos(0),0)]+sh[1:-1]+[(3.3,0),(3.3,5.6),(1.95,5.6),(1.95,1.55)]
    out=[];
    wet=glow(material('wet',(.02,.05,.12),.2,.35),COLD,.05)
    body=prism(circle(4.25,0,0,96),2.2,'x',at=(-1.1,0,0),mat=cast,name='corpo');nk=prism(rounded(2.7,6.0,.2,cx=2.62,cy=2.9),2.19,'x',at=(-1.1,0,0),mat=cast);cut(body,nk,None,'UNION')
    sq=[(sp(t)*math.cos(t),sp(t)*math.sin(t)) for t in TH[12:]];cav=prism(sq+[(3.3,6.5),(2.0,6.5)],1.7,'x',at=(-.60,0,0),mat=wet);cut(body,cav,wet)
    for d in(130,175,220,265,320):
        a=D(d);y,z=4.45*math.cos(a),4.45*math.sin(a);prism([(y+.62*math.cos(b),z+.62*math.sin(b)) for b in [2*PI*i/32 for i in range(32)]],2.0,'x',at=(-1.1,0,0),mat=cast,bevel=.1);cylinder(.30,.3,(.02,y,z),'x',mat=steel,n=6,bevel=.03)
    R=empty('rotor');R.rotation_euler=(D(Q['spin']),0,0);lathe([(0,.1),(.45,.1),(.62,0),(.75,-.5),(1.2,-1.0),(2.05,-1.15),(2.05,-1.32),(0,-1.32)],axis='x',mat=steel,parent=R,name='cubo');cylinder(.26,.5,(.2,0,0),'x',mat=hub,parent=R,bevel=.04)
    for k in range(7):
        c=[];a0=2*PI*k/7
        for i in range(15):r=.62+(2.08-.62)*i/14;a=a0-.75*((r-.62)/1.46)**1.2;c.append((r*math.cos(a),r*math.sin(a)))
        n=[];
        for i in range(15):
            p,q=c[max(0,i-1)],c[min(14,i+1)];l=math.dist(p,q);n.append((-(q[1]-p[1])/l*.06,(q[0]-p[0])/l*.06))
        prism([(x+u,y+v) for (x,y),(u,v) in zip(c,n)]+[(x-u,y-v) for (x,y),(u,v) in list(zip(c,n))[::-1]],1.05,'x',at=(-.62,0,0),mat=steel,parent=R,bevel=.02)
    def drop(a0,q,x,s0,rr):
        # from the hub, out along the vanes, round the casing and up the outlet
        A1,B1=1.0,(2*PI-a0-.9)*2.6;B1=max(.3,B1);C1=6.0;tot=1.6+B1+C1;v=5.2
        def f(t):
            s=((s0+t*v/tot)%1);d=s*tot
            if d<1.6:k=d/1.6;rr_=.62+(2.15+(sp(a0+.9)-2.35)*q*.9-.62)*k;a=a0+.9*k
            elif d<1.6+B1:a=a0+.9+(d-1.6)/2.6;rr_=2.15+(sp(min(a,2*PI))-2.35)*q*.9
            else:
                y=2.15+.9*q*.92;return (x,y,d-1.6-B1),.04,ends(s,14)
            return (x,rr_*math.cos(a),rr_*math.sin(a)),.04,ends(s,14)
        dot(f,rr)
    for k in range(190):drop(rnd.random()*(2*PI-1.3),rnd.random(),-.32-.5*rnd.random(),rnd.random(),.085*rnd.uniform(.8,1.2))
    SPIN=(R,lambda i:17*i)
    def step(t,i,u):dots(t);return mix([30,14,25,.4,.9],[14,8,19,.5,.5],ez(u))
elif PC=='cap':
    wet=glow(material('wet',(.25,.07,.01),0,.4),WARM,.18);s=Q['lift']*.35
    half(lathe([(1.15,-3.4),(1.45,-3.4),(1.45,-1.55),(2.0,-1.35),(2.0,1.0),(2.45,1.1),(2.45,1.28),(1.82,1.28),(1.82,-1.15),(1.15,-1.15),(1.15,-3.4)],mat=alu,name='bocal'),face)
    bc=bpy.data.objects['bocal'];cut(bc,cylinder(.24,1.2,(0,2.0,-.35),'y'),face);half(lathe([(.24,1.95),(.36,1.95),(.36,4.1),(.24,4.1),(.24,1.95)],axis='y',at=(0,0,-.35),mat=alu,name='ladrao'),face)
    half(lathe([(0,1.75),(2.35,1.75),(2.75,1.62),(2.85,1.4),(2.85,.55),(2.70,.55),(2.70,1.36),(2.3,1.55),(0,1.55)],mat=black,name='tampa'),face);lathe([(1.75,1.30),(2.45,1.30),(2.45,1.54),(1.75,1.54),(1.75,1.30)],mat=rubber) and None
    for o in list(bpy.data.objects):
        if o.name.startswith('lathe') and o.data.materials and o.data.materials[0]==rubber:half(o,rubber)
    half(lathe([(0,1.55),(1.25,1.55),(1.25,.7),(1.13,.7),(1.13,1.43),(0,1.43)],mat=steel),steel)
    half(lathe([(.42,-.80+s),(1.35,-.80+s),(1.35,-.95+s),(.42,-.95+s),(.42,-.80+s)],mat=steel),steel);half(lathe([(.55,-.95+s),(1.55,-.95+s),(1.55,-1.15+s),(.55,-1.15+s),(.55,-.95+s)],mat=rubber),rubber)
    half(lathe([(0,-1.18+s),(.75,-1.18+s),(.75,-1.28+s),(0,-1.28+s)],mat=brass),brass);cylinder(.12,.9,(0,0,-.75+s),'z',mat=brass,n=24);coil(.28,.035,-.78+s,-.35+s,3,steel);cylinder(.34,.06,(0,0,-.33+s),'z',mat=brass)
    coil(.92,.11,-.72+s,1.45,4.5,steel)
    w=cylinder(1.13,2.1,(0,0,-2.35),'z',mat=flat(tuple(x*.55 for x in WARM),1,1));half(w,flat(tuple(x*.75 for x in WARM),1))
    for k in range(44):
        def f(t,y=rnd.uniform(-1,1),z=rnd.uniform(-3.25,-1.5),p=rnd.random()*6,q=rnd.random()*6):return (.02,y*.94+.06*math.sin(2.3*t+p),z+.07*math.sin(3.1*t+q)),.95,1
        dot(f,.07)
    AR=[arr((.25,y,-2.7),(.25,y,-1.42),(1,.93,.75),.085,1) for y in(-.72,0,.72)]
    def step(t,i,u):
        dots(t);k=sm((t-.5)/.5)
        for n,e in enumerate(AR):e.scale=(max(1e-3,k),max(1e-3,k),max(1e-3,k));e.location.z=-2.78+.12*math.sin(2*PI*(t*.9-n*.12))
        return mix([30,14,21,.5,-.5],[14,6,15.5,.3,-.9],ez(u))
elif PC=='fan':
    Lw,Hh=6.2,4.0;box((.34,Lw,Hh),(0,0,0),'nucleo',black)
    for i in range(38):box((.38,Lw,.022),(0,0,-Hh/2+.06+i*(Hh-.12)/37),'t',alu)
    for w in(-1,1):box((.62,.46,Hh+.24),(0,w*(Lw/2+.2),0),'caixa',black,bevel=.10)
    for w,z in((-1,1.5),(1,-1.5)):cylinder(.20,.7,(.3,w*(Lw/2+.2),z),'x',mat=black,bevel=.03)
    for w in(-1,1):box((.45,Lw+.1,.10),(0,0,w*(Hh/2+.05)),'lat',alu,bevel=.02)
    sh=prism(rounded(Lw-.1,Hh-.1,.2),.10,'x',at=(.30,0,0),mat=black,holes=[circle(1.62,n=96)],bevel=.02);lathe([(1.62,0),(1.72,0),(1.72,.55),(1.62,.55),(1.62,0)],axis='x',at=(.26,0,0),mat=black)
    R=empty('f',at=(.55,0,0));R.rotation_euler=(D(Q['spin']),0,0);cylinder(.46,.30,(0,0,0),'x',mat=black,parent=R,bevel=.06)
    bl=material('pa',(.10,.105,.12),.1,.32)
    for k in range(7):
        bm=bmesh.new();G=[]
        for i in range(9):
            u=i/8;r=.42+1.14*u;ch=.62+.10*math.sin(PI*u);tw=D(38-16*u);sw=D(26)*u*u;row=[]
            for j in range(9):c=(j/8-.5)*ch;x=-c*math.sin(tw)+.05*(1-(2*j/8-1)**2);a=sw+c*math.cos(tw)/r;row.append(bm.verts.new((x,r*math.cos(a),r*math.sin(a))))
            G.append(row)
        for i in range(8):
            for j in range(8):bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
        o=add(bm,'pa',bl,R,smooth=60);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.035;bake(o);o.data.shade_smooth();o.rotation_euler=(2*PI*k/7,0,0)
    cylinder(.34,.36,(1.02,0,0),'x',mat=steel,bevel=.05)
    for d in(30,150,270):
        a=D(d);o=box((.06,1.5,.13),(0,.95,0),'br',black,bevel=.015);o.location=(.98,0,0);o.rotation_euler=(a,0,0)
    AIR=[]
    for y,z in((-1.05,.55),(1.05,.55),(-1.05,-.6),(1.05,-.6),(0,1.15),(0,-1.15)):AIR.append((arr((1.15,y,z),(2.25,y*1.08,z*1.08),(1.,.50,.18),.045,1.2),y,z,rnd.random()))
    w0=58;rate=lambda i:19*sm((i-w0)/28);ANG=[0]
    for i in range(NF+2):ANG.append(ANG[-1]+rate(i))
    SPIN=(R,lambda i:ANG[max(0,i)])
    def step(t,i,u):
        k=sm((i-w0-10)/22)
        for e,y,z,s0 in AIR:s=(s0+.9*t)%1;q=max(1e-3,ends(s,5)*k);e.scale=(q,q,1);e.location=(1.1+1.5*s,y*(1+.12*s),z*(1+.12*s))
        return mix([38,16,19,0,0],[24,9,13.5,0,0],ez(u))
setup(1080,1240,SPP,.34);k=1 if PC=='fan' else 2.1
light((6*k,-6*k,5*k),(4*k,4*k),620*k*k,(1,.97,.92),T);light((5*k,7*k,2*k),(2*k,5*k),460*k*k,(.75,.86,1),T);light((-2*k,0,8*k),(6*k,4*k),420*k*k,target=T);light((8*k,0,-2*k),(5*k,3*k),170*k*k,(.8,.9,1),T)
S=bpy.context.scene;S.render.resolution_percentage=int(PCT*100);S.cycles.transparent_max_bounces=16;S.cycles.max_bounces=4;S.cycles.adaptive_threshold=.04;S.view_settings.look='AgX - Punchy'
c_=S.cycles;c_.glossy_bounces=3;c_.diffuse_bounces=1;c_.adaptive_threshold=.05;c_.caustics_reflective=c_.caustics_refractive=False;c_.seed=3;S.render.image_settings.compression=30
S.render.motion_blur_position='START';S.render.motion_blur_shutter=1;bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
cam=camera((20,0,0),(0,0,0),70);PTS={};t0=time.time()
if PC not in('pump','fan'):SPIN=None
for i in range(F0,min(F1,NF)):
    az,el,ds,ty,tz=step(i/30,i,i/max(1,NF-1));az,el=D(az),D(el);t=Vc((0,ty,tz));cam.location=t+Vc((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))*ds;cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    if SPIN:
        R,g=SPIN;a,d=g(i),g(i+1)-g(i);S.render.use_motion_blur=d>1;R.animation_data_clear()
        for f,x in((1,a-d*.22),(2,a+d*.22)):R.rotation_euler=(D(x),0,0);R.keyframe_insert('rotation_euler',frame=f)
        S.frame_set(1)
    bpy.context.view_layer.update();PTS[i]=dict(wax=project((0,.1,-1.5)),O=project((0,0,0)));render(f'frames/{SHOT}_{i:04d}.png');json.dump(PTS,open(f'frames/{SHOT}_{F0}.json','w'));print('T',SHOT,i,round(time.time()-t0,1),flush=True)
