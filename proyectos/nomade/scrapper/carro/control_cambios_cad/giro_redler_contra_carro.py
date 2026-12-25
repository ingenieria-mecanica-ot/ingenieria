# Giro del redler sobre el pivote contra las piezas fijas del carro V3. Contorno convexo en (z, y) y solape en x.
# Se excluyen enganches, pernos, cilindros y tensores (piezas de la regulacion) y los pares que ya se pisan a 0 grados.
import pickle,sys,math,re,collections,numpy as np
from concurrent.futures import ProcessPoolExecutor
S=sys.argv[1]; src=open(S+'/drv/giro.py',encoding='utf-8').read(); exec(src[src.index('def hull'):src.index('def datos')]); PZ,PY=750.,800.
def datos(v):
    C=[(n,'/'.join(p[1:]),q) for n,p,q,_ in pickle.load(open(S+f'/v3/{v}.pkl','rb'))]; rd,fx=[],[]
    for n,p,q in C:
        H=hull(q[:,[2,1]])
        if len(H)<3: continue
        e=(n,H,q[:,0].min(),q[:,0].max())
        if p.startswith('10.06 - Redler'): rd.append(e)
        elif not re.search(r'Enganche|Cilindro|Tensor|Moro|Green|G6313|EN-|70008',p+n): fx.append(e)
    return rd,fx
def cruza(A,B):                     # separacion por ejes entre dos convexos; True si se pisan mas de 1 mm
    for P in(A,B):
        d=np.roll(P,-1,0)-P; N=np.c_[-d[:,1],d[:,0]]; l=np.hypot(*N.T); N=N[l>1e-6]/l[l>1e-6][:,None]
        a,b=A@N.T,B@N.T
        if (np.minimum(a.max(0),b.max(0))-np.maximum(a.min(0),b.min(0))<1).any(): return False
    return True
def uno(a):
    v,g=a; rd,fx=datos(v); c,s=math.cos(math.radians(g)),math.sin(math.radians(g)); out=set()
    F=np.array([[H[:,0].min(),H[:,0].max(),H[:,1].min(),H[:,1].max(),x0,x1] for _,H,x0,x1 in fx])
    for i,(n,H,x0,x1) in enumerate(rd):
        d=H-[PZ,PY]; K=np.c_[d[:,0]*c-d[:,1]*s+PZ,d[:,0]*s+d[:,1]*c+PY]; a0,b0=K.min(0),K.max(0)
        for j in np.nonzero((F[:,1]>a0[0]+1)&(F[:,0]<b0[0]-1)&(F[:,3]>a0[1]+1)&(F[:,2]<b0[1]-1)&(F[:,5]>x0+1)&(F[:,4]<x1-1))[0]:
            if cruza(K,fx[j][1]): out.add((i,j,n[:30],fx[j][0][-26:]))
    return v,g,len(rd),len(fx),out
if __name__=='__main__':
    G=[0]+[s*x for x in(1,2,3,4,5,6,8,10,15,20,30) for s in(-1,1)]
    with ProcessPoolExecutor(6) as X: r=list(X.map(uno,[(v,g) for v in('t','p') for g in G]))
    for v in('t','p'):
        b=[x for x in r if x[0]==v and x[1]==0][0]; print('##',{'t':'Tensores','p':'Pistones'}[v],'redler',b[2],'solidos, carro fijo',b[3],'| ya se pisan a 0:',len(b[4]),collections.Counter((k[2],k[3]) for k in b[4]).most_common(4))
        for x in sorted((x for x in r if x[0]==v and x[1]),key=lambda x:x[1]):
            n=x[4]-b[4]; print('  %+d: %s'%(x[1],'libre' if not n else '%d contactos nuevos %s'%(len(n),collections.Counter((k[2],k[3]) for k in n).most_common(2))))
