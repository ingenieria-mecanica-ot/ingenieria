"""Riel HEB 120 en el extremo de cada tope (ISO t.18: 344 K3 propuesto / 442 K4 actual) con RISA V19, todas las estaciones.
Mismo motor y criterio A/P que la memoria de fatiga de barras Rev. 8. Complemento CIRSOC 301 Ap. 3 cat. E (Miner)."""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/risa'); sys.path.insert(0, '/home/claude/memorias_v19/02_fatiga')
from v19lib import *
import importlib.util
spec = importlib.util.spec_from_file_location('fd', '/home/claude/memorias_v19/02_fatiga/fat_datos.py')
CV = json.load(open('/home/claude/memorias_v19/02_fatiga/curvas_iso5049_t20_t21.json')); KG = np.array(CV['kappa'])
sD = lambda cl, s, K, k: np.interp(k, KG, np.array(CV[f'{cl}_{s}_{K}']))
riel = [m for m in PUENTE if MEM[m]['set'] == '1_Larguero HEB120']
p = HEB120
nA, nP, Cf = 3983, 99600, 11e8     # por locación (Rev. 7 §3.3); CIRSOC 301 Ap. 3 cat. E
best = {'K3': None, 'K4': None}; Dmax = (0, None); pts = []
for m in riel:
    for est in range(5):
        for c in (27.5, 40.0):
            ps = [q for q in POS if cp(q) == c]
            S = np.stack([SEC[q][IX[m], 0:10, est].astype(float) for q in ps])
            N, My, Mz = S[..., 0] * 1e3, S[..., 4] * 1e6, S[..., 5] * 1e6
            for sy in (1, -1):
                for sz in (1, -1):
                    v = (-N / p['A'] + sy * My / p['Sy'] + sz * Mz / p['Sz']) / 1.5
                    vmax, vmin = v.max(), v.min()
                    sm = vmax if abs(vmax) >= abs(vmin) else vmin; so = vmin if sm == vmax else vmax
                    kA = so / sm; dP = (v.max(1) - v.min(1)).max(); kP = max(-1, 1 - dP / abs(sm)); s = 't' if sm > 0 else 'c'
                    for K in ('K3', 'K4'):
                        UA, UP = abs(sm) / sD('B', s, K, kA), abs(sm) / sD('C', s, K, kP)
                        U = max(UA, UP)
                        if best[K] is None or U > best[K]['U']:
                            best[K] = dict(m=m, est=est + 1, cp=c, sm=float(sm), so=float(so), kA=float(kA), kP=float(kP), dP=float(dP), UA=float(UA), UP=float(UP), U=float(U))
                    D = 130 * (nA * (vmax - vmin) ** 3 + nP * dP ** 3) / (327 * Cf)
                    if D > Dmax[0]: Dmax = (float(D), m, est + 1, c, float(vmax - vmin), float(dP))
                    pts.append((m, est, c, float(max(abs(sm) / sD('B', s, 'K3', kA), abs(sm) / sD('C', s, 'K3', kP)))))
nK4 = len({(a, b) for a, b, c, u in [(t[0], t[1], t[2], 0) for t in pts]})
out = dict(best=best, D=Dmax, n=len(pts))
json.dump(out, open('topes_datos.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
