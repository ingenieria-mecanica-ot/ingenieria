"""Tension elastica en la punta mas cargada de cada cordon recto: fuerza y momento, metodo de lineas, contra 216 MPa. Todas las combinaciones de RISA V23.
Uso, desde esta carpeta: python momento_cordon.py <red.json> <secciones.json> <carpeta con V23_*.pkl>"""
import json,numpy as np,pickle,glob,sys
sys.path.insert(0,'../../memorias/puente/lib')
import nudo as ND, base; ND.ALMA=ND.AXIL=()
r=json.load(open(sys.argv[1])); S=json.load(open(sys.argv[2])); O=r['orden']; RR=np.array(r['R'])
D=json.load(open('../../idea/cad/NS-10a.json')); print({k:round(np.linalg.norm(v['centro']),1) for k,v in S.items()})
Q=[];tag=[];mr=0
dirs={'RIEL_C':(0,0,1),'RIEL_L':(0,0,-1),'COL':(0,-1,0),'TRANS':(-1,0,0),'PRATT':(0,-.689,-.725),'CRUZV':(-.604,-.797,0),'CRUZH':(-.59,0,-.807)}
for f in sorted(glob.glob(sys.argv[3]+'/V23_*.pkl')):
    d=pickle.load(open(f,'rb'))
    for n,p in d['N'].items():
        if abs(abs(p[0])-63)>1 or abs(p[1]-2200)>1 or abs(abs(p[2])-750)>1: continue
        sx,sz=np.sign(p[0]),np.sign(p[2]); mapF=lambda v:np.array([sz*v[2],v[1],-sx*v[0]]); s=sx*sz     # det de [[0,0,sz],[0,1,0],[-sx,0,0]] = sx*sz
        for lc in d['LC']:
            if not base.caso(lc): continue
            q=np.zeros(42);lib=0
            for b in ND.barras_en(d,n):
                _,F,M=ND.extremo(d,lc,b); F=mapF(F)*1e3; M=s*mapF(M)*1e6
                g='RUEDA' if b['set'].startswith('RIGID') else max(dirs,key=lambda k:np.dot(dirs[k],mapF(b['dir'])))
                if g=='RIEL_L': lib=np.r_[F,M]; continue
                a=6*O.index(g); q[a:a+3]=F; q[a+3:a+6]=M-np.cross(S[g]['centro'],F)
            e=RR@q-lib; mr=max(mr,abs(e[:3]).max()/abs(lib[:3]).max()); Q.append(q); tag.append((f[20:-4],n,lc))
Q=np.array(Q); print(len(Q),'reaccion F err',mr); t=.7071*6; W={}
# cordones rectos: (centro, eje de largo, L)
T=3.175
for z,q in((1,'a'),(-1,'b')):
    W[f'w_G5_rala1_{q}']=((-66.35,z*T,-90.75),2,80.5); W[f'w_G5_rala2_{q}']=((-66.35,z*T,-170.75),2,37.5); W[f'w_G5_trans_{q}']=((-116.35,z*T,-40),0,79)
    W[f'w_G1_trans_{q}']=((-99.35,-40,z*T),0,49); W[f'w_G1_col_{q}']=((-40,-109,z*T),1,81); W[f'w_G9_riel_{q}']=((z*T,-60,-130.75),2,160.5); W[f'w_G9_col_{q}']=((z*T,-137.25,-40),1,133.5); W[f'w_RP_rala_{q}']=((-60,0,-200),1,82)
def maxs(F,s): return
for k,v in r['IF'].items():
    w,pz=k.split('>'); 
    if w in W and pz not in('G5','G1','G9','RP'):
        c,ax,L=W[w]; X=np.array(v)@Q.T; F=X[:3]; M=X[3:]-np.cross(np.array(c),F.T).T; o=[i for i in range(3) if i!=ax]
        sm=np.linalg.norm(F,axis=0)/(t*L)/216; best=0
        for sg in(1,-1):
            P=F/(t*L)+0; e=np.zeros(3); e[ax]=sg*L/2; P=P+np.cross(M.T*np.array([i!=ax for i in range(3)]),e).T/(t*L**3/12); best=np.maximum(best,np.linalg.norm(P,axis=0)/216)
        i=best.argmax(); print(f'{k:20s} media {sm.max():.3f}  pico elastico {best[i]:.3f}',tag[i])
    if k in('w_COL_riel>RIEL','w_TRANS_RALA>RALA'):
        X=np.array(v)@Q.T;F=X[:3]; col='COL' in k; c=np.array([0,-63.,0]) if col else np.array([-69.35,0,0]); M=X[3:]-np.cross(c,F.T).T; ax=1 if col else 0; o=[i for i in range(3) if i!=ax]
        A=t*298; I=t*298*43**2*2/3*.95; J=2*I; best=0
        for a in(43,-43):
            for b in(43,-43):
                e=np.zeros(3); e[o[0]]=a;e[o[1]]=b; m1=M*np.array([[i!=ax] for i in range(3)]); m2=M*np.array([[i==ax] for i in range(3)])
                P=F/A+np.cross(m1.T,e).T/I+np.cross(m2.T,e).T/J; best=np.maximum(best,np.linalg.norm(P,axis=0)/216)
        i=best.argmax(); print(f'{k:20s} media {(np.linalg.norm(F,axis=0)/A/216).max():.3f}  pico elastico {best[i]:.3f}',tag[i])
