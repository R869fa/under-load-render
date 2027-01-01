"""One cylinder of an engine, cut open: block with water jacket, head, valves, cams, piston, rod and crank. 1 unit = 100 mm. Run by engine.py."""
import sys,json,math,random
from kit import *
OUT=sys.argv[1];O=dict(r=16,deg=0,gas='',heat=0,cam=[20,8,6,0,1.6],w=1080,h=1240,pct=60,sam=16,n=16);O.update(json.loads(sys.argv[2]))
D=math.radians;B=.80;E_=B/2;STK=.5305;TH=STK/2;ROD=1.20;CH=.30;DI=O.get('diesel');TL=D(0 if DI else 9);TN=math.tan(TL);G=STK/(O['r']-1)
ZT=TH+ROD+CH;G=.010 if DI else G;RZ=ZT+G;DECK=RZ-E_*TN;VX,VY,VR=.19,.195,.158
Vc=Vector;reset()
steel=material('steel',(.66,.67,.69),1,.2,brushed=True);alloy=material('alloy',(.76,.77,.78),1,.27,brushed=True);dark=material('dark',(.07,.08,.09),1,.36);rodm=material('rod',(.42,.41,.40),1,.42)
cast=material('cast',(.36,.38,.41),.85,.48,bump=.3,bump_scale=70);bore=material('bore',(.58,.59,.61),1,.28,brushed=True);face=material('face',(.50,.54,.60),.35,.40,bump=.10,bump_scale=90);cover=material('cover',(.055,.06,.07),.2,.38,bump=.25,bump_scale=80);bronze=material('bronze',(.62,.38,.16),1,.30);exh=material('exh',(.46,.33,.24),1,.44);seatm=material('seat',(.80,.74,.62),1,.25);gasket=material('gasket',(.03,.03,.035),.5,.4);rubber=material('rubber',(.03,.03,.035),0,.45);pipe=material('pipe',(.50,.50,.52),1,.44);white=material('white',(.86,.85,.8),0,.3)
def glow(m,c,k):
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=k
if O['heat']:
    for m,k in((face,.16),(cast,.03),(alloy,.10),(bore,.10)):glow(m,(1,.05,.0),k*O['heat'])
def meshcopy(o):
    q=o.copy();bpy.context.collection.objects.link(q);return q
def chev(z0,z1,R,name,mat):
    """slice parallel to the roof, between two heights at the ridge"""
    e=E_+.02;p=prism([(-e,z0-e*TN),(0,z0),(e,z0-e*TN),(e,z1-e*TN),(0,z1),(-e,z1-e*TN)],1.0,'x',mat=mat,name=name);cut(p,cylinder(R,3,(0,0,(z0+z1)/2),'z',n=128),mat,'INTERSECT');return p
def cat(P,n=14):
    P=[P[0]]+P+[P[-1]];o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):t=i/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-2]]
SZ=RZ-VY*TN;seat=lambda w,x:Vc((x,w*VY,SZ));axis=lambda w:Vc((0,w*math.sin(TL),math.cos(TL)))
def port(w,x):
    s0=seat(w,x);a=axis(w);up=.42 if w<0 else .12
    return cat([s0-a*.02,s0+a*.10,Vc((x,w*.36,SZ+.27)),Vc((x,w*.52,SZ+.36)),Vc((x,w*.74,SZ+.43)),Vc((x,w*1.1,SZ+.44+up*.30)),Vc((x,w*1.9,SZ+.45+up*1.0))])
def tmesh(P,r):
    o=tube(P,r,sides=10);dep=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dep));bpy.data.objects.remove(o);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return add(bm,'pt',pipe)
W2=.64;Z0=.98;PX=.0 if DI else VX;HX=1.0
def front(o):cut(o,box((2,4,6),(PX+1,0,2)),face);return o
def place(o,w,x):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.data.transform(Matrix.Translation(seat(w,x))@Matrix.Rotation(-w*TL,4,'X'));o.data.update();return o
block=prism([(-W2,Z0),(W2,Z0),(W2,DECK-.10),(W2+.03,DECK-.08),(W2+.03,DECK-.008),(-W2-.03,DECK-.008),(-W2-.03,DECK-.08),(-W2,DECK-.10)],HX,'x',name='block',mat=cast)
cut(block,lathe([(.475,Z0+.16),(.565,Z0+.16),(.565,DECK-.10),(.475,DECK-.10),(.475,Z0+.16)],mat=cast,name='j'),cast)
cut(block,cylinder(E_+.045,3,(0,0,1.5),'z',n=128),cast);front(block)
lin=lathe([(E_+.003,Z0-.05),(E_+.043,Z0-.05),(E_+.043,DECK-.008),(E_+.003,DECK-.008),(E_+.003,Z0-.05)],mat=bore,name='liner',n=128);cut(lin,box((2,4,6),(PX+1,0,2)),seatm)
gk=prism([(-W2-.03,DECK-.007),(W2+.03,DECK-.007),(W2+.03,DECK+.003),(-W2-.03,DECK+.003)],HX,'x',mat=gasket);cut(gk,cylinder(E_+.002,1,(0,0,DECK),'z',n=96),gasket);cut(gk,box((2,4,6),(PX+1,0,2)),gasket)
for w in(-1,1):
    for x in(-.42,-.22):cylinder(.012,.012,(x,w*W2,1.2),'y',mat=steel)
J=DECK+.90
head=prism([(-.63,DECK+.004),(.63,DECK+.004),(.63,DECK+.17),(.68,DECK+.21),(.68,DECK+.60),(.605,DECK+.68),(.605,J),(-.605,J),(-.605,DECK+.68),(-.68,DECK+.60),(-.68,DECK+.21),(-.63,DECK+.17)],HX,'x',name='head',mat=cast,bevel=.008)
cut(head,chev(DECK-.5,RZ,E_+.003,'roof',bore),bore)
for w in(-1,1):
    for x in(-VX,VX):cut(head,tmesh(port(w,x),.112),pipe)
    c=box((.92+.6,.37,1.0),(.30+.04,0,.50+.5),name='cav',mat=cast,bevel=.035);place(c,w,0);cut(head,c,cast)
    cut(head,prism([(w*y,DECK+z) for y,z in((.445,.055),(.575,.055),(.585,.075),(.585,.185),(.57,.20),(.50,.165),(.445,.10))],1.6,'x',at=(.35,0,0),mat=cast),cast)
    cut(head,prism(circle(.036,w*.128,DECK+.40,24),1.6,'x',at=(.35,0,0),mat=cast),cast)
if not DI:cut(head,cylinder(.075,1.2,(0,0,RZ+.70),'z',n=48),cast)
front(head)
for w in(-1,1):
    for x in(-VX,VX):
        rr=(VR if w<0 else VR*.88)
        g=lathe([(rr-.030,.006),(rr+.014,.006),(rr+.014,.050),(rr-.030,.050),(rr-.030,.006)],name='seat',mat=seatm,n=64);place(g,w,x)
        q=lathe([(.024,.20),(.046,.20),(.046,.56),(.024,.56),(.024,.20)],name='guide',mat=bronze,n=40);place(q,w,x)
        for o in(g,q):
            cut(o,box((2,4,6),(PX+1.0025,0,2)),o.data.materials[0])
def hump(R,z0,c=.345,h=.975):return [(c+R*math.cos(PI*i/28),DECK+h+R*math.sin(PI*i/28)) for i in range(29)]
A_=hump(.262,0);L_=[(.607,J+.005)]+A_+[(.05,DECK+.955),(-.05,DECK+.955)]+[(-y,z) for y,z in A_[::-1]]+[(-.607,J+.005)]
cv=prism(L_,HX,'x',name='cover',mat=cover,bevel=.006)
for w in(-1,1):
    B_=[(.578,J-.05)]+hump(.230,0)+[(.115,J-.05)];cut(cv,prism([(w*y,z) for y,z in B_],1.5,'x',at=(.30,0,0),mat=cover),cover)
if not DI:cut(cv,cylinder(.062,1,(0,0,J),'z',n=48),cover)
cut(cv,box((2,4,6),(PX+1,0,2)),face)
for w in(-1,1):
    lip=prism([(w*.600,J-.035),(w*.655,J-.035),(w*.655,J+.035),(w*.600,J+.035)],HX,'x',mat=cover,bevel=.006);cut(lip,box((2,4,6),(PX+1,0,2)),face)
    for x in(-.36,-.08):
        cylinder(.026,.03,(x,w*.632,J+.05),'z',mat=steel,n=6,bevel=.003)
    for i in range(4):prism([(q[0]*w,q[1]) for q in hump(.274,0)[3:-3]]+[(q[0]*w,q[1]) for q in hump(.255,0)[3:-3][::-1]],.022,'x',at=(-.42+.155*i,0,0),mat=cover,bevel=.004)
for w in(-1,1):
    mt=pipe if w<0 else exh
    for x in(-VX,VX):
        P=port(w,x);k=next(i for i,p in enumerate(P) if abs(p.y)>.70);o=tmesh(P[k:],.134);o.data.materials.clear();o.data.materials.append(mt);cut(o,tmesh(P,.114),mt)
        if x>0:cut(o,box((2,8,8),(PX+1,0,2)),face if w<0 else exh)
    zc=P[k].z;fl=prism(rounded(.70,.40,.06,cx=-.0,cy=0),.045,'y',at=(0,w*.705,zc),mat=mt,bevel=.006)
    for x in(-VX,VX):cut(fl,tmesh(port(w,x),.113),mt)
    cut(fl,box((2,4,6),(PX+1,0,2)),face if w<0 else exh)
    for x,z in((-.30,.155),(0,.155),(0,-.155),(-.30,-.155)):cylinder(.028,.045,(x,w*.745,zc+z),'y',mat=steel,n=6,bevel=.004)
if DI:
    lathe([(0,RZ-.018),(.012,RZ-.018),(.022,RZ),(.034,RZ+.03),(.034,RZ+.26),(.056,RZ+.29),(.056,RZ+.62),(.040,RZ+.66),(.040,RZ+1.1),(0,RZ+1.1)],mat=steel,name='inj',n=48);lathe([(.036,RZ+.012),(.050,RZ+.012),(.050,RZ+.03),(.036,RZ+.03),(.036,RZ+.012)],mat=bronze,n=40)
else:
    cylinder(.043,.12,(0,0,RZ+.05),'z',mat=steel,n=40);cylinder(.066,.09,(0,0,RZ+.155),'z',mat=steel,n=6,bevel=.006);lathe([(0,RZ+.2),(.036,RZ+.2),(.033,RZ+.30),(.026,RZ+.31),(.026,RZ+.40),(0,RZ+.40)],mat=white,n=40)
    lathe([(0,RZ+.33),(.050,RZ+.33),(.050,RZ+.86),(.058,RZ+.88),(.058,RZ+1.0),(0,RZ+1.0)],mat=rubber,n=48);box((.30,.13,.12),(-.03,0,RZ+1.045),'coil',rubber,bevel=.02);cylinder(.02,.03,(.09,0,RZ+1.115),'z',mat=steel,n=6);box((.09,.07,.07),(-.21,0,RZ+1.06),'plugc',white,bevel=.01)
    cylinder(.010,.05,(0,0,RZ-.012),'z',mat=steel,n=16)
def lobe():
    o=[]
    for i in range(96):
        t=2*PI*i/96;q=(t+PI)%(2*PI)-PI;hh=.105+(.095*(1+math.cos(PI*q/D(64)))/2 if abs(q)<D(64) else 0);o.append((hh*math.sin(t),hh*math.cos(t)))
    return o
if not DI:
  for w in(-1,1):
    for x in(-VX,VX):
        ax=empty('ax',at=seat(w,x));ax.rotation_euler=(-w*TL,0,0);r=VR if w<0 else VR*.88
        lathe([(0,.001),(r-.006,.001),(r,.014),*[(.022+(r-.022)*(1-u/14)**3.4,.014+.186*u/14) for u in range(1,15)],(.022,.78),(0,.78)],name='valve',mat=steel,parent=ax,n=64)
        lathe([(0,.835),(.118,.835),(.125,.828),(.125,.70),(.112,.70),(.112,.80),(0,.80)],name='bucket',mat=alloy,parent=ax,n=64);lathe([(.024,.765),(.094,.765),(.094,.745),(.05,.725),(.024,.725)],name='retainer',mat=dark,parent=ax,n=48)
        for rr,tr,nt in((.080,.0115,5),(.054,.008,6)):
            s_=tube([(rr*math.cos(t),rr*math.sin(t),.515+.235*t/(2*PI*nt)) for t in [2*PI*nt*i/130 for i in range(131)]],tr,'spring',steel if rr<.07 else dark,ax,sides=3)
        cm=empty('cam',ax,(0,0,.835+.107));cm.rotation_euler=(D(w*(118 if w<0 else 128)),0,0);prism(lobe(),.15,'x',name='lobe',mat=steel,parent=cm,bevel=.012)
    ax=empty('ax',at=seat(w,0));ax.rotation_euler=(-w*TL,0,0);cylinder(.066,.80,(-.10,0,.942),'x',mat=steel,parent=ax,n=48,bevel=.006);cylinder(.03,.012,(.303,0,.942),'x',mat=dark,parent=ax,n=32)
    cylinder(.05,.02,(.295,0,.942),'x',mat=alloy,parent=ax,n=48)
    box((.12,.30,.10),(0,0,1.005),'cap',alloy,ax,bevel=.02)
    for y in(-.115,.115):cylinder(.024,.035,(0,y,1.07),'z',mat=steel,parent=ax,n=6,bevel=.003)
a=D(O['deg']);py,pz=-TH*math.sin(a),TH*math.cos(a);h=pz+math.sqrt(ROD**2-py*py)
K=empty('piston');R=E_-.004;sh=CH-E_*TN
def bowl(k=0):return [(0,CH-.052+k),(.06,CH-.060+k),(.16,CH-.105+k),(.235,CH-.105+k),(.275,CH-.075+k),(.275,CH-.035+k),(.255,CH)]
grv=[q for z in(.05,.09,.135) for q in((R,sh-z),(R-.026,sh-z),(R-.026,sh-z-.016),(R,sh-z-.016))]+[(R,-.16),(R-.04,-.16),(R-.04,.05),(0,.07)]
body=lathe((bowl()+[(R,CH)] if DI else [(0,sh-.03),(R,sh-.03)])+grv,name='body',mat=alloy)
for q in(-1,1):cut(body,box((.3,1.2,.36),(q*.42,0,-.10),bevel=.04),alloy)
cut(body,cylinder(.092,1.2,(0,0,0),'x'),dark);body.parent=K
dome=chev(CH-.10,CH,R,'dome',alloy);dome.parent=K
cylinder(.09,.50,(0,0,0),'x',mat=steel,parent=K,bevel=.008)
for z in(.05,.09,.135):lathe([(R-.022,-.015),(R+.003,-.015),(R+.003,-.001),(R-.022,-.001),(R-.022,-.015)],at=(0,0,sh-z),name='ring',mat=dark,parent=K)
K.location=(0,0,h)
if DI:
    bpy.data.objects.remove(dome)
    for o in(body,):cut(o,box((2,4,6),(1.0,0,0)),face)
    for o in list(K.children):
        if o.name.startswith('ring'):cut(o,box((2,4,6),(1.0,0,0)),dark)
Rd=empty('rod');prism([(-.10,.19),(-.07,.45),(-.06,ROD-.1),(.06,ROD-.1),(.07,.45),(.10,.19)],.12,'x',mat=rodm,bevel=.01,parent=Rd);prism(circle(.265,n=64),.18,'x',mat=rodm,parent=Rd,holes=[circle(.212,n=64)],bevel=.01);prism(circle(.145,0,ROD,48),.17,'x',mat=rodm,parent=Rd,holes=[circle(.094,0,ROD,48)],bevel=.01)
Rd.location=(0,py,pz);Rd.rotation_euler=(math.asin(py/ROD),0,0)
CR=empty('crank');cylinder(.21,.30,(0,0,TH),'x',mat=steel,parent=CR)
for q in(-1,1):
    cylinder(.225,.24,(q*.36,0,0),'x',mat=steel,parent=CR);prism([(.25*math.cos(PI*i/16),TH+.25*math.sin(PI*i/16)) for i in range(17)]+[(.5*math.cos(PI*(1.08+.84*i/24)),.5*math.sin(PI*(1.08+.84*i/24))) for i in range(25)],.11,'x',at=(q*.2,0,0),mat=rodm,parent=CR,bevel=.015)
CR.rotation_euler=(a,0,0)
