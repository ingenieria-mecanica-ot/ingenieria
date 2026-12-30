"""Soporte vigente con el juego axial quitado por la tapa exterior: el eje solo corre r (residual) + elástico. Reparto H = soporte(u) + rodamiento(u)."""
import sys; sys.path.insert(0,'/tmp/rv')
from sol import *
M=modelo(12.7,'supl',h=5.,ytop=85.,hoy=True); C=M['C']; TN,W,D0,DH=c.TN*1e3,nt.W*1e3,c.D0,c.DH; KB=8.1e3/.09
ce=M['S'][0][1]; x,y=ce.T[:2]; r_=np.hypot(x,y); der=np.where(y>-100,1e9,170+(y+100)/80*70-x); pie=(y>-174)&(y<-168)&(x>-166)&(der>8)
Wp=c.n.W(50.); tt=c.n.T_PLACA*1e3/2/Wp; KF=c.n.KFAT
def caso(H,r,nu=1.):
    P=[];o=np.zeros(5)
    for k,s,sd,sh,sz in itertools.product((1.,3.),(1,-1),(1,-1),(1,-1),(1,-1)):
        g=lambda u: res(C,k,c.ext(W,s*TN),f5(sd*D0+sh*DH,sz*u))
        # u: corrimiento; el soporte toma |q2|, el rodamiento el resto
        a=abs(g(0.)[0][2]); b=abs(g(1.)[0][2]-g(0.)[0][2]); u=max((H+KB*r-a)/(KB+b),0.); u=u if u>r else max((H-a)/b,0.)
        q,p=g(u); P.append(p); m=[np.hypot(q[3]-(t.ZK-zz)*q[1],q[4]+(t.ZK-zz)*q[0])/1e6 for zz in (c.ZR,t.Z1)]
        o=np.maximum(o,[*m,np.hypot(q[0],q[1])/1e3,abs(q[2])/1e3,u])
    n,_,A,a,b=tens(M,np.array(P).T)[0]; s=np.maximum(vm(a+b),vm(a-b)); sb=o[1]*1e6/Wp
    f={k:round(((KF[k][0]*sb)**2+3*(KF[k][1]*tt)**2)**.5/244.8,2) for k in ('cambio','punta')}
    print(f'H {H/1e3:.2f} r {r:.2f} | Mrod %.2f Mboca %.2f Frad %.1f Faxial KL2 %.2f u %.3f'%tuple(o),'| fatiga punta',f,'estatico',round((sb**2+3*tt**2)**.5/170,2),'| pie servicio',round(float(s[pie].max())),flush=True)
for r in (0.,.05,.1,.15,.416): caso(7900.,r)
caso(1950.,.1); caso(1950.,.416)
