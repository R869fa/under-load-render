"""Five engines, one camera: crank, rods, pistons in glass cylinders, fire and glowing exhaust pulses. Two crank turns = 96 frames.
engine_fire.py <i4|i6|v8|v10|v12> <pct> <samples> [frame list | a:b:s] [out dir]"""
import sys,os
A=sys.argv[1:];K=A[0]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
D=math.radians;N=int(os.environ.get('N','130'));SP=float(os.environ.get('SP','7.5'));PH=float(os.environ.get('PH','0'));SH=os.environ.get('SH','a')
BORE,THROW,ROD,CROWN=.89,.40,1.42,.33;PITCH=1.08
# fire: (pin, bank, crank angle of its firing top dead centre). Banks: -1 left (towards the camera), 1 right
if K=='i4':LEAN=0;PN=4;FIRE=[(0,-1,0),(2,-1,180),(3,-1,360),(1,-1,540)]
if K=='i6':LEAN=0;PN=6;FIRE=[(c-1,-1,120*i) for i,c in enumerate((1,5,3,6,2,4))]
if K=='v8':LEAN=45;PN=4;FIRE=[(0,-1,45),(3,1,135),(3,-1,225),(1,-1,315),(2,1,405),(2,-1,495),(1,1,585),(0,1,675)]
if K=='v10':LEAN=45;PN=5;FIRE=[q for i,c in enumerate((1,5,2,3,4)) for q in((c-1,1,144*i),(c-1,-1,144*i+90))]
if K=='v12':LEAN=32.5;PN=6;FIRE=[q for i,c in enumerate((1,5,3,6,2,4)) for q in((c-1,1,120*i),(c-1,-1,120*i+65))]
V=LEAN>0;L=D(LEAN);PIN={}
for c,b,f in FIRE:
    p=(-(b*LEAN if V else 0)-f)%360;assert abs((PIN.setdefault(c,p)-p+180)%360-180)<.01,(c,b,f)
X=[(i-(PN-1)/2)*PITCH for i in range(PN)];END=X[-1]+.54
def emi(n,col,st):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=st;t.links.new(e.outputs[0],o.inputs[0]);return m,e
def fire(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();nn=t.nodes.new;o=nn('ShaderNodeOutputMaterial');e=nn('ShaderNodeEmission');w=nn('ShaderNodeLayerWeight');w.inputs[0].default_value=.35
    tc=nn('ShaderNodeTexCoord');mp=nn('ShaderNodeMapping');z=nn('ShaderNodeTexNoise');z.inputs['Scale'].default_value=3.2;z.inputs['Detail'].default_value=5;t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],z.inputs['Vector'])
    a=nn('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=-.55;t.links.new(w.outputs['Facing'],a.inputs[0]);t.links.new(z.outputs['Fac'],a.inputs[2])
    r=nn('ShaderNodeValToRGB');c=r.color_ramp;c.elements[0].position=.12;c.elements[0].color=(.55,.035,.0,1);c.elements[1].position=.62;c.elements[1].color=(1,.62,.14,1);q=c.elements.new(.36);q.color=(1,.17,.008,1);t.links.new(a.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);return m,e,mp
def clear(n,col,alpha,rough=.12,metal=0):
    m=material(n,col,metal,rough);m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=alpha;return m
reset()
steel=material("steel",(.66,.67,.69),1,.2,brushed=True);forged=material("forged",(.30,.31,.33),1,.42,bump=.3,bump_scale=40);rodmat=material("rod",(.42,.41,.40),1,.32,bump=.15,bump_scale=40);alloy=material("alloy",(.74,.75,.76),1,.28,brushed=True);dark=material("dark",(.10,.11,.12),1,.36)
glass=clear('glass',(.55,.75,1),.10,.08);pipe=clear('pipe',(.62,.60,.58),.30,.25,.9);rim=material('rim',(.55,.60,.66),1,.25)
crank=empty('crank')
for i in range(PN+1):cylinder(.25,.30,((i-PN/2)*PITCH,0,0),'x',mat=steel,parent=crank,bevel=.012)
for c in range(PN):
    p=D(PIN[c]);x=X[c];tn=lambda y,z:(y*math.cos(p)-z*math.sin(p),y*math.sin(p)+z*math.cos(p));y,z=tn(0,THROW)
    cylinder(.21,.46,(x,y,z),'x',mat=steel,parent=crank,bevel=.01)
    web=[(.28*math.cos(PI*i/16),THROW+.28*math.sin(PI*i/16)) for i in range(17)]+[(-.31,.02)]+[(.62*math.cos(PI*(1.05+.9*i/24)),.62*math.sin(PI*(1.05+.9*i/24))) for i in range(25)]+[(.31,.02)]
    for s in(-1,1):prism([tn(*q) for q in web],.13,'x',at=(x+s*.31,0,0),name='web',mat=forged,parent=crank,bevel=.02)
cylinder(.15,.5,(-END-.35,0,0),'x',mat=steel,parent=crank)
prism(circle(.42,n=96),.16,'x',at=(-END-.45,0,0),name='damper',mat=dark,parent=crank,bevel=.015,holes=[circle(.05,.27*math.cos(k*PI/3),.27*math.sin(k*PI/3),20) for k in range(6)])
prism(circle(.62,n=128),.12,'x',at=(END+.25,0,0),name='flange',mat=steel,parent=crank,bevel=.015,holes=[circle(.05,.42*math.cos(k*PI/4),.42*math.sin(k*PI/4),20) for k in range(8)])
def make_rod():
    r=empty('rod');prism([(-.125,.23),(-.085,.55),(-.075,ROD-.12),(.075,ROD-.12),(.085,.55),(.125,.23)],.13,'x',name='beam',mat=rodmat,bevel=.012,parent=r)
    prism(circle(.29,n=64),.2,'x',name='big',mat=rodmat,parent=r,holes=[circle(.212,n=64)],bevel=.012)
    for s in(-1,1):box((.15,.13,.32),(0,s*.285,0),'sh',rodmat,r,bevel=.03);cylinder(.04,.42,(0,s*.295,0),'z',mat=steel,parent=r,n=6,bevel=.006)
    prism(circle(.165,0,ROD,48),.18,'x',name='small',mat=rodmat,parent=r,holes=[circle(.105,0,ROD,48)],bevel=.012);return r
def make_piston():
    k=empty('piston');R,top=BORE/2-.006,CROWN;prof=[(0,top-.02),(.26,top-.02),(.29,top),(R-.008,top),(R,top-.008)]
    for z in(.06,.115,.18):prof+=[(R,top-z),(R-.03,top-z),(R-.03,top-z-.02),(R,top-z-.02)]
    prof+=[(R,-.22),(R-.05,-.22),(R-.05,.03),(0,.05)];b=lathe(prof,name='piston',mat=alloy)
    for s in(-1,1):cut(b,box((.3,1.2,.5),(s*.5,0,-.14),bevel=.05),alloy)
    cut(b,cylinder(.1,1.2,(0,0,0),'x'),dark);b.parent=k
    for z in(.06,.115,.18):lathe([(R-.026,-.019),(R+.004,-.019),(R+.004,-.001),(R-.026,-.001)],at=(0,0,top-z),name='ring',mat=dark,parent=k)
    cylinder(.098,.58,(0,0,0),'x',mat=steel,parent=k,bevel=.01);return k
def copy(e):
    n=bpy.data.objects.new(e.name,None);bpy.context.collection.objects.link(n)
    for o in e.children:q=o.copy();bpy.context.collection.objects.link(q);q.parent=n
    return n
def lobe():
    o=[]
    for i in range(72):
        t=2*PI*i/72;d=(t+PI)%(2*PI)-PI;h=.115+(.10*(1+math.cos(PI*d/D(62)))/2 if abs(d)<D(62) else 0);o.append((h*math.sin(t),h*math.cos(t)))
    return o
VALVE=empty('V');lathe([(0,-.012),(.150,-.012),(.157,.008),(.11,.045),(.04,.11),(.026,.2),(.026,.62),(0,.62)],name='valve',mat=steel,parent=VALVE,n=40);lathe([(0,.745),(.125,.745),(.125,.60),(.03,.60)],name='bucket',mat=alloy,parent=VALVE,n=40)
SPR=tube([(.088*math.cos(t),.088*math.sin(t),t/(12*PI)) for t in [12*PI*i/130 for i in range(131)]],.013,'spring',dark,sides=2);SPR.hide_render=True
CAM=empty('C');prism(lobe(),.22,'x',name='lobe',mat=steel,parent=CAM,bevel=.01);cylinder(.075,PITCH,(0,0,0),'x',mat=steel,parent=CAM,n=32)
R0,K0=make_rod(),make_piston();TOP=THROW+ROD+CROWN+.05;PARTS=[]
def catmull(P,n=14):
    P=[P[0]]+P+[P[-1]];o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-2]]
for j,(c,b,f) in enumerate(FIRE):
    x=X[c]+(b*.115 if V else 0);ln=b*L if V else 0;bank=empty('bank',at=(0,0,0));bank.rotation_euler=(-ln,0,0)
    r=copy(R0);k=copy(K0);sl=lathe([(BORE/2+.004,ROD-THROW-.05),(BORE/2+.05,ROD-THROW-.05),(BORE/2+.05,TOP),(BORE/2+.004,TOP)],at=(x,0,0),name='liner',mat=glass,parent=bank)
    for z in(TOP,ROD-THROW-.05):lathe([(BORE/2+.0,z-.02),(BORE/2+.065,z-.02),(BORE/2+.065,z+.02),(BORE/2+.0,z+.02),(BORE/2+.0,z-.02)],at=(x,0,0),name='rim',mat=rim,parent=bank)
    fm,fe,mp=fire(f'fire{j}');g=cylinder(BORE/2-.012,1,(0,0,.5),'z',mat=fm,parent=bank,n=64);g.location=(x,0,0)
    lp=bpy.data.lights.new('fl','POINT');lp.color=(1,.36,.08);lp.shadow_soft_size=.2;lo=bpy.data.objects.new('fl',lp);bpy.context.collection.objects.link(lo);lo.parent=bank;lo.location=(x,0,TOP+.25)
    VV=[]
    for w in(-1,1):
        tl=w*D(15);ax=empty('ax',bank,(x,w*.10,TOP+.02));ax.rotation_euler=(-tl,0,0);vv=empty('v',ax);q=copy(VALVE);q.parent=vv;sp_=SPR.copy();bpy.context.collection.objects.link(sp_);sp_.parent=ax;sp_.hide_render=False
        cm=empty('cam',ax,(0,0,.86));q=copy(CAM);q.parent=cm;VV.append((vv,sp_,cm,-w*b if V else -w))
    # exhaust: up from the head, outwards, down to a shared pipe that leaves at the back
    o=b;loc=lambda v,u:Vector((x,v*math.cos(ln)+u*math.sin(ln),-v*math.sin(ln)+u*math.cos(ln)));p0,p1,p2=loc(o*.16,TOP+.04),loc(o*.36,TOP+.20),loc(o*.72,TOP+.20)
    yc=o*(1.62 if not V else 2.95 if K!='v12' else 2.55);zc=.62 if not V else .55;xe=END+1.1
    P=catmull([p0,p1,p2,Vector((x+.10,yc*.93,p2.z*.62+zc*.38)),Vector((x+.42,yc,zc+.18)),Vector((x+.85,yc,zc))]);P+=[Vector((x+.85+(xe-x-.85)*i/30,yc,zc)) for i in range(1,31)]
    tube(P[:-30],.115,'runner',pipe,sides=8)
    cu=bpy.data.curves.new('pulse','CURVE');cu.dimensions='3D';cu.bevel_depth=.098;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(15)
    for q,pt in enumerate(sp.points):pt.radius=max(.05,math.sin(PI*(q+.4)/15.8))**.6
    pm,pe,mp2=fire(f'pulse{j}');cu.materials.append(pm);po=bpy.data.objects.new('pulse',cu);bpy.context.collection.objects.link(po)
    S=[0]
    for a_,b_ in zip(P,P[1:]):S.append(S[-1]+(b_-a_).length)
    PARTS.append((VV,mp,mp2,x,b if V else 0,D(PIN[c]),f,r,k,g,fe,lp,sp,po,pe,P,S))
import random
AIR=[];am,_=emi('air',(.02,.22,1),2.2);gm,_=emi('fuel',(.30,1,.10),1.6)
if SH=='air':
    R_=random.Random(3)
    for c in range(PN):
        fq=[f for p_,b_,f in FIRE if p_==c][0]
        for i in range(46):
            j,l_=R_.uniform(-.24,.24),R_.uniform(-.16,.16);x=X[c];P=catmull([Vector((x+j,2.7,TOP+1.0+l_)),Vector((x+j,1.7,TOP+.85+l_)),Vector((x+j*.7,.85,TOP+.42+l_*.7)),Vector((x+j*.5,.26,TOP+.10)),Vector((x+j,.12+l_,TOP-.12)),Vector((x+j*1.3,l_*1.6,TOP-.55))],10);S=[0]
            for a_,b_ in zip(P,P[1:]):S.append(S[-1]+(b_-a_).length)
            cu=bpy.data.curves.new('air','CURVE');cu.dimensions='3D';cu.bevel_depth=.019;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(9)
            for q,pt in enumerate(sp.points):pt.radius=math.sin(PI*(q+.3)/9.6)**.7
            cu.materials.append(gm if i%5==0 else am);o=bpy.data.objects.new('air',cu);bpy.context.collection.objects.link(o);AIR.append((o,sp,P,S,fq,R_.random()))
def airs(deg):
    for o,sp,P,S,fq,h in AIR:
        q=(deg-fq-340)%720;u=(q-h*110)/130;o.hide_render=not 0<u<1
        if 0<u<1:
            for k,pt in enumerate(sp.points):pt.co=(*at(P,S,u*(S[-1]-.3)+k*.035),1)
for e in(R0,K0,VALVE,CAM):
    for o in e.children:o.hide_render=True
for b in((-1,1) if V else (-1,)):
    yc=b*(1.62 if not V else 2.95 if K!='v12' else 2.55);zc=.62 if not V else .55;tube([Vector((X[0]+.6,yc,zc)),Vector((END+1.1,yc,zc))],.165,'collector',pipe,sides=8)
setup(1080,1240,20,.30);tz=1.05 if V else 1.15
light((-6,-7,7),(4,4),900,(1,.97,.92),(0,0,.9));light((7,-6,3),(1.4,5),560,(.75,.86,1),(0,0,.7));light((-1,4,7),(7,3),650,target=(0,0,.7));light((0,-8,-2),(6,2),150,(.8,.9,1),(0,0,.3));light((-9,3,3),(2,5),420,(.6,.78,1),(0,0,1))
CAMO=camera((0,-10,0),(0,0,1),76)
# shot -> (azimuth, elevation, distance, target) at the start and at the end
LEN={'i4':1.0,'i6':1.22,'v8':1.10,'v10':1.22,'v12':1.32}[K]
SHOT={'air':((58,24,12.4,(0,.1,1.25)),(30,24,10.2,(-.2,.15,1.35))),'late':((-74,30,6.6,(X[0]+.35,-.55,1.75)),(-52,18,5.9,(X[0]+.75,-1.05,1.45))),'a':((-62,24,15.2*LEN,(0,-.15,1.1)),(-40,27,13.6*LEN,(.05,-.15,1.1))),'b':((-24,30,14.2*LEN,(0,-.1,1.15)),(-50,24,13.2*LEN,(0,-.1,1.15))),'near':((-30,20,8.2,(X[0]+.4,-.2,1.75)),(-66,26,9.4,(X[-1]-.6,-.2,1.6))),'exh':((-38,16,9.0,(.3,-1.7,.9)),(-14,20,9.6,(END-.2,-2.2,.7)))}[SH]
def view(u):
    u=sm(u)*.6+u*.4;q=[a+(b-a)*u for a,b in zip(SHOT[0][:3],SHOT[1][:3])];t=Vector(SHOT[0][3]).lerp(Vector(SHOT[1][3]),u);az,el=D(q[0]),D(q[1]);d=Vector((-math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));CAMO.location=t+d*q[2];CAMO.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
sm=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)))
def at(P,S,s):
    import bisect
    s=max(0,min(S[-1]-1e-5,s));i=max(0,min(len(P)-2,bisect.bisect(S,s)-1));return P[i].lerp(P[i+1],(s-S[i])/(S[i+1]-S[i]))
def pose(n):
    deg=SP*n+PH;a=D(deg);airs(deg);view(n/max(1,N-1));crank.rotation_euler=(a,0,0)
    for VV,mp,mp2,x,b,p,f,r,k,g,fe,lp,sp,po,pe,P,S in PARTS:
        t=a+p;py,pz=-THROW*math.sin(t),THROW*math.cos(t);ln=b*L;c,s=math.cos(ln),math.sin(ln);v,u=py*c-pz*s,py*s+pz*c;h=u+math.sqrt(ROD*ROD-v*v)
        r.location=(x,py,pz);r.rotation_euler=(math.asin(v/ROD)-ln,0,0);k.location=(x,h*s,h*c);k.rotation_euler=(-ln,0,0)
        q=(deg-f)%720;on=sm((q-38)/9)*(1-sm((q-190)/70));g.hide_render=on<.02;z=h+CROWN+.004;g.location=(x,0,z);g.scale=(1,1,max(.01,TOP-z))
        fe.inputs[1].default_value=.2+1.9*on;lp.energy=30*on;j_=x*3.1+b;mp.inputs[1].default_value=(j_,j_*2+n*.02,-n*.09)
        for vv,sp_,cm,ex in VV:
            c0=470 if ex<0 else 245;dd=((deg-f-c0+360)%720-360)/2;cm.rotation_euler=(PI+D(dd),0,0);lf=.10*(1+math.cos(PI*dd/62))/2 if abs(dd)<62 else 0;vv.location=(0,0,-lf);sp_.scale=(1,1,.56-lf)
        d=(q-121)/330;po.hide_render=not 0<d<1
        if 0<d<1:
            mp2.inputs[1].default_value=(0,n*.05,j_);e=d**.85*(S[-1]+1.1)-.0
            for m,pt in enumerate(sp.points):pt.co=(*at(P,S,e-1.1+m*1.1/15),1)
            pe.inputs[1].default_value=2.0*(1-.35*d)
s=bpy.context.scene;s.render.resolution_percentage=int(float(A[1])*100);s.cycles.samples=int(A[2]);s.cycles.transparent_max_bounces=14;s.cycles.max_bounces=4;s.cycles.glossy_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.adaptive_threshold=.05;s.view_settings.look='AgX - Punchy';s.render.image_settings.file_format='WEBP';s.render.image_settings.quality=92
if os.environ.get('TH'):s.render.threads_mode='FIXED';s.render.threads=int(os.environ['TH'])
F=range(N);OUT=A[4] if len(A)>4 else f'frames/l-eng'+('' if SH=='a' else '-'+SH);OUT=os.path.abspath(OUT);os.makedirs(OUT,exist_ok=True)
if len(A)>3 and A[3]!='all':q=A[3];F=range(*[int(z) for z in q.split(':')]) if ':' in q else [int(z) for z in q.split(',')]
import time
for n in F:
    o=f'{OUT}/{n:03d}.webp' if len(A)<=4 else f'{OUT}/{K}{SH}_{n:03d}.webp'
    if os.path.exists(o) and len(A)<=4:continue
    t0=time.time();pose(n);render(o);print('T',K,n,round(time.time()-t0,1),flush=True)
