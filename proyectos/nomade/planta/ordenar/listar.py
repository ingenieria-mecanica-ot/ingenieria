import sys,collections
from arbol_step import Step
from rearmar_sistema import limpio
sys.stdout.reconfigure(encoding='utf-8'); S=Step(sys.argv[1]); n=collections.Counter()
def baja(p):
    for h,_ in S.hijos[p]:
        if S.pieza(h): n[limpio(S.nombre(h))]+=1
        else: baja(h)
[baja(r) for r in S.raices]
d=collections.Counter(limpio(S.nombre(p)) for p in S.reps if S.pieza(p))
print('## piezas',len(n)); [print(k,'|',v,'|',d[k]) for k,v in sorted(n.items())]
print('## ensambles'); vis={}
for p in S.hijos: vis.setdefault(limpio(S.nombre(p)),[]).append(p)
for k,v in vis.items(): print(k,'|',len(v),'|',dict(collections.Counter(limpio(S.nombre(h))[:34] for h,_ in S.hijos[v[0]])))
print('## raíz',[limpio(S.nombre(r)) for r in S.raices])
