"""Unión soldada del travesaño TP1 (tubo 50×50×4.75) con la cara interior de los largueros M14 y M16 (80×80×6.35): AISC 360-22 K5 (filete perimetral), K4.2 y cap. J (pared), apéndice 3 (fatiga).
Esfuerzos: los extremos de TP1 en la RISA V18, rígida y articulada (esfuerzos_v18.json). Uso: python3 travesano.py"""
import sys, json, re
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / 'lib'))
import calc_nudos as C, fatiga as F
B, TU = C.B, C.TU; X, Y, Z = np.eye(3)
B.PERFIL['50X50X4.75'] = (50, 4.75); B.SEC['50X50X4.75'] = B.tubo(50, B.K_T * 4.75); B.SHAPE['TP1'] = '50X50X4.75'
LARG = dict(set='2_Refuerzo 80x80 Redler', dir=X)                        # los largueros corren según X de RISA
SEC = B.SEC[B.SHAPE[LARG['set']]]; J = json.loads((A / 'esfuerzos_v18.json').read_text())
BR, LR, TR = 60., 75., 9.53                                               # placa de refuerzo, F-24 (Fy 235): 60 en vertical, 75 a lo largo [mm]
RE, HP = 12.7, 6.                                                         # radio exterior de esquina del 80×80 en el STEP; cateto placa–larguero: D-146, espesor de la pieza más delgada (la tabla J2.4 pide 3) [mm]
PLANO = 80 - 2 * RE; DB = (BR - PLANO) / 2                                # cara plana (54.6) y lo que cada borde largo pasa sobre la curva (2.7) [mm]
GAP = RE - np.sqrt(RE ** 2 - DB ** 2)                                     # luz bajo ese borde (0.3) [mm]
GARG = HP * np.cos((np.pi / 2 + np.arcsin(DB / RE)) / 2) - GAP            # garganta del filete largo sobre la curva: ángulo entre caras 102° y luz descontada [mm]
EXT = 750 + 34 - 680                                                     # del eje del travesaño a la punta del larguero [mm]: cara de EN1 más adelantada; la tapa de G6 cierra esa punta


def barra(c, m, e, v):
    """TP1 va de Y = −612.5 (I, larguero M14) a +612.5 (J, larguero M16); ejes locales x = Y, z = x × Z = X, y = z × x = −(…): los de calc_nudos.ejes."""
    x, y, z = Y, np.cross(np.cross(Y, Z), Y), np.cross(Y, Z); s = -1 if e == 'I' else 1; v = np.array(v)
    return dict(set='TP1', dir=x if e == 'I' else -x), v, s * (v[0] * x + v[1] * y + v[2] * z), s * (v[3] * x + v[4] * y + v[5] * z)


def refuerzo(P, Mip, Mop, V_, fop):
    """Placa BR × LR × TR soldada en todo el borde entre el tubo y la cara del larguero: la pared recibe la carga en el ancho de la placa.
    Pared: las mismas líneas de fluencia (K1/K4.2) con el contorno de la placa. Placa: voladizo desde la cara del tubo hasta su borde, con toda la carga entrando por el borde (F11, φ 0.90).
    Filete placa–larguero: elástico en el contorno, sin aumento por ángulo (J2.4). V_ [N] es el corte de la barra: agrega V·TR al momento."""
    Mip, Mop = abs(Mip) + V_ * TR, abs(Mop) + V_ * TR
    p = C.V.pared_T(P, Mip, Mop, 80, B.K_T * 6.35, B.FY_TUBO, BR, LR, 6.35, B.FY_TUBO, 90, fop)      # β = BR/80, como la norma; contando solo los 54.6 mm planos el uso pasa de 0.67 a 0.85
    if 'Pbarra' in p['lim']: p['lim'].pop('Pbarra')
    Pc = min(a * b for a, b, _ in p['lim'].values()); u = abs(P) / Pc + Mip / (p['mi']['cara'][0]) + Mop / (p['mo']['cara'][0])
    L = 2 * (BR + LR); Sx = LR ** 2 / 3 + BR * LR; Sy = BR ** 2 / 3 + BR * LR
    q = abs(P) / L + Mip / Sx + Mop / Sy; q = np.hypot(q, V_ / L)
    placa = q * (LR - 50) / 2 / (.9 * 235 * TR ** 2 / 4)
    return {'pared del larguero con placa': u, 'placa de refuerzo': placa, 'filete placa-larguero': q / (.75 * .6 * 482 * GARG)}


def junto(s):
    """Sección del larguero en el travesaño, a 70 mm del nudo del pivote (extremo I): el reporte no trae ese punto; sale por equilibrio del tramo con el corte del extremo (dMy/dx = Vz, dMz/dx = −Vy)."""
    N, Vy, Vz, T, My, Mz = s; return [N, Vy, Vz, T, My + Vz * .07, Mz - Vy * .07]


def correr(h):
    TU.H = h; top = {}; fat = {}
    for q in 'RA':
        for c, m, e, *v in J[q]:
            g = re.match(r'(?:VU-)?(I+)', c)
            if m != 'TP1' or not g: continue
            L = J[q + '_larguero'][c]['M14' if e == 'I' else 'M16']; fop = max([C.fcomp(s, SEC) for s in L] + [C.fcomp(junto(L[0]), SEC)])
            w, p, fw = TU.rama(barra(c, m, e, v), LARG, max(fop, 0), g.group(1))
            rr = refuerzo(p['P'], p['Mip'], p['Mop'], 1e3 * float(np.hypot(v[1], v[2])), max(fop, 0))
            for k, u in (('filete perimetral', w['dcr']), ('pared del larguero sin placa', p['dcr']), *rr.items()):
                if u > top.get(k, (0,))[0]: top[k] = (round(float(u), 2), c, q, e)
            if c.startswith('I-'):                                       # caso I ÷ 1.5, con signo, en las cuatro esquinas
                N, My, Mz = -v[0] * 1e3, v[4] * 1e6, v[5] * 1e6; S5 = B.SEC['50X50X4.75']; esq = [(i, j) for i in (1, -1) for j in (1, -1)]
                qb = lambda bb, ll: [N / (2 * (bb + ll)) + i * My / (ll ** 2 / 3 + bb * ll) + j * Mz / (bb ** 2 / 3 + bb * ll) for i, j in esq]
                qp = qb(BR, LR)
                for (n, k), x in {('garganta del filete del tubo', 'F'): [a / (.707 * h) for a in qb(50, 50)], ('tubo, pie del filete', 'E'): [N / S5['A'] + i * My / S5['Sy'] + j * Mz / S5['Sz'] for i, j in esq],
                                  ('placa de refuerzo, pie del filete', 'C'): [a * (LR - 50) / 2 / (TR ** 2 / 6) for a in qp], ('garganta del filete de la placa', 'F'): [a / GARG for a in qp]}.items():
                    fat.setdefault((n, k), {}).setdefault((q, e), []).append([a / 1.5 for a in x])
    return top, {n: max(round(float(F.evaluar(np.array(s)[None], k)['U']), 2) for s in d.values()) for (n, k), d in fat.items()}


if __name__ == '__main__':
    N = [v[3] for q in 'RA' for v in J[q] if v[1] == 'TP1']; print('TP1, compresión', min(N), 'a', max(N), 'kN')
    for h in (3., 4.75):
        t, f = correr(h); print('cateto', h, t, '| fatiga', f)
    assert max(v[0] for k, v in t.items() if 'sin placa' not in k) <= .8 and max(f.values()) <= .8
    print('compresión máxima del larguero junto al travesaño', round(max(C.fcomp(junto(L[m][0]), SEC) for q in 'RA' for L in J[q + '_larguero'].values() for m in ('M14', 'M16'))), 'MPa')
    c = 80 * (1 - 50 / 80) ** .5; print('distancia a la punta del larguero', EXT - 25, 'mm; mínima sin reducir (K1.4)', round(c, 1))
