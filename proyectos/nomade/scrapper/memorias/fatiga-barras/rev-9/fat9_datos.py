"""Fatiga de barras del puente, Rev. 9 (ISO 5049-1 §7). Diferencia con la Rev. 8: los esfuerzos se reconstruyen por
equilibrio en todo punto de cada barra física (recon.py), incluidos los nudos intermedios (rueda del carro, montantes,
cruces), y en el riel HEB se suman los detalles soldados a mitad de barra medidos en el STEP (chapas de cierre R-ALA,
rigidizadores R-AL) y la envolvente de los topes del riel del carro (cada 25 mm). Clase C (tabla 21), caso I / 1,5."""
import rutas, sys, json, numpy as np
from v19lib import PUENTE, MEM, POS, cp, prop, SEC, IX, NOMBRE
from recon import Corrida
CV = json.load(open(rutas.AQUI / 'curvas_iso5049_t20_t21.json')); KG = np.array(CV['kappa'])
sD = lambda s, K, k: np.interp(k, KG, np.array(CV[f'C_{s}_{K}']))
C = {k: Corrida(k) for k in POS}
c0 = C[POS[0]]
# detalles a mitad de barra en el riel HEB, |x| global RISA [mm], medidos en el STEP desde el nudo vecino (cad/README, D-37)
RALA = [13, 313, 1863, 2363, 3913, 4413, 5963, 6463, 8013, 8513, 10063, 10363, 10663]   # extremos de chapas de cierre: 441 K4
RAL = [263, 10710]                                                                     # rigidizadores fuera de nudo: 333 K3
def puntos(m):
    """abscisas locales a evaluar y su detalle."""
    L = c0.L[m]; heb = MEM[m]['set'] == '1_Larguero HEB120'
    pts = {0.0: 'ext', L: 'ext'}
    fijos = set.intersection(*[{round(xk, 1) for xk, _ in k.interior(m)} for k in C.values()])   # nudos de la estructura (en las 14 corridas)
    for k in C.values():
        for xk, n in k.interior(m): pts.setdefault(round(xk, 1), 'nudo' if round(xk, 1) in fijos else 'rueda')
    if heb:
        a = c0.NOD[MEM[m]['I']][0]; u = c0.R[m][0][0]
        for x in np.arange(0, L, 25.0): pts.setdefault(round(x, 1), 'tope')
        for X in RALA + RAL:
            for sg in (1, -1):
                t = (sg * X - a) / u
                if -0.5 <= t <= L + 0.5: pts[round(min(max(t, 0), L), 1)] = 'RALA' if X in RALA else 'RAL'
    return pts
def esq(S, p):
    N, My, Mz = S[..., 0] * 1e3, S[..., 4] * 1e6, S[..., 5] * 1e6
    return np.stack([(-N / p['A'] + a * My / p['Sy'] + b * Mz / p['Sz']) / 1.5 for a in (1, -1) for b in (1, -1)], -1)
FIT = {}
def fuerzas(k, m, lc):
    key = (k, m, lc)
    if key not in FIT:
        w, ld, err = C[k].fit(m, lc, SEC[k][IX[m], lc - 8].astype(float)) if C[k].interior(m) else (np.zeros(3), [], 0.0)
        if not C[k].interior(m):
            st = np.linspace(0, C[k].L[m], 5); b = np.array([C[k].at(m, lc, x, np.zeros(3), 1, []) for x in st]); R = SEC[k][IX[m], lc - 8].astype(float)
            w = np.array([np.sum(st * (b - R)[:, i]) / np.sum(st * st) for i in range(3)]); err = np.abs(np.array([C[k].at(m, lc, x, w, 1, []) for x in st]) - R).max()
        st = np.linspace(0, C[k].L[m], 5); R = SEC[k][IX[m], lc - 8].astype(float)
        c0_, c1_ = (np.array([C[k].at(m, lc, x, w, sd, ld) for x in st]) for sd in (-1, 1))
        b = np.where(np.abs(c0_ - R) <= np.abs(c1_ - R), c0_, c1_)
        errMPa = float(np.abs(esq(b, prop(m)) - esq(R, prop(m))).max() * 1.5)   # sin ν, en las 4 esquinas
        FIT[key] = (w, ld, err, errMPa)
    return FIT[key][:3]
res = []; errmax = 0; ERRG = {}
for m in PUENTE:
    p = prop(m); pts = puntos(m)
    xs = sorted(pts)
    for side in (-1, 1):
        # S[pos, lc, x, 6]
        S = np.zeros((len(POS), 10, len(xs), 6))
        for i, k in enumerate(POS):
            for lc in range(8, 18):
                w, ld, err = fuerzas(k, m, lc); errmax = max(errmax, err); g_ = MEM[m]['set']; ERRG[g_] = max(ERRG.get(g_, 0), FIT[(k, m, lc)][3])
                S[i, lc - 8] = [C[k].at(m, lc, x, w, side, ld) for x in xs]
        sig = esq(S, p)                                # [pos, lc, x, 4]
        for c in (27.5, 40.0):
            ii = [i for i, k in enumerate(POS) if cp(k) == c]
            v = sig[ii].reshape(len(ii) * 10, len(xs), 4)
            vmax, vmin = v.max(0), v.min(0)
            sm = np.where(np.abs(vmax) >= np.abs(vmin), vmax, vmin); so = np.where(sm == vmax, vmin, vmax)
            kap = np.where(np.abs(sm) > 1e-6, so / np.where(np.abs(sm) > 1e-6, sm, 1), 1.0)
            for j, x in enumerate(xs):
                K = 'K4' if pts[x] == 'RALA' else 'K3'
                for e in range(4):
                    s = 't' if sm[j, e] > 0 else 'c'
                    U = abs(sm[j, e]) / sD(s, K, kap[j, e])
                    U4 = abs(sm[j, e]) / sD(s, 'K4', kap[j, e])
                    res.append((m, MEM[m]['set'], round(x, 1), pts[x], side, c, e, float(sm[j, e]), float(kap[j, e]), float(U), float(U4), K))
# ---- resumen para la memoria
import collections
G = collections.OrderedDict(); D = {}
for r in res:
    m, st, x, tipo, side, c, e, sm, kap, U, U4, K = r
    g = G.setdefault(st, dict(U=0, K4=0, ends=set(), ends4=set(), best=None))
    if U > g['U']: g['U'] = U; g['best'] = r
    g['K4'] = max(g['K4'], U4); g['ends'].add((m, x))
    if U4 > 1: g['ends4'].add((m, x))
    if st == '1_Larguero HEB120':
        dd = D.setdefault(tipo, dict(U=0, best=None))
        if U > dd['U']: dd['U'] = U; dd['best'] = r
out = dict(errmax=float(errmax), grupos={s: dict(U=g['U'], K4=g['K4'], n=len(g['ends']), nK4=len(g['ends4']), best=g['best']) for s, g in G.items()},
           heb=D, n_puntos=len(res), n_distintos=len({(r[0], r[2]) for r in res}), err_MPa=ERRG)
json.dump(out, open(rutas.AQUI / 'fat9_datos.json', 'w'), indent=1, default=float)
print('error máximo de la reconstrucción contra las estaciones [kN; kN·m]:', round(errmax, 2)); print('error en tensión por grupo [MPa]:', {NOMBRE[g]: round(v, 2) for g, v in ERRG.items()})
for s, g in sorted(out['grupos'].items(), key=lambda kv: -kv[1]['U']): print(f"{NOMBRE[s]:34s} U={g['U']:.3f} K4={g['K4']:.2f} n={g['n']} nK4={g['nK4']} {g['best'][0]} x={g['best'][2]} {g['best'][3]}")
for t, dd in D.items(): print('HEB', t, round(dd['U'], 3), dd['best'][:9])
