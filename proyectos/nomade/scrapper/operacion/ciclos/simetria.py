"""Rango con posiciones propias y espejadas (D-127). RISA V22 lleva la rueda hasta la columna izquierda (-10,313) pero a la derecha solo hasta +8,263.
Para cada punto: máximo y mínimo sobre las 7 posiciones de la barra y las 7 de su simétrica (x -> -x). El sentido de la barra y el signo de los momentos
se eligen comparando las posiciones que sí tienen espejo (0 y ±1,313 m); la diferencia que queda es la asimetría real del modelo.
Uso: simetria.py <V22_x>"""
import sys, json, itertools
from collections import Counter
sys.argv=[sys.argv[0],sys.argv[1],__file__.replace('simetria.py','traza_3000t.json')]
exec(open(__file__.replace('simetria.py','conteo.py')).read().split("out=[]")[0])
N=D[0]['N']; LCS=EXC+CARRO+MARCHA
def k(m,s=1):
    i,j,q=D[0]['M'][m]; return q,frozenset((round(s*N[n][0]/5),round(N[n][1]/5),round(N[n][2]/5)) for n in(i,j))
B1={m:next((B.SEC[q] for kk,q in SEC if s.startswith('1_') and kk in s),None) for m,(i,j,s) in D[0]['M'].items()}
B1={m:c for m,c in B1.items() if c is not None and all(m in d['S'] and d['M'][m][2]==D[0]['M'][m][2] for d in D)}
K={k(m):m for m in B1}; T={m:sig(m,LCS,c) for m,c in B1.items()}        # (esquina, posición, combinación, estación)
esp=[4,3,2]                                                            # índice espejo de las posiciones 2, 3, 4 (-1,313; 0; +1,313)
res={}
for m,t in T.items():
    p=K.get(k(m,-1)); own=t.max((1,2))-t.min((1,2)); u=own; asim=None; trac=t.max((1,2))
    if p and p!=m:
        q=T[p]; best=None
        # combinaciones laterales y de marcha cambian de signo con el espejo: se compara y se une sobre el máximo y el mínimo de cada posición
        for perm in ((0,1,2,3),(1,0,3,2),(2,3,0,1),(3,2,1,0)):
            for rev in (1,-1):
                w=q[list(perm)][:,:,:,::rev]
                e=max(abs(t[:,[2,3,4]].max(2)-w[:,esp].max(2)).max(),abs(t[:,[2,3,4]].min(2)-w[:,esp].min(2)).max())
                if best is None or e<best[0]: best=(e,w)
        asim,w=best; hi=np.maximum(t.max((1,2)),w.max((1,2))); lo=np.minimum(t.min((1,2)),w.min((1,2))); u=hi-lo; trac=hi
    res[m]=dict(s=D[0]['M'][m][2],propio=float(own.max()),union=float(u.max()),act=bool(((u>31)&(trac>0)).any()),asim=None if asim is None else float(asim))
json.dump(res,open(S/f'simetria_{v}.json','w'))
A=[r for r in res.values() if r['asim'] is not None]; a=np.array([r['asim'] for r in A])
print(v,len(res),'rango > 31: propio',sum(r['propio']>31 for r in res.values()),'unión',sum(r['union']>31 for r in res.values()),'con tracción',sum(r['act'] for r in res.values()),dict(Counter(r['s'][2:] for r in res.values() if r['act'])))
print(' máximo',max((round(r['union'],1),m) for m,r in res.items()),'| asimetría MPa: mediana %.1f, p90 %.1f, máx %.1f, barras > 5: %d'%(np.median(a),np.percentile(a,90),a.max(),(a>5).sum()))
print(' M372/M394',[{x:round(res[m][x],1) for x in('propio','union')} for m in('M372','M394')],'| barras con uso > 0,9 de E′ (107):',sum(r['union']>96 for r in res.values()))
