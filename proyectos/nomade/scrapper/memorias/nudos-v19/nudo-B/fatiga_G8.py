"""Control del ciclo de fatiga del riel HEB 120 en el extremo libre de G8 (nudo B), V19.

Caso I (LC 8-17) dividido una vez por nu_I = 1,5 (ISO 5049-1 §7.1: cargas del caso I).
Sección a 211 mm del nudo (25 de media columna + 186 de G8, STEP), ala inferior
(y = -60 mm). Mz varía con dMz/dx = -Vy entre el nudo y la siguiente carga
(convención de sección de RISA verificada en barras sin cargas intermedias).
Ciclo: máximo y mínimo entre las 7 posiciones y las 10 LC, por contrapeso (como la Rev. 7).
kappa = sigma_min / sigma_max, con sigma_max la de mayor valor absoluto (§7.2.2).
"""
import numpy as np, pickle, collections
from cargas_nudo import nodes, mem, runs
A, S, Sz, x = 3400.0, 144000.0, 52900.0, 0.211   # mm², mm³ (catálogo, como la Rev. 7), m
Bn = [n for n, p in nodes.items() if abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1
      and round(abs(p[0])) in (2113, 4163, 6213, 8263)]
heb = [(m, 'I' if v['I'] == n else 'J', n) for n in Bn for m, v in mem.items()
       if 'HEB' in v['set'] and n in (v['I'], v['J'])]
cyc = collections.defaultdict(list)       # (barra, extremo, contrapeso, fibra) -> sigmas
for pos, f in runs().items():
    R = pickle.load(open(f, 'rb')); cp = pos.rsplit('_', 1)[1]
    for m, e, n in heb:
        for lc in range(8, 18):
            N, Vy, Vz, T, My, Mz = R[(lc, m, e)]
            Mx = Mz - Vy * x if e == 'I' else Mz + Vy * x
            Myx = My + Vz * x if e == 'I' else My - Vz * x       # flexión lateral (signo de dMy/dx sin efecto: se toman ±)
            for fib in (+1, -1):
                base = -N * 1e3 / A + fib * Mx * 1e6 / S
                cyc[(m, e, n, cp, fib, 'centro')].append(base / 1.5)          # pie de G8: centro del ala
                for lat in (+1, -1):
                    cyc[(m, e, n, cp, fib, 'punta%+d' % lat)].append((base + lat * Myx * 1e6 / Sz) / 1.5)
out = []
for k, s in cyc.items():
    s = np.array(s); smax = s[np.argmax(abs(s))]; smin = s[np.argmin(abs(s))] if False else (s.min() if smax > 0 else s.max())
    out.append((abs(smax), smax, smin / smax, k))
out.sort(reverse=True)
for loc in ('centro', 'punta'):
    for fib in (+1, -1):
        a, smax, kap, k = [o for o in out if o[3][5].startswith(loc) and o[3][4] == fib][0]
        print(loc, 'fibra', fib, k[:4], f'sigma_max={smax:.1f} MPa  kappa={kap:.2f}')

# Uso en clase C, K4, compresión: curva de la Rev. 7 (tabla 21) interpolada en kappa
KAP = [-1, 0, 0.2, 0.4, 0.6, 0.8]; SD = [29.0, 53.6, 66.8, 86.2, 113.1, 160.0]
for loc in ('centro', 'punta'):
    a, smax, kap, k = [o for o in out if o[3][5].startswith(loc)][0]
    sd = np.interp(kap, KAP, SD)
    print(f'{loc}: sigma_D={sd:.1f} MPa  U={a / sd:.3f}')
