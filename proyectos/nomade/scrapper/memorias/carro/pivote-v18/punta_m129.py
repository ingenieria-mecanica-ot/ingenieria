"""Puntas de M129 (nudo N14) y M130 (nudo N60), tubo 50×50×4.75 ranurado sobre la placa EN1 de 12.7: axil, cortes y momentos de extremo de la RISA V18, rígida y articulada.
Solape de 130 mm medido en el STEP V8 y cuatro filetes de 4.75. Resistencia AISC 360-22 J2, J4 y cap. H; fatiga, apéndice 3, categoría E (caso 4.1) en el tubo y F en la garganta. Uso: python3 punta_m129.py <v18.pkl o carro_v27_piston.pkl>"""
import sys, pickle
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lib'))
import calc_nudos as C, fatiga as F
B = C.B; L, h, tp, b, t = 130., 4.75, 12.7, 50., B.K_T * 4.75
A = 4 * (b - t) * t; I = (b ** 4 - (b - 2 * t) ** 4) / 12; r = 2 * (tp + 1) * t; An = A - r
Sz = (I - r * ((b - t) / 2) ** 2) / (b / 2); Sy = (I - 2 * t * (tp + 1) ** 3 / 12) / (b / 2)   # tubo con las dos ranuras (paredes de arriba y abajo)


def usos(v):
    """v = N, Vy, Vz, T, My, Mz. Mz trabaja en el plano de EN1: par entre los filetes de arriba y de abajo (50 mm); My la dobla de costado: par entre las dos caras de EN1."""
    N, Vy, Vz, T, My, Mz = np.abs(v) * [1e3, 1e3, 1e3, 1e6, 1e6, 1e6]
    e = Vy * L / 2 + Mz, Vz * L / 2 + My                                   # momentos llevados al centro del solape
    q = np.hypot(N / (4 * L) + e[0] / (b * 2 * L) + e[1] / (tp * 2 * L), (Vy + Vz) / (4 * L) + T / (b * 2 * L)); w = b + 2 * L * np.tan(np.pi / 6)
    return {'filetes': q / (.75 * .6 * 482 * .707 * h), 'pared del tubo junto al filete': q / (.75 * .6 * B.FU_TUBO * t),
            'tubo ranurado': N / (.75 * B.FU_TUBO * An * .75) + Mz / (.9 * B.FY_TUBO * Sz) + My / (.9 * B.FY_TUBO * Sy),
            'EN1 de costado y en su plano': N / (.9 * 235 * w * tp) + e[1] / (.9 * 235 * w * tp ** 2 / 4) + e[0] / (.9 * 235 * tp * w ** 2 / 6)}, q


top = {}
for q, D in pickle.load(open(sys.argv[1], 'rb')).items():
    n = D.get('barras', {'M129': 'M129', 'M130': 'M130'}); C.LC = D.get('nombres', C.LC)       # V27: nombres y combinaciones del puente
    for m, e in ((n['M129'], 'J'), (n['M130'], 'I')):
        assert D['M'][m][1 if e == 'J' else 0] in ('N14', 'N60', D['M'].get(n.get('RPD'), ' ')[0], D['M'].get(n.get('RPI'), ' ')[0]); S = []
        for lc in D['LC']:
            if not C.caso(lc): continue
            v = np.array(D['E'][(lc, m, e)], float); u, qq = usos(v)
            for k, x in u.items():
                if x > top.get(k, (0,))[0]: top[k] = (round(float(x), 2), q, m, lc)
            if C.caso(lc) == 'I': S.append((v / 1.5, qq / 1.5))
        S = S[:10]; assert len(S) == 10
        s = np.array([[-v[0] * 1e3 / An + a * v[5] * 1e6 / Sz + c * v[4] * 1e6 / Sy for a in (1, -1) for c in (1, -1)] for v, _ in S])
        for nom, x, cat in [('fatiga del tubo', s[:, j], 'E') for j in range(4)] + [('fatiga de la garganta', np.array([x for _, x in S]) / (.707 * h), 'F')]:
            f = float(F.evaluar(x.reshape(1, 10, 1), cat)['U'])
            if f > top.get(nom, (0,))[0]: top[nom] = (round(f, 2), q, m)
print(top); assert max(v[0] for v in top.values()) <= .8
