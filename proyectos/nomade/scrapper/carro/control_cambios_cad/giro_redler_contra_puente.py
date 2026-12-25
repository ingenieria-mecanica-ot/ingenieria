# Giro del redler sobre el pivote del enganche inferior (z 750, y 800 del carro) hasta tocar el puente o el propio carro.
# Contorno convexo de cada solido: en piezas concavas exagera, o sea que el giro libre real es igual o mayor.
import pickle,sys,math,numpy as np
from concurrent.futures import ProcessPoolExecutor
S=sys.argv[1]; DY=1192.2; PZ,PY=750.,800.
def hull(p):
    p=sorted(set(map(tuple,np.round(p,1))))
    def h(p):
        r=[]
        for q in p:
            while len(r)>1 and (r[-1][0]-r[-2][0])*(q[1]-r[-2][1])-(r[-1][1]-r[-2][1])*(q[0]-r[-2][0])<=0: r.pop()
            r.append(q)
        return r
    return np.array(h(p)[:-1]+h(p[::-1])[:-1]) if len(p)>2 else np.array(p)
def toca(H,r):
    Q=[tuple(x) for x in H]
    for k,v,s in((0,r[0]+1,1),(0,r[1]-1,-1),(1,r[2]+1,1),(1,r[3]-1,-1)):
        R=[]
        for i in range(len(Q)):
            a,b=Q[i-1],Q[i]; da,db=s*(a[k]-v),s*(b[k]-v)
            if (da>=0)!=(db>=0): t=da/(da-db); R.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
            if db>=0: R.append(b)
        Q=R
        if not Q: return False
    return True
def datos():
    C=[(n,'/'.join(p[1:]),q) for n,p,q,_ in pickle.load(open(S+'/v3/t.pkl','rb'))]; P=[(n,q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+'/pte/p.pkl','rb'))]
    rd=[(n,hull(q[:,[2,1]])) for n,p,q in C if p.startswith('10.06 - Redler')]; rd=[x for x in rd if len(x[1])>2]
    br={}
    for n,a,b in P:
        if b[2]<-7700 or a[2]>9750: continue
        for l in(1,-1):
            z=sorted((l*a[0],l*b[0])); k=(round(z[0]),round(z[1]),round(a[1]-DY),round(b[1]-DY))
            if z[1]>-100 and z[0]<2500 and k[3]>-1500: br[k]=n[-28:]
    return rd,br
def uno(g):
    rd,br=datos(); c,s=math.cos(math.radians(g)),math.sin(math.radians(g)); R=np.array([[k[0],k[1],k[2],k[3]] for k in br],float); N=list(br.values()); out=set(); punta=9e9
    for n,H in rd:
        d=H-[PZ,PY]; K=np.c_[d[:,0]*c-d[:,1]*s+PZ,d[:,0]*s+d[:,1]*c+PY]; punta=min(punta,K[:,1].min()); a,b=K.min(0),K.max(0)
        for i in np.nonzero((R[:,1]>a[0]+1)&(R[:,0]<b[0]-1)&(R[:,3]>a[1]+1)&(R[:,2]<b[1]-1))[0]:
            if toca(K,R[i]): out.add((n[:34],N[i]))
    return g,punta,sorted(out)[:3],len(out)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as X: r=list(X.map(uno,[x for x in range(-20,21,2)]))
    b=[x for x in r if x[0]==0][0][1]
    for g,p,o,n in r: print('giro %+d grados | punto mas bajo del redler %+.0f mm | %s'%(g,p-b,'libre' if not n else '%d pares: %s'%(n,o)))
