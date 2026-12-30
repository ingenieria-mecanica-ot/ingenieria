"""Esquemas de la memoria 2: cajón de la testera. Vista lateral: x desde el centro de la testera, y desde el eje de la rueda. Corte: z desde el plano medio. Medidas en mm, de testera.py."""
from math import *
from esquemas import *
import testera as t
YI, YS, X0, X1, XL, XF, XE = t.YI, t.YS, t.X0, t.X1, t.XL, t.XF, t.XE; TT, TA = t.T_TAPA, t.T_AL; YT = YS + TT; YB = YI - t.T_FON; YLB = t.YLB
XD, XC = 1103.3, 612.5                                            # ejes de la brida de la diagonal y de la columna
def k_(v, d=2): return f'{v:.{d}f}'
def lat(e, x0, x1=X1, rueda=True, brd=True, e_='thick'):
    """Cajón de costado entre x0 y x1."""
    e.linea((x0, YS), (x1, YS), (x1, YLB), (XE, YLB), e=e_).linea((XF, YI), (x0, YI), e=e_).linea((x0, YT), (x1, YT), e='thin').linea((x0, YB), (XF, YB), (XF, YI), e='thin')
    if x0 < XL: e.linea((XL, YS), (XL, YI), (XF, YI), e='thin')
    e.raw(rf'\draw[{e_}] ({XF},{YI}) -- ({XF + 2},{YI}) arc (90:0:25) -- ({XE},{YLB});').cir(X0, 0, 118, e='thin').zig((x0, YB - 12), (x0, YT + 12))
    if rueda: e.cir(X0, 0, 100, e='very thin,dashed').eje((X0, -125), (X0, 170)).eje((X0 - 130, 0), (X0 + 130, 0))
    if brd:
        for xc in (XD, XC):
            if xc - 110 > x0: e.rer(xc - 110, YT, xc + 110, YT + 28.6, paso=2.4, e='thin')
    return e
def plano():
    e = E(15.6, -160, 1560, 'plano cajón'); lat(e, 0); e.eje((0, YB - 30), (0, YT + 60)).tex(0, YT + 64, 'centro', 'south')
    for y in t.G_Y: e.cir(t.XG, y, 9, e='thin')
    e.cota((0, YB), (X0, YB), '1250', -1.0).cota((0, YB), (X1, YB), '1440', -1.4).cota((XL, YB), (X0, YB), '182', -.75).cota((XF, YLB), (X0, YLB), '100', -.25, lado='b').cota((0, YI), (0, YS), '220', .45)
    e.ref((XD, YT + 28.6), (XD - 60, YT + 110), 'brida de la diagonal, 28.6', 'east').ref((XC, YT + 28.6), (XC - 60, YT + 110), 'brida de la columna, 28.6', 'east').ref((X0 + 83, 83), (X1 + 15, YT + 60), 'agujero Ø236', 'west')
    e.ref((t.XG, t.G_Y[1]), (t.XG - 90, 20), 'garra: 2 Ø18', 'east').ref((XL, 60), (XL - 60, -30), 'empieza la pared de 19.05', 'east').ref((XF, YB), (XF - 90, YB - 55), 'termina el fondo', 'east').ref((XF + 12, YI - 8), (X1 + 15, -60), 'rincón R25', 'west')
    return e.ref((400, YT), (330, YT + 60), 'tapa 6.35', 'east').ref((400, YB), (330, YB - 55), 'fondo 6.35', 'east').ref((300, 30), (240, 30), 'alma 4.8', 'east').out()
def dcl(V, D, C, an=12.):
    """Media testera con lo que recibe. Rojo: rueda. Azul: barras que llegan."""
    e = E(an, -120, 1560, 'dcl cajón'); lat(e, 0, brd=False)
    e.fle((X0, YLB - 190), (X0, YLB - 8), f'rueda: ${V}$', R).fle((XD, YT + 180), (XD, YT + 6), f'diagonal{D}', Z).fle((XC, YT + 180), (XC, YT + 6), f'columna{C}', Z)
    e.linea((850, YB - 40), (850, YT + 40), e='thin,dashed', c=R).tex(850, YT + 44, 'corte en $x$', 'south', R).cota((850, YB - 150), (X0, YB - 150), '$1250-x$', -.25)
    return '% esq:dcl\n' + e.out()
def corte_x(an=7.):
    """Lo que queda a la derecha del corte, con los esfuerzos internos en la cara cortada."""
    e = E(an, 600, 1560, 'corte en x'); xc = 850
    e.linea((xc, YS), (X1, YS), (X1, YLB), (XE, YLB)).linea((XF, YI), (xc, YI)).raw(rf'\draw[thick] ({XF},{YI}) -- ({XF + 2},{YI}) arc (90:0:25) -- ({XE},{YLB});').cir(X0, 0, 118, e='thin').linea((xc, YI), (xc, YS), e='very thick', c=Z)
    e.fle((X0, YLB - 170), (X0, YLB - 8), 'rueda', R).fle((XD, YT + 170), (XD, YT + 6), 'diagonal', R).fle((xc - 8, 60), (xc - 150, 60), '', Z).tex(xc - 95, 68, '$N$', 'south', Z).fle((xc - 40, 130), (xc - 40, -30), '', Z).tex(xc - 46, -30, '$V$', 'east', Z).mom(xc, 28, 190, 200, 160, '$M$', Z)
    return '% esq:dcl\n' + e.out()
def seccion_x(x, y=None, txt='', x0=560, an=5.6, tramo=None):
    """Cajón de costado con la sección que se verifica en rojo y el punto donde se mira la tensión."""
    e = E(an, x0 - 30, 1470, f'sección {x:.0f}'); lat(e, x0, rueda=False); e.linea((x, YB - 22), (x, YT + 22), e='thick,dashed', c=R).tex(x, YB - 48, f'$x={x:.0f}$', 'north', R)
    for yy in t.G_Y:
        if x0 < t.XG: e.cir(t.XG, yy, 9, e='thin')
    if tramo: e.linea((tramo[0], YI - 3), (tramo[1], YI - 3), e='ultra thick', c=R)
    if y is not None: e.raw(rf'\fill[{R}] ({x},{y}) circle (9);')
    if txt: e.tex(x - 40 if x - x0 < 250 else x, YT + 42, txt, 'south west' if x - x0 < 250 else 'south', R)
    return e.out()
def caja(e, z=0., pared=False, fondo=True):
    """Sección del cajón: tapa, dos almas y fondo."""
    e.rer(z - 90, YS, z + 90, YT, paso=2.2).rer(z - 85.4, YI, z - 80.6, YS, paso=2.2).rer(z + 80.6, YI, z + 85.4, YS, paso=2.2)
    if fondo: e.rer(z - 90, YB, z + 90, YI, paso=2.2)
    if pared:
        for s in (-1, 1): e.rer(z + s * 80.6, YLB, z + s * 61.55, YS, ang=-45)
    return e
def tens(st, sb, yg, an=4.3, fondo=True):
    """Sección del cajón y reparto lineal de la tensión normal. st, sb: MPa arriba y abajo."""
    e = E(an, -110, 300, 'tensiones'); caja(e, fondo=fondo); x = 170; m = max(abs(st), abs(sb)); f = 70 / m; yc = YI + yg; yb = YB if fondo else YI
    e.eje((-105, yc), (x + 95, yc)).tex(-108, yc + 3, '$y_g$', 'south east').linea((x, yb), (x, YT), e='thin')
    e.macizo([(x, YT), (x + st * f, YT), (x + sb * f, yb), (x, yb)]).linea((x + st * f, YT), (x + sb * f, yb), e='thick', c=R)
    e.tex(x + max(st * f, 0) + 4, YT, f'{st:.1f}', 'west', R).tex(x + max(sb * f, 0) + 4, yb, f'{sb:.1f}', 'west', R)
    return '% esq:tensiones\n' + e.out()
def corte_tau(an=4.2):
    """Corte y torsión en las almas."""
    e = E(an, -130, 130, 'corte almas'); caja(e)
    for s in (-1, 1): e.fle((s * 104, 70), (s * 104, -30), r'$\tau$', R)
    return e.mom(0, 28, 42, 200, -20, '$T$', R).fle((0, YB - 60), (0, YB - 6), '$V$', R).out()
def brida(k, q='', an=4.6):
    """Corte por la brida de la diagonal. k: q (fuerza en cada alma), m (flexión de la brida), w (cordones alma–tapa), c (cordones del contorno)."""
    e = E(an, -135, 135, 'brida ' + k); e.raw(rf'\clip (-135,{YS - 75}) rectangle (135,{YT + 110});'); caja(e, fondo=False); e.rer(-110, YT, 110, YT + 28.6, ang=-45).rec(-4.8, YT + 28.6, 4.8, YT + 95, e='thin').tex(8, YT + 80, 'cartela', 'west')
    if k in ('q', 'm'):
        for s in (-1, 1): e.fle((s * 83, YS - 60), (s * 83, YS - 6), '', Z).tex(92, YS - 40, f'${q}$' if q and s > 0 else '', 'west', Z)
        e.fle((0, YT + 105), (0, YT + 32), '', R)
    if k == 'm': e.cota((-83, YS - 68), (0, YS - 68), '83', -.2).linea((0, YT), (0, YT + 28.6), e='very thick', c=R)
    if k == 'w':
        for s in (-1, 1): e.macizo([(s * 85.4, YS), (s * 85.4, YS - 9), (s * 94.4, YS)], o=.9)
        e.ref((87, YS - 3), (60, YS - 55), 'filete de 4', 'east', R).cota((-83, YS - 68), (83, YS - 68), '$b=166$', -.2)
    if k == 'c':
        for s in (-1, 1): e.macizo([(s * 110, YT), (s * 110, YT + 10), (s * 120, YT)], o=.9)
        e.ref((113, YT + 3), (125, YT + 60), 'filete de 5', 'east', R)
    return e.out()
def pared(k, txt=(), an=6.2):
    """Punta del cajón de costado, con la pared lateral. k: g1 (media vuelta y tapa), g2 (tres cordones), r25, media (media vuelta con la reacción)."""
    e = E(an, 1000, 1560, 'pared ' + k); lat(e, 1030, rueda=False, brd=False); arc = rf'\draw[ultra thick,{R}] ({X0 - 118},0) arc (180:0:118);'
    if k in ('g1', 'media'): e.raw(arc)
    if k == 'g1': e.linea((X0 - 118, YS), (X1, YS), e='ultra thick', c=R).linea((X0 - 118, YB - 25), (X0 - 118, YT + 25), e='thin,dashed', c=R).tex(X0 - 118, YB - 28, '$x=1132$', 'north', R)
    if k == 'g2': e.linea((XL, YI), (XL, YS), (X1, YS), e='ultra thick', c=R).linea((XL, YI), (XF, YI), e='ultra thick', c=R)
    if k == 'r25': e.raw(rf'\draw[ultra thick,{R}] ({XF + 2},{YI}) arc (90:0:25);').linea((XE, YB - 25), (XE, YT + 25), e='thin,dashed', c=R).tex(XE, YT + 28, '$x=1176$', 'south', R)
    if k == 'arco': e.raw(rf'\draw[ultra thick,{R}] ({X0 - 100},{-sqrt(118**2 - 100**2)}) arc ({180 + degrees(acos(100 / 118))}:{180 - degrees(acos(100 / 118))}:118);').linea((X0 - 118, YB - 25), (X0 - 118, YT + 25), e='thin,dashed', c=R).tex(X0 - 121, YT + 28, '$x=1132$', 'south east', R).linea((XF, YB - 25), (XF, YT + 25), e='thin,dashed', c=R).tex(XF + 3, YT + 28, '$x=1150$', 'south west', R)
    if k == 'm12':
        for i in range(8): a = radians(22.5 + 45 * i); e.cir(X0 + 93 * cos(a), 93 * sin(a), 12, e='very thick', c=R)
        for u_, l_, k_ in ((93 * cos(pi / 8), '$x=1164$', 'south east'), (93 * cos(3 * pi / 8), '$x=1214$', 'south west')): e.linea((X0 - u_, YB - 25), (X0 - u_, YT + 25), e='thin,dashed', c=R).tex(X0 - u_, YT + 28, l_, k_, R)
    if k == 'media': e.fle((X0, -150), (X0, -8), txt[0] if txt else '$R$', R)
    for i, (x, y, s) in enumerate(txt[1:] if k == 'media' else txt): e.tex(x, y, s, 'west', R)
    return e.out()
def planta(k='', an=5.):
    """Pared lateral vista desde arriba: viga entre el diafragma y la cabecera con el empuje lateral."""
    e = E(an, 1010, 1500, 'planta ' + k); e.rer(XL, 0, X1, 19.05, paso=2.4).rer(XL - 6.35, -60, XL, 19.05, ang=-45).rer(X1, -60, X1 + 19.05, 19.05, ang=-45).eje((X0, -70), (X0, 90))
    e.fle((X0, -75), (X0, -4), '$H$', R).fle((XL - 3, 108), (XL - 3, 24), r'$\alpha H$', Z).fle((X1 + 9, 108), (X1 + 9, 24), r'$\beta H$', Z).cota((XL, 19.05), (X0, 19.05), '$s_1=182$', .75).cota((X0, 19.05), (X1, 19.05), '$s_2=190$', .75)
    e.tex(XL, -66, 'diafragma', 'north').tex(X1 + 10, -66, 'cabecera', 'north')
    if k == 'r': e.linea((XE, -8), (XE, 27), e='thick,dashed', c=R).tex(XE, -16, '1176', 'north', R)
    if k == 'm12': e.linea((X0 - 35.6, -8), (X0 - 35.6, 27), e='thick,dashed', c=R).tex(X0 - 40, -16, '1214', 'north east', R)
    if k == 'a': e.linea((XL, 0), (XL, 19.05), e='ultra thick', c=R)
    if k == 'b': e.linea((X1, 0), (X1, 19.05), e='ultra thick', c=R)
    return e.out()
def cabecera(an=4.6):
    """Tapa de cabecera vista desde arriba: apoya en las dos paredes y recibe el golpe en 56 de ancho."""
    e = E(an, -120, 120, 'cabecera'); e.rer(-90, 0, 90, 19.05, paso=2.4).rer(-80.6, -70, -61.55, 0, ang=-45).rer(61.55, -70, 80.6, 0, ang=-45)
    for i in range(5): e.fle((-28 + 14 * i, 75), (-28 + 14 * i, 22), '', R)
    return e.tex(34, 60, '$F$', 'west', R).cota((-28, 19.05), (28, 19.05), '$a=56$', 1.3).cota((-74.65, -70), (74.65, -70), '$l=149.3$', -.3).out()
def base(k='', an=5.):
    """Corte por la base del larguero: placa de 22.23 contra el alma, soldada a la tapa y al fondo."""
    e = E(an, -20, 260, 'base ' + k); caja(e, z=80); zb = 165.4; e.rer(zb, YI, zb + 22.23, YS, ang=-45).filete(zb, YS, 4, 1, 1).filete(zb, YI, 4, 1, -1)
    for y in t.BL_Y: e.eje((zb - 14, y), (zb + 60, y))
    if k == 't': e.fle((zb + 80, 28), (zb + 30, 28), '$N$', R).mom(zb + 45, 28, 34, -60, 60, '$M_v$', R, en=.88).fle((zb + 11, YT + 12), (zb + 11, YT + 55), '', Z).tex(zb + 16, YT + 40, '$F_t$', 'west', Z)
    if k == 'f': e.fle((zb + 80, 28), (zb + 30, 28), '$N$', R).mom(zb + 45, 28, 34, -60, 60, '$M_v$', R, en=.88).fle((zb + 11, YB - 12), (zb + 11, YB - 55), '', Z).tex(zb + 16, YB - 40, "$F_t'$", 'west', Z)
    if k == 'r':
        for y in t.BL_Y: e.macizo([(zb + 3, y - 8), (zb + 22.23, y - 8), (zb + 22.23, y + 8), (zb + 3, y + 8)], o=.6)
        e.ref((zb + 12, t.BL_Y[1]), (zb + 40, YT + 30), 'rosca: 16 útiles', 'west', R)
    if k == 'fb':
        e.fle((zb + 24, t.BL_Y[1]), (zb + 70, t.BL_Y[1]), '', R).tex(zb + 72, t.BL_Y[1], '$2\\,T_u$', 'west', R).fle((zb + 60, YS), (zb + 24, YS), '', Z).fle((zb + 60, YI), (zb + 24, YI), '', Z)
        e.cota((zb + 22.23, t.BL_Y[1]), (zb + 22.23, YS), '$a_1$', -.9).cota((zb + 22.23, YI), (zb + 22.23, t.BL_Y[1]), '$a_2$', -.9)
    return e.out()
def base_frente(an=4.4, cotas=False):
    """Base del larguero de frente, con sus cuatro bulones."""
    e = E(an, -150, 170, 'base frente'); e.rec(-110, YI, 110, YS).eje((0, YI - 12), (0, YS + 12))
    for x in (-82, 82):
        for y in t.BL_Y: e.cir(x, y, 8, e='thin').eje((x - 13, y), (x + 13, y))
    e.cota((-82, t.BL_Y[0]), (82, t.BL_Y[0]), r'\hspace{9mm}164', -1.25).cota((110, t.BL_Y[0]), (110, t.BL_Y[1]), '116', -.3)
    if cotas: e.cota((-110, YS), (110, YS), '220', .3).cota((-110, YI), (-110, YS), '220', .35).ref((82, t.BL_Y[1]), (60, 40), '4 M16', 'east')
    else: e.raw(rf'\fill[{R}] (82,{t.BL_Y[1]}) circle (8);')
    return e.out()
def base_plano():
    e = E(11.5, -200, 520, 'base plano'); e.rec(-110, YI, 110, YS).eje((0, YI - 12), (0, YS + 12))
    for x in (-82, 82):
        for y in t.BL_Y: e.cir(x, y, 8, e='thin').eje((x - 13, y), (x + 13, y))
    e.cota((-82, t.BL_Y[0]), (82, t.BL_Y[0]), r'\hspace{9mm}164', -.95).cota((110, t.BL_Y[0]), (110, t.BL_Y[1]), '116', -.3).cota((110, t.BL_Y[1]), (110, YS), '44', -.3).cota((-110, YS), (110, YS), '220', .3).cota((-110, YI), (-110, YS), '220', .35)
    e.ref((82 + 5.6, t.BL_Y[0] - 5.6), (120, YI - 30), '4 M16 roscados', 'west').tex(0, YI - 55, 'Vista de frente', 'north')
    z = 300; caja(e, z=z); zb = z + 85.4; e.rer(zb, YI, zb + 22.23, YS, ang=-45).filete(zb, YS, 4, 1, 1).filete(zb, YI, 4, 1, -1).cota((zb, YI), (zb + 22.23, YI), '22.23', -.5, lado='b')
    e.ref((zb + 2, YS + 2), (zb + 50, YS + 40), 'filete de 4 contra la tapa', 'west').ref((zb + 2, YI - 2), (zb + 50, YI + 30), 'filete de 4 contra el fondo', 'west').ref((z + 83, 30), (zb + 50, 60), 'alma, sin cordón', 'west').tex(z, YI - 55, 'Corte', 'north')
    return e.out()
def diafragma(k='', an=0):
    """Corte del cajón por el diafragma de la columna: platina soldada al fondo por un agujero alargado."""
    e = E(an or (4.4 if k else 5.4), -120, 120 if k else 200, 'diafragma ' + k); caja(e); e.rec(-80.6, YI + 6.35, 80.6, YS, e='thin').rer(-20, YI, 20, YI + 6.35, ang=-45).rec(-21, YB, 21, YI, e='thin', f='fill=white')
    if k: e.tex(0, 30, 'diafragma')
    else: e.ref((0, 30), (100, 60), 'diafragma', 'west').ref((15, YI + 3), (100, YI + 30), r'platina $6.35\times40\times60$', 'west').ref((18, YB + 3), (100, YB - 20), r'agujero de $42\times20$ en el fondo', 'west')
    if k == 'w': e.macizo([(-21, YI), (-21, YB), (-14, YI)], o=.9).macizo([(21, YI), (21, YB), (14, YI)], o=.9).ref((19, YI - 2), (30, YB - 35), 'filete de 4', 'west', R)
    return e.out()
