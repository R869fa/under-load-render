"""V12 with twelve separate exhaust pipes that meet in one outlet. Built in code; shots.py renders it."""
import sys,json,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
sys.path.insert(0,os.path.dirname(HERE));ENGINE=os.path.join(os.path.dirname(HERE),'engine.py');sys.argv=['engine.py','v12','1','16','all']
src=open(ENGINE).read()
src=src.replace("BORE,THROW,ROD,CROWN=.89,.40,1.42,.33","BORE,THROW,ROD,CROWN=.95,.41,1.42,.33")
src=src[:src.index('for b in((-1,1) if V else (-1,)):')]+src[src.index('sm=lambda t:'):src.index('s=bpy.context.scene;s.render.resolution_percentage')]      # internals only; pipes, body and lights are ours
ENG={'__name__':'engine','__file__':ENGINE};exec(compile(src,'engine','exec'),ENG)
from kit import *
PARTS,pose,SP,FIRE,TOP,clear=[ENG[k] for k in('PARTS','pose','SP','FIRE','TOP','clear')]
import numpy as np
from pipes import C0,U,Wv,loc,hole,UM,WM,MO,HOLE,PORTX,BY
E0=-3.3
inside=[o for o in bpy.data.objects]
root=empty('engine',at=(E0,0,0))
for o in inside:
    if o.parent is None and o.type!='LIGHT':o.parent=root
for *_,po,pe,P_,S_ in PARTS:po.hide_render=True;po.scale=(0,0,0)
for o in inside:
    if o.name.startswith('runner'):o.hide_render=True;o.scale=(0,0,0)
V3=lambda a:Vector([float(q) for q in a])
# ---------- materials
def nset(m,**k):
    for a,b in k.items():m.node_tree.nodes['Principled BSDF'].inputs[a.replace('_',' ')].default_value=b
inconel=material('inconel',(.56,.53,.50),1,.24,brushed=True)
weld=material('weld',(.47,.37,.28),1,.30);bright=material('bright',(.80,.81,.83),1,.10);ti=material('ti',(.62,.62,.63),1,.24,brushed=True)
cast=material('cast',(.17,.18,.20),1,.42,bump=.25,bump_scale=9);machined=material('machined',(.60,.61,.63),1,.26,brushed=True);black=material('black',(.025,.027,.03),.2,.4)
cover=material('cover',(.055,.06,.068),.5,.32,bump=.15,bump_scale=12,coat=.3);foil=material('foil',(.72,.72,.70),1,.30,bump=1,bump_scale=6)
def carbon():
    m=material('carbon',(.02,.021,.024),.0,.30,coat=1);t=m.node_tree;n=t.nodes;p=n['Principled BSDF'];g=n.new('ShaderNodeTexCoord');w=n.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='DIAGONAL';w.inputs['Scale'].default_value=5.5
    r=n.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=.22;r.inputs['To Max'].default_value=.55;c=n.new('ShaderNodeValToRGB');c.color_ramp.elements[0].color=(.012,.013,.015,1);c.color_ramp.elements[1].color=(.06,.064,.072,1)
    t.links.new(g.outputs['Object'],w.inputs['Vector']);t.links.new(w.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],p.inputs['Roughness']);t.links.new(w.outputs['Fac'],c.inputs[0]);t.links.new(c.outputs[0],p.inputs['Base Color']);nset(m,Coat_Roughness=.08);return m
cf=carbon();shell=clear('shell',(.45,.62,.85),.10,.25,.2)
# ---------- pipes: own mesh with bellows, weld beads and a length attribute
def frames(p):
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.cross(t[0],[0.1,.2,1.]);n/=np.linalg.norm(n);N=[n]
    for a in t[1:]:n=n-a*(n@a);n/=np.linalg.norm(n);N.append(n)
    N=np.array(N);return t,N,np.cross(t,N)
def skin(p,rad,name,mat,seg=36,s=None,parent=None):
    t,n,b=frames(p);a=np.linspace(0,2*np.pi,seg,endpoint=False);q=p[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*n[:,None]+np.sin(a)[None,:,None]*b[:,None])
    N=len(p);i=np.arange(N-1)[:,None]*seg;j=np.arange(seg);k=(j+1)%seg;f=np.stack([i+j,i+k,i+seg+k,i+seg+j],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name);me.from_pydata(q.reshape(-1,3).tolist(),[],f.tolist());me.shade_smooth()
    if s is not None:me.attributes.new('s','FLOAT','POINT').data.foreach_set('value',np.repeat(s,seg).astype(np.float32))
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(mat);o.parent=parent;return o
def smp(p,s,q):return np.stack([np.interp(q,s,p[:,k]) for k in range(3)],1)
Z=np.load(HERE+'/pipes.npz');PIPE={}
def hot(name):
    """Bare metal plus a glow that depends on the distance along the pipe: a travelling pulse and a steady heat."""
    m=inconel.copy();m.name=name;t=m.node_tree;n=t.nodes;L=t.links;p=n['Principled BSDF'];a=n.new('ShaderNodeAttribute');a.attribute_name='s'
    r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='LINEAR';mr=n.new('ShaderNodeMapRange');mr.name='span';L.new(a.outputs['Fac'],mr.inputs[0]);L.new(mr.outputs[0],r.inputs[0]);r.name='glow'
    e=n.new('ShaderNodeMath');e.operation='MULTIPLY';e.name='gain';L.new(r.outputs['Alpha'],e.inputs[0]);tn=n.new('ShaderNodeValToRGB');lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;iv=n.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1.02;L.new(lw.outputs['Facing'],iv.inputs[1]);pw=n.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.4;L.new(iv.outputs[0],pw.inputs[0]);L.new(iv.outputs[0],tn.inputs[0]);e2=n.new('ShaderNodeMath');e2.operation='MULTIPLY';L.new(e.outputs[0],e2.inputs[0]);ge=n.new('ShaderNodeNewGeometry');mxx=n.new('ShaderNodeMath');mxx.operation='MAXIMUM';L.new(pw.outputs[0],mxx.inputs[0]);L.new(ge.outputs['Backfacing'],mxx.inputs[1]);L.new(mxx.outputs[0],e2.inputs[1]);L.new(e2.outputs[0],p.inputs['Emission Strength']);tn.color_ramp.elements[0].color=(1,.30,.15,1);tn.color_ramp.elements[1].color=(1,1.25,1,1);hm=n.new('ShaderNodeMix');hm.data_type='RGBA';hm.blend_type='MULTIPLY';hm.inputs[0].default_value=1;L.new(r.outputs['Color'],hm.inputs[6]);L.new(tn.outputs[0],hm.inputs[7]);L.new(hm.outputs[2],p.inputs['Emission Color']);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';k2=n.new('ShaderNodeMath');k2.operation='MULTIPLY';k2.use_clamp=True;k2.inputs[1].default_value=1.6;L.new(r.outputs['Alpha'],k2.inputs[0]);L.new(k2.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(.56,.53,.50,1);mx.inputs[7].default_value=(.30,.12,.05,1);L.new(mx.outputs[2],p.inputs['Base Color']);e.inputs[1].default_value=0;mr.inputs['To Min'].default_value=0;mr.inputs['To Max'].default_value=1
    return m
def lin(h):return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4))
G=dict(root=empty('exhaust'))
for k in Z.files:
    p=Z[k];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];L=s[-1];u=(p-C0)@U;m=hot('hot'+k)
    sg=-1 if k[0]=='L' else 1;x0=p[(np.abs(p[:,0])<9)][0]
    sp=s[np.argmin(np.where(u<-1,9,np.abs(u)))]            # where it goes through the plate
    # bellows on the climb to the middle and just before the plate
    past=np.where((s>s[np.argmax(np.abs(p[:,1]))])&(np.abs(p[:,1])<BY(5-int(k[1])))&(p[:,2]>1.9))[0]
    B=[s[past[0]],sp-.40];q=[np.linspace(0,L,int(L/.05))]
    for b in B:q.append(np.linspace(b-.3,b+.3,96))
    q=np.unique(np.concatenate(q));r=np.full(len(q),.243)
    r+=.016*np.clip((q-sp-.05)/.2,0,1)*np.clip((L-q)/1.5,0,1)-.041*np.clip(1-(L-q)/1.3,0,1)
    for bi,b in enumerate(B):
        w=np.abs(q-b)<.27;r[w]=(.262,.250)[bi]+(.034,.022)[bi]*np.cos((q[w]-b)/.27*np.pi*6)
        for e in(-1,1):r+=(.02,.008)[bi]*np.exp(-((q-b-e*.29)/.02)**2)
    pts=smp(p,s,q);o=skin(pts,r,'pipe'+k,m,s=q,parent=G['root'])
    # weld beads where bends begin, about one every 0.9
    c=.5
    while c<L-.4:
        if min(abs(c-b) for b in B)>.42 and abs(c-sp)>.15:
            z=np.linspace(c-.02,c+.02,5);skin(smp(p,s,z),np.interp(c,q,r)+.007*np.cos((z-c)/.02*np.pi/2)+.001,'weld',weld,s=z,parent=G['root'],seg=28)
        c+=.92
    # flange on the head
    d=V3(p[4]-p[0]).normalized();f=cylinder(.36,.09,(0,0,0),'z',mat=machined,bevel=.015,parent=G['root'],n=40);f.location=V3(p[0])+d*.05;f.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    PIPE[k]=dict(p=p,s=s,L=L,mat=m,sp=sp)
# ---------- everything after the plate lives in a tilted frame: local x = along U, z = Wv
low=empty('low',at=C0);low.rotation_euler=(0,math.radians(20),0)
bpy.context.view_layer.update()
hs=[hole(k) for k in range(12)]
sc=lambda y:.42-.11*y*y
Yp=np.linspace(-2.23,2.23,121);up=[(y,sc(y)+.335+.035*math.cos(2*PI*y/.55+PI)) for y in Yp];dn=[(y,min(-.60+.22*max(0,abs(y)-1.0)**2,sc(y)-.33)) for y in Yp[::-1]]
pl=prism(up+dn,.075,'x',name='plate',mat=machined,holes=[circle(.262,y,w,40) for y,w in hs],bevel=.012);pl.parent=low
for i in range(7):
    y=-1.65+.55*i;bolt((.04,y,sc(y)+.315),'x',.040,bright,low)
for y in(-.58,0,.58):bolt((.04,y,-.53),'x',.040,bright,low)
for y in(-.55,.55):box((.05,.09,.42),(-.02,y,sc(y)+.50),'tab',machined,low,bevel=.012)
# collector: polished cups, a shell, a slotted inner ring at the exit
R1=1.02;LEN=1.45
def turned(prof,name,mat,n=128):o=lathe([(r,h) for r,h in prof],'x',(UM,0,WM),name,mat,low,n);return o
TH=.15
def chrome_():
    """Thick polished tube. The dark and light bands stand for the room it would mirror; straw and blue tint near the hot end."""
    m=material('tip',(.8,.8,.8),1,.11);t=m.node_tree;n=t.nodes;L_=t.links;P=n['Principled BSDF'];a=n.new('ShaderNodeAttribute');a.attribute_name='ang';r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='B_SPLINE';L_.new(a.outputs['Fac'],r.inputs[0]);e=r.color_ramp.elements
    B_=[(0,.62),(.05,.95),(.10,.62),(.16,.24),(.24,.34),(.30,.95),(.35,.55),(.45,.18),(.58,.22),(.66,.55),(.71,.95),(.76,.40),(.84,.26),(.90,.62),(.95,.98),(1,.62)]
    e[0].position=0;e[0].color=(*[B_[0][1]]*3,1);e[1].position=1;e[1].color=(*[B_[-1][1]]*3,1)
    for q,v in B_[1:-1]:v=.22+.80*v;e.new(q).color=(v,v*1.0,v*1.02,1)
    x=n.new('ShaderNodeAttribute');x.attribute_name='s';h=n.new('ShaderNodeValToRGB');L_.new(x.outputs['Fac'],h.inputs[0]);k=h.color_ramp.elements;k[0].position=0;k[0].color=(.45,.52,.95,1);k[1].position=1;k[1].color=(1,1,1,1)
    for q,c in((.07,(.62,.45,.75,1)),(.15,(1,.70,.38,1)),(.28,(1,.92,.78,1)),(.42,(1,1,1,1))):k.new(q).color=c
    u=n.new('ShaderNodeMix');u.data_type='RGBA';u.blend_type='MULTIPLY';u.inputs[0].default_value=1;L_.new(r.outputs[0],u.inputs[6]);L_.new(h.outputs[0],u.inputs[7]);L_.new(u.outputs[2],P.inputs['Base Color'])
    g=n.new('ShaderNodeTexCoord');z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=5;z.inputs['Detail'].default_value=6;L_.new(g.outputs['Object'],z.inputs['Vector']);w=n.new('ShaderNodeMapRange');w.inputs['To Min'].default_value=.05;w.inputs['To Max'].default_value=.24;L_.new(z.outputs['Fac'],w.inputs[0]);L_.new(w.outputs[0],P.inputs['Roughness']);return m
def tag(o,ln):
    """s = distance along the tube, ang = 0..1 round it."""
    bpy.context.view_layer.update();M=low.matrix_world.inverted()@o.matrix_world;Q=[M@v.co for v in o.data.vertices]
    o.data.attributes.new('s','FLOAT','POINT').data.foreach_set('value',[(v.x-UM)/ln for v in Q]);o.data.attributes.new('ang','FLOAT','POINT').data.foreach_set('value',[abs(math.atan2(v.y,v.z-WM))/PI for v in Q])
tipm=chrome_()
lip=[(R1-TH/2+TH/2*math.cos(t),LEN-TH/2*.8+TH/2*.8*math.sin(t)) for t in np.linspace(0,PI,14)]
sleeve=turned([(R1-.03,-.10),(R1,-.07)]+[(R1,h) for h in np.linspace(0,LEN-.12,12)]+lip+[(R1-TH,h) for h in np.linspace(LEN-.12,LEN-.42,4)]+[(R1-TH-.004,LEN-.42),(R1-TH-.004,-.10),(R1-.03,-.10)],'sleeve',tipm);tag(sleeve,LEN)
band_=turned([(R1-.01,.02),(R1+.022,.035),(R1+.022,.085),(R1-.01,.10)],'seam',weld)
inn_m=hot('inner');inner=turned([(R1-TH-.008,h) for h in np.linspace(.08,LEN-.16,24)]+[(R1-TH+.004,LEN-.155)],'inner',inn_m);tag(inner,1)
# back wall with twelve mouths, and the spikes that fill the gaps between them
wall=prism(circle(R1-TH+.03,0,WM,90),.10,'x',at=(UM-.03,0,0),name='wall',mat=inconel,holes=[circle(.196,my,mw+WM,40) for my,mw in MO]);wall.parent=low
wm=hot('wallhot');wall.data.materials.clear();wall.data.materials.append(wm)
sk=lathe([(.09,0),(.075,.35),(.028,.8),(0,.83)],'x',(UM,0,WM),'spike',ti,low,32)
# springs between the cups and the primaries
for my,mw in MO[:9]:
    pass
# ---------- block, heads, covers, intake
body=empty('body');L2=math.radians(32.5);x0,x1=-6.75,-.05;mid,ln=(x0+x1)/2,x1-x0
def bk(pts,b):return [(b*(v*math.cos(L2)+u*math.sin(L2)),-v*math.sin(L2)+u*math.cos(L2)) for v,u in pts]   # v = outwards from the bank axis
SOLID=[];TOPZ=TOP
def S(o):SOLID.append(o);o.parent=body;return o
case=[(-1.0,-.95),(1.0,-.95),(1.12,-.4),(1.12,.15)]+bk([(.62,1.0),(.62,2.05),(-.62,2.05)],1)+[(0,1.05)]+bk([(-.62,2.05),(.62,2.05),(.62,1.0)],-1)+[(-1.12,.15),(-1.12,-.4)]
S(prism(case,ln,'x',at=(mid,0,0),name='block',mat=cast,bevel=.06))
S(prism([(-.85,-.95),(.85,-.95),(.7,-1.45),(-.7,-1.45)],ln-.3,'x',at=(mid,0,0),name='sump',mat=cast,bevel=.07))
for b in(-1,1):
    S(prism(bk([(-.70,2.02),(.70,2.02),(.74,2.75),(-.74,2.75)],b),ln-.05,'x',at=(mid,0,0),name='head',mat=machined,bevel=.04))
    for w in(-1,1):
        S(prism(bk([(w*.40+.33*math.cos(t),2.75+.42*math.sin(t)) for t in np.linspace(0,PI,20)],b),ln-.12,'x',at=(mid,0,0),name='camcover',mat=cover,bevel=.03))
    for i in range(6):
        y,z=bk([(0,2.8)],b)[0];q=cylinder(.15,.35,(0,0,0),'z',mat=black,bevel=.03);q.location=(PORTX[i]+b*.115,y,z);q.rotation_euler=(-b*L2,0,0);S(q)
    for i in range(7):
        y,z=bk([(.70,2.30)],b)[0];q=cylinder(.06,.10,(0,0,0),'z',mat=bright,n=6,bevel=.008);q.location=(PORTX[0]-.54+1.08*i,y,z);q.rotation_euler=(-b*(L2+PI/2),0,0);S(q)
for i in range(7):                                    # ribs on the block side
    for b in(-1,1):S(box((.09,.10,1.15),(PORTX[0]-.54+1.08*i,b*1.13,-.25),'rib',cast,bevel=.03))
S(prism(circle(1.42,0,.35,72),.16,'x',at=(x1+.05,0,0),name='rear',mat=machined,bevel=.03))
S(prism([(-1.35,-1.1),(1.35,-1.1),(1.45,.3),(2.2,2.2),(1.3,2.95),(0,1.6),(-1.3,2.95),(-2.2,2.2),(-1.45,.3)],.30,'x',at=(x0-.1,0,0),name='gearcase',mat=cast,bevel=.08))
def sm3(P,n=160):
    from pipes import spl,re as rs;return rs(spl(P),n=n)
for b in(-1,1):
    p=sm3([(-6.7,b*1.0,3.9),(-4.6,b*1.05,4.0),(-2.6,b*1.12,4.02),(-1.3,b*1.2,4.02)]);t=np.linspace(0,1,len(p));S(skin(p,np.interp(t,[0,.04,.2,.7,1],[.05,.55,.82,.78,.52]),'plenum',cf,48))
    for i in range(6):S(cylinder(.27,.9,(PORTX[i]+b*.115,b*.80,3.05),'z',mat=cf,bevel=.02,top=.33))
    q=cylinder(.60,.34,(-1.12,b*1.2,4.02),'x',mat=machined,bevel=.03);S(q);S(cylinder(.66,.07,(-1.25,b*1.2,4.02),'x',mat=bright,bevel=.01));S(cylinder(.66,.07,(-.98,b*1.2,4.02),'x',mat=bright,bevel=.01))
    p=sm3([(-1.0,b*1.2,4.02),(-.75,b*1.2,4.06),(-.42,b*1.05,4.20),(-.34,b*.65,4.45),(-.60,b*.22,4.68),(-1.0,b*.1,4.85)]);n=len(p);S(skin(p,np.linspace(.50,.56,n),'elbow',cf,48));c=slice(int(n*.42),int(n*.72));S(skin(p[c],np.linspace(.50,.56,n)[c]+.012,'foil',foil,48))
p=sm3([(-.75,0,4.78),(-1.6,0,5.0),(-2.8,0,5.3),(-3.6,0,5.75),(-3.9,0,6.4)]);S(skin(p,np.linspace(.62,.95,len(p)),'snorkel',cf,56));S(cylinder(1.08,.10,(0,0,0),'z',mat=cf));SOLID[-1].location=(-3.9,0,6.35)
KEEP={o.name:list(o.data.materials) for o in SOLID}
# ---------- light, camera, render
setup(1080,1920,24,.22)
for a in((( 7,-9,8),(5,5),1500,(1,.96,.90),(1.5,0,1.5)),((13,7,5),(1.5,6),1100,(.70,.83,1),(3,0,1)),((0,2,12),(10,3),1100,(1,1,1),(0,0,2)),((-6,-12,3),(8,3),520,(.75,.86,1),(-3,0,1.5)),((-8,11,6),(4,6),800,(.62,.78,1),(-2,0,2)),((6,0,-5),(8,3),180,(.6,.75,1),(4,0,0))):light(*a[:4],target=a[4])
s=bpy.context.scene;s.cycles.transparent_max_bounces=16;s.view_settings.look='AgX - Punchy';s.cycles.max_bounces=6
CAMO=camera((17,0,9),(2,0,1.5),60);ENG['view']=lambda u:None;ENG['N']=99
ORDER=sorted([(f,c,b) for c,b,f in FIRE])
LE={};LMIN=min(d['L'] for d in PIPE.values())
def glow(m,L,stops,gain):
    n=m.node_tree.nodes;n['span'].inputs['From Min'].default_value=0;n['span'].inputs['From Max'].default_value=L;r=n['glow'].color_ramp
    while len(r.elements)>1:r.elements.remove(r.elements[-1])
    stops=sorted((min(1,max(0,q/L)),c,a) for q,c,a in stops);r.elements[0].position=stops[0][0];r.elements[0].color=(*stops[0][1],stops[0][2])
    for q,c,a in stops[1:]:e=r.elements.new(q);e.color=(*c,a)
    n['gain'].inputs[1].default_value=gain
FIRE_C=[(1,.36,.035),(1,.17,.006),(1,.08,.002)]
def floor(st,L,b,sp,tail=.75):
    """Steady heat under the pulse: strongest at the head and at the exit."""
    st=sorted(st);S_=[q[0] for q in st];o=[]
    for z in np.linspace(0,L,24):
        sm=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t)));h=b*max(.10,1-.9*sm((z-sp+4.6)/3.6),tail*sm((z-sp-1.6)/2.6));a=np.interp(z,S_,[q[2] for q in st],left=0,right=0);c=[np.interp(z,S_,[q[1][k] for q in st]) for k in range(3)]
        t=a/(a+h);o.append((z,tuple(t*c[k]+(1-t)*(1,.10+.10*h,.004)[k] for k in range(3)),max(a,h)))
    return o
def run(j):
    s.render.resolution_x,s.render.resolution_y=j.get('size',[540,960]);s.cycles.samples=j.get('spp',20)
    at_,ta,le=j['cam'];CAMO.location=at_;CAMO.data.lens=le;CAMO.rotation_euler=(V3(ta)-V3(at_)).to_track_quat('-Z','Y').to_euler();CAMO.data.shift_x,CAMO.data.shift_y=j.get('shift',[0,0]);CAMO.data.clip_start=.02
    g=j.get('ghost',0)
    for o in SOLID:
        o.hide_render=bool(g==2 or (g and o.name.split('.')[0] in j.get('hide',['plenum','elbow','foil','snorkel','camcover','cylinder','rib','gearcase','box'])))
        o.data.materials.clear();[o.data.materials.append(shell if g else m) for m in KEEP[o.name]]
    root.hide_render=False
    for o in inside:
        if not o.name.startswith(('runner','pulse')) and o.type in('MESH','CURVE'):o.hide_viewport=not(g or j.get('cut'));
    deg=j.get('deg',0);N_=deg/SP;pose(N_)
    if not g:
        for o in inside:
            if o.type=='LIGHT':o.data.energy=0
    on=j.get('only');speed=j.get('speed',.062)
    for f,c,b in ORDER:
        k=('R' if b>0 else 'L')+str(c);d=PIPE[k];L=d['L'];st=[(0,FIRE_C[2],0)]
        q=(deg-f)%720-135;head=q*speed;w=j.get('w',2.6);col=[lin(j['tint'][k])]*3 if j.get('tint') and k in j['tint'] else FIRE_C
        gain=j.get('gain',1.5)
        if j.get('heat'):st=[(0,(1,.10,.01),j['heat']*.9),(L*.5,(1,.06,.0),j['heat']*.45),(L*.8,(1,.05,0),j['heat']*.25),(L,(1,.09,.01),j['heat']*.6)]
        elif q>0 and head-w<L and (on is None or k in on):
            for z,ci,a in((-w,2,0),(-w*.55,1,.35),(-w*.22,0,1),(-.10,0,.9),(.18,1,0)):
                if -.01<=head+z<=L+.3:st.append((head+z,col[ci],a))
            if head+.18>L>head-w:st.append((L,col[1],.5))
        elif not j.get('base'):gain=0
        if j.get('base') and not j.get('heat'):st=floor(st,L,j['base']*(.38+.62*math.exp(-((deg-f)%720)/260)),d['sp'],j.get('tail',.75));gain=max(gain,j.get('gain',1.5))
        glow(d['mat'],L,st,gain)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in inside and not o.name.startswith('tmpl'):o.data.energy=LE.setdefault(o.name,o.data.energy)*j.get('dim',1)
    it=j.get('inner',0);glow(inn_m,LEN,[(0,(1,.22,.015),1),(LEN*.35,(1,.13,.006),.62),(LEN*.7,(1,.07,.002),.16),(LEN,(1,.05,.0),0)],it*2.2);glow(wm,1,[(0,(1,.11,.005),1),(1,(1,.11,.005),1)],it*.12)
    for o in [o for o in bpy.data.objects if o.name.startswith('tmpl')]:bpy.data.objects.remove(o)
    for a in j.get('lights',[]):o=light(a[0],a[1],a[2],a[3],a[4]);o.name='tmpl'
    for o in G['root'].children:
        o.hide_render=bool(on and j.get('solo') and o.name[4:] not in on)
    if j.get('exec'):exec(j['exec'],globals())
    s.render.image_settings.file_format='PNG';render(j['out'])
