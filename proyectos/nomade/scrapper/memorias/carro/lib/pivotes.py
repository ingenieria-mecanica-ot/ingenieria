"""Pivote del redler (PV, placa EN1) y soporte del pistón (PT, placa EN11), con la horquilla y los bulones del lado del redler (EN2, EN7).
Geometría: STEP V8 (24 dic 2026). Fuerzas en los pasadores: barras rígidas RPI/RPD y vástagos M131/M132 de RISA V15 Pistones.
AISC 360-22: D5 (placa con pasador), J7 (aplastamiento), J3 (bulones), J2 (filetes), J4/F11 (chapa). Uso: python3 pivotes.py"""
import pickle, json, math
import numpy as np
import calc_nudos as C, horquilla as Q
B, V = C.B, C.V
FY, FU = B.FY_F24, B.FU_F24
FYP, FUP = 225.0, 360.0                                                  # pasadores: piso F-24 de 16 a 40 mm (S-CR24, a definir)
FNT, FNV = 780.0, 469.0                                                  # tabla J3.2, Grupo 150 (10.9), rosca en el plano de corte


SEC = Q.secciones(25.4, [])


def interp(m, n, v, p, vv):                                              # Manual AISC 9-1: M + N² + V⁴
    return m + n ** 2 + v ** 4


def oreja(P, d, dh, capas, a):
    """D5.1 y J7. capas: [(t, distancia del borde del agujero al borde de la pieza)]; a: ídem en la dirección de la fuerza."""
    tr = sum(2 * t * min(2 * t + 16, e) for t, e in capas) * FU * .75 / 1e3
    co = sum(2 * t * (min(a, e) + d / 2) for t, e in capas) * .6 * FU * .75 / 1e3
    ap = .75 * 1.8 * FY * d * sum(t for t, _ in capas) / 1e3
    return {'rotura a tracción en el agujero (D5-1)': P / tr, 'rotura a corte del borde (D5-2)': P / co, 'aplastamiento (J7-1)': P / ap}


def pasador(P, d, brazo):
    """Doble corte. Corte: tabla J3.2, vástago sin rosca 0,563·Fu; flexión: F11 redondo macizo."""
    return {'corte del pasador': P / 2 / (.75 * .563 * FUP * math.pi * d ** 2 / 4 / 1e3), 'flexión del pasador': P * brazo / 1e3 / (.9 * FYP * d ** 3 / 6 / 1e6)}


def bulones_plano(Fx, Fz, pin, H, N=0.0, Mperp=0.0, s=None):
    """Corte por bulón [kN] con la excentricidad en el plano; tracción por N y por el momento fuera del plano con las dos filas."""
    H = np.array(H, float); c = H.mean(0); r = H - c; M = (pin[0] - c[0]) * Fz - (pin[1] - c[1]) * Fx; J = (r ** 2).sum()
    v = np.array([[Fx / 4 - M * q[1] / J, Fz / 4 + M * q[0] / J] for q in r]); vb = np.linalg.norm(v, axis=1).max()
    return vb, abs(N) / 4 + (abs(Mperp) / s / 2 if s else 0)


def m20(vb, tb, t):
    ab = math.pi * 100; Fnt = min(1.3 * FNT - FNT / (.75 * FNV) * vb * 1e3 / ab, FNT)
    return {'bulones M20 a corte': vb / (.75 * FNV * ab / 1e3), 'bulones M20 a tracción con corte': tb / (.75 * Fnt * ab / 1e3), 'aplastamiento en los bulones': vb / (.75 * 2.4 * 20 * t * FU / 1e3)}


T1, T2, FY1, FU1 = 25.4, 25.4, 345.0, 490.0                                # EN1 y EN2: chapa de 1" F-36 (U 500-42)
YA, DP = 625.4, 50.0                                                       # cara de la placa del fabricante donde apoya EN2 (STEP, eje Y); pasador
YC1, YC2 = YA - 5 - T1 / 2, YA + T2 / 2                                    # planos medios de EN1 y EN2; juego de 5 mm
DH, BO = 51.0, 50 - 25.5                                                   # agujero del pasador y borde (radio 50 del contorno)
SECP = [s for k in range(15, 166, 5) for d in (35, 45, 55) if (s := Q.seccion(math.radians(k), T2, [], d))]    # líneas entre el cordón del pasador y el primer bulón
AR42 = 1121.0                                                              # rosca M42 x 4,5, área resistente


def cordon_pasador(F):
    """Pasador soldado a EN2: chaflán de 12 mm a 45 grados adentro (garganta 9, t. J2.1) y filete z10 afuera. q por mm de cordón con garganta 7,07."""
    th = np.arange(0, 360, 4) * math.pi / 180; L = math.pi * DP / len(th)
    P = np.array([(25 * math.cos(a), y, 25 * math.sin(a)) for y in (YA + 6, YA + T2) for a in th]); w = np.full(len(P), L); c = np.array([0, YA + (6 + T2) / 2, 0])
    return V.grupo(P, w, F, np.cross(np.array([0, YC1, 0]) - c, F))[0]


def pv(X, Y, Z, cs, esp=False):
    """X, Y (eje del pasador), Z en kN: fuerza que el carro le hace al redler a través de EN1 y el pasador (la del redler sobre EN1 es la opuesta).
    esp: lado izquierdo (hacia afuera = -Y). El pasador va soldado a EN2 y trabaja en voladizo; la tuerca de la punta interior toma Y."""
    P = math.hypot(X, Z); t = T1; r = {}
    r.update({'EN1, ' + k: v * (FY / FY1 if 'J7' in k else FU / FU1) for k, v in oreja(P, DP, DH, [(t, BO / 1.33)], BO).items()})
    m = P * (YA + 6 - YC1); ar = math.pi * DP ** 2 / 4; Mp = .9 * FYP * min(DP ** 3 / 6, 1.6 * math.pi * DP ** 3 / 32)
    r['corte del pasador'] = P * 1e3 / (.75 * .563 * FUP * ar); r['pasador, flexión con tracción'] = m * 1e3 / Mp + (abs(Y) * 1e3 / (.9 * FYP * ar)) ** 2
    r['rosca M42 del pasador a tracción'] = abs(Y) * 1e3 / (.75 * .75 * FUP * math.pi * 42 ** 2 / 4)
    G = np.array([X, Y * (-1 if esp else 1), Z]); q = cordon_pasador(G * 1e3); r['cordones del pasador a EN2'] = V.filete(q, 10, cs)['dcr']
    # EN1 en la cara superior del larguero: ancho de Whitmore, a la derecha cortado por la punta del larguero (40 mm)
    e = 60.0; w = 40 + min(20 + e * math.tan(math.radians(30)), 74)
    n = abs(Z) * 1e3 / (.9 * FY1 * w * t); v = math.hypot(X, Y) * 1e3 / (.6 * FY1 * w * t); mx = abs(X) * e * 1e3 / (.9 * FY1 * t * w ** 2 / 4)
    r['EN1, flexión lateral sobre el larguero'] = interp(abs(Y) * e * 1e3 / (.9 * FY1 * w * t ** 2 / 4) + mx, n, v, 0, 0)
    # el larguero toma Y y su momento con una cupla entre la cara de arriba y la de abajo (80 mm), en el mismo ancho
    q = np.hypot((abs(Y) * (1 + e / 80)) * 1e3 / (2 * w), np.hypot(X, Z) * 1e3 / (4 * w)); r['filetes z6 de EN1 a la cara del larguero, con el empuje lateral'] = V.filete(q, 6, cs, Fy_base=B.FY_TUBO)['dcr']
    sg = [((x0, y, z), (x1, y, z)) for y in (-t / 2, t / 2) for z in (-60, -140) for x0, x1 in ((-189, 40),)] + \
         [((x, y, -339), (x, y, -141)) for y in (-t / 2, t / 2) for x in (-40, 40)]         # ranuras en el larguero M16 (230) y en la columna M21 (199)
    Pw, w_ = V.lineas(sg); c = (Pw * w_[:, None]).sum(0) / w_.sum(); F = np.array([X, Y, Z]) * 1e3; q = V.grupo(Pw, w_, F, np.cross(-c, F))[0]
    f = V.filete(q, 6, cs, Fy_base=B.FY_TUBO); r['filetes z6 de EN1 a los tubos'] = f['dcr']
    r['pared de los tubos junto al filete'] = q / (.75 * .6 * B.FU_TUBO * 6.35 * B.K_T)
    # lado del redler: EN2 y sus 4 M20 a la placa del fabricante
    Tb, vb = Q.bulones(G, YA - YC1)
    for a, b in zip(np.maximum(Tb, 0), vb):
        for k, u in m20(b, a, 15.87).items(): r['EN2, ' + k] = max(r.get('EN2, ' + k, 0), u)
    r['EN2, flexión en la línea del primer bulón'] = Q.en2(G, T2, [], YA - YC1, SEC)['u'] * Q.FY / FY1
    r['EN2, flexión junto al pasador'] = Q.en2(G, T2, [], YA - YC1, SECP)['u'] * Q.FY / FY1
    return r


def pt(N, cs):
    """N: axil del vástago (+ compresión). Horquilla del cilindro sobre EN11 (15,88) + EN13 (9,53, Ø64)."""
    P = abs(N); r = {'EN11, ' + k: v for k, v in oreja(P, 25, 26, [(15.88, 16.0), (9.53, 19.0)], 16.0).items()}
    r['corte del pasador del cilindro'] = pasador(P, 25, 0)['corte del pasador']
    ux, uz = .7334, .6798; F = P * 1e3 * np.array([ux, 0, uz]); y0 = 8.5       # eje entre pasadores; cilindro centrado en Y = 621 y EN11 en 612,5 (STEP). RISA pone el eje a 38,3 mm (D-CR21)
    # eje a través de la garganta de EN11 entre el ojo y los tubos: ancho 118 mm a 55 mm del ojo
    r['EN11, tracción y flexión fuera del plano'] = P * 1e3 / (.9 * FY * 118 * 15.88) + P * 1e3 * y0 / (.9 * FY * 118 * 15.88 ** 2 / 4)
    sg = []                                                              # ranuras: M80 (110), M129 (101), M207 (85), M183 (40) sobre EN11
    for a, b in (((-350, 3565), (-350, 3674)), ((-292, 3663), (-207, 3609)), ((-487, 3580), (-423, 3636))):
        d = np.subtract(b, a) / np.linalg.norm(np.subtract(b, a)); n = np.array([-d[1], d[0]]) * 25
        for s in (1, -1):
            for y in (-7.94, 7.94): sg.append(((a[0] + s * n[0], y, a[1] + s * n[1]), (b[0] + s * n[0], y, b[1] + s * n[1])))
    Pw, w = V.lineas(sg); c = (Pw * w[:, None]).sum(0) / w.sum(); q = V.grupo(Pw, w, F, np.cross(np.array([-255, y0, 3740]) - c, F))[0]
    r['filetes z3 de EN11 a los tubos'] = V.filete(q, 3, cs, Fy_base=B.FY_TUBO)['dcr']; r['pared de los tubos junto al filete'] = q / (.75 * .6 * B.FU_TUBO * 3.2 * B.K_T)
    vb, tb = bulones_plano(ux * P, uz * P, (210, 4171), [(409, 4298), (459, 4211), (496, 4348), (546, 4261)], 0, P * 3.2, 100.0)
    r['EN7, tracción y flexión fuera del plano'] = P * 1e3 / (.9 * FY * 72 * 15.88) + P * 1e3 * 4.8 / (.9 * FY * 72 * 15.88 ** 2 / 4)      # ojo EN7 + disco (615,9 a 641,3), horquilla en 628,6; ancho 72 junto al ojo
    r.update({'EN7, ' + k: v for k, v in m20(vb, tb, 15.88).items()}); r.update({'EN7, ' + k: v for k, v in oreja(P, 25, 26, [(15.88, 23.0)], 23.0).items()})
    return r


def correr(D, **k):
    out = {'PV': {}, 'PT': {}}
    for i, l in enumerate(D['LC']):
        cs = C.caso(l)
        if not cs: continue
        for lado, r, v in (('N60', 'RPI', 'M131'), ('N14', 'RPD', 'M132')):
            s = D['S'][r][i, 4]
            for q, res in (('PV', pv(s[2], -s[1], s[0], cs, esp=r == 'RPI')), ('PT', pt(D['S'][v][i, 0, 0], cs))):
                for n, u in res.items():
                    if u > out[q].get(n, (-1,))[0]: out[q][n] = (float(u), lado, C.LC[l].strip(' "'))
    return out


if __name__ == '__main__':
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb'))
    o = correr(D)
    for q in o:
        for n, u in sorted(o[q].items(), key=lambda z: -z[1][0]): print(q, f'{n:62s} {u[0]:.2f}', u[1:])
