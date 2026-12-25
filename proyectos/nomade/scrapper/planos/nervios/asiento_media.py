"""Asiento de los postes deslizantes M646 y M647 (unión cinta-puente): voladizo cara del poste-bulón con chapa de 1/4", 3/8" y 1/2".
Mismo método que la memoria de la unión (Rev. 6): ISO 5049-1 caso I / 1,5, curva K4, ancho 76 mm, tracción del bulón con brazo 28 mm, de la cara del poste al eje del bulón."""
import json, gzip, pathlib, numpy as np
D = pathlib.Path(__file__).resolve().parents[2] / 'memorias/union-cinta-puente/rev-4'
CV = json.loads((D / 'curvas_iso5049_t20_t21.json').read_text()); IF = json.load(gzip.open(D / 'iface_v2.json.gz', 'rt'))
sD = lambda k: float(np.interp(k, CV['kappa'], CV['C_t_K4']))
b, h, br = 76., 14., 28.
def uso(p, t):
    o = [0, 0, 0]
    for sg in (1, -1):
        M = lambda r, l: (max(0, -IF[r][p][str(l)][1]) * br + max(0, sg * IF[r][p][str(l)][2]) * (h + t / 2)) * 1e3
        S = np.array([M(r, l) for r in IF for l in range(8, 18)]) / 1.5; A = max(M(r, l) for r in IF for l in range(8, 69))
        s = S.max() / (b * t * t / 6); u = s / sD(max(0, S.min() / S.max())) if S.max() > 0 else 0
        o = max(o, [u, s, A / (.9 * 235 * b * t * t / 4)])
    return o
if __name__ == '__main__':
    P = [p for p in next(iter(IF.values())) if p not in ('M306', 'M308')]
    for t in (6.35, 9.525, 12.7):
        r = sorted(((uso(p, t), p) for p in P), reverse=True)[:3]
        print(t, [(p, *[round(x, 2) for x in u]) for u, p in r])
    assert max(uso(p, 12.7)[0] for p in P) < 1
