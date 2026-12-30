import sys; sys.path.insert(0,'/tmp/rvu')
from sol import *
print('zonas de sol.py: junto a supl', "y>=40 y<62")
for h in (5.,3.5):
    M=modelo(6.35,'supl',h=h,yb0=72.,ybol=95.,ytop=118.); G={}
    for nm,k,e,d in casos(): G.setdefault(nm,[]).append(res(M['C'],k,e,d)[1])
    ce=M['S'][0][1]; x,y=ce.T[:2]; r=np.hypot(x,y); Z=dict(U=(r<124)&(y<4),brazo=(abs(x)>70)&(y>=0)&(y<64),borde=(abs(x)>70)&(y>=52)&(y<74),pie=(y>-174)&(y<-168)&(x>-166)&(x<90))
    for nm in ('III 1.2 + dz.5','II','R2 rango dz1','R1 rango sin dz'):
        n,_,A,a,b=tens(M,np.array(G[nm]).T)[0]; f=pr if nm[0]=='R' else vm; s=np.maximum(f(a+b),f(a-b)); print(h,nm,{q:round(float(s[m].max())) for q,m in Z.items()},flush=True)
