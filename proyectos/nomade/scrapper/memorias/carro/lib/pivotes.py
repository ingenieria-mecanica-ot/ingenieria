"""Pivote del redler (PV, placa EN1) y soporte del pistón (PT, placa EN11), con la horquilla y los bulones del lado del redler (EN2, EN3, EN7).
Geometría: STEP V8 (24 dic 2026). Fuerzas en los pasadores: barras rígidas RPI/RPD y vástagos M131/M132 de RISA V15 Pistones.
AISC 360-22: D5 (placa con pasador), J7 (aplastamiento), J3 (bulones), J2 (filetes), J4/F11 (chapa). Uso: python3 pivotes.py"""
import pickle, json, math
import numpy as np
import calc_nudos as C
B, V = C.B, C.V
FY, FU = B.FY_F24, B.FU_F24
FYP, FUP = 225.0, 360.0                                                  # pasadores: piso F-24 de 16 a 40 mm (S-CR24, a definir)
FNT, FNV = 780.0, 469.0                                                  # tabla J3.2, Grupo 150 (10.9), rosca en el plano de corte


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


def pv(X, Y, Z, cs, t=15.88, nerv=False):
    """X, Y (eje del pasador), Z en kN sobre la placa EN1."""
    P = math.hypot(X, Z); r = {'EN1, ' + k: v for k, v in oreja(P, 40, 40.5, [(t, 29.7)], 29.7).items()}
    r.update({'EN2, ' + k: v for k, v in oreja(P / 2, 40, 40.5, [(15.88, 29.7)], 29.7).items()})
    r.update(pasador(P, 40, (20.5 * 22 / 42.5)))
    e = 60.0; b = 40 + 2 * e * math.tan(math.radians(30)); w = min(b / 2, 74) + b / 2      # ancho de Whitmore a la cara superior del larguero
    n = abs(Z) * 1e3 / (.9 * FY * w * t); v = math.hypot(X, Y) * 1e3 / (.6 * FY * w * t); mx = abs(X) * e * 1e3 / (.9 * FY * t * w ** 2 / 4)
    if not nerv: r['EN1, flexión lateral sobre el larguero'] = interp(abs(Y) * e * 1e3 / (.9 * FY * w * t ** 2 / 4) + mx, n, v, 0, 0)
    else:                                                                # nervios EN1-N: 2 pares de PL 9,53 × 32 × 50 sobre el larguero, a los costados del pasador
        L = 140.0; tw = 6.35 * B.K_T; M1 = abs(Y) * e / 2                 # luz entre nervios; momento por par [kN·mm]
        r['nervios EN1-N, flexión en la base'] = M1 * 1e3 / (.9 * FY * 9.53 * (t + 64) ** 2 / 4)
        r['EN1 entre nervios, flexión'] = abs(Y) * 1e3 * L / 8 / (.9 * FY * 80 * t ** 2 / 4) + n ** 2
        fb = M1 / (t + 2 * 21)                                           # cupla entre los dos nervios de un par, en el centro de su cordón de base [kN]
        r['filete z5 de los nervios al larguero'] = V.filete(fb * 1e3 / (2 * 22), 5, cs, Fy_base=B.FY_TUBO)['dcr']
        r['filete z5 de los nervios a EN1'] = V.filete(math.hypot(abs(Y) / 4, fb) * 1e3 / (2 * 40), 5, cs)['dcr']
        r['pared lateral del larguero bajo los nervios (J10-2)'] = fb * 1e3 / (B.FY_TUBO * tw * (5 * 1.5 * tw + 9.53))
    sg = [((x0, y, z), (x1, y, z)) for y in (-t / 2, t / 2) for z in (-60, -140) for x0, x1 in ((-189, 40),)] + \
         [((x, y, -339), (x, y, -141)) for y in (-t / 2, t / 2) for x in (-40, 40)]         # ranuras en el larguero M16 (230) y en la columna M21 (199)
    Pw, w_ = V.lineas(sg); c = (Pw * w_[:, None]).sum(0) / w_.sum(); F = np.array([X, Y, Z]) * 1e3; q = V.grupo(Pw, w_, F, np.cross(-c, F))[0]
    f = V.filete(q, 5, cs, Fy_base=B.FY_TUBO); r['filetes z5 de EN1 a los tubos'] = f['dcr']
    r['pared de los tubos junto al filete'] = q / (.75 * .6 * B.FU_TUBO * 6.35 * B.K_T)
    # lado del redler: 4 M20 a la placa del fabricante
    H = [(-16, 166), (70, 216), (-66, 252), (20, 302)]; vb, tb = bulones_plano(X, Z, (0, 0), H, Y, abs(Y) * 202.5, 100.0)
    r.update({'EN2, ' + k: v for k, v in m20(vb, tb, 15.88).items()})
    A = [(150 * 15.88, 7.94), (2 * 15.88 * 60, 45.88)]; yg = sum(a * y for a, y in A) / sum(a for a, _ in A)
    I = 150 * 15.88 ** 3 / 12 + A[0][0] * (yg - 7.94) ** 2 + 2 * 15.88 * 60 ** 3 / 12 + A[1][0] * (45.88 - yg) ** 2
    r['EN2 con sus dos nervios, flexión en la primera fila'] = abs(Y) * 152e3 / (.9 * FY * I / (75.88 - yg)) + P * 1e3 / (.9 * FY * (A[0][0] + A[1][0]))
    return r


def pt(N, cs):
    """N: axil del vástago (+ compresión). Horquilla del cilindro sobre EN11 (15,88) + EN13 (9,53, Ø64)."""
    P = abs(N); r = {'EN11, ' + k: v for k, v in oreja(P, 25, 26, [(15.88, 16.0), (9.53, 19.0)], 16.0).items()}
    r['corte del pasador del cilindro'] = pasador(P, 25, 0)['corte del pasador']
    ux, uz = .7725, .635; F = P * 1e3 * np.array([ux, 0, uz]); y0 = 38.3      # el eje del vástago en RISA está a 38,3 mm del plano de EN11
    # eje a través de la garganta de EN11 entre el ojo y los tubos: ancho 118 mm a 55 mm del ojo
    r['EN11, tracción y flexión fuera del plano'] = P * 1e3 * y0 / (.9 * FY * 118 * 15.88 ** 2 / 4) if 0 else P * 1e3 / (.9 * FY * 118 * 15.88) + P * 1e3 * 8.7 / (.9 * FY * 118 * 15.88 ** 2 / 4)
    sg = []                                                              # ranuras: M80 (110), M129 (101), M207 (85), M183 (40) sobre EN11
    for a, b in (((-350, 3565), (-350, 3674)), ((-292, 3663), (-207, 3609)), ((-487, 3580), (-423, 3636))):
        d = np.subtract(b, a) / np.linalg.norm(np.subtract(b, a)); n = np.array([-d[1], d[0]]) * 25
        for s in (1, -1):
            for y in (-7.94, 7.94): sg.append(((a[0] + s * n[0], y, a[1] + s * n[1]), (b[0] + s * n[0], y, b[1] + s * n[1])))
    Pw, w = V.lineas(sg); c = (Pw * w[:, None]).sum(0) / w.sum(); q = V.grupo(Pw, w, F, np.cross(np.array([-255, y0, 3740]) - c, F))[0]
    r['filetes z3 de EN11 a los tubos'] = V.filete(q, 3, cs, Fy_base=B.FY_TUBO)['dcr']; r['pared de los tubos junto al filete'] = q / (.75 * .6 * B.FU_TUBO * 3.2 * B.K_T)
    vb, tb = bulones_plano(ux * P, uz * P, (210, 4171), [(409, 4298), (459, 4211), (496, 4348), (546, 4261)], 0, P * 17.8, 100.0)
    r.update({'EN7, ' + k: v for k, v in m20(vb, tb, 15.88).items()}); r.update({'EN7, ' + k: v for k, v in oreja(P, 25, 26, [(15.88, 23.0)], 23.0).items()})
    return r


def correr(D, **k):
    out = {'PV': {}, 'PT': {}}
    for i, l in enumerate(D['LC']):
        cs = C.caso(l)
        if not cs: continue
        for lado, r, v in (('N60', 'RPI', 'M131'), ('N14', 'RPD', 'M132')):
            s = D['S'][r][i, 4]
            for q, res in (('PV', pv(s[2], -s[1], s[0], cs, **k)), ('PT', pt(D['S'][v][i, 0, 0], cs))):
                for n, u in res.items():
                    if u > out[q].get(n, (-1,))[0]: out[q][n] = (float(u), lado, C.LC[l].strip(' "'))
    return out


if __name__ == '__main__':
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb'))
    for nom, k in (('CAD', {}), ('EN1 22,2', dict(t=22.23)), ('con nervios', dict(nerv=True))):
        o = correr(D, **k); print('==', nom)
        for q in o:
            for n, u in sorted(o[q].items(), key=lambda z: -z[1][0])[:14 if nom == 'CAD' else 9]:
                if nom == 'CAD' or q == 'PV': print(q, f'{n:58s} {u[0]:.2f}', u[1:])
