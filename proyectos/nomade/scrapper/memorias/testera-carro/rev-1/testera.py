"""Testera propia del carro del redler, completa: geometría de todas las piezas (mm). De acá salen el 3D, los planos, la lista de materiales y los datos del cálculo.
x a lo largo de la testera (0 = centro), y vertical (0 = eje de rueda; la barra del riel, en -100), z transversal (750 = centro del riel; el motor, hacia +z).
Uso: python3 testera.py <brep V8> <kl2.brep> <carpeta de salida> [motriz|conducida]. Escribe los STEP, las mallas y el control de choques y de desarme."""
import sys, json, itertools
from math import cos, sin, radians
from pathlib import Path
import cadquery as cq
RHO = 7.85e-6; Z0 = 750.
# ---- parámetros
X0, X1, XL, XF = 1250., 1440., 1068., 1150.           # eje de rueda, punta del cajón, comienzo de la pared lateral y fin del fondo (se solapan 82)
T_AL, T_LAT, T_TAPA, T_FON, T_CAB = 4.8, 19.05, 6.35, 6.35, 19.05
YI, YS, YLB = -82., 138., -105.                      # borde inferior y superior del alma; borde inferior de la pared lateral
HI = 81.                                             # semiancho interior del cajón
LI, LE = (Z0 - HI, Z0 - HI + T_LAT), (Z0 + HI - T_LAT, Z0 + HI)
D_AG, D_AL, D_BR, R_B, ANG = 160., 236., 222., 93., tuple(22.5 + 45 * i for i in range(8))
YT = YS + T_TAPA
Z1, LH = LE[1] + 75.4, 210.; ZK = Z1 + LH / 2        # cara del eje hueco del KL2 y su plano medio; los 75.4 dejan flexible la chapa entre el plegado y las patas
XG, G_Y, G_LG = 990., (-45., 85.), 150.               # garra: centro, alturas de sus 2 M16 (uno sobre otro) y largo
B_BAR, T_BAR, T_SUP, T_GAR, YLAB = 50.8, 19.05, 4.8, 12.7, -176.
YG = YLAB - T_GAR - 6.3                               # borde inferior de la pierna; el labio va a tope contra su cara interna
ZG = Z0 + 90 + .6; ZGE = ZG + T_GAR                  # caras de la pierna de la garra
PX, PZ, YP = (X0 - 110., X0 + 40.), (ZK - 82.5, ZK + 82.5), -180.      # agujeros de las patas del KL2 y su cara de apoyo
# soporte del reductor: una sola chapa plegada en L. La cara vertical rodea la tapa del rodamiento y va a la pared lateral con 4 M16; la horizontal recibe las 4 patas
S_CH = 10.                                           # chaflán de los nervios en el rincón (regla CAR-14)
S_T, S_N, S_D, S_B, S_Y = 12.7, (9.5, 30., 15., 10.), 230., (140., 55.), 85.      # espesor, nervios (espesor, alto hasta pasar la primera fila de patas, alto en la punta y distancia al borde, para poder soldarlos por los dos lados), agujero para la tapa Ø222, bulones (± respecto del eje de rueda) y borde superior
S_W, S_YW, S_X, S_Z = 170., -100., (X0 - 170., X0 + 100.), ZK + 110.   # semiancho de la cara vertical hasta S_YW; de ahí se angosta hasta el ancho de la horizontal, S_X; fin de la horizontal
S_R = 12.                                            # radio de las dos puntas donde el agujero corta el borde de arriba
S_SY = 77.                                           # suplementos entre alma y soporte: semialtura
# ---- ayudas
def cil(d, z, x=X0, y=0.): return cq.Workplane('XY').circle(d / 2).extrude(z[1] - z[0]).translate((x, y, z[0]))
def cx(d, x, y, z): return cq.Workplane('YZ').circle(d / 2).extrude(x[1] - x[0]).translate((x[0], y, z))
def cy(d, y, x, z): return cq.Workplane('XZ').circle(d / 2).extrude(-(y[1] - y[0])).translate((x, y[0], z))
def caja(x, y, z): return cq.Workplane('XY').box(x[1] - x[0], y[1] - y[0], z[1] - z[0], centered=False).translate((x[0], y[0], z[0]))
def polo(a, r=R_B): return X0 + r * cos(radians(a)), r * sin(radians(a))
def une(L):
    w = L[0]
    for q in L[1:]: w = w.union(q)
    return w
def corta(w, L):
    for q in L: w = w.cut(q)
    return w
def zz(s, p, a, c): return tuple(sorted((p + s * a, p + s * c)))
# ---- piezas del cabezal derecho (x > 0). El izquierdo es el mismo, girado o reflejado: todas las piezas tienen plano de simetría
def chaflan(d, z, s, c=2.):                           # tronco de cono que deja un chaflán c × 45° en el borde del agujero d; s: hacia dónde entra. Libra el radio de 1.5 del eje (S-CR48)
    return cq.Workplane(cq.Solid.makeCone(d / 2 + c, d / 2, c, cq.Vector(X0, 0, z), cq.Vector(0, 0, s)))
def rueda():
    pr = [(-35, 42.5), (-35, 65), (-27.5, 65), (-27.5, 85), (-52.5, 85), (-52.5, 114), (-32.5, 114), (-32.5, 100), (32.5, 100), (32.5, 114), (52.5, 114), (52.5, 85), (27.5, 85), (27.5, 65), (35, 65), (35, 42.5)]
    w = cq.Workplane('XY').polyline([(r, z) for z, r in pr]).close().revolve(360, (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (1, 0, 0), 90).translate((X0, 0, Z0))
    w = w.cut(caja((X0 - 11, X0 + 11), (0, 47.9), (Z0 - 40, Z0 + 40))).cut(chaflan(85, Z0 + 35, -1))      # solo contra el collar: del otro lado el casquillo de Ø90 apoya entre Ø85 y Ø90
    return corta(w, [cil(8.5, (Z0 - 36, Z0 - 10), *polo(a, 52.5)) for a in (45, 135, 225, 315)])
Z_RI, Z_RE = LI[0] + 27.6, LE[1] - 27.6              # cara interna de los rodamientos, los dos fijos
Z_SEE = Z_RI - 33.                                   # cara externa del rodamiento fijo = cara del anillo
def eje(motriz):
    a = Z_SEE - 8.; t = [(80, a, Z0 - 33), (85, Z0 - 33, Z0 + 35), (100, Z0 + 35, Z0 + 39), (90, Z0 + 39, Z_RE), (80, Z_RE, Z_RE + 32.4 if motriz else Z_RE + 33 + 2.65 + 5.35)]
    if motriz: t += [(60, Z_RE + 32.4, Z1 - 2), (50, Z1 - 2, Z1 + LH - 10)]
    w = une([cil(d, (p, q)) for d, p, q in t]); f = t[-1][2]
    w = w.cut(cil(85, (Z_SEE - 2.65, Z_SEE)).cut(cil(76.5, (Z_SEE - 3, Z_SEE + 1)))).cut(chaveta_rueda()).cut(cil(14, (a - 1, a + 35)))
    if motriz: return w.cut(chaveta_red()).cut(cil(14, (f - 40, f + 1))), t
    return w.cut(cil(85, (Z_RE + 33, Z_RE + 35.65)).cut(cil(76.5, (Z_RE + 32, Z_RE + 36)))), t
LCR, LCD = 60., 100.                                  # largo de la chaveta de la rueda, con sus puntas redondas, y tramo recto de la del reductor, que suma 7 de punta redonda hacia adentro
def chaveta_rueda(c=LCR / 2 - 11): return caja((X0 - 11, X0 + 11), (33.5, 47.5), (Z0 - c, Z0 + c)).union(cy(22, (33.5, 47.5), X0, Z0 - c)).union(cy(22, (33.5, 47.5), X0, Z0 + c))
def chaveta_red(): return caja((X0 - 7, X0 + 7), (19.5, 28.5), (Z1 + LH - 10 - LCD, Z1 + LH - 10)).union(cy(14, (19.5, 28.5), X0, Z1 + LH - 10 - LCD))
def alojamiento(s, p): return corta(cil(D_BR, zz(s, p, 0, 12)).union(cil(160, zz(s, p, -42.9, 0))).cut(cil(140, zz(s, p, -27.6, 20))).cut(cil(128, zz(s, p, -29.6, 0))).cut(cil(110, zz(s, p, -39.9, 0))).cut(cil(104, zz(s, p, -44, 0))).cut(anillo(158.7, 148.9, *zz(s, p, 9.3, 12))), [cil(13.5, zz(s, p, -1, 13), *polo(a)) for a in ANG])
LUZ = .2                                             # bajo la brida de la tapa: el centrado de 6.8 aprieta el aro (cara a 5.4 de la pared) y la brida no apoya
def tapa(s, p, h, paso):                             # h: hasta dónde entra el centrado, desde la cara de la pared más LUZ
    p += s * LUZ
    t = cil(D_BR, zz(s, p, 12, 24)).union(cil(139.8, zz(s, p, h, 12))).cut(cil(128, zz(s, p, 0, 10.7 if paso else 18)))
    if paso: t = t.cut(cil(104, zz(s, p, 0, 40))).cut(cil(110, zz(s, p, 0, 21)))
    return corta(t, [cil(13.5, zz(s, p, 11, 25), *polo(a)) for a in ANG])
def m12(s, p): p += s * LUZ; return une([cil(12, zz(s, p, -13.5, 26.5), *polo(a)).union(cil(24, zz(s, p, 24, 26.5), *polo(a))).union(cil(19, zz(s, p, 26.5, 34), *polo(a))) for a in ANG])
E_M8 = T_LAT / 2                                      # el M8 va centrado en el canto de la pared
XE = XF + 27.                                          # comienzo de la parte baja de la pared; rincón de R25, tangente en XF + 2
def lateral(z, rosca=False):                          # rosca: 4 M16 del soporte del reductor (pared de afuera de la motriz)
    if rosca: return corta(lateral(z), [cil(14, z, X0 + a * S_B[0], b * S_B[1]) for a in (1, -1) for b in (1, -1)])
    m = z[0] + E_M8 if z == LI else z[1] - E_M8; return corta(caja((XL, X1), (YLB, YS), z).cut(caja((XL - 20, XE), (YLB - 20, YI), (z[0] - 1, z[1] + 1)).edges('>X and >Y').fillet(25)).cut(cil(D_AG, z)), [cil(10.2, z, *polo(a)) for a in ANG] + [cx(6.8, (X1 - 30, X1 + 1), y, m) for y in (-91., 125.)])
def alma(z, L=()):                                   # L: agujeros Ø18 (x, y) de la mitad derecha
    w = caja((-X1, X1), (YI, YS), z); w = corta(w, [cil(D_AL, z, s * X0) for s in (1, -1)])
    return corta(w, [cil(18, z, s * x, y) for s in (1, -1) for x, y in L])
TB = tuple((Z0 + s * (HI - E_M8), y) for s in (-1, 1) for y in (-91., 125.))       # bulones M8 de la tapa de cabecera, roscados en el canto de las paredes (z, y)
def cabecera():
    d = caja((X1, X1 + T_CAB), (YLB, YT), (Z0 - 90, Z0 + 90)).cut(caja((X1 - 1, X1 + 20), (YLB - 1, -95), (700, 800)))
    return corta(d, [cx(9, (X1 - 1, X1 + 20), y, z) for z, y in TB])
def m8():
    e = X1 + T_CAB; return une([cx(8, (e + 1.6 - 45, e + 1.6), y, z).union(cx(13, (e + 1.6, e + 6.9), y, z)).union(cx(16, (e, e + 1.6), y, z)) for z, y in TB])
B_BG, BG_Y = 48., (-70., 116.)                        # garra: una sola barra roscada vertical, de menos de 50 a lo largo del cajón (fatiga cat. C), y sus extremos
def barra_g(): return corta(caja((XG - B_BG / 2, XG + B_BG / 2), BG_Y, (LE[1] - T_BAR, LE[1])), [cil(14, (LE[1] - 20, LE[1] + 1), XG, y) for y in G_Y])
def supl(y): return caja((XG - G_LG / 2, XG + G_LG / 2), (y - B_BAR / 2, y + B_BAR / 2), (LE[1] + T_AL, ZG)).cut(cil(18, (LE[1], ZG + 1), XG, y))
def garra(): return corta(caja((XG - G_LG / 2, XG + G_LG / 2), (YG, 115), (ZG, ZGE)), [cil(18, (ZG - 1, ZGE + 1), XG, y) for y in G_Y])      # la misma en las dos testeras
def labio(): return caja((XG - G_LG / 2, XG + G_LG / 2), (YLAB - T_GAR, YLAB), (Z0 + 35, ZG))
def soporte():
    b = YP - S_T - S_N[1]                                        # la cara vertical baja hasta el borde de abajo de los nervios
    v = cq.Workplane('XY').polyline([(X0 - S_W, S_Y), (X0 + S_W, S_Y), (X0 + S_W, S_YW), (S_X[1], YP), (S_X[1], b), (S_X[0], b), (S_X[0], YP), (X0 - S_W, S_YW)]).close().extrude(S_T).translate((0, 0, ZG))
    w = v.union(caja(S_X, (YP - S_T, YP), (ZGE, S_Z)))
    for x in (S_X[0] + S_N[3], S_X[1] - S_N[3] - S_N[0]): w = w.union(cq.Workplane('YZ').polyline([(YP - S_T, ZGE + S_CH), (YP - S_T - S_CH, ZGE), (b, ZGE), (b, PZ[0] + 15), (YP - S_T - S_N[2], S_Z), (YP - S_T, S_Z)]).close().extrude(S_N[0]).translate((x, 0, 0)))      # nervios por abajo
    w = corta(w, [cil(S_D, (ZG - 1, ZGE + 1))] + [cil(18, (ZG - 1, ZGE + 1), X0 + p * S_B[0], q * S_B[1]) for p in (1, -1) for q in (1, -1)] + [cy(18, (YP - S_T - 1, YP + 1), x, z) for x in PX for z in PZ])
    e = (S_D**2 / 4 - S_Y**2)**.5; return w.edges(cq.selectors.BoxSelector((X0 - e - 1, S_Y - 1, ZG - 1), (X0 + e + 1, S_Y + 1, ZGE + 1), boundingbox=True)).edges('|Z').fillet(S_R)      # el agujero corta el borde de arriba: esas dos puntas van redondeadas
def supl_s(): return une([corta(caja((X0 + p * S_B[0] - 25.4, X0 + p * S_B[0] + 25.4), (-S_SY, S_SY), (LE[1] + T_AL, ZG)).cut(cil(D_AL, (LE[1], ZG + 1))), [cil(18, (LE[1], ZG + 1), X0 + p * S_B[0], q * S_B[1]) for q in (1, -1)]) for p in (1, -1)])
def m16p():                                          # M16 x 60 de las patas: cabeza arriba, sin arandela (no entra); arandela y tuerca abajo
    a = YP + 28.; b = YP - S_T; return une([q for x in PX for z in PZ for q in (cy(16, (a - 60, a), x, z), cy(26, (a, a + 10), x, z), cy(30, (b - 3, b), x, z), cy(26, (b - 16, b - 3), x, z))])
def m16l(L): return une([cil(16, (ZGE + 3 - 45, ZGE + 3), x, y).union(cil(30, (ZGE, ZGE + 3), x, y)).union(cil(26, (ZGE + 3, ZGE + 13), x, y)) for x, y in L])      # M16 x 45 con la cabeza contra la chapa de 12.7: garra y soporte
def m16g(): return m16l([(XG, y) for y in G_Y])
def m16s(): return m16l([(X0 + p * S_B[0], q * S_B[1]) for p in (1, -1) for q in (1, -1)])
RODAM = []
def rodam(a): return cil(140, (a, a + 33)).cut(cil(80, (a - 1, a + 34)))      # envolvente, para los choques
def rodam_skf(a):                                    # CAD de SKF del 22216 E (80 × 140 × 33), eje a lo largo de z
    if not RODAM:
        import lzma, tempfile
        with tempfile.NamedTemporaryFile(suffix='.stp') as f:
            f.write(lzma.open(Path(__file__).resolve().parents[3] / 'cad/SKF-22216-E.stp.xz').read()); f.flush(); RODAM.append(cq.Workplane(cq.Compound.makeCompound(cq.importers.importStep(f.name).solids().vals())).rotate((0, 0, 0), (0, 1, 0), -90))
        b = RODAM[0].val().BoundingBox(); assert abs(b.xlen - 140) < .1 and abs(b.zlen - 33) < .1 and abs(b.zmin) < .1
    return RODAM[0].translate((X0, 0, a))
def retn(a): return cil(110, (a, a + 10)).cut(cil(91.2, (a - 1, a + 11)))      # el agujero deja lugar a la camisa y a su cono (Ø91 a 2 de la pestaña); el labio real llega a Ø90
def oring(s, p): return anillo(156., 148.9, *zz(s, p, 9.3, 12 + LUZ))      # Parker 2-257, 148.82 x 3.53, ya aplastado contra la tapa
def camisa():                                        # CAD de SKF de la Speedi-Sleeve 99352, con la pestaña contra el collar; se recorta el apriete de 0.08 en diámetro contra el eje
    c = cq.importers.importStep(str(Path(__file__).resolve().parents[3] / 'cad/SKF-99352.stp')).rotate((0, 0, 0), (0, 1, 0), -90); b = c.val().BoundingBox(); assert abs(b.xlen - 101.6) < .1 and abs(b.zlen - 13.67) < .1 and abs(b.zmin) < .1
    return c.translate((X0, 0, Z0 + 39)).cut(cil(90, (Z0 + 38, Z0 + 53)))
def see(a): return cil(87, (a, a + 2.5)).cut(cil(76.5, (a - 1, a + 3)))
def anillo(D, d, a, b): return cil(D, (a, b)).cut(cil(d, (a - 1, b + 1)))
def brida(x, V8, n):                                 # contorno y agujeros del CAD V8; espesor único 28.575 (1 1/8 pulgada)
    import glob; s = cq.Workplane(cq.Shape.importBrep(sorted(glob.glob(f'{V8}/*{n}*'))[0])); f = s.faces('>Y').wires().toPending(); c = s.val().BoundingBox()
    w = cq.Workplane(cq.Solid.extrudeLinear(s.faces('>Y').val().outerWire(), s.faces('>Y').val().innerWires(), cq.Vector(0, -28.575, 0)))
    return w.translate((x - (c.xmin + c.xmax) / 2, YT + 28.575 - c.ymax, 0))
def base_larguero(x):                                # BR1-UT3 del CAD V8 (22.23, 4 M16 a ±82 y ±58, centro 36), alargada a 220 de alto para soldarla a la tapa y al fondo
    z = LE[1] + T_AL; w = caja((x - 110, x + 110), (YI, YS), (z, z + T_BL)).edges('|X').edges('<Z').chamfer(4)
    for dx in (-82, 82):
        for y in BL_Y: w = w.cut(cil(14, (z - 1, z + T_BL + 1), x + dx, y))
    return w
def testera(motriz, V8):
    """dict nombre -> (sólido, grupo, cuántas por testera). Lo que se repite del otro lado lleva el nombre terminado en ' ·2'"""
    N = {}; e, _ = eje(motriz)
    H = {'Rueda': rueda(), 'Eje': e, 'Chaveta de la rueda': chaveta_rueda(), 'Anillo Seeger interior': see(Z_SEE - 2.575), 'Casquillo de la rueda': anillo(90, 80, Z_RI, Z0 - 35),
         'Alojamiento interior': alojamiento(-1, LI[0]), 'Alojamiento exterior': alojamiento(1, LE[1]), 'Rodamiento interior': rodam(Z_SEE), 'Rodamiento exterior': rodam(Z_RE),
         'O-ring interior': oring(-1, LI[0]), 'O-ring exterior': oring(1, LE[1]), 'Camisa del retén': camisa(), 'Retén interior': retn(LI[0] + 29.9), 'Retén exterior': retn(LE[1] - 39.9), 'Tapa interior': tapa(-1, LI[0], 5.2, False), 'Tapa exterior': tapa(1, LE[1], 5.2, motriz),
         'Bulones M12 interiores': m12(-1, LI[0]), 'Bulones M12 exteriores': m12(1, LE[1]),
         'Pared lateral interior': lateral(LI), 'Pared lateral exterior': lateral(LE, motriz), 'Tapa de cabecera': cabecera(), 'Bulones M8 de la cabecera': m8(),
         'Barrevías': caja((X1 - 6.35, X1), (-125, -45), (694, 806)).cut(caja((X1 - 8, X1 + 1), (-126, -97), (719, 781))),
         'Barras roscadas de la garra': barra_g(), 'Suplementos de la garra': une([supl(y) for y in G_Y]), 'Pierna de la garra': garra(), 'Labio de la garra': labio(), 'Bulones M16 de la garra': m16g()}
    if motriz:
        H |= {'Retén del reductor': retn(LE[1] + 11 + LUZ), 'Casquillo del reductor': anillo(90, 60, Z_RE + 33, Z1).cut(chaflan(60, Z_RE + 33, 1)), 'Chaveta del reductor': chaveta_red(), 'Tornillo M16 de la punta': une([cil(16, (Z1 + LH - 40, Z1 + LH + 10)), cil(70, (Z1 + LH, Z1 + LH + 10)), cil(26, (Z1 + LH + 10, Z1 + LH + 20))]),
              'Bulones M16 de las patas': m16p(), 'Soporte del reductor': soporte(), 'Suplementos del soporte': supl_s(), 'Bulones M16 del soporte': m16s()}
    else: H['Anillo Seeger exterior'] = see(Z_RE + 33 + .075)
    for k, v in H.items(): N[k] = v; N[k + ' ·2'] = v.mirror('YZ')
    N['Alma interior'] = alma((LI[0] - T_AL, LI[0])); N['Alma exterior'] = alma((LE[1], LE[1] + T_AL), [(XG, y) for y in G_Y] + ([(X0 + p * S_B[0], q * S_B[1]) for p in (1, -1) for q in (1, -1)] if motriz else []))
    N['Tapa superior'] = caja((-X1, X1), (YS, YT), (Z0 - 90, Z0 + 90)); f_ = caja((-XF, XF), (YI - T_FON, YI), (Z0 - 90, Z0 + 90)); P_ = [] if motriz else [q * 612.5 for q in (1, -1)]      # solo la conducida: platina bajo el diafragma y agujero alargado de 42 × 20 en el fondo
    N['Fondo'] = corta(f_, [cq.Workplane('XZ').center(x, Z0).slot2D(42, 20, 90).extrude(-T_FON - 2).translate((0, YI - T_FON - 1, 0)) for x in P_]) if P_ else f_
    N['Diafragmas'] = une([caja((x - 2.4, x + 2.4), (YI, YS), (Z0 - HI, Z0 + HI)) for x in (-XL + 2.4, -612.5, 0, 612.5, XL - 2.4)] + [caja((x - 20, x + 20), (YI, YI + 6.35), (Z0 - 30, Z0 + 30)) for x in P_])
    for s in (1, -1): N[f'Brida de la columna{"" if s > 0 else " ·2"}'] = brida(s * 612.5, V8, 'UT1'); N[f'Brida de la diagonal{"" if s > 0 else " ·2"}'] = brida(s * 1103.3, V8, 'UT2')
    if not motriz:
        for s in (1, -1): N[f'Base del larguero{"" if s > 0 else " ·2"}'] = base_larguero(s * 612.5)
    return {k: v.val() for k, v in N.items()}
def kl2(ruta):
    from OCP.gp import gp_Trsf
    s = cq.Shape.importBrep(ruta).scale(1 / 25.4); out = []
    for M in ([(0, 1, 0, X0 - 1960.3), (0, 0, 1, 6020.3), (1, 0, 0, ZK - 18457.45)], [(0, -1, 0, 1960.3 - X0), (0, 0, 1, 6020.3), (-1, 0, 0, ZK + 18457.45)]):
        T = gp_Trsf(); T.SetValues(*[float(a) for f in M for a in f]); out.append(s.moved(cq.Location(T)))
    return out                                       # el segundo es el mismo reductor girado 180° alrededor de la vertical
def riel():
    b = caja((-1700, 1700), (-157.15, -100), (Z0 - 28.575, Z0 + 28.575)); y = -157.15
    h = caja((-1700, 1700), (y - 11, y), (690, 810)).union(caja((-1700, 1700), (y - 120, y - 109), (690, 810))).union(caja((-1700, 1700), (y - 110, y - 10), (746.75, 753.25)))
    return {'Barra del riel': b.val(), 'HEB 120': h.val()}
T_BL, BL_Y = 22.23, (-22., 94.)                      # base del larguero, solo en la conducida
SOLD = ('Pared', 'Alma', 'Tapa superior', 'Fondo', 'Diaf', 'Barras rosc', 'Brida', 'Base')      # conjunto soldado
if __name__ == '__main__':
    V8, KL, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
    def vol(a, b):
        p, q = a.BoundingBox(), b.BoundingBox()
        if p.xmin >= q.xmax or q.xmin >= p.xmax or p.ymin >= q.ymax or q.ymin >= p.ymax or p.zmin >= q.zmax or q.zmin >= p.zmax: return 0.
        return a.intersect(b).Volume()
    for motriz in [m for m in (True, False) if len(sys.argv) < 5 or sys.argv[4] == ('motriz' if m else 'conducida')]:
        T = testera(motriz, V8); G = {**T, **riel()}; n = 'motriz' if motriz else 'conducida'
        dr = {k: v for k, v in G.items() if not k.endswith('·2')}
        print('==', n, len(T), 'cuerpos;', round(sum(v.Volume() for v in T.values()) * RHO, 1), 'kg')
        rosca = lambda a, b: any(q in a + b for q in ('Bulones', 'Tornillo'))
        print('choques:', {(a, b): round(v) for a, b in itertools.combinations(dr, 2) if (v := vol(dr[a], dr[b])) > (1 if not rosca(a, b) else 1e9)} or 'ninguno')
        print('bulones que tocan otra pieza (mm3; rosca = esperado):', {(a, b): round(v) for a, b in itertools.combinations(dr, 2) if rosca(a, b) and (v := vol(dr[a], dr[b])) > 1})
        def pasa(t, mov, fijas, D):
            print(' ', t, {(a, b) for d in D for a in mov for b in fijas if vol(dr[a].translate(cq.Vector(*d)), dr[b]) > 1} or 'sale libre')
        caj = [k for k in dr if k.startswith(SOLD)] + ['Barra del riel', 'HEB 120']; ii = ['Alojamiento interior', 'Rodamiento interior', 'Retén interior', 'O-ring interior', 'Tapa interior', 'Casquillo de la rueda', 'Anillo Seeger interior']
        ee = [k for k in ('Eje', 'Chaveta de la rueda', 'Alojamiento exterior', 'Rodamiento exterior', 'Retén exterior', 'Camisa del retén', 'O-ring exterior', 'Tapa exterior', 'Retén del reductor', 'Casquillo del reductor', 'Chaveta del reductor', 'Anillo Seeger exterior') if k in dr]
        pasa('alojamiento interior, hacia adentro:', ii, caj + ['Rueda'], [(0, 0, -z) for z in (2, 6, 12, 20, 30, 42, 60)])
        pasa('eje con alojamiento exterior, hacia afuera:', ee, caj + ['Rueda', 'Pierna de la garra', 'Labio de la garra', 'Suplementos de la garra'], [(0, 0, z) for z in range(2, 240, 14)])
        pasa('rueda, por la punta:', ['Rueda'], caj, [(x, 0, 0) for x in range(5, 330, 25)])
        for k, z in (('Rodamiento interior', Z_SEE), ('Rodamiento exterior', Z_RE)):      # se exporta el rodamiento real
            dr[k] = rodam_skf(z).val(); T.pop(k); T.pop(k + ' ·2')
        a = cq.Assembly(name='testera-' + n)
        for k, v in T.items(): a.add(cq.Workplane(v), name=k.replace(' ·2', ' 2'))
        for q in (1, -1):
            for k, z in (('interior', Z_SEE), ('exterior', Z_RE)): a.add(RODAM[0], name=f'Rodamiento 22216 {k}' + ('' if q > 0 else ' 2'), loc=cq.Location(cq.Vector(q * X0, 0, z)))
        a.save(str(OUT / f'testera-{n}.step'))
        M = {}
        for k, v in dr.items():
            V, F = v.tessellate(.25, .25); M[k] = dict(v=[round(c, 2) for p in V for c in p.toTuple()], t=[i for f in F for i in f], kg=round(v.Volume() * RHO, 2))
        for k in ('Alma interior', 'Alma exterior', 'Tapa superior', 'Fondo', 'Diafragmas'): assert k in M
        (OUT / f'mallas-{n}.json').write_text(json.dumps(M))
