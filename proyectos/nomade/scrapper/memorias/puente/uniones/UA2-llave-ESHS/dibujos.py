"""Esquemas de cada verificación de la llave superior (UA-2). Vista lateral: (z, y) del STEP, con y desde el borde inferior de las chapas y z = 0 en
la junta; columna E a la izquierda (z = -79) y H a la derecha (z = 79). Solo dibuja: los valores entran ya calculados."""
import math
import numpy as np
import calc as K
from esquemas import E, R, Z, N, mohr, diagramas
from dibujos_u import kn, registrar, filete

Y0 = 165.; HT = K.H_CH; F5 = [y - Y0 for y in K.FILAS[:5]]; FT = [y - Y0 for y in K.FILAS]
P0 = lambda c: [(z, y - Y0) for y, z in c['cont']]


def detalle(ch='ES', ancho=4.0, nom='grupo inferior', x0=-200, x1=130, alto=300):
    """Extremo inferior de una chapa con las cinco filas de abajo; la columna, a su lado."""
    e = E(ancho, x0, x1, nom); s = -1 if ch == 'ES' else 1
    b = [(z * (1 if ch == 'ES' else 1), y) for z, y in P0(K.ES if ch == 'ES' else K.HS)]
    zl = max(z for z, _ in b) if ch == 'ES' else min(z for z, _ in b); c = 12.7 * (-s)
    e.linea((s * 159, 0), (zl - c, 0), (zl, 12.7), (zl, alto)); e.zig((s * 159, alto), (zl, alto)) if s > 0 else e.zig((s * 159, alto), (zl, alto))
    e.linea((s * 79, -14), (s * 79, alto + 10), e='thin').linea((s * 159, -14), (s * 159, alto + 10), e='thin')
    for y in F5:
        for z in K.COLS: e.cir(z, y, 11)
    return e


def cuerpo_libre(P=44., ancho=4.6):
    """ES cortada en la cara de la columna: P vertical en la junta (rojo) y lo que devuelve la columna (azul)."""
    e = E(ancho, -190, 190, 'cuerpo libre'); H = 300
    e.linea((-79, 0), (38.3, 0), (51, 12.7), (51, H)).zig((-79, H), (51, H)).linea((-79, 0), (-79, H), e='very thick', c=Z)
    for y in F5:
        for z in K.COLS: e.cir(z, y, 11)
    e.eje((0, -30), (0, H + 60)).fle((0, H + 95), (0, H + 12)).tex(8, H + 74, f'$F_y={P:.0f}$ kN', 'west', R)
    e.fle((-100, 90), (-100, 190), c=Z).tex(-106, 140, f'{P:.0f} kN', 'east', Z).mom(-79, 250, 34, 100, 260, c=Z).tex(-122, 262, f'${P * .079:.2f}$ kN·m', 'east', Z)
    return '% esq:dcl\n' + e.cota((-79, 0), (0, 0), '79', -.55).out()


def grupo(dm, v, ancho=4.6, i=None):
    """Fuerza de cada bulón (los veinte) para la carga del caso, por el método elástico."""
    e = E(ancho, -190, 190, 'fuerza por bulon'); k = 60 / max(np.linalg.norm(v, axis=1)); b = P0(K.ES)
    e.linea((51, 12.7), (51, HT - 12.7)).linea((51, 12.7), (38.3, 0), (-79, 0), (-79, HT), (38.3, HT), (51, HT - 12.7))
    n = 0
    for y in FT:
        for z in K.COLS:
            e.cir(z, y, 9); e.fle((z, y), (z - v[n][0] * k, y - v[n][1] * k), c=R if n == i else Z); n += 1
    return e.out()


def esfuerzos(ang=90, ancho=6.4):
    """Corte y momento de ES desde la cara de la columna hasta la última fila de bulones, con las fuerzas reales de los bulones."""
    dm = K.demanda(ang); v, _ = K.bulones(dm, 1); Fy = dm['Fl'][1]; x = [0, K.COLS[0] + 79, K.COLS[1] + 79]
    V = [(0, 0), (0, Fy / 1e3)]; M0 = Fy * 79; M = [(0, 0), (0, M0 / 1e6)]; q, m = Fy, M0
    for c in (0, 1):
        idx = np.arange(c, K.NB, 2); m -= q * (x[c + 1] - x[c]); M.append((x[c + 1], m / 1e6)); V.append((x[c + 1], q / 1e3))
        q -= v[idx, 1].sum(); m -= -(v[idx, 0] * K.BUL[idx, 1]).sum(); V.append((x[c + 1], q / 1e3)); M.append((x[c + 1], m / 1e6))
    assert abs(q) < 1e-3 and abs(m) < 1e-2, (q, m)              # los bulones cierran el corte y el momento
    return diagramas([('V', 'kN', V), ('M', 'kN·m', M)], ancho, 'esfuerzos ES', [(0, 'columna'), (x[1], 'col. 1'), (x[2], 'col. 2')])


def seccion(sg, M, ancho=4.6):
    """Chapa cortada frente a la columna: tensión normal de flexión en el alto de 740 mm."""
    e = E(ancho, -430, 640, 'seccion chapa'); h = HT / 2
    e.linea((0, -h), (260, -h)).linea((0, h), (260, h)).zig((260, -h), (260, h)).linea((0, -h), (0, h), e='very thick', c=R)
    for s in (1, -1): e.macizo([(0, 0), (-s * 190, s * h), (0, s * h)], R if s > 0 else Z, .18).linea((0, 0), (-s * 190, s * h), (0, s * h), e='semithick', c=R if s > 0 else Z)
    e.tex(-190, h + 20, rf'${sg:.1f}$ MPa', 'south', R).mom(400, 0, 110, -80, 80).tex(530, 0, rf'${M / 1e6:.2f}$', 'west', R)
    return '% esq:tensiones\n' + e.cota((260, -h), (260, h), '740', -.5).out()


def corte_doble(V, ancho=4.8, planos=True, T=None):
    """Corte por un bulón: ES entre las dos HS."""
    e = E(ancho, -62, 62, 'corte doble'); a, b = 6.4, 13.7
    for s in (1, -1):
        y0, y1 = sorted((s * 10, s * 38)); e.rer(-a, y0, a, y1, paso=2.2)
        for g in (1, -1): x0, x1 = sorted((g * (a + .9), g * b)); e.rer(x0, y0, x1, y1, paso=2.2, ang=-45)
    e.rec(-b, -10, b, 10, f='fill=white')
    for g in (1, -1): e.rec(*sorted((g * b, g * (b + 4)))[:1], -18.5, max(g * b, g * (b + 4)), 18.5, f='fill=white').rec(min(g * (b + 4), g * (b + 16)), -16, max(g * (b + 4), g * (b + 16)), 16, f='fill=white')
    if planos:
        for g in (1, -1): e.linea((g * (a + .45), -10), (g * (a + .45), 10), e='very thick', c=R)
    else:
        for g in (1, -1): e.linea((g * (a + .45), 10), (g * (a + .45), 38), e='very thick', c=R).linea((g * (a + .45), -10), (g * (a + .45), -38), e='very thick', c=R).fle((g * 54, 0), (g * (b + 17), 0), c=Z)
        e.tex(34, 7, T, 'south west', Z)
    e.fle((0, 64), (0, 40)).tex(3, 56, f'${kn(V)}$ kN', 'west', R)
    for g in (1, -1): e.fle((g * 10.4, -60), (g * 10.4, -40), c=Z)
    return e.tex(-14, -52, 'HS', 'east').tex(3, 45, 'ES', 'west') .out() if planos else e.out()


def desgarro(lc, V, ancho=4.0):
    e = E(ancho, -62, 62, 'desgarro llave'); b = lc + 11
    e.linea((-45, -b), (45, -b)).zig((-45, -b), (-45, 26)).zig((45, -b), (45, 26)).zig((-45, 26), (45, 26)).cir(0, 0, 11)
    e.linea((-11, 0), (-11, -b), e='thin', c=R).linea((11, 0), (11, -b), e='thin', c=R).fle((0, 20), (0, -10)).tex(4, 17, f'${kn(V)}$ kN', 'west', R)
    return e.cota((14, -11), (14, -b), f'$l_c={lc:.0f}$', .5, c=R).out()


def bloque(g, ancho=3.8):
    """Bloque que gobierna, en el extremo de la chapa."""
    e = detalle(g['chapa'], ancho, 'bloque'); a, b = K.COLS; y = F5[-1]
    if g['dir'] == 'vertical':
        e.macizo([(a, 0), (b, 0), (b, y), (a, y)], R, .1).linea((a, 0), (a, y), e='very thick', c=R).linea((b, 0), (b, y), e='very thick', c=R).linea((a, y), (b, y), e='very thick', c=Z)
        return e.fle(((a + b) / 2, -8), ((a + b) / 2, -58)).tex((a + b) / 2 + 8, -44, f'${kn(g["dem"])}$ kN', 'west', R).out()
    zl, zc = (51, a) if g['chapa'] == 'ES' else (-71, b)
    return e.linea((zc, F5[0]), (zl, F5[0]), e='very thick', c=R).linea((zc, F5[0]), (zc, 300), e='very thick', c=Z).fle((zl, 150), (zl + (60 if zl > 0 else -60), 150)).tex(zl + (30 if zl > 0 else -30), 158, f'${kn(g["dem"])}$ kN', 'south', R).out()


def seccion_neta(ancho=3.8, bruta=False):
    e = detalle('ES', ancho, 'seccion bruta' if bruta else 'seccion neta'); a = -79 if bruta else K.COLS[0]
    if bruta: return e.linea((a, 0), (a, 300), e='line width=1.8pt', c=R).out()
    ys = [0] + [q for y in F5 for q in (y - 11, y + 11)] + [300]
    for p, q in zip(ys[::2], ys[1::2]): e.linea((a, p), (a, q), e='line width=1.8pt', c=R)
    return e.out()


def cordones(q, ch, ancho=4.4):
    e = detalle(ch, ancho, 'cordones ' + ch, *((-200, 130) if ch == 'ES' else (-130, 200))); s = -1 if ch == 'ES' else 1
    return e.linea((s * 79, 0), (s * 79, 300), e='line width=1.8pt', c=R).tex(s * 119, 150, f'${q:.0f}$', 'south', R).tex(s * 119, 146, 'N/mm', 'north', R).out()


def bordes(ancho=3.8):
    e = detalle('ES', ancho, 'bordes', -200, 150); a, b = K.COLS
    return e.cota((b, 0), (b, F5[0]), f'{F5[0]:.0f}', -1.0).cota((b, F5[0]), (b, F5[1]), f'{F5[1] - F5[0]:.0f}', -1.0).cota((a, 0), (b, 0), f'{b - a:.0f}', -.45).cota((b, 0), (51, 0), f'{51 - b:.0f}', -.45).out()
