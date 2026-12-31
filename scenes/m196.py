"""Motor M196 inteiro. Medidas reais: 76 x 68,8 mm, biela 137,5 mm, valvulas 50 e 43 mm a 43 e 45 graus, motor deitado 37 graus da horizontal,
dois blocos de 4 cilindros com o trem de engrenagens no meio (f1technical.net, corte do Autocar, corte transversal). Distancia entre cilindros,
ordem de ignicao e diametro das engrenagens nao foram publicados onde olhamos: sao ilustrativos.
Eixos: x = virabrequim (frente em +x; no carro o motor gira 180 graus em z e deita 53 graus para a direita), u = eixo dos cilindros, v = lado da admissao."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit import *
import kit,cams,desmo
from cams import CZ,PY,PZ
R_,ROD,B=.344,1.375,.38;SP=.96;GAP=.62;TOP=R_+ROD+.42
X=[(i-3.5)*SP+(-GAP/2 if i<4 else GAP/2) for i in range(8)]
FIRE=[0,540,180,360,450,270,630,90]      # graus de virabrequim em que cada cilindro queima (ilustrativo, regular a cada 90)
IN,EX=math.radians(43),math.radians(45);SI=(.205,TOP+.215);SE=(-.225,TOP+.195)
D=math.radians
def gear(r,n,w,mat,parent,at=(0,0,0),holes=6):
    P=[]
    for i in range(n):
        for f,q in((-.30,.965),(-.16,1.035),(.16,1.035),(.30,.965)):t=2*PI*(i+f)/n;P.append((r*q*math.cos(t),r*q*math.sin(t)))
    H=[[(a+.60*r*math.cos(2*PI*k/holes),b+.60*r*math.sin(2*PI*k/holes)) for a,b in circle(r*.19,n=28)] for k in range(holes)] if holes else []
    e=empty('g',parent,at);prism(P,w,'x',name='gear',mat=mat,parent=e,holes=H,bevel=.006);cylinder(r*.25,w*1.5,(0,0,0),'x','gh',mat,e,bevel=.006);return e
def build(parent=None,block='ghost',plenum=True,half=0):
    G={};root=empty('M196',parent)
    steel=material('steel',(.62,.63,.66),1,.22,brushed=True);valve=material('valve2',(.82,.82,.82),1,.16);rockm=material('rocker',(.95,.42,.04),.75,.30);copen=material('copen',(.06,.32,.85),.75,.24);cclose=material('cclose',(.95,.42,.04),.75,.24);shaft=material('shaft',(.36,.37,.40),1,.28,brushed=True);alloy=material('alloy',(.74,.75,.76),1,.28,brushed=True);bronze=material('bronze',(.62,.38,.16),1,.3);capm=material('cap2',(.72,.73,.75),1,.2);gearm=material('gearm',(.50,.50,.52),1,.27,brushed=True);alu=material('alu',(.55,.56,.57),.95,.36,bump=.12,bump_scale=40);liner=material('liner',(.45,.47,.50),1,.3,brushed=True)
    p1,p2=cams.profiles();lp=lambda P:P[::4]
    # malhas-mestre
    M={}
    def keep(o,k):M[k]=o.data;bpy.data.objects.remove(o)
    for k,rv in(('vi',1.),('ve',.86)):
        keep(lathe([(0,0),(.250*rv,0),(.250*rv,.020),(.15*rv,.062),(.085,.105),(.045,.19),(.040,.80),(.062,.86),(.062,1.150),(.042,1.150),(.042,1.232),(.062,1.232),(.062,1.306),(.15,1.300),(.165,1.325),(.150,CZ-.17),(0,CZ-.17)],n=40,mat=valve),k)
    keep(prism(lp(p1),.12,'x',mat=copen,bevel=.006),'c1');keep(prism(lp(p2),.10,'x',(-.14,0,0),mat=cclose,bevel=.006),'c2')
    A=cams.P0;a0=math.atan2(-cams._d[1],-cams._d[0]);RP=cams.RP;arc=[(A[0]+RP*math.cos(a0+t),A[1]+RP*math.sin(a0+t)) for t in [D(q) for q in range(-52,53,8)]];up=arc if arc[0][1]>arc[-1][1] else arc[::-1]
    a=prism(up+[(-.085,.082),(0,-.02),(.112,.036),(.075,.20),(up[0][0]+.075,up[0][1]-.05),(up[0][0]+.018,up[0][1]+.022)],.10,'x',(-.14,0,0),'arm',rockm,bevel=.008);F=cams.F0;L=[a]
    for x in(-.066,.066):L.append(prism([(F[0]+cams.RF*math.cos(t),F[1]+cams.RF*math.sin(t)) for t in [D(b) for b in range(60,271,30)]]+[(-.16,-.01),(-.075,-.09),(0,-.02),(.02,.10),(-.09,.165)],.045,'x',(x,0,0),'f',rockm,bevel=.006))
    L.append(cylinder(.105,.33,(-.045,0,0),'x','hub',rockm,bevel=.01,n=40));keep(join(L),'rk')
    def inst(k,par,name,mat):
        o=bpy.data.objects.new(name,M[k]);bpy.context.collection.objects.link(o);o.parent=par
        if not M[k].materials:M[k].materials.append(mat)
        M[k].shade_smooth();M[k].set_sharp_from_angle(angle=D(35));return o
    G['v']=[];G['p']=[]
    # comandos (um eixo por fila), balancins e valvulas
    for kind,ang,(v0,u0),k in(('i',-IN,SI,'vi'),('e',EX,SE,'ve')):
        fr=empty('fila',root,(0,v0,u0));fr.rotation_euler=(ang,0,0);cs=[]
        ln=X[-1]-X[0]+1.0;sh=empty('ax',fr,(0,0,CZ));cylinder(.095,ln,(0,0,0),'x','eixo',shaft,sh,n=48);cylinder(.040,ln,(0,PY,PZ),'x','eixo-b',steel,fr,n=32)
        gear(.62,46,.16,gearm,sh,(0,0,0));G['sh_'+kind]=sh
        for n,x in enumerate(X):
            c=empty('c',sh,(x,0,0));inst('c1',c,'c1',copen);inst('c2',c,'c2',cclose);v=empty('v',fr,(x,0,0));inst(k,v,'valv',valve);r=empty('r',fr,(x,PY,PZ));inst('rk',r,'rk',rockm)
            cen=(-FIRE[n]-(468 if kind=='i' else 252))/2;c.rotation_euler=(D(cen),0,0);G['v'].append((kind,cen,v,r,n))
            for q in(-1,1):cylinder(.13,.05,(x+q*.30,0,CZ),'x','mancal',alu,fr,n=40,bevel=.006)
        for x in X:lathe([(.05,.48),(.092,.48),(.092,.80),(.15,.80),(.14,1.09),(.095,1.09),(.095,.80),(.05,.80),(.05,.48)],at=(x,0,0),mat=bronze,parent=fr,n=32)
    # virabrequim, bielas e pistoes
    ck=empty('ck',root);G['ck']=ck
    for x in [X[0]-.48]+[(a+b)/2 for a,b in zip(X[:3],X[1:4])]+[X[3]+.48,X[4]-.48]+[(a+b)/2 for a,b in zip(X[4:7],X[5:])]+[X[7]+.48]:
        cylinder(.205,.24,(x,0,0),'x','moente',steel,ck,n=48,bevel=.008)
        cylinder(.40,.14,(x,0,0),'x','rol',alu,root,n=56,bevel=.012);[cylinder(.045,.17,(x,.30*math.cos(2*PI*i/14),.30*math.sin(2*PI*i/14)),'x','rolete',steel,root,n=14) for i in range(14)]
    cylinder(.15,X[-1]-X[0]+1.3,(0,0,0),'x','nucleo',steel,ck,n=40) if 0 else None
    cylinder(.16,GAP+.4,(0,0,0),'x','centro',steel,ck,n=40);gear(.33,24,.20,gearm,ck)
    for n,x in enumerate(X):
        th=D(-FIRE[n]);py,pz=R_*math.sin(th),R_*math.cos(th);cylinder(.275,.30,(x,py,pz),'x','moentepin',steel,ck,n=48,bevel=.006)
        for q in(-1,1):
            P=[(.34*math.cos(t),R_+.34*math.sin(t)) for t in [D(b) for b in range(0,181,15)]]+[(-.30,0)]+[(.52*math.cos(t),-.02+.52*math.sin(t)) for t in [D(b) for b in range(205,336,13)]]+[(.30,0)]
            c,s=math.cos(-th),math.sin(-th);prism([(a*c-b*s,a*s+b*c) for a,b in P],.10,'x',(x+q*.225,0,0),'braco',steel,ck,bevel=.012)
        rd=empty('rd',root,(x,0,0));cylinder(.385,.22,(0,0,0),'x','pe',alloy,rd,n=56,bevel=.012);prism([(-.17,.30),(.17,.30),(.115,1.22),(-.115,1.22)],.075,'x',(0,0,0),'alma',alloy,rd,bevel=.01)
        for y in(-1,1):prism([(y*.13,.30),(y*.20,.30),(y*.135,1.22),(y*.085,1.22)][::y],.17,'x',(0,0,0),'mesa',alloy,rd,bevel=.008)
        cylinder(.155,.22,(0,0,ROD),'x','cab',alloy,rd,n=40,bevel=.01)
        ps=empty('ps',root,(x,0,0));o=lathe([(0,.40),(.20,.385),(.34,.33),(.374,.30),(.374,.255),(.355,.255),(.355,.225),(.374,.225),(.374,.185),(.355,.185),(.355,.155),(.374,.155),(.374,.115),(.355,.115),(.355,.085),(.374,.085),(.374,-.22),(.33,-.22),(.33,.10),(0,.18)],mat=alloy,parent=ps,n=72);cylinder(.095,.66,(0,0,0),'x','pino',steel,ps,n=32);G['p'].append((n,x,rd,ps))
        # camisa em meia-lua e teto da camara
        lathe([(.383,1.10),(.415,1.10),(.415,TOP-.03),(.383,TOP-.03),(.383,1.10)],at=(x,0,0),mat=liner,parent=root,n=72);_l=bpy.context.collection.objects[-1];_b=bmesh.new();_b.from_mesh(_l.data);bmesh.ops.remove_doubles(_b,verts=_b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(_b,faces=_b.faces);_b.to_mesh(_l.data);_b.free();cut(_l,box((30,2,6),(0,1.0*half,1.5)),liner) if half else None;G.setdefault('liners',[]).append(bpy.context.collection.objects[-1])
    # trem de engrenagens do centro: virabrequim -> intermediarias -> comandos
    ci=Vector((0,SI[0]+CZ*math.sin(IN),SI[1]+CZ*math.cos(IN)));ce=Vector((0,SE[0]-CZ*math.sin(EX),SE[1]+CZ*math.cos(EX)));G['idle']=[]
    # cadeia: raios escolhidos para tangenciar
    g1=Vector((0,0,.33+.52));G['idle'].append((gear(.52,38,.16,gearm,root,g1),-.33/.52))
    mid=Vector((0,0,2.05));r2=(mid-g1).length-.52;G['idle'].append((gear(r2,50,.16,gearm,root,mid),.33/r2))
    for c in(ci,ce):
        d=(c-mid).length-r2-.62
        if d>.1:p=mid+(c-mid).normalized()*(r2+d/2);G['idle'].append((gear(d/2,max(12,int(d*37)),.14,gearm,root,p,0),-.33/(d/2)))
    # coletor de admissao: tubo unico com 8 corredores entre os comandos
    if plenum:
        PV,PU=.98,TOP+2.45;pl=[]
        for x in X:
            s0=Vector((x,SI[0],SI[1]));ax=Vector((0,math.sin(IN),math.cos(IN)));yv=Vector((0,math.cos(IN),-math.sin(IN)))
            pts=[s0+ax*.0,s0+ax*.16-yv*.05,s0+ax*.32-yv*.20,s0+ax*.50-yv*.48,Vector((x,.02,TOP+1.25)),Vector((x,.02,TOP+1.9)),Vector((x,.02,TOP+2.4))]
            from desmo import bpy as _b
            o=tube(cr(pts),.19,'corredor',alu,root,sides=10);o.data.use_fill_caps=False
        lathe([(0,-4.14),(.36,-4.12),(.44,-4.05),(.44,3.75),(.36,3.95),(.27,4.6),(.32,4.62),(.32,4.72),(.25,4.72),(.24,4.0),(0,4.0)],'x',(0,.02,TOP+2.75),'plenum',alu,root,n=72)
    # escape: 8 canos -> 2 saidas (como no carro)
    G['ex']=[]
    exh=material('exh2',(.40,.33,.29),1,.34,bump=.1)
    for n,x in enumerate(X):
        s0=Vector((x,SE[0],SE[1]));ax=Vector((0,-math.sin(EX),math.cos(EX)));out=Vector((0,-math.cos(EX),-math.sin(EX)))
        g=1 if n<4 else 0;ex=4.9+.0;y=Vector((0,-1.95-g*.36,.75-.0*g))
        pts=[s0,s0+ax*.15+out*.05,s0+ax*.30+out*.22,s0+ax*.36+out*.62,s0+ax*.20+out*1.15,Vector((x-.45,y.y,y.z+.25)),Vector((x-1.0,y.y,y.z)),Vector((-5.2,y.y,y.z))]
        o=tube(cr(pts),.135,'tubo-esc',exh,root,sides=8);G['ex'].append(o)
    # carter e bloco
    if block:
        gl=material('vidro',(.55,.72,.90),0,.25);pb=gl.node_tree.nodes['Principled BSDF'];pb.inputs['Alpha'].default_value=.075
        x0,x1=X[0]-.62,X[-1]+.62
        o=prism([(-.62,-.55),(.62,-.55),(.70,.1),(.50,.75),(.50,TOP),(-.50,TOP),(-.50,.75),(-.70,.1)],x1-x0,'x',((x0+x1)/2,0,0),'bloco',gl,root,bevel=.06);G['block']=o
    G['root']=root;return G
def cr(P,n=10):
    P=[P[0]]+list(P)+[P[-1]];o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):t=i/n;o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-2])]
def pose(G,deg):
    """deg = graus de virabrequim"""
    G['ck'].rotation_euler=(D(-deg),0,0)
    for n,x,rd,ps in G['p']:
        a=D(deg-FIRE[n]) ;y,z=R_*math.sin(a),R_*math.cos(a);h=z+math.sqrt(ROD**2-y*y);ps.location=(x,0,h);rd.location=(x,y,z);rd.rotation_euler=(math.atan2(y,h-z),0,0)
    for k in'ie':G['sh_'+k].rotation_euler=(D(deg/2),0,0)
    for kind,cen,v,r,n in G['v']:
        h=cams.lift(D(deg/2+cen));v.location=(v.location.x,0,-h);r.rotation_euler=(cams.rock(h),0,0)
    for e,k in G['idle']:e.rotation_euler=(D(-deg*k),0,0)
if __name__=='__main__':
    import json,os
    J=json.load(open(sys.argv[1]));reset();G=build(block=J.get('block','ghost'),plenum=J.get('plenum',True),half=J.get('half',0));G['root'].rotation_euler=(D(J.get('roll',0)),0,0)
    exec(J.get('exec',''))
    light((-6,-9,10),(7,7),J.get('k',1)*1500,(1,.97,.92),(0,0,1.5));light((-9,7,5),(3,8),J.get('k',1)*800,(.62,.78,1),(0,0,1.5));light((9,2,8),(8,3),J.get('k',1)*900,(.75,.86,1),(0,0,1.5));light((0,0,12),(10,4),J.get('k',1)*600,(1,1,1),(0,0,1))
    first=True
    for j in J['v']:
        if first:kit.setup(*j['size'],j['spp'],.4);cam=camera((5,0,1),(0,0,1));first=False
        s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=j['size'];s.cycles.samples=j['spp'];s.cycles.transparent_max_bounces=24;p,t,l=j['cam'];cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=l;pose(G,j.get('deg',0));render(j['out'])
