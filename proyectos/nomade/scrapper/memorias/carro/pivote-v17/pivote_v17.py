"""Pivote inferior con travesaño: verificación a resistencia (AISC 360-22) con la corrida RISA V17 Piston.
Esfuerzos: extremo I de RPD y RPI, 74 combinaciones, tal como salen del reporte (esfuerzos_v17.json: comb, barra, N, Vy, Vz, T, My, Mz).
Placas: EN1 15.88 F-24 en el CAD (se corre en F-24), EN2 19.05 F-36 sin nervios, perno Ø50 soldado a EN2. No incluye fatiga.
Uso: python3 pivote_v17.py"""
import sys, math, re, json, pathlib
import numpy as np
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import horquilla as Q, pivotes as P

D = {}
for c, b, *v in json.load(open(AQUI / 'esfuerzos_v17.json')): D.setdefault(c, {})[b] = v[:3]
caso = lambda c: c.startswith(('I-', 'II-', 'III-', 'VU'))

def fuerzas(c, R, modo):
    """'tot': cada pivote con su lateral de RISA. 'neto': el lateral neto entero en cualquiera de los dos pivotes, en los dos sentidos."""
    s = D[c][R]; f = np.array([-s[2], s[1] if R == 'RPD' else -s[1], -s[0]]); f = f if R == 'RPD' else f * [1, -1, 1]
    n = abs(D[c]['RPD'][1] + D[c]['RPI'][1])
    return [f] if modo == 'tot' else [np.array([f[0], y, f[2]]) for y in (n, -n)]

def corre(t1, t2, fy, fu, modo, dp=50., dh=51.):
    P.T1, P.T2, P.FY1, P.FU1 = t1, t2, fy, fu; P.YC1 = P.YA - 5 - t1 / 2; P.YC2 = P.YA + t2 / 2; P.DP = dp; P.DH = dh; P.BO = 50 - dh / 2
    P.SEC = Q.secciones(t2, []); P.SECP = [s for k in range(15, 166, 5) for d in (35, 45, 55) if (s := Q.seccion(math.radians(k), t2, [], d))]
    top = {}
    for c in filter(caso, D):
        for R in ('RPD', 'RPI'):
            for f in fuerzas(c, R, modo):
                for k, u in P.pv(-f[0], -f[1] if R == 'RPD' else f[1], -f[2], re.match(r'(?:VU-)?(I+)', c).group(1), esp=R == 'RPI').items():
                    if u > top.get(k, (0,))[0]: top[k] = (float(u), c, R)
    return top

if __name__ == '__main__':
    F24, F36 = (corre(15.88, 19.05, *m, 'neto') for m in ((235, 360), (345, 490)))
    r = {k: v for k, v in F24.items() if k.startswith('EN1')} | {k: v for k, v in F36.items() if not k.startswith('EN1')}
    tot = corre(15.88, 19.05, 345, 490, 'tot')
    for k, v in sorted(r.items(), key=lambda x: -x[1][0]): print(f'{v[0]:.2f}  {k}  {v[1]} {v[2]}')
    assert all(abs(tot[k][0] - F36[k][0]) < 0.05 for k in tot), 'el reparto del lateral cambia el resultado'
    assert max(v[0] for v in r.values()) < 0.80
