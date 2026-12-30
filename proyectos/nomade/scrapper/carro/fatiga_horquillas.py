"""Fatiga de los agarres del redler con horquilla abulonada (D-CR61): AISC 360-22 ap. 3, caso I de RISA V28 dividido 1.5, n = 1.2e6 (D-CR18).
Mismas funciones y categorías que memorias/carro/pivote-v18/pivote.py. Uso: python3 carro/fatiga_horquillas.py"""
import math, numpy as np
import horquilla_inferior as H
V, Q, P = H.V, H.Q, H.P; F_ = V.X.F
W = math.pi * H.D ** 3 / 32; BO = 29.5; top = {}
bal = H.B - H.B.mean(0)


def bulon(gi):                                                            # fuerza en el plano de cada M20 de la horquilla (reparto elástico, igual que en resistencia)
    cb = H.B.mean(0); J = (bal ** 2).sum(); M = -cb[0] * gi[1] + cb[1] * gi[0]
    return np.r_[gi[0] / len(bal) - M * bal[:, 1] / J, gi[1] / len(bal) + M * bal[:, 0] / J]


def rama(gi):                                                             # tensión en los dos bordes de cada sección de la rama interior
    o = []
    for u, w, tc in H.SECR:
        m = (gi[0] * u - gi[1] * tc) * 1e3 / (H.TR * w ** 2 / 6); a = gi[1] * 1e3 / (H.TR * w); o += [a + m, a - m]
    return o


def neta(gi):                                                             # tensión elástica en los dos bordes, sección neta de la primera fila (agujeros 22 + 2)
    u = H.B[:, 1].min(); w = H.SUP[2] - H.SUP[0]; ts = H.B[H.B[:, 1] == u][:, 0] - (H.SUP[0] + H.SUP[2]) / 2
    I = H.TR * (w ** 3 / 12 - sum(24 ** 3 / 12 + 24 * t ** 2 for t in ts)); A = H.TR * (w - 24 * len(ts)); m = (gi[0] * u - gi[1] * (H.SUP[0] + H.SUP[2]) / 2) * 1e3 * w / 2 / I
    return [gi[1] * 1e3 / A + m, gi[1] * 1e3 / A - m]


PL = lambda f: np.array([f @ Q.TT, f @ Q.AA])
CASOS = {
    'inferior: rama interior, sección neta en el agujero del perno': ('E', lambda f: list(PL(f) * H.b / H.L * 1e3 / (2 * BO * H.TR)), {}),
    'inferior: placa del larguero, sección neta en el agujero del perno': ('E', lambda f: list(PL(f) * 1e3 / (2 * BO * 12.7)), {}),
    'inferior: rama interior, flexión en el plano con axil': ('B', lambda f: rama(PL(f) * H.b / H.L), {}),
    'inferior: perno Ø40, flexión': ('B', lambda f: list(PL(f) * H.a * H.b / H.L * 1e3 / W), {}),
    'inferior: rama interior, sección neta en la primera fila de M20, axil con flexión': ('B', lambda f: neta(PL(f) * H.b / H.L), {})}


def rangos():
    for R in ('RPD', 'RPI'):
        for q in V.QS:
            S = [V.fuerza(c, R) / 1.5 for c in V.D if c.startswith('I-') and c[-1] == q]; assert len(S) == 10
            for k, (cat, g, kw) in CASOS.items():
                v = np.array([np.asarray(g(f), float) for f in S]); e = F_.evaluar(v[None], cat, **kw); u = float(max(e['U'], e.get('pico', 0)))
                if u > top.get(k, (0,))[0]: top[k] = (u, cat, round(float(e['dS']), 1), R)
    return top


if __name__ == '__main__':
    for k, v in sorted(rangos().items(), key=lambda x: -x[1][0]): print('%.2f %s | categoría %s, rango %.1f MPa, %s' % (v[0], k, v[1], v[2], v[3]))
    t = V.fatiga(12.7, 15.88, 'F-36', H.D)
    for k in t:
        if 'EN1, pie' in k or 'EN1, garganta' in k or 'EN2, línea' in k or 'bulones' in k: print('%.2f %s (cuenta previa, perno en voladizo: conservadora) %s' % (t[k][0], k, t[k][1:]))
    dF = 4.83; ds = dF / 2 * 1e3 / (2 * 20 * 15.88)                       # perno superior: rango del cilindro en caso I, sin ν (RISA V28)
    print('superior: rango %.2f kN, rama interior en el agujero %.1f MPa' % (dF, ds))
    assert max(v[0] for v in top.values()) <= 1
