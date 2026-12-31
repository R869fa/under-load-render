"""Animated shots of the twelve-into-one exhaust. python shots.py <shot> <scale> <samples> <first:last> ; writes frames/<shot>_<n>.png"""
import sys,os
NAME,K,SPP,RNG=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from model import *
import time,model
N={'intro':156,'hook':211,'fire':879,'follow':237,'usual':224,'keep':115,'meet':166,'echo':258,'end':212}[NAME]
def ez(x):x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
A3=lambda *a:np.array(a,float)
def mix(a,b,u):return [float(p+(q-p)*u) for p,q in zip(a,b)]
def path(keys,u):
    """Smooth way through (u, value) keys."""
    k=[q[0] for q in keys];V=np.array([q[1] for q in keys],float);i=max(0,min(len(k)-2,int(np.searchsorted(k,u))-1));w=ez((u-k[i])/(k[i+1]-k[i]));return (V[i]+(V[i+1]-V[i])*w).tolist()
L_=lambda u,y,w:[float(q) for q in loc(u,y,w)]
W_={'intro':(1080,1500),'hook':(1080,1500),'fire':(1080,1240),'follow':(1080,1400),'usual':(1080,620),'keep':(1080,1240),'meet':(1080,1340),'echo':(1080,430),'end':(1080,1400)}[NAME]
RP=[(0,6130),(1,6940),(2,7730),(3,8490),(4,9210),(4.5,9690),(5,10200),(99,10200)]   # follows the engine recording
def rpm(t):return float(np.interp(t,[q[0] for q in RP],[q[1] for q in RP]))
def base(i):return dict(size=[int(W_[0]*K)//2*2,int(W_[1]*K)//2*2],spp=SPP,base=.9,gain=2.6,dim=.6,w=7)
def low_on(v):
    for o in list(G['root'].children)+list(low.children):o.hide_render=not v
model.low_on=low_on
def job(i):
    t=i/(90 if NAME=='fire' else 30);j=base(i)      # 'fire' is drawn three times a frame and averaged later, so fast parts blur
    if NAME=='intro':                               # the engine alone: heat and pulses follow the revs, then it hands over to 'hook'
        u=ez(t/5.2);e=lambda x:sm(x/4.3)*(1-sm((x-4.4)/.8))
        j.update(cam=[path([(0,L_(11.4,-2.2,1.7)),(1,[12.6,-3.6,9.2])],u),path([(0,L_(5.0,0,-.33)),(1,[2.3,-.1,2.3])],u),58+12*u],deg=250-sum(4.2+9*e(k/30) for k in range(i,N)),inner=.45*(1-u)+.15*u+.25*e(t),base=.18+.27*sm(t/5.2)+.5*e(t),tail=.75*u+.08*(1-u))
    if NAME=='hook':
        u=ez((t-.7)/5.2);j.update(cam=[path([(0,[12.6,-3.6,9.2]),(1,[21,0,12.5])],u),path([(0,[2.3,-.1,2.3]),(1,[4.3,0,.75])],u),70-6*u],deg=250+4.2*i,inner=.15+.25*sm(t/4),base=.45+.45*sm(t/3))
    if NAME=='fire':
        a=math.radians(-72+17*ez(t/9.7));r=14.0;d=300+sum(18.0*rpm(q/90)/10200 for q in range(i))
        j=dict(size=j['size'],spp=SPP,ghost=1,deg=d,cam=[[-3.2+r*math.cos(a),r*math.sin(a),6.6],[-3.2,0,.9],56],exec='low_on(False)')
    if NAME=='follow':
        d=PIPE['L3'];t1=4.75;f=[f for f,c,b in ORDER if c==3 and b<0][0];j.update(only=['L3'],base=.05,gain=3.2,w=3.4,dim=.62)
        head=-.2+(d['sp']+1.0+.2)*max(0,(t-.35)/(t1-.35)) if t<t1 else 0;pt=lambda s_:smp(d['p'],d['s'],np.array([min(max(s_,0),d['L'])]))[0]
        if t<t1:
            q=np.mean([pt(head+k) for k in np.linspace(-1.6,1.6,9)],0);u=ez(t/t1)
            j.update(cam=[(q+A3(*mix([2.4,-7.6,3.6],[5.2,-6.0,4.4],u))).tolist(),(q*.9+A3(.25,0,-.15)).tolist(),50],deg=f+135+head/.062)
        else:
            z=(t-t1)/(N/30-t1);s0=d['sp']-5.2;s1=d['L']+.30;c=s0+(s1-s0)*(z**1.25);h=c+2.0+1.4*z;a=pt(c);b=pt(c+.55) if c+.55<d['L'] else pt(d['L'])+U*(c+.55-d['L'])
            if c>d['L']:a=a+U*(c-d['L'])
            j.update(cam=[a.tolist(),b.tolist(),15],deg=f+135+h/.062,w=1.5,gain=2.2,base=.035,inner=.3,lights=[[(a+(b-a)*.1).tolist(),[.10,.10],1.1,[1,.85,.7],b.tolist()]])
    if NAME=='keep':
        u=ez(t/3.8);j.update(cam=[mix(L_(9.6,-7.9,4.4),L_(10.6,-4.6,3.2),u),mix(L_(1.2,0,.4),L_(3.4,0,0),u),50],deg=300+4.2*i,inner=.4)
    if NAME=='meet':
        u=ez(t/5.5);a=.25*u;j.update(cam=[L_(6.1-.75*u,.18*math.cos(a),-.25),L_(4.0,0,-.35),24],deg=300+4.0*i,gain=2.6,base=.12,tail=.05,dim=1,w=9,inner=.22,lights=[[L_(6.6,.3,.2),[.4,.4],14,[1,.85,.7],L_(4,0,-.35)]])
    if NAME=='end':
        u=ez(t/6.6);j.update(cam=[mix(L_(11.0,-4.4,4.6),L_(12.0,-1.0,1.3),u),mix(L_(4.6,0,-.1),L_(5.0,0,-.33),u),56],deg=300+4.2*i,inner=.4,tail=.08,w=9)
    return j
if NAME=='follow':                                  # what the camera passes inside the pipe
    d=PIPE['L3']
    for c in np.arange(.5,d['L']-.2,.46):
        z=np.linspace(c-.022,c+.022,7);skin(smp(d['p'],d['s'],z),.240-.010*np.cos((z-c)/.022*np.pi/2),'ring',weld,parent=G['root'],seg=40)
def bare():
    """Hide the whole engine; the comparison shots build their own few parts."""
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE','EMPTY','LIGHT'):o.hide_render=True
def lamps(t):
    light((-3,-7,6),(6,3),900,target=t);light((5,-3,7),(4,4),600,(.8,.9,1),t);light((0,5,3),(8,2),500,(.7,.8,1),t)
if NAME=='usual':
    from pipes import spl,re as rs
    bare();RIG=[];mac=machined
    for g in(0,1):
        y0=-1.9+3.8*g;box((.35,3.1,1.0),(-4.2,y0,0),'flange',mac,bevel=.05)
        for i in range(3):
            y=y0+(i-1)*1.0;q=rs(spl([(-4.1,y,0),(-3.2,y,.02),(-1.6,y0+(i-1)*.8,.35 if i==1 else .1),(0,y0+(i-1)*.30,.18 if i==1 else -.06),(1.0,y0+(i-1)*.24,.12 if i==1 else -.08)]),n=90);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
            m=hot(f'u{g}{i}');skin(q,np.full(len(q),.25),'p',m,s=s_);RIG.append((m,s_[-1],240*i+120*g))
        pr=[(.52,0),(.52,.35),(.33,1.3),(.33,3.0),(.30,3.0),(.30,1.3),(.48,.35),(.48,0)];m=hot(f'c{g}');o=lathe([(r,h) for r,h in pr[:3]]+[(.33,h) for h in np.linspace(1.4,3.0,24)]+pr[4:],'x',(.85,y0,0),'col',m)
        me=o.data;M=o.matrix_world;me.attributes.new('s','FLOAT','POINT').data.foreach_set('value',[(M@v.co).x-.85 for v in me.vertices]);RIG.append((m,3.0,g));cylinder(.5,.05,(.9,y0,0),'x',mat=mac)
    lamps((0,0,0))
if NAME=='echo':
    bare();mac=material('mac',(.6,.61,.63),1,.26,brushed=True);cst=material('cst',(.20,.21,.23),1,.4,bump=.2,bump_scale=12)
    def half(prof,mat,nm):
        a=np.linspace(0,PI,49);V=[];n=len(a)
        for r,x in prof:V+=[(x,r*math.sin(t),r*math.cos(t)) for t in a]
        F_=[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(len(prof)-1) for j in range(n-1)];me=bpy.data.meshes.new(nm);me.from_pydata(V,[],F_);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return add(bm,nm,mat,smooth=40)
    R=.42;half([(R,-4.4),(R+.05,-4.4),(R+.05,2.0),(R,2.0),(R,-4.4)],mac,'tubehalf');half([(R,1.96),(1.25,1.96),(1.25,4.6),(1.18,4.6),(1.18,2.04),(R,2.04),(R,1.96)],mac,'coll');box((1.3,1.0,3.2),(-5.02,.55,0),'cylhead',cst,bevel=.05)
    vv=empty('valve',at=(-4.50,0,0));lathe([(0,0),(.36,0),(.38,.05),(.22,.16),(.07,.36),(.06,1.6),(0,1.6)],'x',(0,0,0),'valve',mac,vv,48);VA=math.radians(35);vv.rotation_euler=(0,-VA,0);gd=cylinder(.13,.5,(0,0,0),'x',mat=cst,name='guide');gd.rotation_euler=(0,-VA,0);gd.location=(-3.52,0,.62)
    def lift(q):vv.location=(-4.42-.30*q*math.cos(VA),0,-.02-.30*q*math.sin(VA))
    def gas(col,nm):
        """A cloud between x0 and x1; a moving noise makes it look alive."""
        m=bpy.data.materials.new(nm);m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes.new;o=n('ShaderNodeOutputMaterial');e=n('ShaderNodeEmission');tr=n('ShaderNodeBsdfTransparent');mx=n('ShaderNodeMixShader');tc=n('ShaderNodeTexCoord');sp=n('ShaderNodeSeparateXYZ');rr=n('ShaderNodeValToRGB');mr=n('ShaderNodeMapRange');mr.name='span';nz=n('ShaderNodeTexNoise');nz.noise_dimensions='4D';nz.name='noise';nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=4;ma=n('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.7;ma.inputs[2].default_value=-.35;t.links.new(tc.outputs['Object'],nz.inputs['Vector']);t.links.new(nz.outputs[0],ma.inputs[0]);ad=n('ShaderNodeMath');ad.operation='ADD';t.links.new(tc.outputs['Object'],sp.inputs[0]);t.links.new(sp.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],ad.inputs[0]);t.links.new(ma.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],rr.inputs[0]);c=rr.color_ramp.elements
        c[0].position=.08;c[0].color=(*col[0],0);c[1].position=.98;c[1].color=(*col[2],.35);z=c.new(.62);z.color=(*col[1],.95);e.inputs[1].default_value=1.25;t.links.new(rr.outputs[0],e.inputs[0]);t.links.new(rr.outputs[1],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
    GAS={'out':gas([(.8,.03,0),(1,.12,.004),(1,.42,.07)],'gout'),'back':gas([(.03,.25,1),(.05,.33,1),(.02,.16,.8)],'gback')};lamps((0,0,0))
    def cloud(kind,tail,head):
        for o in [o for o in bpy.data.objects if o.name.startswith('cloud')]:bpy.data.objects.remove(o)
        lo,hi=max(-4.3,min(tail,head)),min(1.95,max(tail,head))
        if hi-lo<.12:return
        x=np.linspace(lo,hi,34);u=(x-lo)/(hi-lo);r=(R-.03)*np.sqrt(np.clip(1-(2*u-1)**6,0,1))+.001;m=GAS[kind];half(list(zip(r,x)),m,'cloud');q=m.node_tree.nodes['span'].inputs;q[1].default_value,q[2].default_value=tail,head;m.node_tree.nodes['noise'].inputs['W'].default_value=T0*1.5
a,b=map(int,RNG.split(':'));os.makedirs('frames',exist_ok=True)
for i in range(a,min(b,N) if NAME!='echo' else min(b,2*N)):
    t0=time.time();t=i/30;out=os.path.abspath(f'frames/{NAME}_{i:04d}.png');sz=[int(W_[0]*K)//2*2,int(W_[1]*K)//2*2]
    if NAME in('usual','echo'):
        s.render.resolution_x,s.render.resolution_y=sz;s.cycles.samples=SPP;s.cycles.transparent_max_bounces=16
        if NAME=='usual':
            C=camera(*path_cam) if 0 else CAMO;u=ez(t/7.4);p_=A3(2.6-.9*u,-9.5+.5*u,8.6-.5*u);C.location=p_;C.data.lens=50;C.rotation_euler=(V3((-.35,0,-.1))-V3(p_)).to_track_quat('-Z','Y').to_euler();s.camera=C
            cyc=t*250
            for m,L,ph in RIG:
                sp_=.022;st=[(0,FIRE_C[2],0)]
                if L!=3.0:hs_=[((cyc-ph)%720)*sp_]
                else:hs_=[((cyc-120*ph-240*k)%720)*sp_-5.35 for k in range(3)]
                z0=[]
                for h in hs_:
                    for z,ci,al in((-1.9,2,0),(-1.0,1,.45),(-.35,0,1),(0,0,.8),(.25,1,0)):z0.append((h+z,FIRE_C[ci],al))
                z0=sorted(q for q in z0 if -.0<=q[0]<=L)
                if hs_ and L!=3.0 and hs_[0]+.25>L>hs_[0]-1.9:z0.append((L,FIRE_C[1],.7))
                if L==3.0 and any(h-1.9<0<h+.25 for h in hs_):st=[(0,FIRE_C[1],.7)]
                glow(m,L,st+z0,2.6)
        else:
            T0=t%(N/30);k=i>=N                       # second half of the numbers: the suction pass
            CAMO.location=(0,-15,1.2);CAMO.data.lens=52;CAMO.rotation_euler=(V3((-.45,0,0))-V3((0,-15,1.2))).to_track_quat('-Z','Y').to_euler();s.camera=CAMO
            if not k:
                z=T0%2.9;h=-4.4+2.75*max(0,z-.25);lift(sm(z/.25)*(1-sm((z-1.5)/.45)));cloud('out',h-2.3,h)
            else:
                z=(T0-1.55)%2.9 if T0>1.55 else -1;h=1.95-2.75*max(0,z-.1);lift(sm((z-1.2)/.4)*(1-sm((z-2.5)/.3)))
                if z>=0:cloud('back',h+2.3,h)
                else:cloud('back',9,9)
        s.render.image_settings.file_format='PNG';render(out)
    else:
        j=job(i);j['deg']=float(j['deg']);j['out']=out;run(j)
    print('T',NAME,i,round(time.time()-t0,1),flush=True)
