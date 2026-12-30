"""Control: soporte como laminas (DKT + CST). Ejes locales a (X0,0,0). mm, N."""
from g import *
import numpy as np, itertools
from scipy.spatial import Delaunay
import scipy.sparse as sp, scipy.sparse.linalg as sl
E,nu=200e3,.3
def tri(P,keep):
    T=Delaunay(P).simplices; c_=P[T].mean(1); a=P[T]; _d1,_d2=a[:,1]-a[:,0],a[:,2]-a[:,0]; A=_d1[:,0]*_d2[:,1]-_d1[:,1]*_d2[:,0]; ok=keep(c_)&(abs(A)>.05); return T[ok]
def modelo(tf,modo,h=5.,th=12.7,hn=30.,ybol=85.,yb0=60.,ytop=110.,hoy=False,SW=170.,verb=0,zf0=None,taper=True,hs=None):
    zf=(ZGF:=t.ZG if hoy else 842.15)+tf/2; ym=-180-th/2; yb=-180-th-hn; xL,xR=-170.,100.; xn=[xL+14.75,xR-14.75]; Rr=115.
    # cara: bordes que hay que respetar
    xs=np.unique(np.r_[np.arange(-SW,SW+.1,h),xn,xL,xR]); xs=xs[np.r_[True,np.diff(xs)>.8]] if 0 else xs
    ys_=np.unique(np.r_[np.arange(yb,ym,(ym-yb)/round((ym-yb)/h)),ym,-180+6.,np.arange(-170,ytop+.1,h),ytop])
    X,Y=np.meshgrid(xs,ys_); P=np.c_[X.ravel(),Y.ravel()]; r=np.hypot(*P.T); P=P[(r>Rr+.45*h)&((P[:,1]<=0)|(abs(P[:,0])>Rr+.45*h))]; _y=np.arange(h,ytop+.1,h); _y=np.unique(np.r_[_y,ytop]); P=np.r_[P,np.c_[_y*0+Rr,_y],np.c_[_y*0-Rr,_y]]
    a=np.linspace(0,2*np.pi,int(2*np.pi*Rr/h*1.25),endpoint=False); a=a[Rr*np.sin(a)<=.1] ; P=np.r_[P,np.c_[Rr*np.cos(a),Rr*np.sin(a)]]
    anc=lambda y:np.where(y>-100,-SW,np.where(y<-180,xL,xL))      # izquierda recta
    der=lambda y:np.where(y>-100,SW,np.where(y<-180,xR,SW+(y+100)/(-80)*(xR-SW))) if taper else np.full_like(y,SW)
    dentro=lambda q:(np.hypot(*q.T)>Rr-.3)&(q[:,0]<der(q[:,1])+.3)&~((abs(q[:,0])<Rr-.3)&(q[:,1]>0))
    P=P[dentro(P)|(np.hypot(*P.T)<Rr+.1)]; Tc=tri(P,dentro); N=[np.c_[P,np.full(len(P),zf)]]; EL=[(Tc,tf,'cara')]
    off=len(P)
    zs=np.unique(np.r_[np.linspace(zf,928.9-17,int(66/h)+1),np.arange(928.9-17,1121.5,h),1121.4])
    X,Z=np.meshgrid(np.unique(np.r_[xs[(xs>=xL)&(xs<=xR)]]),zs); Q=np.c_[X.ravel(),Z.ravel()]; Th=tri(Q,lambda q:q[:,0]<1e9); N.append(np.c_[Q[:,0],np.full(len(Q),ym),Q[:,1]]); EL.append((Th+off,th,'hor')); off+=len(Q)
    s=np.linspace(0,1,8)
    for x in xn:
        f=lambda z:np.where(z<943.9,yb,yb+(z-943.9)/(1121.4-943.9)*(hn-15))
        W=np.array([(ym+(f(z)-ym)*k,z) for z in zs for k in np.linspace(0,1,round((ym-yb)/h)+1)]); lo=np.array([(k,j) for j in range(len(zs)) for k in range(round((ym-yb)/h)+1)]); m=round((ym-yb)/h)+1
        T=[]; 
        for j in range(len(zs)-1):
            for k in range(m-1): i=j*m+k; T+=[(i,i+1,i+m),(i+1,i+m+1,i+m)]
        N.append(np.c_[np.full(len(W),x),W]); EL.append((np.array(T)+off,9.5,'nerv')); off+=len(W)
    N=np.vstack(N)
    key=np.round(N,2); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); N=N[ix]; EL=[(inv[T],t_,n_) for T,t_,n_ in EL]
    nn=len(N); I,J,V=[],[],[]; DATA=[]
    for T,t_,nm in EL:
        a=N[T]; e1=a[:,1]-a[:,0]; e1/=np.linalg.norm(e1,axis=1)[:,None]; n3=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); A=np.linalg.norm(n3,axis=1)/2; n3/=2*A[:,None]
        ref={'cara':(1.,0,0),'hor':(1.,0,0),'nerv':(0,0,1.)}[nm]; e1=np.tile(ref,(len(T),1)); e2=np.cross(n3,e1); Rm=np.stack([e1,e2,n3],1); m=len(T)
        xy=np.einsum('eij,enj->eni',Rm,a-a[:,:1])[:,:,:2]; x,y=xy[...,0],xy[...,1]
        b=np.stack([y[:,1]-y[:,2],y[:,2]-y[:,0],y[:,0]-y[:,1]],1)/(2*A[:,None]); c_=np.stack([x[:,2]-x[:,1],x[:,0]-x[:,2],x[:,1]-x[:,0]],1)/(2*A[:,None])
        Bm=np.zeros((m,3,18))
        for i in range(3): Bm[:,0,6*i]=b[:,i]; Bm[:,1,6*i+1]=c_[:,i]; Bm[:,2,6*i]=c_[:,i]; Bm[:,2,6*i+1]=b[:,i]
        D=E/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]]); K=np.einsum('eai,ab,ebj,e->eij',Bm,D,Bm,A*t_)
        # H: beta (bx,by) en 6 nodos -> gdl
        H=np.zeros((m,6,2,18))
        for i in range(3): H[:,i,0,6*i+4]=1; H[:,i,1,6*i+3]=-1
        for k,(i,j) in enumerate(((0,1),(1,2),(2,0))):
            d=xy[:,j]-xy[:,i]; L=np.linalg.norm(d,axis=1); s_=d/L[:,None]; no=np.stack([-s_[:,1],s_[:,0]],1)
            bs=lambda q,v:np.einsum('ec,ecg->eg',v,H[:,q])
            Bs=-.25*(bs(i,s_)+bs(j,s_)); Bs[:,6*j+2]-=1.5/L; Bs[:,6*i+2]+=1.5/L; Bn=.5*(bs(i,no)+bs(j,no)); H[:,3+k]=np.einsum('ec,eg->ecg',s_,Bs)+np.einsum('ec,eg->ecg',no,Bn)
        Bf=[]
        for l in ((.5,.5,0),(0,.5,.5),(.5,0,.5),(1/3,1/3,1/3)):
            dN=[(4*l[i]-1)*np.stack([b[:,i],c_[:,i]],1) for i in range(3)]+[4*(l[i]*np.stack([b[:,j],c_[:,j]],1)+l[j]*np.stack([b[:,i],c_[:,i]],1)) for i,j in ((0,1),(1,2),(2,0))]
            B=np.zeros((m,3,18))
            for q in range(6): B[:,0]+=dN[q][:,:1]*H[:,q,0]; B[:,1]+=dN[q][:,1:]*H[:,q,1]; B[:,2]+=dN[q][:,1:]*H[:,q,0]+dN[q][:,:1]*H[:,q,1]
            Bf.append(B)
        for B in Bf[:3]: K+=np.einsum('eai,ab,ebj,e->eij',B,D*t_**3/12,B,A/3)
        kd=1e-3*E*t_*A
        for i in range(3):
            for j in range(3): K[:,6*i+5,6*j+5]+=kd*(1 if i==j else -.5)
        TT=np.zeros((m,18,18)); 
        for i in range(6): TT[:,3*i:3*i+3,3*i:3*i+3]=Rm
        K=np.einsum('eki,ekl,elj->eij',TT,K,TT); g_=(T[:,:,None]*6+np.arange(6)).reshape(m,18)
        I.append(np.repeat(g_,18,1).ravel()); J.append(np.tile(g_,(1,18)).ravel()); V.append(K.ravel()); DATA.append((nm,T,t_,A,g_,TT,Bm,Bf[3],D,b,c_,Rm))
    K=sp.csr_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(6*nn,6*nn))
    # patas rigidas atadas a RK; bulones empotrados
    RK=np.array([0,0,t.ZK]); pie=np.zeros(nn,bool)
    for px in (-110.,40.):
        for pz in t.PZ: pie|=(abs(N[:,1]-ym)<.01)&(np.hypot(N[:,0]-px,N[:,2]-pz)<17.6)
    ca=abs(N[:,2]-zf)<.01; fijo=np.zeros(nn,bool)
    for sx in (1,-1):
        for yb_ in ((55.,-55.) if hoy else (ybol,)):
            fijo|=ca&(np.hypot(N[:,0]-sx*140,N[:,1]-yb_)<14) if modo=='bulon' else ca&(abs(N[:,0]-sx*140)<25.5)&(N[:,1]>=(yb0 if not hoy else -77)-.1)&(N[:,1]<=(1e3 if not hoy else 77.1))
    lib=np.where(~pie&~fijo)[0]; mp=np.full(nn,-1); mp[lib]=np.arange(len(lib)); nl=len(lib)*6
    r,c1,v_=[],[],[]
    for i in lib:
        for d in range(6): r.append(6*i+d); c1.append(6*mp[i]+d); v_.append(1.)
    for i in np.where(pie)[0]:
        d=N[i]-RK; S=np.block([[np.eye(3),-c._X(d)],[np.zeros((3,3)),np.eye(3)]])
        for a_,b_ in zip(*np.nonzero(S)): r.append(6*i+a_); c1.append(nl+b_); v_.append(S[a_,b_])
    Tm=sp.csr_matrix((v_,(r,c1)),shape=(6*nn,nl+6)); Kr=(Tm.T@K@Tm).tocsc(); F=np.zeros((nl+6,6)); F[nl:]=np.eye(6); lu=sl.splu(Kr); u=lu.solve(F); C=u[nl:]; U=Tm@u
    S=[]
    for nm,T,t_,A,g_,TT,Bm,Bf,D,b,c_,Rm in DATA:
        ue=np.einsum('eij,ejk->eik',TT,U[g_]); sm=np.einsum('ab,ebi,eik->eak',D,Bm,ue); sf=np.einsum('ab,ebi,eik->eak',D*t_/2,Bf,ue); S.append((nm,N[T].mean(1),A,t_,sm,sf,Rm))
    Rf=np.array([ (K@U)[6*np.where(fijo&(np.sign(N[:,0])==s))[0][:,None]+np.arange(6)] for s in (1,-1)],dtype=object) if 0 else {s:(np.where(fijo&(np.sign(N[:,0])==s))[0]) for s in (1,-1)}
    KU=K@U
    def bul(p):
        o=[]
        for s,ii in Rf.items():
            f=(KU[(ii[:,None]*6+np.arange(6)).ravel()]@p).reshape(-1,6); X_=N[ii]-np.array([s*140,ybol if not hoy else 0,zf]); o.append(np.r_[f[:,:3].sum(0),(f[:,3:]+np.cross(X_,f[:,:3])).sum(0)])
        return np.array(o)
    return dict(C=(C+C.T)/2,S=S,bul=bul,N=N,U=U,K=K,Tm=Tm,Kr=Kr,DATA=DATA,nl=nl,zf=zf,u=u,err=abs(C-C.T).max()/abs(C).max())
L5=[0,1,2,3,4]; CEf=c.eje_()
def res(C,k,e,d,z=True):
    L=L5 if z else [0,1,3,4]; q=np.linalg.solve(C[np.ix_(L,L)]+k*CEf[np.ix_(L,L)],(C@e)[L]-d[L]); p=e.copy(); p[L]-=q; Q=np.zeros(5); Q[L]=q; return Q,p
f5=lambda v,dz:np.r_[v[:2],dz,v[2:]]
if __name__=='__main__':
    # autocontrol: voladizo -> flexibilidad de la chapa plana contra teoria se ve en comp.py
    M=modelo(6.35,'supl'); print(M['err'],len(M['N'])); print(np.array2string(M['C'],precision=3)); print('k z libre',1/M['C'][2,2]/1e3,'kN/mm')
