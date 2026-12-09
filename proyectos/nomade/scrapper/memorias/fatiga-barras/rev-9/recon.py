"""Esfuerzos internos de RISA V19 en cualquier punto de una barra física con nudos intermedios.
Equilibrio: S(x) = E_I - Σ_{x_k<x} q_k - w·x (fuerzas); momentos con los brazos correspondientes.
q_k: fuerza que las barras conectadas al nudo intermedio k ejercen sobre la barra (de sus fuerzas de extremo, block I/J).
w: carga uniforme local (peso propio y cargas repartidas), ajustada con las 5 estaciones de RISA.
En un nudo que cae justo en una estación RISA informa un lado u otro: se toman los dos lados."""
import numpy as np, collections
from axeslib import axes, load
def ex(v): return np.array([0.0,-v[2],v[1]])
class Corrida:
    def __init__(s,key):
        d=load(key); s.key=key; s.NOD,s.MEM,s.E=d['NOD'],d['MEM'],d['E']
        s.att=collections.defaultdict(list)
        for m,v in s.MEM.items(): s.att[v['I']].append((m,'I')); s.att[v['J']].append((m,'J'))
        s.R={}; s.L={}
        for m in s.MEM: s.R[m],s.L[m]=axes(s.NOD,s.MEM,m)
        s.P=np.array(list(s.NOD.values())); s.names=list(s.NOD); s._int={}
    def interior(s,m):
        if m not in s._int:
            a=s.NOD[s.MEM[m]['I']]; u=s.R[m][0]; L=s.L[m]
            t=(s.P-a)@u; d=np.linalg.norm((s.P-a)-np.outer(t,u),axis=1)
            s._int[m]=sorted([(t[i],s.names[i]) for i in np.where((d<1)&(t>1)&(t<L-1))[0]])
        return s._int[m]
    def fjm(s,m,e,lc):
        v=s.E[(lc,m,e)]*(-1 if e=='I' else 1); R=s.R[m]
        return R.T@v[:3], R.T@v[3:]
    def loads(s,m,lc):
        out=[]
        for xk,n in s.interior(m):
            Q=np.zeros(3); QM=np.zeros(3)
            for mm,e in s.att[n]:
                if mm==m: continue
                f,mo=s.fjm(mm,e,lc); Q-=f; QM-=mo
            out.append((xk,s.R[m]@Q,s.R[m]@QM))
        return out
    def at(s,m,lc,x,w,side=+1,ld=None):
        EI=s.E[(lc,m,'I')]; ld=ld if ld is not None else s.loads(m,lc)
        F=EI[:3]-w*x; M=EI[3:]-x*ex(EI[:3])/1e3+(x/2)*ex(w*x)/1e3
        for xk,q,qm in ld:
            if xk<x-0.5 or (abs(xk-x)<=0.5 and side>0):
                F=F-q; M=M-qm-(xk-x)*ex(q)/1e3
        return np.r_[F,M]
    def fit(s,m,lc,Sst):
        """w por mínimos cuadrados (fuerzas) y error máximo contra las 5 estaciones."""
        ld=s.loads(m,lc); st=np.linspace(0,s.L[m],5)
        def best(x,w,R):
            c0,c1=(s.at(m,lc,x,w,sd,ld) for sd in (-1,1))
            return np.where(np.abs(c0-R)<=np.abs(c1-R),c0,c1)   # RISA mezcla lados por componente en la misma estación
        w=np.zeros(3)
        for _ in range(2):
            b=np.array([best(x,np.zeros(3),R) if _==0 else best(x,w,R) for x,R in zip(st,Sst)])
            b0=np.array([best(x,np.zeros(3),R) for x,R in zip(st,Sst)])
            w=np.array([np.sum(st*(b0-Sst)[:,i])/max(np.sum(st*st),1) for i in range(3)])
        err=max(np.abs(best(x,w,R)-R).max() for x,R in zip(st,Sst))
        return w,ld,err
