"""Esquemas de la memoria 4: garra antivuelco. Corte: z horizontal desde el eje del riel, y vertical desde el eje de la rueda. Medidas en mm, de testera.py."""
from math import *
from esquemas import *
import testera as t
ZA = t.LE[1] - t.Z0; ZP = t.ZG - t.Z0; ZE = t.ZGE - t.Z0; ZB = ZA - t.T_BAR; ZL = 35.; YL = t.YLAB; YG = t.YG; Y1, Y2 = t.G_Y; B1, B2 = t.BG_Y; YT = 115.
YF = YL + 7.85                                                    # cara de abajo del ala del riel
def k_(v, d=2): return f'{v:.{d}f}'
def corte(e, riel=True, bul=True):
    e.rer(ZA, t.YI, ZA + t.T_AL, t.YS, paso=2.2).rer(ZB, B1, ZA, B2, ang=-45).rer(ZP, YG, ZE, YT).rer(ZL, YL - t.T_GAR, ZP, YL, ang=-45)
    e.rec(ZA - 60, t.YS, ZA + t.T_AL, t.YS + t.T_TAPA, e='thin').rec(ZA - 60, t.YI - t.T_FON, ZA + t.T_AL, t.YI, e='thin').filete(ZP, YL, 5, -1, 1).filete(ZP, YL - t.T_GAR, 5, -1, -1)
    for y in (Y1, Y2):
        e.rec(ZA + t.T_AL, y - 25.4, ZP, y + 25.4, e='thin')
        if bul: e.eje((ZB - 12, y), (ZE + 22, y)).rec(ZE, y - 12, ZE + 10, y + 12, e='thin', f='fill=white')
    if riel: e.rec(-8, YF, 60, YF + 11, e='thin').rec(-3.25, YF - 60, 3.25, YF, e='thin').rec(-8, YF + 11, 28.6, YF + 30, e='thin').zig((-8, YF + 36), (-8, YF - 64))
    return e
def plano():
    e = E(15.4, -330, 300, 'plano garra'); X = -190
    e.rec(X - 75, YG, X + 75, YT).linea((X - 75, YL), (X + 75, YL), e='thin,dashed').linea((X - 75, YL - t.T_GAR), (X + 75, YL - t.T_GAR), e='thin,dashed')
    for y in (Y1, Y2): e.cir(X, y, 9).eje((X - 16, y), (X + 16, y))
    e.eje((X, YG - 12), (X, YT + 12)).cota((X - 75, YT), (X + 75, YT), '150', .35).cota((X - 75, YG), (X - 75, YT), k_(YT - YG, 0), .45).cota((X + 75, Y1), (X + 75, Y2), '130', -.4).cota((X + 75, Y2), (X + 75, YT), '30', -.4)
    e.ref((X + 6.4, Y1 - 6.4), (X + 30, Y1 - 60), '2 Ø18', 'west').tex(X, YG - 22, 'Vista de frente', 'north')
    corte(e); e.cota((ZP, YT), (ZE, YT), '12.7', .3, lado='b').cota((ZL, YL - t.T_GAR), (ZP, YL - t.T_GAR), k_(ZP - ZL, 1), -.35).cota((ZL, YL - t.T_GAR), (ZL, YL), '12.7', .3, lado='a').cota((ZB, B1), (ZB, B2), '186', .4)
    e.ref((ZA + 2.4, 20), (190, 30), 'alma del cajón 4.8', 'west').ref((ZB + 8, 100), (190, 125), r'barra roscada $48\times19.05$', 'west').ref((ZA + 7, Y2 + 20), (190, 150), 'suplemento 4.8', 'west').ref((ZE + 10, Y1), (190, Y1), 'M16 8.8', 'west')
    e.ref((ZP - 3, YL + 3), (190, YL + 40), 'filete de 5, los dos lados', 'west').ref((40, YF + 5), (190, YF - 40), 'ala del riel HEB 120', 'west').ref((20, YF + 20), (190, YF + 60), 'barra de rodadura', 'west')
    e.cota((60, YL), (60, YF), '7.8', -.3, lado='b').tex(ZP - 20, YG - 22, 'Corte por la garra', 'north')
    return e.out()
def vuelco(F0, F):
    """Testera a punto de volcar, de costado."""
    e = E(11.5, -1900, 1900, 'vuelco'); e.rec(-1440, 0, 1440, 220)
    for x in (-1250, 1250): e.cir(x, 82, 118)
    e.fle((1250, 250), (1250, 640), '', R).tex(1250, 660, f'$F_0={k_(F0)}$', 'south', R).fle((990, 0), (990, -380), '', Z).tex(990, -400, f'garra: $F={k_(F)}$', 'north', Z).fle((-1250, -400), (-1250, -45), f'apoyo: ${k_(F - F0)}$', Z)
    e.cota((-1250, -560), (990, -560), '1250 + 990', -.3).cota((-1250, 700), (1250, 700), '2500', .55)
    return '% esq:dcl\n' + e.out()
def garra(k='', F=0., V=0., T=0., M=0., an=4.6):
    """Corte de la garra con lo que se verifica en rojo. k: dcl, M, w, V, T, r, d, b, fb, al."""
    x0, x1, y0, y1, an = {'M': (-15, 175, YG - 12, YF + 75, 5.), 'w': (-15, 240, YG - 12, YF + 75, 5.6), 'V': (30, 170, Y2 - 60, t.YS + 14, 4.4), 'r': (-80, 150, Y2 - 45, t.YS + 14, 5.), 'd': (30, 230, Y2 - 45, t.YS + 14, 5.),
                          'al': (30, 230, Y2 - 30, t.YS + 14, 5.), 'T': (0, 170, YG - 5, t.YS + 12, 3.4), 'b': (-60, 240, YG - 5, t.YS + 12, 5.6), 'fb': (-60, 150, t.YI - 60, t.YS + 60, 3.6)}.get(k, (-75, 190, -1e3, 1e3, an))
    e = E(an, x0, x1, 'garra ' + k); e.raw(rf'\clip ({x0},{y0}) rectangle ({x1},{y1});') if y0 > -999 else None; corte(e, riel=k in ('dcl', 'M', 'w'), bul=k != 'al')
    if k in ('dcl', 'M', 'w'): e.fle((ZL + 3, YL + 55), (ZL + 3, YL + 1), f'$F={k_(F)}$' if F else '$F$', R)
    if k == 'dcl':
        for y, s in ((Y1, 1), (Y2, -1)): e.fle((ZE + 16, y - 34), (ZE + 16, y - 4), f'${k_(V)}$', Z).fle((ZE + 50 if s > 0 else ZE + 14, y + 8), (ZE + 14 if s > 0 else ZE + 50, y + 8), f'${k_(T)}$', Z, 'west' if s > 0 else 'south west')
        e.cota((ZL + 3, YL - t.T_GAR), ((ZP + ZE) / 2, YL - t.T_GAR), '$e$', -.5)
    if k == 'M': e.mom((ZP + ZE) / 2, YL - 6, 24, 250, 20, '', R).tex(ZE + 22, YL + 14, f'$M={k_(M, 3)}$', 'west', R).macizo([(ZP, YL - t.T_GAR), (ZE, YL - t.T_GAR), (ZE, YL), (ZP, YL)])
    if k == 'w': e.macizo([(ZP, YL), (ZP - 9, YL), (ZP, YL + 9)], o=.9).macizo([(ZP, YL - t.T_GAR), (ZP - 9, YL - t.T_GAR), (ZP, YL - t.T_GAR - 9)], o=.9).ref((ZP - 4, YL + 4), (130, YL + 45), 'dos filetes de 5', 'west', R)
    if k == 'V':
        for y in (Y1, Y2): e.fle((ZE + 28, y - 40), (ZE + 28, y - 4), '', R).tex(ZE + 34, y - 22, '$V$', 'west', R).linea((ZP, y - 9), (ZP, y + 9), e='very thick', c=R)
    if k == 'T': e.fle((ZE + 12, Y1), (ZE + 55, Y1), '', R).tex(ZE + 57, Y1, '$T$', 'west', R).fle((ZE + 55, Y2), (ZE + 12, Y2), '$T$', R).cota((ZB - 6, Y1), (ZB - 6, Y2), '130', .35)
    if k == 'r':
        for y in (Y1, Y2): e.macizo([(ZB + 3, y - 8), (ZA, y - 8), (ZA, y + 8), (ZB + 3, y + 8)], o=.6)
        e.ref((ZB + 10, Y2), (ZB - 30, Y2 + 30), 'rosca: 16 útiles', 'east', R)
    if k == 'd': e.linea((ZP, Y1 - 25.4), (ZP, Y1 + 25.4), e='very thick', c=R).linea((ZP, Y2 - 25.4), (ZP, Y2 + 25.4), e='very thick', c=R).ref((ZP, Y2 + 20), (135, Y2 + 45), 'caras que rozan', 'west', R)
    if k == 'b': e.linea((ZA, B1), (ZA, B2), e='very thick', c=R).ref((ZA, -20), (ZE + 20, -20), 'dos filetes de 4', 'west', R).cota((ZB, B1), (ZB, B2), '$l_b=186$', .35)
    if k == 'fb':
        e.fle((ZB - 40, Y1), (ZB - 2, Y1), '$T$', R).fle((ZB - 2, Y2), (ZB - 40, Y2), '', R).tex(ZB - 42, Y2, '$T$', 'east', R)
        d_ = 1 if Y1 > Y2 else -1; xa, xb = ZB + 9 + 24 * d_, ZB + 9 - 24 * d_; e.fle((xa, t.YS + 12), (xb, t.YS + 12), '', Z).tex(ZB + 9, t.YS + 18, r'tapa: $T\cdot130/220$', 'south', Z).fle((xb, t.YI - 12), (xa, t.YI - 12), '', Z).tex(ZB - 22, t.YI - 12, r'fondo: $T\cdot130/220$', 'east', Z)
    if k == 'al': e.macizo([(ZA, B2), (ZA + t.T_AL, B2), (ZA + t.T_AL, t.YS), (ZA, t.YS)], o=.8).ref((ZA + 2.4, (B2 + t.YS) / 2), (135, t.YS - 5), f'alma sola, {t.YS - B2:.0f}', 'west', R)
    return ('% esq:dcl\n' if k == 'dcl' else '') + e.out()
def frente():
    """Pierna de frente: distancia libre al borde."""
    e = E(4.2, -120, 120, 'pierna frente'); e.rec(-75, 20, 75, YT).zig((-75, 20), (75, 20)).cir(0, Y2, 9).eje((-16, Y2), (16, Y2)).eje((0, Y2 - 16), (0, YT + 8))
    e.cota((0, Y2 + 9), (0, YT), '$l_c$', .45, R).fle((30, Y2 - 40), (30, Y2 - 6), '$V$', R)
    return e.out()
def voladizo(F0):
    """Punta del cajón con la rueda en el aire."""
    e = E(6.4, 850, 1500, 'voladizo'); e.rec(900, t.YI, 1440, t.YS).zig((900, t.YI - 20), (900, t.YS + 20)).cir(1250, 0, 100, e='thin').eje((990, t.YI - 60), (990, t.YS + 30))
    e.fle((1250, t.YS + 10), (1250, t.YS + 110), '', R).tex(1262, t.YS + 60, f'$F_0={k_(F0)}$', 'west', R).fle((990, t.YI - 10), (990, t.YI - 110), '', Z).tex(980, t.YI - 60, 'garra', 'east', Z).cota((990, t.YI - 130), (1250, t.YI - 130), '260', -.3).linea((990, t.YI), (990, t.YS), e='very thick', c=R)
    return e.out()
def riel(k, F=0.):
    """Riel HEB 120 con el labio: ala o alma en rojo."""
    e = E(4.4, -95, 125, 'riel ' + k); e.rer(-60, -11, 60, 0).rer(-3.25, -109, 3.25, -11, ang=-45).rer(-60, -120, 60, -109).rec(-28.6, 0, 28.6, 30, e='thin').rec(22, -32, 78, -19, e='thin')
    e.fle((58, -62), (58, -33), f'$F={k_(F)}$' if F else '$F$', R).cota((0, 30), (60, 30), '60', .3)
    if k == 'ala': e.linea((3.25, -11), (3.25, 0), e='very thick', c=R).cota((3.25, -11), (60, -11), '56.75', -.75, R)
    else: e.linea((-3.25, -11), (3.25, -11), e='very thick', c=R).ref((-3.25, -60), (-40, -70), 'alma 6.5', 'east')
    return e.out()
