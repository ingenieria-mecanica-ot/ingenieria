"""Dónde queda libre una cara de chapa una vez armado el carro: mapa de altura de los vecinos sobre la cara, en coordenadas de la pieza."""
from scipy import ndimage as ndi
PASO=.002
def tris(y):
    L=[]
    for b in (y.GetBodies2(0) or ()):
        for F in como('IBody2',b).GetFaces():
            t=como('IFace2',F).GetTessTriangles(True)
            if t: L.append(np.array(t,float).reshape(-1,3,3))
    return np.concatenate(L) if L else np.zeros((0,3,3))
def TR(y): a=np.array(y.Transform2.ArrayData); return a[:9].reshape(3,3),a[9:12]
def muestras(T):
    out=[]
    for t in T:
        n=int(min(400,max(1,np.ceil(max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[2]-t[1]))/PASO*1.3)))); i,j=np.meshgrid(range(n+1),range(n+1)); k=i+j<=n; u,v=i[k]/n,j[k]/n; out.append(t[0]+u[:,None]*(t[1]-t[0])+v[:,None]*(t[2]-t[0]))
    return np.concatenate(out) if out else np.zeros((0,3))
def mapas(K,pat,cache):
    """Por cada pieza que coincide con pat: {(eje,lado): (origen, máscara propia, altura libre mínima entre todas las instancias)}"""
    ys=[y for y in (como("IComponent2",z_) for z_ in como("IAssemblyDoc",K).GetComponents(False)) if y.GetSuppression2() and y.GetBodies2(0) and y.GetBox(False,False)]; r={}
    for y in [q for q in ys if re.search(pat,q.Name2)]:
        R,t=TR(y); T=tris(y); mn,mx=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); eje=int(np.argmin(mx-mn)); ej=[i for i in range(3) if i!=eje]; b=np.array(y.GetBox(False,False)); V=[]
        for z in ys:
            c=z.GetBox(False,False)
            if z.Name2==y.Name2 or any(c[i]>b[i+3]+.15 or c[i+3]<b[i]-.15 for i in range(3)): continue
            if z.Name2 not in cache: cache[z.Name2]=tris(z)
            Rz,tz=TR(z); W=cache[z.Name2]@Rz+tz; W=(W-t)@R.T
            k=np.all([(W[:,:,i].min(1)<mx[i]+(.15 if i==eje else 0))&(W[:,:,i].max(1)>mn[i]-(.15 if i==eje else 0)) for i in range(3)],axis=0); V.append(W[k])
        P=muestras(np.concatenate(V)) if V else np.zeros((0,3)); sh=tuple(int(np.ceil((mx[i]-mn[i])/PASO))+1 for i in ej)
        def idx(Q): I=((Q[:,ej]-mn[ej])/PASO).round().astype(int); k=np.all((I>=0)&(I<sh),axis=1); return I[k],k
        for lado in (1,-1):
            z0=mx[eje] if lado>0 else mn[eje]; pl=T[np.all(abs(T[:,:,eje]-z0)<1e-6,axis=1)]; m=np.zeros(sh,bool); I,_=idx(muestras(pl)); m[I[:,0],I[:,1]]=True
            H=np.full(sh,.15); al=(P[:,eje]-z0)*lado; q=al>-1e-5; I,k=idx(P[q]); np.minimum.at(H,(I[:,0],I[:,1]),al[q][k])
            o=r.get((y.Name2.rsplit('-',1)[0],eje,lado)); H=ndi.minimum_filter(H,3); r[(y.Name2.rsplit('-',1)[0],eje,lado)]=(mn,mx,m if o is None else m&o[2],H if o is None else np.minimum(H,o[3]))
    return r
def lugares(m,H,mn,mx,eje,w,h,libre=.004):
    """Mejor rectángulo w×h (más libre): primero la mayor altura libre, después lo más cerca del centro. Devuelve ambos sentidos."""
    ej=[i for i in range(3) if i!=eje]; out=[]
    for a,(dx,dy) in enumerate(((w,h),(h,w))):
        s=[int(np.ceil((d+2*libre)/PASO))|1 for d in (dx,dy)]; ok=ndi.minimum_filter(m.astype(np.uint8),s,mode='constant',cval=0)>0; A=ndi.minimum_filter(H,[int(np.ceil(d/PASO))|1 for d in (dx,dy)]); 
        if not ok.any(): continue
        c=(np.array(m.shape)-1)/2; I=np.argwhere(ok); al=A[ok]; ds=np.hypot(*(I-c).T)*PASO; k=np.lexsort((ds,-np.minimum(al,.04).round(3)))[0]; q=[0]*3; q[ej[0]],q[ej[1]]=mn[ej]+I[k]*PASO; out.append((round(float(al[k])*1000,1),'xyz'[ej[a]],[round(v*1000,1) for v in q]))
    return out
