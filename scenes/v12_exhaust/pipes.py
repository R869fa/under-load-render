"""Routes for the twelve pipes. x = rearward, y = side, z = up. One unit = 100 mm."""
import numpy as np
try:                    # only needed to work the routes out again; pipes.npz holds the result
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter1d as gf
except ImportError:
    pass
T=np.radians(20);C0=np.array([4.75,0,1.95]);U=np.array([np.cos(T),0,-np.sin(T)]);Wv=np.array([np.sin(T),0,np.cos(T)]);Y=np.array([0,1.,0])
def loc(u,y,w):return C0+U*u+Y*y+Wv*w
UM,WM=4.0,-.35
PORTX=[-6.0+1.08*i for i in range(6)]
TOP=[(-1.925+.55*i) for i in range(8)]
def hole(k):
    if k<8:return TOP[k],.42-.11*TOP[k]**2
    return [-.87,-.29,.29,.87][k-8],-.28
HOLE={('L',i):k for i,k in enumerate([2,1,0,4,10,11])}|{('R',i):k for i,k in enumerate([5,6,7,3,9,8])}
BY=lambda lane:2.12-.11*lane      # where the bellows sit, distance from the middle
rim=[(.645*np.sin(a),.645*np.cos(a)) for a in np.radians(20+40*np.arange(9))]
inn=[(.255*np.sin(a),.255*np.cos(a)) for a in np.pi+np.arange(3)*2*np.pi/3]
MO=rim+inn;PICK={0:6,7:2,1:8,6:0,2:7,5:1,8:5,11:3,9:4,3:10,4:11,10:9}
def spl(P):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,30,endpoint=False):
            a,b,c,d=Q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
def re(p,step=None,n=None):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.linspace(0,s[-1],n or int(s[-1]/step)+2)
    return np.stack([np.interp(t,s,p[:,k]) for k in range(3)],1)
def routes():
    o={}
    for s,sg in(('L',-1),('R',1)):
        for i in range(6):
            x=PORTX[i]+3.3+sg*.115-3.3;k=HOLE[s,i];y,w=hole(k);my,mw=MO[PICK[k]];mw+=WM
            lane=5-i;row,col=lane//2,lane%2;ly=2.80+.60*col;lz=1.95-.58*row;top=k<8;q=lane
            ex=.78+.62*q;by=BY(q);ez,bz=2.12-.07*q,3.20-.10*q
            P=[(x,sg*1.85,1.68),(x+.1,sg*2.3,lz*.5+.85),(x+.6,sg*ly,lz)]
            if ex-1.0>x+1.0:P+=[(ex-1.0,sg*ly,lz)]
            if ex-3>x+1.0:P.insert(-1,((ex+x)/2-.2,sg*ly,lz))
            P+=[(ex-.42,sg*3.56,ez-.28),(ex-.02,sg*3.30,ez+.06),(ex+.05,sg*by,bz)]
            if q<3:                 # meet in the middle, left over right over left, each one tucked under the next
                cx=.60+1.02*q+(.51 if sg>0 else 0);cz=4.20-.17*q-(.08 if sg>0 else 0);f=lambda t:ex+.05+(cx-ex-.05)*t
                P+=[(f(.55),sg*1.25,bz+(cz-bz)*.72),(cx,sg*.62,cz),(cx+.02,sg*.12,cz-.04),(cx+.03,-sg*.27,cz-.38),(cx+.03,-sg*.30,cz-.95)]
                if q==2:P+=[(cx+.25,-sg*.31,2.75)]
                elif q==1:P+=[(cx+.05,-sg*.33,2.3),(cx+.45,-sg*.33,1.85),(3.0,-sg*.33,1.75)]
                else:P+=[(cx+.05,-sg*.42,2.5),(cx+.25,-sg*.75,1.95),(cx+.8,-sg*.99,1.78),(3.0,-sg*.99,1.80)]
            else:                   # the lower ones dive before the middle
                cz=bz+.42;P+=[(ex+.05,sg*1.28,cz-.10),(ex+.07,sg*.86,cz-.12),(ex+.12,sg*.70,cz-.55)]
                if q==5:P+=[(ex+.25,sg*.80,2.68)]
                else:P+=[(ex+.25,sg*(.80 if q==4 else .95),2.55),(ex+.6,sg*(abs(y)*.78),2.36)]
            P+=[tuple(loc(-.55,y,w+.10)),tuple(loc(0,y,w)),tuple(loc(.55,y,w))]
            if k in(1,6):P+=[tuple(loc(1.15,y,w+.12)),tuple(loc(1.52,y*.93,w+.42)),tuple(loc(1.70,y*.62,w+.74)),tuple(loc(1.86,y*.34,w+.72)),tuple(loc(2.25,y*.22,w+.42)),tuple(loc(2.75,my*1.3,mw+.42))]
            elif k in(0,7):P+=[tuple(loc(1.3,y,w)),tuple(loc(2.3,y*.62,w*.6-.1))]
            else:P+=[tuple(loc(1.2,y,w-.05)),tuple(loc(2.2,(y+my*1.4)/2,(w+mw)/2-.05))]
            P+=[tuple(loc(3.1,my*1.45,(mw-WM)*1.35+WM)),tuple(loc(3.7,my*1.06,(mw-WM)*1.06+WM)),tuple(loc(UM,my,mw))]
            o[s,i]=re(spl(P),.1)
    return o
def relax(o,it=1600,gap=.55):
    K=list(o);R0={k:gf(o[k],1.8,axis=0,mode='nearest') for k in K};D={k:np.zeros_like(o[k]) for k in K}
    S=np.r_[0,np.cumsum([len(o[k]) for k in K])];I=np.repeat(np.arange(12),np.diff(S))
    for t in range(it):
        X=np.vstack([R0[k]+D[k] for k in K]);lu=(X-C0)@U
        pr=cKDTree(X).query_pairs(gap,output_type='ndarray');pr=pr[I[pr[:,0]]!=I[pr[:,1]]];pr=pr[lu[pr[:,0]]<3.1]
        d=X[pr[:,0]]-X[pr[:,1]];l=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;f=d/l*(gap-l)*.4
        F=np.zeros_like(X);np.add.at(F,pr[:,0],f);np.add.at(F,pr[:,1],-f)
        for j,k in enumerate(K):
            f=np.clip(gf(F[S[j]:S[j+1]],4,axis=0,mode='constant')*2,-.05,.05);x=X[S[j]:S[j+1]];u=lu[S[j]:S[j+1]]
            pl=1-np.exp(-(u/.35)**4)*(np.abs(x[:,0]-C0[0])<1.3)
            e=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/8)
            d=gf(D[k]+f,1.5,axis=0,mode='nearest');D[k]=d*(pl*e)[:,None]
    return {k:R0[k]+D[k] for k in K}
def report(o):
    K=list(o);mn={}
    for a in range(12):
        for b in range(a):
            A=o[K[a]];A=A[(A-C0)@U<3.2];B=o[K[b]];d,_=cKDTree(B).query(A);
            if d.min()<.52:mn[K[a],K[b]]=(round(d.min(),2),A[d.argmin()].round(1).tolist())
    print('close',mn)
    for k in K:
        p=re(o[k],.05);g=6;a=p[g:-g]-p[:-2*g];b=p[2*g:]-p[g:-g];u=lambda v:v/np.linalg.norm(v,axis=1)[:,None]
        an=np.arccos(np.clip((u(a)*u(b)).sum(1),-1,1));r=.3/np.maximum(an,1e-4);print(k,'len',round(len(p)*.05,1),'bend',round(r.min(),2),p[r.argmin()+g].round(1))
if __name__=='__main__':
    o=relax(routes());o={k:re(gf(v,1.6,axis=0,mode='nearest'),.06) for k,v in o.items()};report(o);np.savez(__file__.replace('.py','.npz'),**{k[0]+str(k[1]):v for k,v in o.items()})
