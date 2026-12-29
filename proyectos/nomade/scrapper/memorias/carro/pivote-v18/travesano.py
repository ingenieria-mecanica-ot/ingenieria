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
BR, LR, TR = 60., 75., 9.53                                               # placa de refuerzo, F-24 (Fy 235): 60 en vertical (cara plana del 80×80: 80 − 3·6.35 = 61), 75 a lo largo [mm]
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
    p = C.V.pared_T(P, Mip, Mop, 80, B.K_T * 6.35, B.FY_TUBO, BR, LR, 6.35, B.FY_TUBO, 90, fop)
    if 'Pbarra' in p['lim']: p['lim'].pop('Pbarra')
    Pc = min(a * b for a, b, _ in p['lim'].values()); u = abs(P) / Pc + Mip / (p['mi']['cara'][0]) + Mop / (p['mo']['cara'][0])
    L = 2 * (BR + LR); Sx = LR ** 2 / 3 + BR * LR; Sy = BR ** 2 / 3 + BR * LR
    q = abs(P) / L + Mip / Sx + Mop / Sy; q = np.hypot(q, V_ / L)
    placa = q * (LR - 50) / 2 / (.9 * 235 * TR ** 2 / 4)
    return {'pared del larguero con placa': u, 'placa de refuerzo': placa, 'filete placa-larguero': q / (.75 * .6 * 482 * .707 * 4.75)}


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
            if c.startswith('I-'): fat.setdefault((q, e), []).append(fw / 1.5)
    f = max(F.evaluar(np.array(s).reshape(1, 10, 1), 'F')['U'] for s in fat.values())
    return top, float(f)


if __name__ == '__main__':
    N = [v[3] for q in 'RA' for v in J[q] if v[1] == 'TP1']; print('TP1, compresión', min(N), 'a', max(N), 'kN')
    for h in (3., 4.75):
        t, f = correr(h); print('cateto', h, t, '| fatiga de la garganta', round(f, 2))
    assert max(v[0] for k, v in t.items() if 'sin placa' not in k) <= .8 and f <= .8
    print('compresión máxima del larguero junto al travesaño', round(max(C.fcomp(junto(L[m][0]), SEC) for q in 'RA' for L in J[q + '_larguero'].values() for m in ('M14', 'M16'))), 'MPa')
    c = 80 * (1 - 50 / 80) ** .5; print('distancia a la punta del larguero', EXT - 25, 'mm; mínima sin reducir (K1.4)', round(c, 1))
