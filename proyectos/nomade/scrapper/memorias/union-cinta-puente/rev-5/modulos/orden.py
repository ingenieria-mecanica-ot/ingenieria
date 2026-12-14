# Fuente: /mnt/project-files/FLB - REV L - CT Movil R01.STEP (13 dic 2026). Uso: python3 diagx.py STEP diagR01.json; python3 orden.py
import json, itertools
R = json.load(open('diagR01.json'))
# módulos reales (inicio en x del STEP de la cinta, largo)
M = {'6T': (0, 6010), '3a': (6010, 3000), '3b': (9010, 3000), '2a': (12010, 2000), '2b': (14010, 2000),
     '2Q': (16010, 2000), '2M': (18010, 2000)}
def rangos(m):
    x0, L = M[m]; out = []
    for r in R:
        for c in r[7:]:
            if c and x0 - 5 <= c[0] and c[1] <= x0 + L + 5: out.append((c[0] - x0, c[1] - x0))
    return out
CR = {m: rangos(m) for m in M}
APOYOS = [-8319, -6269, -4219, -2169, -119, 119, 2169, 4219, 6269, 8319, 10369]
Z0, ZF, RW = -9086, 10914, 18.5      # inicio cinta en el puente; radio cabeza/arandela
def evalua(orden, girado):
    pos, x = [], 0
    for m in orden: pos.append((m, x)); x += M[m][1]
    Ltot = x
    juntas = [p[1] for p in pos[1:]]
    tr = lambda xl: (Z0 + xl) if not girado else (Z0 + Ltot - xl)
    res = []
    for za in APOYOS:
        bul = [za - 60, za + 60] if za == 10369 else [za]
        dj = min(abs(tr(j) - za) for j in juntas)
        dd = 1e9
        for m, x in pos:
            for a, b in CR[m]:
                lo, hi = sorted((tr(x + a), tr(x + b)))
                for zb in bul:
                    dd = min(dd, 0 if lo <= zb <= hi else min(abs(zb - lo), abs(zb - hi)))
        res.append((za, round(dj), round(dd - RW)))
    return Ltot, res
for g in (False, True):
    L, res = evalua(['6T', '3a', '3b', '2a', '2b', '2Q', '2M'], g)
    print('STEP real', 'girado' if g else 'directo', L)
    for r in res: print('  apoyo', r[0], 'empalme a', r[1], '(pide >=325)  libre diag', r[2])
# permutando el medio (6T y 2M fijos en los extremos)
best = []
for mid in set(itertools.permutations(['3a', '3b', '2a', '2b', '2Q'])):
    o = ['6T'] + list(mid) + ['2M']
    for g in (False, True):
        L, res = evalua(o, g)
        best.append((min(r[1] - 325 for r in res), min(r[2] for r in res), [m[0] for m in o], g))
best.sort(key=lambda t: (t[0] >= 0, t[1]), reverse=True)
uniq = []
for b in best:
    k = (tuple(b[2]), b[3])
    if k not in [(tuple(u[2]), u[3]) for u in uniq]: uniq.append(b)
for b in uniq[:8]: print('margen empalme', b[0], 'libre diag min', b[1], '-'.join(b[2]), 'girado' if b[3] else 'directo')
print('--- con empalmes libres (margen >= 0), ordenado por diagonal')
ok = [b for b in uniq if b[0] >= 0]; ok.sort(key=lambda t: -t[1])
for b in ok[:10]: print(b[0], b[1], '-'.join(b[2]), 'girado' if b[3] else 'directo')
print('n ok', len(ok), 'de', len(uniq))
for o, g in [(['6T','2a','2b','2Q','3a','3b','2M'], False)]:
    L, res = evalua(o, g); print('detalle', '-'.join(o)); [print('  ', r) for r in res]
print('--- corrimiento mínimo del bulón a lo largo de la cinta para 6 mm libres (orden 6-2-2-2-3-3-2 directo)')
o=['6T','2a','2b','2Q','3a','3b','2M']; pos=[];x=0
for m in o: pos.append((m,x)); x+=M[m][1]
segs=sorted((Z0+x+a, Z0+x+b) for m,x in pos for a,b in CR[m])
for za in APOYOS[:-1]:
    best=None
    for s in range(0,101):
        for sg in (1,-1):
            zb=za+sg*s
            d=min(0 if lo<=zb<=hi else min(abs(zb-lo),abs(zb-hi)) for lo,hi in segs)-RW
            if d>=6 and best is None: best=sg*s
    print('  apoyo',za,'corrimiento',best)
# subida por el quiebre: fondo del bastidor
for r in R: pass
