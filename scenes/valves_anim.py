"""Animated shots of a springless (desmodromic) valve, a spring valve and a straight eight. valves_anim.py <shot> <a:b> [scale] [samples]
Frames go to frames/<shot>_NNNN.png. Loops: spring 60, open 72, pull 72, low 72, vsa/vsb 36. Moves: float 202, engine 156, eight 180."""
import sys,os,math,json;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np,bpy,kit,cams
from kit import *
SHOT=sys.argv[1];a,b=map(int,sys.argv[2].split(':'));K=float(sys.argv[3]) if len(sys.argv)>3 else 1.;SPP=int(sys.argv[4]) if len(sys.argv)>4 else 20
os.makedirs('frames',exist_ok=True);ez=lambda u:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,u)));mix=lambda p,q,u:[x+(y-x)*u for x,y in zip(p,q)]
def aim(cam,p,t,l):cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=l
REV=[3267,3281,3306,3344,3407,3502,3618,3735,3849,3970,4108,4259,4417,4573,4726,4890,5073,5264,5446,5622,5791,5929,6017,6052,6013,5884,5715,5574,5477,5399,5328,5261,5196,5132,5070,5017,4976,4942,4893,4816,4719,4622,4534,4451,4363,4259,4140,4017,3900,3796,3707,3632,3567,3517,3479,3446,3416,3386,3356,3326,3304,3308,3359,3447,3548,3652,3757,3861,3961,4061,4165,4279,4421,4604,4812,5018,5216,5419,5632,5831,5978,6053,6047,5944,5781,5622,5506,5427,5366,5323,5307,5313,5324,5336,5345,5344,5322,5272,5199,5117,5033,4949,4863,4781,4703,4624,4541,4453,4360,4268,4192,4134,4091,4049,3990,3910,3819,3731,3673,3672,3721,3791,3865,3938,4017,4106,4207,4319,4451,4618,4821,5032,5222,5385,5530,5673,5818,5943,6021,6028,5939,5784,5631,5514,5430,5360,5294,5229,5164,5099,5035,4971,4899,4808,4705,4604,4508,4407,4300,4199]      # engine speed (rpm) per frame, measured from a recording of the real car
if SHOT in('engine','eight'):
    import m196
    reset();G=m196.build(block=None,half=1)
    for q in(((-6,-9,10),(7,7),1500,(1,.97,.92),(0,0,1.5)),((-9,7,5),(3,8),800,(.62,.78,1),(0,0,1.5)),((9,2,8),(8,3),900,(.75,.86,1),(0,0,1.5)),((0,0,12),(10,4),600,(1,1,1),(0,0,1))):light(*q)
    w,h=1080,1240;kit.setup(int(w*K),int(h*K),SPP,.4);cam=camera((5,0,1),(0,0,1));s=bpy.context.scene;s.cycles.transparent_max_bounces=24
    if SHOT=='engine':N=156;_d=np.r_[0,np.cumsum(np.array(REV)*50/6100)];deg=lambda f:-30+float(np.interp(f+1,np.arange(len(_d)),_d))
    else:N=180;deg=lambda f:30+6*f
    # poses vao para keyframes, para o borrao de movimento
    mv=[G['ck'],G['sh_i'],G['sh_e']]+[o for q in G['p'] for o in q[2:4]]+[o for q in G['v'] for o in q[2:4]]+[e for e,_ in G['idle']]
    for f in range(a-1,b+2):
        m196.pose(G,deg(f))
        for o in mv:o.keyframe_insert('location',frame=f+10);o.keyframe_insert('rotation_euler',frame=f+10)
    for ac in bpy.data.actions:
        for ly in getattr(ac,'layers',[]):
            for st in ly.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.45
    for f in range(a,b):
        u=f/(N-1);s.frame_set(f+10)
        if SHOT=='engine':t=math.radians(32+26*ez(u));r=12.2;aim(cam,(r*math.cos(t),r*math.sin(t),5.6-.6*u),(.35,0,2.3),mix([42],[44],ez(u))[0])
        else:t=math.radians(48-30*ez(u));r=mix([12.8],[11.6],ez(u))[0];aim(cam,(r*math.cos(t),r*math.sin(t),7.2-.9*u),(.35,0,mix([2.35],[2.25],u)[0]),mix([41],[50],ez(u))[0])
        render(os.path.abspath(f'frames/{SHOT}_{f:04d}.png'));print('T',f,flush=True)
else:
    import desmo
    kind='spring' if SHOT in('spring','float','vsa') else 'desmo';size=(540,1100) if SHOT[:2]=='vs' else (1080,1240)
    G=desmo.scene(kind);desmo.lights();kit.setup(int(size[0]*K),int(size[1]*K),SPP,.35);cam=camera((5,0,1),(0,0,1))
    th,xf,c=cams.float_sim(9500,turns=8);gapmax=(xf-c).max();LIM=.056      # o vao e desenhado, no maximo, com 5,6 mm: ilustrativo
    off=lambda d:float(np.interp((math.radians(d)+math.pi)%(2*math.pi)-math.pi,th,xf-c))*min(1,LIM/gapmax)
    N=210
    def fl(f):
        """angulo do came e quanto da flutuacao entra: acelera (0-129), camera lenta com a valvula solta (130-209, repete em 72)"""
        if f<130:u=f/129;return -140+5*f+20*129*(u**3/3)*1.0,ez((u-.45)/.45)
        return -70+5*(f-130),1.
    for f in range(a,b):
        if SHOT=='spring':d,x=-150+6*f,None;aim(cam,(6,-1.7,2.3),(0,-.06,.80),96)
        elif SHOT=='float':
            d,w=fl(f);x=cams.lift(math.radians(d))+w*off(d);u=ez(f/120) if f<130 else 1;aim(cam,mix((6,-1.7,2.3),(5.2,-.7,1.36),u),mix((0,-.06,.80),(0,.0,1.12),u),96+(132-96)*u)
        elif SHOT=='open':d,x=-150+5*f,None;aim(cam,(6,-1.7,2.3),(0,-.02,.83),96)
        elif SHOT=='low':d,x=-150+5*f,None;aim(cam,(4.4,2.5,2.1),(0,.10,1.20),112)
        elif SHOT=='pull':d,x=-150+5*f,None;aim(cam,(4.6,-2.0,2.2),(0,.13,1.27),122)
        else:d=-150+10*f;x=cams.lift(math.radians(d))+off(d) if SHOT=='vsa' else None;aim(cam,(6,-1.0,1.42),(0,.06,1.10),92)
        desmo.pose(G,kind,d,x);render(os.path.abspath(f'frames/{SHOT}_{f:04d}.png'));print('T',f,flush=True)
