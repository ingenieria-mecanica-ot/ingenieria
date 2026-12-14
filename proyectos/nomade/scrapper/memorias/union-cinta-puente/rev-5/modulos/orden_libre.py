# Orden libre de módulos (Fede 14/12: se intercambian libremente; cinta plana sobre el puente).
# Criterios: empalme a >= 325 del eje del apoyo; bulón con >= 6 mm libres a la diagonal
# (radio cabeza/arandela 18,5); corrimiento del bulón a lo largo de la cinta <= 60 (suplemento 80 dentro del asiento 200).
import json, itertools
R = json.load(open('diagR01.json'))
BASE = {'6': (10, 6000), '3': (6010, 3000), '2': (12010, 2000)}
def rangos(x0, L):
    return [(c[0] - x0, c[1] - x0) for r in R for c in r[7:] if c and x0 - 5 <= c[0] and c[1] <= x0 + L + 5]
CR = {k: rangos(*v) for k, v in BASE.items()}
LEN = {'6': 6000, '3': 3000, '2': 2000}
APOYOS = [-8319, -6269, -4219, -2169, -119, 119, 2169, 4219, 6269, 8319, 10369]
import os
Z0, RW, LIB, SMAX = -9086, 18.5, float(os.environ.get("LIB", 6)), int(os.environ.get("SMAX", 60))
def corr(segs, za):
    for s in range(0, SMAX + 1):
        for zb in (za + s, za - s):
            if min(0 if lo <= zb <= hi else min(abs(zb - lo), abs(zb - hi)) for lo, hi in segs) - RW >= LIB:
                return s
    return None
res = []
for orden in set(itertools.permutations('6332222')):
    for flips in itertools.product((0, 1), repeat=7):
        x, segs, juntas = 0, [], []
        for m, f in zip(orden, flips):
            L = LEN[m]
            for a, b in CR[m]:
                a2, b2 = (L - b, L - a) if f else (a, b)
                segs.append((Z0 + x + a2, Z0 + x + b2))
            x += L; juntas.append(Z0 + x)
        juntas = juntas[:-1]
        mj = min(abs(j - za) for j in juntas for za in APOYOS) - 325
        if mj < 0: continue
        cs = [corr(segs, za) if za != 10369 else max(corr(segs, za - 60) or 0, 0) for za in APOYOS]
        if None in cs: continue
        res.append((max(cs), sum(1 for c in cs if c), mj, ''.join(orden), flips, cs))
res.sort(key=lambda t: (t[0], t[1], -t[2]))
print('órdenes válidos', len(res))
seen = set()
for r in res:
    if r[3] in seen: continue
    seen.add(r[3]); print('corr máx', r[0], 'apoyos a correr', r[1], 'margen empalme', r[2], '-'.join(r[3]), 'girados', r[4], r[5])
    if len(seen) == 6: break
# Sin correr bulones (Fede 14/12): cuántos apoyos quedan con la diagonal sobre el bulón
def libre(segs, zb): return min(0 if lo <= zb <= hi else min(abs(zb - lo), abs(zb - hi)) for lo, hi in segs) - RW
tot = []
for orden in set(itertools.permutations('6332222')):
    for flips in itertools.product((0, 1), repeat=7):
        x, segs, juntas = 0, [], []
        for m, f in zip(orden, flips):
            L = LEN[m]
            for a, b in CR[m]:
                a2, b2 = (L - b, L - a) if f else (a, b)
                segs.append((Z0 + x + a2, Z0 + x + b2))
            x += L; juntas.append(Z0 + x)
        mj = min(abs(j - za) for j in juntas[:-1] for za in APOYOS) - 325
        if mj < 0: continue
        ls = [min(libre(segs, za - 60), libre(segs, za + 60)) if za == 10369 else libre(segs, za) for za in APOYOS]
        tot.append((sum(l < LIB for l in ls), -min(ls), ''.join(orden), flips, [round(l) for l in ls]))
tot.sort()
print('--- sin correr: apoyos con diagonal a menos de', LIB, 'mm de la cabeza')
for t in tot[:5]: print(t[0], '-'.join(t[2]), t[3], t[4])
