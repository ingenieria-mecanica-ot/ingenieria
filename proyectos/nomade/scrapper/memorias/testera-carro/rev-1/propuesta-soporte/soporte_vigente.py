import sys; sys.path.insert(0,'/tmp/rv')
from sol import *
h=float(sys.argv[1]); M=modelo(12.7,'supl',h=h,ytop=85.,hoy=True); C=M['C']; LL=[0,1,3,4]
TN,TP,W,D0,DH=c.TN*1e3,c.TP*1e3,nt.W*1e3,c.D0,c.DH
h3=max((z['H']/z['nu'],z['nu'],z['lc']) for z in c.n.F if z['mot'] and z['nu'] not in (1.5,1.33)); print('H III serv',h3)
ce=M['S'][0][1]; x,y=ce.T[:2]; r=np.hypot(x,y); der=np.where(y>-100,1e9,170+(y+100)/80*70-x)
Z=dict(pie=(y>-174)&(y<-168)&(x>-166)&(der>8),nominal95=(y>-98)&(y<-90)&(r>118),borde=(y>-82)&(y<-77)&(abs(x)>100))
def caso(tag,fW,fT,g,H,rango=False):
    P=[];o=[0]*6
    for k,s,sd,sh,sz in itertools.product((1.,3.),(1,-1),(1,-1),(1,-1),(1,-1)):
        e=c.ext(fW*W,s*fT); d=g*(sd*D0+sh*DH) if not rango else sh*2*DH; e=e.copy(); e[2]-=sz*H
        q=np.linalg.solve(C[np.ix_(LL,LL)]+k*CEf[np.ix_(LL,LL)],(C@e)[LL]-d); p=e.copy(); p[LL]-=q; P.append(p)
        Q=np.r_[q[0],q[1],sz*H,q[2],q[3]]
        for i,zz in enumerate((c.ZR,t.Z1)): o[i]=max(o[i],np.hypot(Q[3]-(t.ZK-zz)*Q[1],Q[4]+(t.ZK-zz)*Q[0])/1e6)
        o[2]=max(o[2],np.hypot(q[0],q[1])/1e3); o[3]=max(o[3],abs((C@p)[2]))
    P=np.array(P).T; L=tens(M,P); n,_,A,a,b=L[0]; f=pr if rango else vm; s=np.maximum(f(a+b),f(a-b)); hh=L[1]; sh_=np.maximum(f(hh[3]+hh[4]),f(hh[3]-hh[4]))[(hh[1][:,2]>M['zf']+15)&(hh[1][:,2]<905)]
    B=np.array([M['bul'](P[:,i]) for i in range(P.shape[1])])
    print(f'{tag:28}',{k_:round(float(s[m].max())) for k_,m in Z.items()},'horiz',round(float(sh_.max())),'| Mrod %.2f Mboca %.2f Frad %.1f dz %.2f'%tuple(o[:4]),'| lado: Mx %.2f N %.1f V %.1f'%(abs(B[...,3]).max()/1e6,abs(B[...,2]).max()/1e3,np.hypot(B[...,0],B[...,1]).max()/1e3),flush=True)
caso('II servicio, H 0',1.,TN,1.,0.); caso('II servicio, H 7.9',1.,TN,1.,7900.); caso('II x1.33, H 7.9',1.33,1.33*TN,1.33,1.33*7900)
caso('III x1.2 patina, H 0',1.2,1.2*TP,1.2,0.); caso('III x1.2 patina, H III',1.2,1.2*TP,1.2,1.2*h3[0]*1e3)
caso('I servicio',1.,TN,1.,1950.); caso('I rango',0.,2*TN,0.,3900.,True); caso('II rango (control)',0.,2*TN,0.,15800.,True)
