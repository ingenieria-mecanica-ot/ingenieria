"""Conteo de ciclos por barra: recorrido del simulador (traza) leído contra las 7 posiciones de RISA V22, caso I / 1,5.
A: el carro recorre el puente (flujo de lluvia de la traza). B: cada pasada (excavación entra y sale, inercias de marcha), carro quieto.
Interpolar entre las 7 posiciones se usa SOLO para contar; las tensiones son las informadas. Uso: conteo.py <V22_x> <traza.json>"""
import sys, json, numpy as np
from pathlib import Path
S=Path(__file__).resolve().parent; import os; sys.path[:0]=[os.environ.get('PUENTE_LIB',str(S.parents[1]/'memorias/puente/lib')),str(S)]   # lib: rama del PR 44 hasta que entre a main
import risa, base as B
from rf import rf
VIDA=48731.15*65; SEC=[('HEB120','HEB120'),('C120','120X120X6.35'),('C80','80X80X6.35'),('C50','50X50X4.75')]
v=sys.argv[1]; r=json.load(open(sys.argv[2])); f=VIDA/r['rec']; ev=r['ev']
XR=np.array([0,3650,7750,9063,10376,12426,16076])/16076
u=lambda x:(x+9.2475)/18.039
P=[a for a in ev if a[1]=='plunge']; xp=np.array([u(e[2]) for e in P]); hist=np.array([u(e[2]) for e in ev])
D=[risa.corrida(p,v) for p in risa.POS]
def sig(m,lcs,sec):
    F=np.stack([d['S'][m][[d['LC'].index(l) for l in lcs]] for d in D])
    N,My,Mz=F[...,0]*1e3,F[...,4]*1e6,F[...,5]*1e6
    return np.stack([-N/sec['A']+a*My/sec['Sy']+b*Mz/sec['Sz'] for a in(1,-1) for b in(1,-1)])/1.5   # (esq,pos,lc,est)
MARCHA=[16,17]; EXC=[8,9,10,11,12,13]; CARRO=[14,15]
out=[]
for m,(i,j,s) in D[0]['M'].items():
    sec=next((B.SEC[q] for k,q in SEC if s.startswith('1_') and k in s),None)
    if sec is None or any(m not in d['S'] or d['M'][m][2]!=s for d in D): continue
    T=sig(m,EXC+CARRO+MARCHA,sec)
    RT=(T.max((1,2))-T.min((1,2)))                         # rango total: todas las posiciones y estados del caso I
    PL=T[:,:,[0,1,2,3,4,5,8,9]]; RB=PL.max(2)-PL.min(2)    # rango de la pasada en cada posición
    # A: carro, por combinación (D-111), mayor rango entre las 7 posiciones
    RA=(T.max(1)-T.min(1)).max(1)
    q=np.unravel_index(np.argmax(RT),RT.shape); e,st=q
    lc=int(np.argmax((T[e,:,:,st].max(0)-T[e,:,:,st].min(0)))); y=T[e,:,lc,st]
    o=rf(list(np.interp(hist,XR,y))); R=y.max()-y.min()
    nA=sum(c*(a/R)**3 for a,c in o)*f; n50=sum(c for a,c in o if a>.5*R)*f
    rb=np.interp(xp,XR,RB[e,:,st]); nB3=(rb**3).sum()*f
    out.append(dict(m=m,s=s,RT=RT[e,st],RA=R,nA=nA,n50=n50,RB=RB[e,:,st].max(),RBmax=RB.max(),nB3=nB3,comp=bool(T[e,:,:,st].max()<=0),act=bool(((RT>31)&(T.max((1,2))>0)).any()),eq=nA+nB3/R**3))
json.dump([{k:(x if isinstance(x,(str,bool)) else float(x)) for k,x in d.items()} for d in out],open(S/f'resultado_{v}.json','w'))
print(v,len(out),'pasadas vida %.3g'%(len(P)*f))
for s in sorted({d['s'] for d in out}):
    L=[d for d in out if d['s']==s]; t=max(L,key=lambda d:d['RA']); b=max(L,key=lambda d:d['RBmax'])
    print(f"{s[:24]:24s} n={len(L):3d} RA {t['RA']:.0f} RT {t['RT']:.0f} RB {t['RB']:.0f} ({t['m']}) nA {t['nA']:.2g} n50 {t['n50']:.2g} | máx nA {max(d['nA'] for d in L):.2g} | RBmáx {b['RBmax']:.0f} ({b['m']})")
c=dict(E=(1.1,31),Ep=(.39,18),D=(2.2,48),C=(4.4,69))
for k,(cf,th) in c.items():
    K=cf*6900**3
    d1=[(x['RT']**3*5.2e4/K,x) for x in out]; dm=[((x['nA']*x['RT']**3+x['nB3'])/K,x) for x in out]
    a,b=max(d1,key=lambda t:t[0]),max(dm,key=lambda t:t[0])
    print(k,'D(5.2e4,RT)=%.2f %s'%(a[0],a[1]['m']),'D(traza A+B)=%.2f %s'%(b[0],b[1]['m']),'barras RB>FTH',sum(x['RBmax']>th for x in out))
    q=[(x['nA']*x['RT']**3+x['nB3'])/(x['RT']**3*5.2e4) for x in out if x['RT']>th]; print('   razón Miner/criterio en barras con RT>FTH: máx %.2f med %.2f n=%d >1: %d'%(max(q),np.median(q),len(q),sum(a>1 for a in q)) if q else '')
