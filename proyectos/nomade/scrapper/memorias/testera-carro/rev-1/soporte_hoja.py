"""PROPUESTA S-CR66: soporte del KL2 con cara vertical fina (6.35) colgada de 2 M16 a y = +85, separada 1.55 del alma. La cara flexiona a lo largo del eje y deja correr juntos eje y reductor. mm, N."""
import sys; sys.path.insert(0,'.')
import calculo as c, numpy as np, itertools
from math import *
t,nt=c.t,c.nt; E,G=c.E_,c.G_; R=t.S_D/2
def ancho(y,SW): return SW-(sqrt(R*R-y*y) if abs(y)<R else 0.)
def corre(tf,ytop,SW,th=12.7,hn=30.,verb=1):
    Ah=c.bh*th; An=2*c.tn*hn; yb=An*(th+hn)/2/(Ah+An); IT=c.bh*th**3/12+Ah*yb**2+2*c.tn*hn**3/12+An*((th+hn)/2-yb)**2; J=(c.bh*th**3+2*hn*c.tn**3)/3
    sh=np.diag([1.2/G/Ah,1.2/G/An,1/E/(Ah+An),1/E/IT,12/E/(th*c.bh**3),1/G/J])
    def sv(p):
        y=p[1]; a=ancho(y,SW); x0=SW-a; A=2*a*tf; Iz=tf*((2*SW)**3-(2*x0)**3)/12
        # dos tiras: el corte horizontal y el par se toman como barra partida; giro z con la inercia de conjunto
        return np.diag([1.2/G/A,1/E/A,1.2/G/A,12/E/(2*a*tf**3),3/G/(2*a*tf**3) if x0==0 else 1/(E*2*a*tf**3/12*0+G*2*a*tf**3/3),1/E/Iz])
    zf=t.PZ[0]; Lf=zf-t.ZGE
    C=c.tramo((t.X0,ytop,c.ZP),(t.X0,c.ys,c.ZP),sv,120)+c.tramo((c.xm,c.ys,c.ZP),(c.xm,c.ys,zf),lambda p:sh)
    L5=[0,1,2,3,4]; CEf=c.eje_()
    def res(k,e,d): q=np.linalg.solve(C[np.ix_(L5,L5)]+k*CEf[np.ix_(L5,L5)],(C@e)[L5]-d); p=e.copy(); p[L5]-=q; return q,p
    f5=lambda v,dz:np.r_[v[:2],dz,v[2:]]; RK=c.RK
    def sig(p):
        m=0;w=None
        for y in np.linspace(ytop,c.ys,60):
            P=np.array([t.X0,y,c.ZP]); M=p[3:]+np.cross(RK-P,p[:3]); a=ancho(y,SW); x0=SW-a; Iz=tf*((2*SW)**3-(2*x0)**3)/12
            s=abs(M[0])/(2*a*tf**2/6)+abs(p[1])/(2*a*tf)+abs(M[2])*SW/Iz+(abs(p[0])/2*0)
            s+=abs(M[1])/(2*SW-a)/(1)*0
            if s>m: m=s;w=round(y)
        return m,w
    out={}
    for nm,T,dz in (('serv',c.TN,.5),('pat',c.TP,.0)):
        B=dict(Frad=0,Fz=0,Mboca=0,Mrod=0,s=0)
        for k,s_,sd,sh_,sz in itertools.product((1.,3.),(1,-1),(1,-1),(1,-1),(1,-1)):
            q,p=res(k,c.ext(nt.W*1e3,s_*T*1e3),f5(sd*c.D0+sh_*c.DH,sz*dz)); B['Frad']=max(B['Frad'],hypot(q[0],q[1])/1e3); B['Fz']=max(B['Fz'],abs(q[2])/1e3)
            for n,z in (('Mrod',c.ZR),('Mboca',t.Z1)): B[n]=max(B[n],hypot(q[3]-(t.ZK-z)*q[1],q[4]+(t.ZK-z)*q[0])/1e6)
            s,w=sig(p)
            if s>B['s']: B['s'],B['y']=s,w
        out[nm]={a:round(float(b),2) for a,b in B.items()}
    # rango de tension por corrimiento 2x0.3 solo
    _,p=res(1.,np.zeros(6),f5(np.zeros(4),1.)); out['MPa por mm']=round(sig(p)[0]); out['kN por mm']=round(float(abs(p[2]))/1e3,2)
    # fuerzas en cada lugar, casos de resistencia (nu 1.5 y 1.2 como en la memoria 3; dz con nu 1.33) y de fatiga (rango)
    bn=2*(c.tn+2*tf); O={}
    def lug(p,tag):
        g=lambda P:np.r_[p[:3],p[3:]+np.cross(RK-np.array(P),p[:3])]
        pl=g((c.xm,t.YP,c.ZP)); b=g((c.xm,c.ys,zf)); w=g((t.X0,85.,c.ZP)); f=g((c.xm,t.YP,t.ZK))
        r={'tiras':sig(p)[0],'pie ancho nervios':abs(pl[3])/(bn*tf**2/6)+abs(pl[1])/c.bh/tf+abs(pl[5])/(tf*c.bh**2/6),
           'fila patas':abs(b[3])/(IT/max(yb+th/2,th/2+hn-yb))*c.bh/(c.bh-36)+abs(b[2])/(Ah+An),
           'pata trac kN':(abs(f[1])/4+abs(f[3])/(2*c.bz)+abs(f[5])/c.bx*(1+Lf/2/c.bz))/1e3,
           'M16 pared corte kN':hypot(abs(w[0])/2,abs(w[1])/2+abs(w[5])/280)/1e3,'M16 pared Mx kNmm':abs(w[3])/1e3,'M16 pared Fz kN':abs(w[2])/2e3+abs(w[4])/280e3}
        for a,b_ in r.items(): O[tag+a]=max(O.get(tag+a,0),float(b_))
    for k,s_,sd,sh_,sz in itertools.product((1.,3.),(1,-1),(1,-1),(1,-1),(1,-1)):
        lug(res(k,c.ext(1.2*nt.W*1e3,s_*1.2*c.TP*1e3),f5(1.2*(sd*c.D0+sh_*c.DH),0))[1],'III ')
        lug(res(k,c.ext(1.33*nt.W*1e3,s_*1.33*c.TN*1e3),f5(1.33*(sd*c.D0+sh_*c.DH),sz*.53))[1],'II ')
        if sz>0: lug(res(k,c.ext(0,2*c.TN*1e3),f5(sd*c.D0+sh_*2*c.DH,0))[1],'R1 ')
        lug(res(k,c.ext(0,2*c.TN*1e3),f5(sd*c.D0+sh_*2*c.DH,sz*1.0))[1],'R2 ')
    print(tf,ytop,SW,out); print('   ',{a:round(b,1) for a,b in O.items()})
if __name__=='__main__':
    for a in ((12.7,-55,170),(6.35,60,170)): corre(*a)      # hoy y propuesta; 60 = borde de abajo del suplemento
    print('fatiga C y D',[round(c.fsr(x),1) for x in 'CD'])
