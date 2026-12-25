import pickle,sys,numpy as np
S=sys.argv[1]; o=pickle.load(open(S+'/v3/ts.pkl','rb')); f=lambda v:[round(float(x)) for x in v]
M=[(n,q) for n,p,q,c in o if 'LENTAX F2T3' in n and q[:,0].mean()>0 and q[:,2].mean()>500]; print('motor, piezas',len(M))
Q=np.vstack([q for _,q in M]); print('caja total x %d..%d y %d..%d z %d..%d'%(Q[:,0].min(),Q[:,0].max(),Q[:,1].min(),Q[:,1].max(),Q[:,2].min(),Q[:,2].max()))
print('por altura sobre el asiento TT-15 (cara superior y = -131):')
for a,b in((-131,-115),(-115,-95),(-95,-60),(-60,-31),(-31,0),(0,60)):
    s=(Q[:,1]>=a-.6)&(Q[:,1]<b); 
    if s.any(): print('   y %d..%d: x %d..%d (centro 1250: %+d..%+d)  z %d..%d'%(a,b,Q[s,0].min(),Q[s,0].max(),Q[s,0].min()-1250,Q[s,0].max()-1250,Q[s,2].min(),Q[s,2].max()))
def caja(nom,f_=lambda a,b:True):
    return [(n,q.min(0),q.max(0)) for n,p,q,c in o if nom in n and f_(q.min(0),q.max(0))]
for n,a,b in caja('TT-15',lambda a,b:a[0]>0)+caja('TT-23',lambda a,b:a[0]>0): print(n[-6:],'x %d..%d y %d..%d z %d..%d'%tuple(f([a[0],b[0],a[1],b[1],a[2],b[2]])))
A,Z=np.array([780,-204,842]),np.array([1040,138,867]); ov=np.minimum(Z,Q.max(0))-np.maximum(A,Q.min(0)); print('garra nueva contra la caja del motor, solape por eje (x,y,z):',f(ov),'CHOCA' if (ov>0).all() else 'libre')
# nervios propuestos: arriba del asiento, en los bordes reales (x = 1250 +- 117) y debajo
s=lambda x0,x1,y0,y1,z0,z1: int(((Q[:,0]>x0)&(Q[:,0]<x1)&(Q[:,1]>y0)&(Q[:,1]<y1)&(Q[:,2]>z0)&(Q[:,2]<z1)).sum())
print('vertices del motor dentro del nervio en el borde, arriba (100 de alto):',s(1363,1370,-131,-31,860,1100),s(1130,1137,-131,-31,860,1100)); print('ancho del motor a la altura del nervio:',f([Q[(Q[:,1]>-131)&(Q[:,1]<-31),0].min(),Q[(Q[:,1]>-131)&(Q[:,1]<-31),0].max()]))
