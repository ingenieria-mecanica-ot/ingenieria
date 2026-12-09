"""Fatiga de barras (ISO 5049-1 §7) con RISA V19. Criterio de la memoria de fatiga Rev. 7 (§3.3):
A barrida del carro -> clase B (tabla 20) con κ del ciclo completo; P entrada a la pila -> clase C (tabla 21) con
κ_P = 1 - Δσ_P/|σmax|, Δσ_P = rango entre combinaciones del caso I con el carro quieto (mayor de las 7 posiciones).
U = max(U_A, U_P). Referencia: U_C (ciclo completo en clase C). Cada contrapeso es una configuración física: el
ciclo se arma por contrapeso y se informa el peor. Cargas LC 8–17 / 1,5 (caso I sin ν, §7.1)."""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/risa')
from v19lib import *

CV = json.load(open('/home/claude/memorias_v19/02_fatiga/curvas_iso5049_t20_t21.json'))
KG = np.array(CV['kappa'])
def sD(cl, s, K, k):
    return np.interp(k, KG, np.array(CV[f'{cl}_{s}_{K}']))

def esquinas(S, p):
    """S[..., 6] -> tensiones en 4 esquinas [MPa], tracción +; sin ν."""
    N, My, Mz = S[..., 0] * 1e3, S[..., 4] * 1e6, S[..., 5] * 1e6
    out = []
    for sy in (1, -1):
        for sz in (1, -1):
            out.append((-N / p['A'] + sy * My / p['Sy'] + sz * Mz / p['Sz']) / 1.5)
    return np.stack(out, -1)       # [..., 4]

res = {}
for m in PUENTE + CARRO:
    p = prop(m); best = None
    ests = range(5) if MEM[m]['set'] == '1_Larguero HEB120' else (0, 4)   # riel: topes soldados cada 500 mm -> todas las estaciones
    for est in ests:
        for c in (27.5, 40.0):
            ps = [q for q in POS if cp(q) == c]
            st = np.stack([esquinas(SEC[q][IX[m], 0:10, est].astype(float), p) for q in ps])  # [pos, lc, esq]
            for e in range(4):
                v = st[:, :, e]
                vmax, vmin = v.max(), v.min()
                sm = vmax if abs(vmax) >= abs(vmin) else vmin
                so = vmin if sm == vmax else vmax
                if abs(sm) < 1e-6: continue
                kA = so / sm
                dP = (v.max(1) - v.min(1)).max()
                kP = max(-1.0, 1 - dP / abs(sm))
                s = 't' if sm > 0 else 'c'
                r = {}
                for K in ('K3', 'K4'):
                    r[K] = dict(UA=abs(sm) / sD('B', s, K, kA), UP=abs(sm) / sD('C', s, K, kP), UC=abs(sm) / sD('C', s, K, kA))
                    r[K]['U'] = max(r[K]['UA'], r[K]['UP'])
                i, j = np.unravel_index(np.abs(v - sm).argmin(), v.shape)
                rec = dict(barra=m, ext=('I' if est == 0 else 'J' if est == 4 else f'e{est+1}'), cp=c, esq=e, smax=float(sm), sotro=float(so), kA=float(kA), dP=float(dP), kP=float(kP),
                           pos=ps[i], lc=int(j + 8), nodo=MEM[m]['I' if est == 0 else 'J'], **{K: {q: float(w) for q, w in r[K].items()} for K in r})
                if best is None or rec['K3']['UC'] > best['K3']['UC']:
                    best = rec
                res.setdefault('todos', []).append((m, rec['ext'], c, e, rec['K3']['UC'], rec['K4']['UC'], rec['K3']['U']))
    res.setdefault('barras', {})[m] = best
grp = {}
for m, b in res['barras'].items():
    s = MEM[m]['set']
    g = grp.setdefault(s, dict(n=0, nK4=0, K3=None, K4=0, UC3=0, UAP=0))
    g['n'] += 2
    g['K4'] = max(g['K4'], max(t[5] for t in res['todos'] if t[0] == m))
    g['UAP'] = max(g['UAP'], max(t[6] for t in res['todos'] if t[0] == m))
    g['UC3'] = max(g['UC3'], max(t[4] for t in res['todos'] if t[0] == m))
    if g['K3'] is None or b['K3']['UC'] > g['K3']['K3']['UC']:
        g['K3'] = b
for s in grp:
    ms = [m for m in res['barras'] if MEM[m]['set'] == s]
    ends = {(t[0], t[1]): max(u[5] for u in res['todos'] if u[0] == t[0] and u[1] == t[1]) for t in res['todos'] if t[0] in ms}
    grp[s]['nK4'] = sum(1 for v in ends.values() if v > 1)
res['grupos'] = grp
del res['todos']
json.dump(res, open('/home/claude/memorias_v19/02_fatiga/fat_datos.json', 'w'), default=float)
for s, g in sorted(grp.items(), key=lambda x: -x[1]['UC3']):
    b = g['K3']
    print(f"{NOMBRE[s]:32s} n={g['n']:3d} C-K3={g['UC3']:.2f} K4C={g['K4']:.2f} nK4={g['nK4']} BC-K3={g['UAP']:.2f} {b['barra']}{b['ext']} σ={b['smax']:.1f} κ={b['kA']:.2f}")
    continue
    print(f"{NOMBRE[s]:32s} n={g['n']:3d} K3 U={b['K3']['U']:.2f} (A {b['K3']['UA']:.2f} P {b['K3']['UP']:.2f}) UC3={g['UC3']:.2f} K4={g['K4']:.2f} nK4>1={g['nK4']} {b['barra']}{b['ext']} σ={b['smax']:.1f} κ={b['kA']:.2f} κP={b['kP']:.2f} cp{b['cp']}")
