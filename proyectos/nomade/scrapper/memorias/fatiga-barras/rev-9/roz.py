"""Apoyos fijos de la cinta en el centro (M646 y M648, x = −63; decisión de Fede del 9/12, memoria unión cinta–puente
Rev. 3). RISA V19 los tiene en la punta (M306 y M308). Se corrige a mano, con un pórtico local poste + saliente:
  - base: la fuerza longitudinal X que RISA da en el fijo de la punta (caso I, con ν) se pasa al fijo del centro de su
    línea, ÷1,5. En la punta queda la de RISA (del lado seguro: ahí ahora es deslizante, Fx < 0,5 kN).
  - control: además, ±H del rozamiento de los 20 deslizantes de la línea (incluidos M306 y M308).
Rozamiento acumulado en el apoyo fijo de su línea.
RISA no lo tiene: los deslizantes llevan liberada la traslación longitudinal. Criterio de la memoria unión cinta–puente
Rev. 2: H = μ Σ (|Fv| + |Ft|) de los deslizantes de la línea, μ = 0,25 (ISO 5049-1 §3.2.5 a, decisión de Fede del 9/12: el rozamiento es carga adicional, caso II; en fatiga va solo como control), alternado (±H).
Se aplica ±H/1,5 (caso I sin ν) en X en el nudo superior del apoyo fijo y se reparte entre poste y saliente con un
pórtico local de dos barras empotradas en la base (elástico, secciones de proyecto). Salida: roz.json."""
import rutas, json, numpy as np
from v19lib import POS, cp, prop, MEM, NOD
from recon import Corrida
CV = json.load(open(rutas.AQUI / 'curvas_iso5049_t20_t21.json')); KG = np.array(CV['kappa'])
sD = lambda s, K, k: np.interp(k, KG, np.array(CV[f'C_{s}_{K}']))
E, G, MU = 200000.0, 77000.0, 0.25
C = {k: Corrida(k) for k in POS}; c0 = C[POS[0]]
posts = [m for m in MEM if MEM[m]['set'] == '1_Union Cinta Puente']; FIX = ['M646', 'M648']; VIEJO = {'M646': 'M306', 'M648': 'M308'}
sal = {MEM[m][e]: (m, e) for m in MEM if MEM[m]['set'] == '1_Saliente C50' for e in 'IJ' if any(MEM[p]['J'] == MEM[m][e] for p in posts)}
def Fap(k, p, lc):           # fuerza del apoyo (poste + saliente) sobre su nudo superior, global [kN]
    top = MEM[p]['J']; s, se = sal[top]
    return -(C[k].fjm(p, 'J', lc)[0] + C[k].fjm(s, se, lc)[0])
def H(k, lc, fx):            # [kN], con ν (caso I)
    z = NOD[MEM[fx]['J']][2]
    return sum(MU * (abs(Fap(k, p, lc)[1]) + abs(Fap(k, p, lc)[2])) for p in posts if p not in FIX and abs(NOD[MEM[p]['J']][2] - z) < 1)
def kel(m):                  # rigidez local 12×12 (N, mm) y transformación
    p = prop(m); R, L = c0.R[m], c0.L[m]; A = p['A']; I = p['Sy'] * p['b'] / 2; J = (p['b'] - p['t']) ** 3 * p['t']  # Bredt, tubo cuadrado de pared delgada
    k = np.zeros((12, 12))
    for i, j, v in [(0, 0, E * A / L), (6, 6, E * A / L), (0, 6, -E * A / L), (3, 3, G * J / L), (9, 9, G * J / L), (3, 9, -G * J / L)]:
        k[i, j] += v; k[j, i] += v if i != j else 0
    c1, c2, c3, c4 = 12 * E * I / L**3, 6 * E * I / L**2, 4 * E * I / L, 2 * E * I / L
    for d, r, sg in ((1, 5, 1), (2, 4, -1)):
        for i, j, v in [(d, d, c1), (d, r, sg * c2), (d, d + 6, -c1), (d, r + 6, sg * c2), (r, r, c3), (r, d + 6, -sg * c2), (r, r + 6, c4),
                        (d + 6, d + 6, c1), (d + 6, r + 6, -sg * c2), (r + 6, r + 6, c3)]:
            k[i, j] += v; k[j, i] += v if i != j else 0
    T = np.kron(np.eye(4), R)
    return T.T @ k @ T, T, k
assert abs(max(abs(Fap(k, p, lc)[1]) for k in POS for p in posts if p not in ('M306', 'M308') for lc in range(8, 18)) - 9.876) < 0.01   # = cargas_apoyos.json (deslizantes de V19)
out = {}
for fx in FIX:
    s, se = sal[MEM[fx]['J']]; mems = [(fx, 'J'), (s, se)]
    K = np.zeros((6, 6)); parts = []
    for m, e in mems:
        kg, T, kl = kel(m); o = 6 if e == 'J' else 0; K += kg[o:o + 6, o:o + 6]; parts.append((m, T, kl, o))
    d = np.linalg.solve(K, np.array([1.0, 0, 0, 0, 0, 0]))          # 1 N en X global
    Hs = {(k, lc): H(k, lc, fx) / 1.5 for k in POS for lc in range(8, 18)}
    Xs = {(k, lc): Fap(k, VIEJO[fx], lc)[0] / 1.5 for k in POS for lc in range(8, 18)}   # X del fijo de la punta en RISA, sin ν
    out[fx] = dict(Hmax=max(Hs.values()), Xmax=max(abs(v) for v in Xs.values()), barras={})
    for m, T, kl, o in parts:
        u = np.zeros(12); u[o:o + 6] = d; f = kl @ (T @ u); p = prop(m)   # fuerzas de extremo por N de H
        for ei, e in enumerate('IJ'):
            fr = f[6 * ei:6 * ei + 6]
            for c in (27.5, 40.0):
                for conH in (False, True):
                    vals = []
                    for k in [q for q in POS if cp(q) == c]:
                        for lc in range(8, 18):
                            Sr = C[k].E[(lc, m, e)]; N, My, Mz = Sr[0] * 1e3, Sr[4] * 1e6, Sr[5] * 1e6; h = Hs[(k, lc)] * 1e3 * conH
                            x = Xs[(k, lc)] * 1e3
                            for sh in ((1, -1) if conH else (1,)):
                                vals.append([(-N / p['A'] + a * My / p['Sy'] + b * Mz / p['Sz']) / 1.5
                                             + (x + sh * h) * (-fr[0] / p['A'] + a * fr[4] / p['Sy'] + b * fr[5] / p['Sz'])
                                             for a in (1, -1) for b in (1, -1)])
                    v = np.array(vals); best = dict(U=0)
                    for q in range(4):
                        w = v[:, q]; sm = w.max() if abs(w.max()) >= abs(w.min()) else w.min(); so = w.min() if sm == w.max() else w.max()
                        U = abs(sm) / sD('t' if sm > 0 else 'c', 'K3', so / sm)
                        if U > best['U']: best = dict(U=float(U), smax=float(sm), kappa=float(so / sm))
                    key = f"{m} {e}"; r = out[fx]['barras'].setdefault(key, dict(sinH=dict(U=0), conH=dict(U=0)))
                    tag = 'conH' if conH else 'sinH'
                    if best['U'] > r[tag]['U']: r[tag] = dict(best, cp=c)
            out[fx]['barras'][f"{m} {e}"]['M_por_kN'] = [float(fr[4]) / 1e3, float(fr[5]) / 1e3]   # N·mm por N = kN·mm por kN -> kN·m por kN /1000
json.dump(out, open(rutas.AQUI / 'roz.json', 'w'), indent=1)
for fx, v in out.items():
    print(fx, 'H máx sin ν =', round(v['Hmax'], 1), 'kN; X de RISA pasado al centro, máx sin ν =', round(v['Xmax'], 2), 'kN')
    for k, r in v['barras'].items(): print('  ', k, 'sin H', round(r['sinH']['U'], 2), 'con H', round(r['conH']['U'], 2), round(r['conH']['smax'], 1), round(r['conH']['kappa'], 2))
