"""Control del número único: en todo punto de barra (esquina x sección) con rango total > 18 MPa, ciclos equivalentes (carro + pasadas) contra 1,05e5."""
import sys, json, numpy as np
exec(open(__file__.replace('todas.py','conteo.py')).read().split("out=[]")[0])
mx=[];c=0
for m,(i,j,s) in D[0]['M'].items():
    sec=next((B.SEC[q] for k,q in SEC if s.startswith('1_') and k in s),None)
    if sec is None or any(m not in d['S'] or d['M'][m][2]!=s for d in D): continue
    T=sig(m,EXC+CARRO+MARCHA,sec); RT=T.max((1,2))-T.min((1,2)); PL=T[:,:,[0,1,2,3,4,5,8,9]]; RB=PL.max(2)-PL.min(2)
    for e,st in zip(*np.where(RT>18)):
        rng=T[e,:,:,st].max(0)-T[e,:,:,st].min(0); lc=int(rng.argmax()); y=T[e,:,lc,st]; R=rng[lc]
        nA=sum(cc*(a/R)**3 for a,cc in rf([float(a) for a in np.interp(hist,XR,y)]))*f
        eq=nA*(R/RT[e,st])**3*1+(np.interp(xp,XR,RB[e,:,st])**3).sum()*f/RT[e,st]**3; c+=1
        eq2=nA+(np.interp(xp,XR,RB[e,:,st])**3).sum()*f/RT[e,st]**3
        mx.append((eq2,m,s,float(RT[e,st]),float(RB[e,:,st].max()),nA))
mx.sort(reverse=True); print(v,'puntos',c,'>1,05e5:',sum(x[0]>1.05e5 for x in mx),'>5,2e4:',sum(x[0]>5.2e4 for x in mx))
for x in mx[:6]: print('%.3g %s %s RT %.0f RB %.0f nA %.2g'%x)
q=[x for x in mx if x[3]>31]; print('RT>31 máx: %.3g %s, solo carro %.3g'%(*q[0][:2],max(x[5] for x in q)))
no=[x for x in mx if x[0]>1.05e5 and x[4]<=.25*x[3]]; print('puntos > 1,05e5 que la regla 0,25 no atrapa:',len(no),no[:3]); assert not no
