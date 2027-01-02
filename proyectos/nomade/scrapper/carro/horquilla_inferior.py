"""Agarre inferior del redler con horquilla abulonada y perno suelto Ø40 (dos Seeger).
EN2 (15.88 F-36, x 625.4 a 641.3), suplemento 22.23, rama interior 15.88 (x 587.3 a 603.2), 4 M20 10.9; EN1 (12.7, x 607.7 a 620.4) queda entre las dos ramas.
Fuerzas: RPD y RPI, RISA V28 Pistón, ×ν de una sola combinación. AISC 360-22: D5/J7 (agujero), F11 (perno y chapas), J3 (bulones, deslizamiento clase A, 179 kN).
Reparto: estática del perno apoyado en las dos ramas. Ejes de EN2: T transversal, U a lo largo, origen en el perno. Uso: python3 horquilla_inferior.py"""
import sys, math, pathlib
import numpy as np
sys.argv = [sys.argv[0], 'V28']
A = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(A.parent / 'memorias/carro/lib'), str(A.parent / 'memorias/carro/pivote-v18')]
import pivote as V, pivotes as P, horquilla as Q
D, TR, XI, XL, XO, XE = 40., 15.88, 595.23, 614.05, 633.34, 625.4       # perno, espesor de rama, planos medios (rama interior, EN1, EN2), cara de contacto de EN2
SUP = (-126, 192, 14, 392)                                                # suplemento: T mín, U mín, T máx, U máx (140 × 200)
B = np.array([(-96, 222), (-16, 222), (-96, 362), (-16, 362)], float); PRE, FNV = 179., 469.
from shapely.geometry import Point, Polygon, box, LineString, MultiPoint
_c = Point(0, 0).buffer(49.75); _A = _c.union(box(*SUP)).convex_hull
RAMA = _A.intersection(box(-500, 85, 14, 500)).union(_A.intersection(box(-500, -100, 500, 85)).intersection(_c.union(MultiPoint([(14, 85), (-500, 85), (-500, -100)])).convex_hull)).buffer(30).buffer(-45).buffer(15)
# contorno de la rama interior en (T, U): extremo redondo R49.75 (29.5 de borde, el de la cuenta del agujero), bordes rectos hasta el suplemento de 140 × 200;
# del lado de la placa de anclaje del redler el borde queda recto en T = 14 desde U = 85 (los nervios del anclaje llegan a T 19.3, U 92.6 en x 595, STEP V9)
SECR = [(u, c.length, (c.coords[0][0] + c.coords[1][0]) / 2) for u in (45, 60, 75, 90, 105, 120, 135, 150, 165, 180, 195, 209) for c in [RAMA.intersection(LineString([(-300, u), (300, u)]))]]   # (brazo desde el perno, ancho, corrimiento del centro)
AR = math.pi * D ** 2 / 4; FY, FU = 355., 490.
V.fijar(12.7, 15.88, 'F-36', D); L = XO - XI; a, b = XL - XI, XO - XL
top = {}
def pon(k, u, c):
    if u > top.get(k, (0,))[0]: top[k] = (float(u), *c)
_n = Polygon([q for q in Q.P if not (q[0] > 225 and q[1] > 130)]).union(box(*SUP)).union(Point(0, 0).buffer(50)).convex_hull.buffer(-15).buffer(30).buffer(-15)
EN2C = [tuple(q) for q in _n.exterior.coords[:-1]]                        # placa del redler: contorno nuevo en (T, U), sin la oreja, con los 8 agujeros de los M20
Q.P = EN2C; Q.H = np.vstack([Q.H, B]); SEC2 = [s for k in range(15, 166, 3) if (s := Q.seccion(math.radians(k), TR, []))]
CU = [s for k in range(0, 181, 5) for d in (30, 35, 45, 55) if (s := Q.seccion(math.radians(k), TR, [], d))]        # cuello de EN2 entre el perno y los bulones de la horquilla
for c in filter(V.caso, V.D):
    for R in ('RPD', 'RPI'):
        f = V.fuerza(c, R); g = np.array([f @ Q.TT, f @ Q.AA]); F = np.linalg.norm(g); Y = abs(f[1]); ri, ro = F * b / L, F * a / L; q = (c, R, round(F, 1), round(ri, 1))
        for nm, Fy, Fu in (('F-24', 225., 360.), ('1045', 310., 570.)):
            Mp = .9 * Fy * min(D ** 3 / 6, 1.6 * math.pi * D ** 3 / 32) / 1e3; pon(f'perno {nm}, flexión', F * a * b / L / Mp, q); pon(f'perno {nm}, corte', max(ri, ro) * 1e3 / (.75 * .563 * Fu * AR), q)
        for k, u in P.oreja(ri, D, D + 1, [(TR, 19.5)], 19.5).items(): pon('rama interior F-36, ' + k, u, q)
        for k, u in P.oreja(ro, D, D + 1, [(TR, 29.5 / 1.33)], 29.5).items(): pon('EN2 (con Fu de F-24), ' + k, u, q)
        for k, u in P.oreja(F, D, D + 1, [(12.7, 29.5 / 1.33)], 29.5).items(): pon('EN1 F-24, ' + k, u, q)
        gi = g * ri / F; cb = B.mean(0); r = B - cb; J = (r ** 2).sum(); M = -cb[0] * gi[1] + cb[1] * gi[0]
        v = np.linalg.norm(np.c_[gi[0] / len(B) - M * r[:, 1] / J, gi[1] / len(B) + M * r[:, 0] / J], axis=1); ex = XE - XI
        t = ex * (abs(gi[0]) * abs(r[:, 0]) / (r[:, 0] ** 2).sum() + abs(gi[1]) * abs(r[:, 1]) / (r[:, 1] ** 2).sum())    # cupla por la separación entre la rama y EN2
        pon('4 M20 de la horquilla, deslizamiento', max(v / (.3 * 1.13 * PRE * (1 - t / (1.13 * PRE)))), q); pon('4 M20 de la horquilla, corte con suplemento de más de 6 mm (J5.2(a), 0.85)', max(v) / (.85 * .75 * FNV * math.pi * 100 / 1e3), q)
        kl = 192 / (TR / 12 ** .5); fe = math.pi ** 2 * 200000 / kl ** 2; fcr = .658 ** (FY / fe) * FY                    # AISC 360-22 E3 (J4.4: KL/r > 25), K = 1.0, largo libre 180 entre el perno y el suplemento, ancho 80
        pon('rama interior F-36, pandeo fuera del plano (E3, K = 1.0, L = 192, ancho 80)', abs(gi[1]) * 1e3 / (.9 * fcr * TR * 80), q)
        pon('EN2 F-36, ala ensanchada: corte en la línea entre el suplemento y la placa de anclaje (122 mm, J4.2)', np.linalg.norm(gi) * 1e3 / (1.0 * .6 * 355 * TR * 122), q)
        for fy, nom in ((235., 'F-24'), (FY, 'F-36')):                  # rama interior: secciones entre el perno y el suplemento, con el contorno real (bordes rectos tangentes)
            pon('rama interior %s, flexión en el plano con axil y corte (sección más exigida)' % nom, max(P.interp((abs(gi[0]) * u + abs(gi[1]) * abs(tc)) * 1e3 / (.9 * fy * TR * w ** 2 / 4), abs(gi[1]) * 1e3 / (.9 * fy * TR * w), abs(gi[0]) * 1e3 / (.6 * fy * TR * w), 0, 0) for u, w, tc in SECR), q)
        u0 = B[:, 1].min(); ts = B[B[:, 1] == u0][:, 0]; xs = np.arange(SUP[0], SUP[2], .1) + .05; xs = xs[np.all([abs(xs - t_) > 12 for t_ in ts], 0)]     # primera fila de M20 de la horquilla: sección neta, agujero 22 + 2 (B4.3b)
        Mn = abs(gi[0] * u0 - gi[1] * (SUP[0] + SUP[2]) / 2) * 1e3; An = len(xs) * .1 * TR; Zn = abs(xs - np.median(xs)).sum() * .1 * TR; Mf = ri * 1e3 * TR / 2; Zf = len(xs) * .1 * TR ** 2 / 4    # Mf: flexión fuera del plano, brazo de medio espesor
        for fu, nom in ((360., 'F-24'), (FU, 'F-36')): pon('rama interior %s, primera fila de M20, sección neta: flexión en los dos planos con axil (J4.5 y D2, módulo plástico neto: S-CR71)' % nom, Mn / (.75 * fu * Zn) + Mf / (.75 * fu * Zf) + (abs(gi[1]) * 1e3 / (.75 * fu * An)) ** 2, q)
        pon('rama interior F-36, M20: desgarro y aplastamiento con la fuerza del bulón más cargado (J3.11), borde 30', max(v) * 1e3 / (.75 * min(1.2 * (30 - 11), 2.4 * 20) * TR * FU), q)
        G = np.array([f[0] * a / L, f[1], f[2] * a / L]); pon('EN2 F-36, cuello', Q.en2(G, TR, [], -TR / 2, CU, 355.)['u'], q)
        G = np.array(f); pon('EN2 F-36, línea del primer bulón al redler', Q.en2(G, TR, [], XE - XL, SEC2, 355.)['u'], q)
        T, vb = Q.bulones(G, XE - XL)
        pon('4 M20 al redler, corte', max(vb) / (.75 * FNV * math.pi * 100 / 1e3), q); pon('4 M20 al redler, deslizamiento', max(vb / (.3 * 1.13 * PRE * (1 - np.maximum(T, 0) / (1.13 * PRE)))), q)
        assert abs(ri + ro - F) < 1e-9
        pon('deslizamiento, caso ' + c.split('-')[0].replace('VU', ''), max(v / (.3 * 1.13 * PRE * (1 - t / (1.13 * PRE)))), q)
if __name__ == '__main__':
    for k, v in sorted(top.items(), key=lambda z: -z[1][0]): print(f'{v[0]:.2f}', k, v[1:])
