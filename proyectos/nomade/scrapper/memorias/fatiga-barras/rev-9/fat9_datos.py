"""Fatiga de barras del puente, Rev. 9 (ISO 5049-1 §7), con D-46 y normas §6.8: solo los esfuerzos de RISA V19 tal
como salen del reporte, en las 5 estaciones de cada barra física (0, L/4, L/2, 3L/4, L). Sin reconstrucciones ni
modelos propios. Clase C (tabla 21), caso I (LC 8–17) ÷ 1,5. En el riel HEB, las estaciones interiores llevan el caso
344 (K3) de los topes (pares cada 500 mm, S-034); los extremos, 347 (K3). Los detalles a mitad de barra que no caen en
una estación (extremos de chapas de cierre R-ALA, 441 K4; rigidizadores R-AL, 333 K3) quedan pendientes: hace falta
el reporte de RISA en esas secciones. Salida: fat9_datos.json."""
import rutas, json, collections, numpy as np
from v19lib import PUENTE, MEM, POS, cp, prop, SEC, IX, NOMBRE, NOD
CV = json.load(open(rutas.AQUI / 'curvas_iso5049_t20_t21.json')); KG = np.array(CV['kappa'])
sD = lambda s, K, k: np.interp(k, KG, np.array(CV[f'C_{s}_{K}']))
RALA = [13, 313, 1863, 2363, 3913, 4413, 5963, 6463, 8013, 8513, 10063, 10363, 10663]   # |X| de los extremos de R-ALA (STEP, D-37)
RAL = [263, 10710]
def esq(S, p):
    N, My, Mz = S[..., 0] * 1e3, S[..., 4] * 1e6, S[..., 5] * 1e6
    return np.stack([(-N / p['A'] + a * My / p['Sy'] + b * Mz / p['Sz']) / 1.5 for a in (1, -1) for b in (1, -1)], -1)
def L_X(m):
    a, b = np.array(NOD[MEM[m]['I']]), np.array(NOD[MEM[m]['J']]); return float(np.linalg.norm(b - a)), a, b
res = []; coinc = []
for m in PUENTE:
    p = prop(m); heb = MEM[m]['set'] == '1_Larguero HEB120'; L, a, b = L_X(m)
    Xst = [float(a[0] + (b[0] - a[0]) * f) for f in (0, .25, .5, .75, 1)]
    tipo = ['ext', 'tope' if heb else 'est', 'tope' if heb else 'est', 'tope' if heb else 'est', 'ext']
    if heb:
        for j, X in enumerate(Xst):
            if any(abs(abs(X) - r) < 1.0 for r in RALA): tipo[j] = 'RALA'; coinc.append((m, X))
    S = np.array([[SEC[k][IX[m], lc - 8].astype(float) for lc in range(8, 18)] for k in POS])   # [pos, lc, 5, 6]
    sig = esq(S, p)
    for c in (27.5, 40.0):
        ii = [i for i, k in enumerate(POS) if cp(k) == c]
        v = sig[ii].reshape(len(ii) * 10, 5, 4); vmax, vmin = v.max(0), v.min(0)
        sm = np.where(np.abs(vmax) >= np.abs(vmin), vmax, vmin); so = np.where(sm == vmax, vmin, vmax)
        kap = np.where(np.abs(sm) > 1e-6, so / np.where(np.abs(sm) > 1e-6, sm, 1), 1.0)
        for j in range(5):
            if not heb and tipo[j] == 'est': continue        # barras comunes: soldaduras en los extremos
            K = 'K4' if tipo[j] == 'RALA' else 'K3'
            for e in range(4):
                s = 't' if sm[j, e] > 0 else 'c'
                res.append((m, MEM[m]['set'], j, round(Xst[j], 1), tipo[j], c, e, float(sm[j, e]), float(kap[j, e]),
                            float(abs(sm[j, e]) / sD(s, K, kap[j, e])), float(abs(sm[j, e]) / sD(s, 'K4', kap[j, e])), K))
G = collections.OrderedDict(); D = {}
for r in res:
    st, U, U4 = r[1], r[9], r[10]
    g = G.setdefault(st, dict(U=0, K4=0, n=set(), best=None))
    if U > g['U']: g['U'] = U; g['best'] = r
    g['K4'] = max(g['K4'], U4); g['n'].add((r[0], r[2]))
    if st == '1_Larguero HEB120':
        dd = D.setdefault(r[4], dict(U=0, best=None))
        if U > dd['U']: dd['U'] = U; dd['best'] = r
out = dict(grupos={s: dict(U=g['U'], K4=g['K4'], n=len(g['n']), best=g['best']) for s, g in G.items()}, heb=D,
           rala_en_estacion=coinc, rala_pendientes=sorted({s * r for r in RALA for s in (1, -1)} - {round(abs(X)) * (1 if X > 0 else -1) for _, X in coinc}))
json.dump(out, open(rutas.AQUI / 'fat9_datos.json', 'w'), indent=1, default=float)
for s, g in sorted(out['grupos'].items(), key=lambda kv: -kv[1]['U']): print(f"{NOMBRE[s]:34s} U={g['U']:.3f} K4={g['K4']:.2f} n={g['n']} {g['best'][0]} est={g['best'][2]} X={g['best'][3]} {g['best'][4]}")
for t, dd in D.items(): print('HEB', t, round(dd['U'], 3), dd['best'][:9])
print('R-ALA en una estación:', coinc)
