"""Empalme del riel HEB 120 en la unión central (x = 0): envolvente de V, M y N con la rueda del carro como carga móvil.

Mismo modelo que resist_datos.py (D-44): S = S_RISA − S_loc(ruedas en su lugar) + S_loc(ruedas corridas Δ), con la rueda
corrida sólo hasta mitad de camino a la posición RISA vecina (estado global y rueda coherentes). Riel continuo entre las
columnas de x = ±63, como en RISA V19 (el empalme real lo verifica el hilo de Nudos, unión U4).
M = Mz global en x = 0 [kN·m]; V = dM/dX entre x = −10 y x = +10 [kN]; N = axil, compresión + [kN]. Valores con ν
(LC 8–68 de RISA). Para fatiga: caso I ÷ 1,5 (máximo y mínimo del ciclo). Salida: empalme_riel.json."""
import os, sys, json, numpy as np
from pathlib import Path
AQUI = Path(__file__).resolve().parent
src = open(AQUI / 'resist_datos.py').read().split('# 1) todas')[0]
exec(compile(src, 'resist_datos.py', 'exec'))
def full(k, zr, lc, X, side):
    m, t, sx = g['ubicar'](zr, X); w, ld, _ = fuerzas(k, m, lc)
    S = C[k].at(m, lc, t, w, side * sx, ld); Mg = -sx * (C[k].R[m].T @ S[3:])
    return np.r_[S[0], S[1], S[2], S[3], Mg[1], Mg[2]]
XS = {}
for k in POS:
    for zr_, rr_ in ruedas(k, 8).items():
        for L, x, _, _ in rr_: XS.setdefault((L, cp(k)), set()).add(round(x, 1))
def vent(L, x, c):
    xs = sorted(XS[(L, c)]); i = int(np.argmin([abs(v - x) for v in xs]))
    a = (xs[i - 1] + xs[i]) / 2 if i > 0 else RANGO[L][0]; b = (xs[i] + xs[i + 1]) / 2 if i < len(xs) - 1 else RANGO[L][1]
    return a, b
xs = np.array([-10.0, 0.0, 10.0]); ix = [jx(v) for v in xs]
env = {}; fat = {}
for zr in (750, -750):
    for k in POS:
        F = {lc: np.array([full(k, zr, lc, x, 1) for x in xs]) for lc in LCS}
        for lc in LCS:
            rr = ruedas(k, lc)[zr]; c = caso(lc)
            lo = max(vent(L, x, cp(k))[0] - x for L, x, _, _ in rr); hi = min(vent(L, x, cp(k))[1] - x for L, x, _, _ in rr)
            D = np.unique(np.r_[np.arange(lo, hi + 0.1, 10.0), 0.0]); D = D[(D >= lo - 0.1) & (D <= hi + 0.1)]
            l0 = sum(Fy * interp_cols(MZ, np.array([x]))[ix, 0] for _, x, Fy, _ in rr)
            lD = sum(Fy * interp_cols(MZ, x + D)[ix] for _, x, Fy, _ in rr)               # [3, nD]
            Mz = F[lc][:, 5:6] - SG[1] * l0[:, None] + SG[1] * lD
            V = (Mz[2] - Mz[0]) / 20.0 * 1e3; M = Mz[1]; N = np.full_like(M, F[lc][1, 0])
            ruedaX = [[float(x + d) for _, x, _, _ in rr] for d in D]
            for q, arr in (('V', V), ('M', M)):
                for sg in (1, -1):
                    i = int(np.argmax(sg * arr)); key = f"{q}{'max' if sg > 0 else 'min'}"
                    d = env.setdefault(c, {}).get(key)
                    if d is None or sg * arr[i] > sg * d[q]:
                        env[c][key] = dict(V=float(V[i]), M=float(M[i]), N=float(N[i]), corrida=k, lc=lc, riel=zr, ruedas_x=ruedaX[i])
            for q, arr in (('Nmax', N), ('Nmin', -N)):
                i = 0; d = env[c].get(q)
                if d is None or arr[i] > (d['N'] if q == 'Nmax' else -d['N']):
                    env[c][q] = dict(V=float(V[i]), M=float(M[i]), N=float(N[i]), corrida=k, lc=lc, riel=zr, ruedas_x=ruedaX[int(np.argmin(abs(D)))])
            if c == 'I':
                f = fat.setdefault(zr, dict(V=[np.inf, -np.inf], M=[np.inf, -np.inf], N=[np.inf, -np.inf]))
                for q, arr in (('V', V / 1.5), ('M', M / 1.5), ('N', N / 1.5)):
                    f[q] = [min(f[q][0], float(arr.min())), max(f[q][1], float(arr.max()))]
    print('riel', zr, flush=True)
out = dict(nota=__doc__, unidades='kN, kN·m; con ν salvo fatiga', envolvente=env, fatiga_casoI_sin_nu={str(z): v for z, v in fat.items()})
json.dump(out, open(AQUI / 'empalme_riel.json', 'w'), indent=1)
for c, d in env.items():
    for key, v in d.items(): print(c, key, round(v['V'], 1), round(v['M'], 2), round(v['N'], 1), v['corrida'], v['lc'], v['riel'], [round(x) for x in v['ruedas_x']])
print('fatiga', fat)
