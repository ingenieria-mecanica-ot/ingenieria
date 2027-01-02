"""Agarres del redler con perno suelto Ø40 y dos Seeger, apoyado en dos placas.
Superior: placa exterior EN7, suplemento de 31.75 y rama interior, apretados con M20 10.9. Inferior: el perno pasa por EN1 y por EN17 agrandada (cara interior del larguero); EN2 queda en la punta.
Fuerzas: RISA V28 Pistón, ×ν de una sola combinación. Resistencia AISC 360-22: D5/J7 (agujero del perno), F11 (perno), J3 (bulones y deslizamiento, clase A, 179 kN).
El reparto entre ramas sale de estática del perno apoyado en las dos placas. Uso: python3 horquillas_abulonadas.py"""
import sys, json, math, pathlib
import numpy as np
A = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / 'memorias/carro/lib'))
import pivotes as P
FY, FU, D = 355., 490., 40.                                               # ramas de 15.88 en F-36
XI, XO, TR = 585.7, 633.3, 15.88                                          # planos medios de la rama interior y de la exterior; espesor
PRE, FNV = 179., 469.


def perno(F, x, ancho):
    """Perno apoyado en los centros de las ramas, carga repartida en el ancho de la pieza del medio. Devuelve usos y reacciones (interior, exterior)."""
    L = XO - XI; a, b = x - XI, XO - x; M = F * (a * b / L - ancho / 8) if ancho else F * a * b / L; ri, ro = F * b / L, F * a / L
    ar = math.pi * D ** 2 / 4; Mp = .9 * P.FYP * min(D ** 3 / 6, 1.6 * math.pi * D ** 3 / 32) / 1e3
    return {'perno, flexión': M / Mp, 'perno, corte': max(ri, ro) * 1e3 / (.75 * .563 * P.FUP * ar)}, ri, ro


def rama(R, borde):
    """Agujero del perno en una rama (D5 y J7)."""
    return P.oreja(R, D, D + 1, [(TR, borde)], borde)


def grupo(R, B, w):
    """Bulones entre la rama interior y la placa exterior. R (T, U) kN en el perno (origen), B posiciones, w ancho del suplemento perpendicular a la fila."""
    B = np.array(B, float); c = B.mean(0); r = B - c; J = (r ** 2).sum(); M = -c[0] * R[1] + c[1] * R[0]
    v = np.array([(R[0] / len(B) - M * q[1] / J, R[1] / len(B) + M * q[0] / J) for q in r]); v = np.linalg.norm(v, axis=1)
    f = (B[-1] - B[0]) / np.linalg.norm(B[-1] - B[0]); s = r @ f; ex = (625.4 - XI) * abs(R @ f)              # cupla en la dirección de la fila
    t = ex * abs(s) / (s ** 2).sum(); lat = abs(R @ np.array([-f[1], f[0]])) * (625.4 - XI)
    ab = math.pi * 100
    return {'bulones, deslizamiento': max(v / (.3 * 1.13 * PRE * (1 - t / (1.13 * PRE)))), 'bulones, corte con suplemento (J5.2(a), 0.85)': max(v) / (.85 * .75 * FNV * ab / 1e3), 'junta: se despega de costado': lat / (len(B) * PRE * w / 6)}


def neta(R, b):
    """Rama interior en la fila de bulones: tracción en la sección con un agujero de 24 y flexión en el plano ya incluida en el grupo; ancho b."""
    return {'rama interior, sección con agujero (tracción)': R * 1e3 / (.75 * FU * (b - 24) * TR)}


if __name__ == '__main__':
    print('SUPERIOR: 61.0 kN, III-5a (M131)')
    F = 61.0; u, ri, ro = perno(F, 609.5, 28); d = np.array([.975, .2215]); B = [(84, 0), (144, 0)]    # suplemento de 120 × 80, de 54 a 174 del perno: 4 mm al ojo del cilindro (R50) y 4 mm al nervio del anclaje del redler (178, STEP V9)
   
    for k, v in {**u, **rama(max(ri, ro), 19.5), **grupo(ri * d, B, 80), **neta(ri, 80)}.items(): print(f'  {v:.2f} {k}')
    print('  reacciones', round(ri, 1), round(ro, 1)); assert abs(ri + ro - F) < 1e-9
    sys.argv = ['x', 'V28']; sys.path.insert(0, str(A.parent / 'memorias/carro/pivote-v18')); import pivote as V
    # INFERIOR: apoyos EN17 (12.7, cara del larguero en x 572.5) y EN1 (12.7, F-36); la fuerza entra por EN2 (centro x 633.3), en voladizo
    x17, x1, x2 = 572.5 - 6.35, 614.05, 633.3; FYP, FUP = 310., 570.       # perno SAE 1045 laminado (S-040, Shigley t. A-20)
    Mp = .9 * FYP * min(D ** 3 / 6, 1.6 * math.pi * D ** 3 / 32) / 1e3; ar = math.pi * D ** 2 / 4; top = {}
    sg = [((642.5, 670.), (789., 670.)), ((642.5, 670.), (642.5, 727.)), ((789., 670.), (789., 727.))]   # filetes de 6 de EN17 a la cara del larguero (z, y)
    pt = np.concatenate([np.linspace(a, b, 60) for a, b in sg]); w = np.concatenate([[math.dist(a, b) / 60] * 60 for a, b in sg]); c = (pt * w[:, None]).sum(0) / w.sum(); r = pt - c; J = (w * (r ** 2).sum(1)).sum(); Iz = (w * r[:, 1] ** 2).sum()
    for k in filter(V.caso, V.D):
        for R in ('RPD', 'RPI'):
            f = V.fuerza(k, R); F = math.hypot(f[0], f[2]); r17 = F * (x2 - x1) / (x1 - x17); r1 = F + r17; g = np.array([f[0], f[2]]) / F * r17 * 1e3
            M = (750 - c[0]) * g[1] - (800 - c[1]) * g[0]; q = np.c_[g[0] / w.sum() - M * r[:, 1] / J, g[1] / w.sum() + M * r[:, 0] / J]; q = np.linalg.norm(q, axis=1).max()
            u = {'perno 1045, flexión': F * (x2 - x1) / Mp, 'perno, corte': F * 1e3 / (.75 * .563 * FUP * ar)}
            u.update({'EN1 F-36, ' + a: b * (235 / 355 if 'J7' in a else 360 / 490) for a, b in P.oreja(r1, D, D + 1, [(12.7, 29.5 / 1.33)], 29.5).items()})
            u.update({'EN17 F-24, ' + a: b for a, b in P.oreja(r17, D, D + 1, [(12.7, 19.5)], 19.5).items()})
            u['EN17, filetes de 6 al larguero'] = q / (.75 * .6 * 482 * 4.243); u['larguero, pared junto al filete'] = q / (.75 * .6 * P.B.FU_TUBO * 6.35 * P.B.K_T)
            for a, b in u.items():
                if b > top.get(a, (0,))[0]: top[a] = (float(b), k, R, round(F, 1), round(r17, 1), round(r1, 1))
    print('INFERIOR')
    for k, v in sorted(top.items(), key=lambda z: -z[1][0]): print(f'  {v[0]:.2f}', k, v[1:])
    EN2 = P.oreja(94.3, D, D + 1, [(15.88, 29.5 / 1.33)], 29.5); print({k: round(v, 2) for k, v in EN2.items()}, 'EN2 si fuera F-24')
