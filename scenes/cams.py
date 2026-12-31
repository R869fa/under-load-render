"""Geometria do comando sem mola, medida na Fig. 1 da patente US 2,814,283 (Daimler-Benz). 1 unidade = 100 mm.
Escala: cabeca da valvula = 50 mm ; admissao real do M196: cabeca 50 mm, curso 12 mm, aberta 256 graus de virabrequim (f1technical.net); o perfil exato e as rampas sao nossos.
Os dois cames saem por calculo (envoltoria), entao o contato e exato em qualquer angulo."""
import numpy as np
from math import *
R0=.170;L=.120;BETA=radians(72);CZ=1.514;PY,PZ=.3546,1.049
# lei de levantamento: aceleracao +b nas rampas, -a no topo, suavizada
_n=7200;_t=np.linspace(-pi,pi,_n,endpoint=False);_t1=BETA*.70
def _law():
    a=np.where(abs(_t)<_t1,-1.,np.where(abs(_t)<BETA-.05,0.,0.));ramp=(abs(_t)>=_t1)&(abs(_t)<BETA-.05);a[ramp]=_t1/(BETA-.05-_t1)
    k=np.hanning(241);k/=k.sum();a=np.convolve(np.r_[a[-240:],a,a[:240]],k,'same')[240:-240];a-=a.mean()
    v=np.cumsum(a)*(2*pi/_n);v-=v[:100].mean();h=np.cumsum(v)*(2*pi/_n);h-=h[:100].mean();s=L/h.max();return h*s,v*s,a*s
H,V,A=_law()
def lift(th):return float(np.interp((th+pi)%(2*pi)-pi,_t,H,period=2*pi))
# balancim: garfo (circulo rf sob o ressalto) e sapata (circulo rp contra o came que fecha)
RF=.03;F0=np.array([-PY,1.228-RF-PZ]);RP=.17;_c=np.array([.316,1.446-CZ]);_d=_c/np.linalg.norm(_c);P0=np.array([0,CZ])+_c+_d*RP-np.array([PY,PZ])
_F=hypot(*F0);_fa=atan2(F0[1],F0[0])
def rock(h):
    """giro do balancim (rad, anti-horario) quando a valvula desce h"""
    q=(F0[1]-h)/_F;return pi-asin(q)-_fa
def pad(h):
    g=rock(h);c,s=cos(g),sin(g);return np.array([PY+c*P0[0]-s*P0[1],PZ+s*P0[0]+c*P0[1]-CZ])
def profiles(n=720):
    """contornos no referencial do came, com o came em th=0 no pico (nariz para baixo); o came gira +th"""
    al=np.linspace(0,2*pi,n,endpoint=False);r1=np.full(n,9.);r2=np.full(n,9.);ths=np.linspace(-pi,pi,2880,endpoint=False)
    for th in ths:
        h=lift(th);d=np.cos(al+th+pi/2);m=d>.05;r1[m]=np.minimum(r1[m],(R0+h)/d[m])      # plano do copo, normal -z
        c=pad(h);rr=hypot(*c);a0=atan2(c[1],c[0])-th;D=np.cos(al-a0);disc=RP**2-rr**2*(1-D**2);m=(disc>0)&(D>0);r2[m]=np.minimum(r2[m],rr*D[m]-np.sqrt(disc[m]))
    f=lambda r:[(float(q*cos(a)),float(q*sin(a))) for q,a in zip(r,al)]
    return f(r1),f(r2)
def float_sim(rpm,k=None,F0=None,m=.12,e=.35,turns=6):
    """valvula com mola: massa m (kg), forca F0+k*x (N). Devolve x(th) da ultima volta; x>came = descolou. Ilustrativo."""
    w=rpm/60*pi;k=k or 26000;F0=F0 or 230;n=20000;dt=2*pi/w/n;x=v=0.;out=[]
    th=-pi+2*pi*np.arange(n)/n;c=np.interp(th,_t,H,period=2*pi)/10;cv=np.interp(th,_t,V,period=2*pi)/10*w
    for _ in range(turns):
        out=[]
        for i in range(n):
            v+=-(F0+k*x)/m*dt;x+=v*dt
            if x<c[i]:
                x=c[i]
                if v<cv[i]:v=cv[i]+e*(cv[i]-v) if cv[i]-v>.6 else cv[i]
            out.append(x)
    return th,np.array(out)*10,c*10
if __name__=='__main__':
    p,q=profiles();r=lambda P:(min(hypot(*a) for a in P),max(hypot(*a) for a in P));print('abre',r(p),'fecha',r(q),'giro max',degrees(rock(L)),'nariz',R0+H.max()+A.min(),'hv',V.max())
    import warnings
    for rpm in(5000,6500,7500,8500,9500):
        th,x,c=float_sim(rpm,turns=3);print(rpm,'descola max mm',round((x-c).max()*100,2))
