from sol import *
def curvatura(M):
    nm,T,t_,A,g_,TT,Bm,Bf,D,b,c_,Rm=M['DATA'][0]; X=M['N']; u=np.zeros(6*len(X)); u[2::6]=X[:,0]**2/2*1e-5; u[4::6]=-X[:,0]*1e-5  # w=x2/2, thy=-w,x
    ue=np.einsum('eij,ej->ei',TT,u[g_]); s=np.einsum('ab,ebi,ei->ea',D*t_/2,Bf,ue); return abs(s[:,0]).min(),abs(s[:,0]).max(),E/(1-nu**2)*t_/2*1e-5
def pandeo(M,p,zfijo):
    KG=[];I=[];J=[]; n6=len(M['N'])*6
    for (nm,T,t_,A,g_,TT,Bm,Bf,D,b,c_,Rm),S in zip(M['DATA'],M['S']):
        s=np.einsum('eak,k->ea',S[4],p); G=np.stack([b,c_],1); sg=np.stack([np.stack([s[:,0],s[:,2]],1),np.stack([s[:,2],s[:,1]],1)],1); k=np.einsum('eai,eab,ebj,e->eij',G,sg,G,A*t_)
        for d in range(3): 
            gi=T*6+d; I.append(np.repeat(gi,3,1).ravel()); J.append(np.tile(gi,(1,3)).ravel()); KG.append(k.ravel())
    KG=sp.csr_matrix((np.concatenate(KG),(np.concatenate(I),np.concatenate(J))),shape=(n6,n6)); Kr=M['Kr'].copy(); Kg=(M['Tm'].T@KG@M['Tm']).tocsc(); nl=M['nl']
    if zfijo: pz=sp.csc_matrix(([1e8],([nl+2],[nl+2])),shape=Kr.shape); Kr=Kr+pz
    mu=sl.eigsh(-Kg,k=2,M=Kr,which='LA',return_eigenvectors=False,Minv=sl.splu(Kr.tocsc()) and sl.LinearOperator(Kr.shape,sl.splu(Kr.tocsc()).solve)); return 1/mu.max()
def modos(M,k):
    m=.1085; cg=np.array([-nt.XG,0,1.6]); # t; inercia de caja 350x350x250 supuesta
    I0=m/12*np.diag([350**2+250**2]*2+[350**2*2]); X=c._X(cg); Mm=np.block([[m*np.eye(3),-m*X],[m*X,I0-m*X@X]]); Ks=np.linalg.inv(M['C']); L=[0,1,3,4]
    Kt=Ks.copy(); Kt[np.ix_(L,L)]+=np.linalg.inv(k*CEf[np.ix_(L,L)]); from scipy.linalg import eigh
    return np.sqrt(eigh(Kt,Mm,eigvals_only=True))/2/np.pi
def holgura(M):
    X=M['N']; ca=abs(X[:,2]-M['zf'])<.01; z=ca&(X[:,1]>-92)&(X[:,1]<-80); o=0
    for nm,k,e,d in casos():
        if nm=='III 1.2 + dz.5':
            q,p=res(M['C'],k,e,d); o=max(o,abs((M['U'][2::6]@p)[z]).max())
    return o
if __name__=='__main__':
    A=modelo(6.35,'supl'); print('curvatura constante min/max/exacto',curvatura(A))
    p=np.array([1e3,2e3,3e3,1e5,2e5,3e5]); b=A['bul'](p); print('equilibrio fuerzas',b[:,:3].sum(0))
    print('corrimiento en z de la cara junto al fondo',holgura(A)); print('modos k1',modos(A,1.).round(1),'k3',modos(A,3.).round(1))
    P=[res(A['C'],k,e,d)[1] for nm,k,e,d in casos() if nm=='III 1.2 + dz.5']
    print('pandeo: factor critico z libre',min(pandeo(A,x,0) for x in P[::3]),'z fijo',min(pandeo(A,x,1) for x in P[::3]))
    sin=c.ext(1.2*nt.W*1e3,1.2*c.TP*1e3); print('sin ayuda del eje, par y peso enteros en el soporte'); 
    for s_ in (1,-1):
        p=c.ext(1.2*nt.W*1e3,s_*1.2*c.TP*1e3); r=[(n,round(float(np.maximum(vm(a+b),vm(a-b))[(zonas(ce)['tiras'] if n=='cara' else ce[:,2]>1e9)].max(initial=0)))) for n,ce,_,a,b in tens(A,p[:,None])]; print(r,A['bul'](p).round(0)[:,:3].tolist(),pandeo(A,p,0))
    del A
    corre(modelo(6.35,'supl',h=3.5),'malla fina'); corre(modelo(6.35,'bulon'),'solo en la cabeza del bulon'); corre(modelo(12.7,'supl',hoy=True),'HOY 12.7 con 4 M16')
