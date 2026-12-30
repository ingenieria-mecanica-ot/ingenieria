import math,sys,glob,numpy as np
from dxf import ent
def lazo(f): return [(d[10][0],d[20][0]) for t,d in ent(f) if t=='LINE']
def analiza(f,mx=4.01):
    V=lazo(f); n=len(V); L=[math.dist(V[i],V[(i+1)%n]) for i in range(n)]
    s=next(i for i in range(n) if L[i]>mx); out=[]; g=[]
    for m in range(n+1):
        i=(s+m)%n
        if L[i]>mx:
            if g:
                P=np.array([V[j] for j in g]+[V[(g[-1]+1)%n]])
                if len(P)>2:
                    A=np.c_[2*P,np.ones(len(P))]; x=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0]; r=math.sqrt(x[2]+x[0]**2+x[1]**2); e=np.abs(np.hypot(*(P-x[:2]).T)-r).max()
                    out.append(f'ARCO n{len(P)} c({x[0]:.2f},{x[1]:.2f}) R{r:.2f} err{e:.2f} de({P[0][0]:.2f},{P[0][1]:.2f}) a({P[-1][0]:.2f},{P[-1][1]:.2f})')
                else: out.append(f'seg {P.round(2).tolist()}')
                g=[]
            if m<n: out.append(f'RECTA ({V[i][0]:.2f},{V[i][1]:.2f})-({V[(i+1)%n][0]:.2f},{V[(i+1)%n][1]:.2f}) largo {L[i]:.1f}')
        else: g.append(i)
    return out
for f in sorted(glob.glob('paquete/cad-cambios-pistones/agarres-redler/dxf/*.dxf')):
    if 'suplemento' in f: continue
    print('##',f.split('\\')[-1]); [print('  ',x) for x in analiza(f,8.5 if 'EN7' in f else 4.6)]
