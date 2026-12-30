"""Planos de pieza (SVG) del cabezal de la testera del carro. Medidas en mm, iguales a memorias/testera-carro/rev-0/cabezal_3d.py."""
from math import cos, sin, radians
class P:
    def __init__(s, w, h, k, x0, y0): s.w, s.h, s.k, s.x0, s.y0, s.o = w, h, k, x0, y0, []
    def X(s, z): return round(s.x0 + z * s.k, 1)
    def Y(s, r): return round(s.y0 - r * s.k, 1)
    def pol(s, pts, c='mat'): s.o.append(f'<path class="{c}" d="M' + 'L'.join(f'{s.X(z)},{s.Y(r)}' for z, r in pts) + 'Z"/>'); return s
    def rev(s, pts, c='mat'): return s.pol(pts, c).pol([(z, -r) for z, r in pts], c)
    def lin(s, a, b, c='fina'): s.o.append(f'<line class="{c}" x1="{s.X(a[0])}" y1="{s.Y(a[1])}" x2="{s.X(b[0])}" y2="{s.Y(b[1])}"/>'); return s
    def cir(s, z, r, d, c='vis'): s.o.append(f'<circle class="{c}" cx="{s.X(z)}" cy="{s.Y(r)}" r="{round(d/2*s.k, 1)}"/>'); return s
    def txt(s, x, y, t, a='middle', rot=0): s.o.append(f'<text x="{x}" y="{y}" text-anchor="{a}"' + (f' transform="rotate({rot} {x} {y})"' if rot else '') + f'>{t}</text>'); return s
    def dh(s, a, b, y, t, desde=None):
        xa, xb = s.X(a), s.X(b)
        if desde is not None:
            for q, r in ((xa, desde[0]), (xb, desde[1])): s.o.append(f'<line class="aux" x1="{q}" y1="{s.Y(r)}" x2="{q}" y2="{y + (4 if y > s.Y(r) else -4)}"/>')
        s.o.append(f'<line class="cota" x1="{xa}" y1="{y}" x2="{xb}" y2="{y}"/>'); w = 6.4 * len(t)
        return s.txt((xa + xb) / 2, y - 4, t) if abs(xb - xa) > w else s.txt(max(xa, xb) + 5, y + 4, t, 'start')
    def dv(s, x, a, b, t, desde=None):
        ya, yb = s.Y(a), s.Y(b)
        if desde is not None:
            for q in (ya, yb): s.o.append(f'<line class="aux" x1="{s.X(desde)}" y1="{q}" x2="{x + (4 if x > s.X(desde) else -4)}" y2="{q}"/>')
        s.o.append(f'<line class="cota" x1="{x}" y1="{ya}" x2="{x}" y2="{yb}"/>'); return s.txt(x - 5, round((ya + yb) / 2, 1), t, 'middle', -90)
    def ref(s, z, r, x, y, t, a='start'):
        s.o.append(f'<line class="fina" x1="{s.X(z)}" y1="{s.Y(r)}" x2="{x}" y2="{y}"/><circle class="pto" cx="{s.X(z)}" cy="{s.Y(r)}" r="2"/>'); return s.txt(x + (4 if a == 'start' else -4), y + 4, t, a) if a != 'middle' else s.txt(x, y + 14 if y > s.Y(r) else y - 5, t, a)
    def eje(s, a, b): return s.lin((a, 0), (b, 0), 'ej')
    def svg(s, t): return f'<svg viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{t}">' + ''.join(s.o) + '</svg>'

import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'memorias/testera-carro/rev-1'))
import testera as t
n = lambda x, d=1: f'{x:.{d}f}'.rstrip('0').rstrip('.') if d else f'{x:.0f}'
def cad(p, pts, y, r):                               # cadena de cotas: una por tramo
    for a, b in zip(pts, pts[1:]): p.dh(a, b, y, n(b - a), (r, r))
    return p
def circ(p, z, r, R, d, angs, c='vis'):
    for a in angs: p.cir(z + R * cos(radians(a)), r + R * sin(radians(a)), d, c)
    return p
def rueda():
    p = P(980, 640, 2.1, 250, 310)
    pr = [(-35, 42.5), (-35, 65), (-27.5, 65), (-27.5, 85), (-52.5, 85), (-52.5, 114), (-32.5, 114), (-32.5, 100), (32.5, 100), (32.5, 114), (52.5, 114), (52.5, 85), (27.5, 85), (27.5, 65), (35, 65), (35, 42.5)]
    p.pol([(z, 47.9 if r == 42.5 else r) for z, r in pr]).pol([(z, -r) for z, r in pr[:-1]] + [(35, -44.5), (33, -42.5)]); p.pol([(-35, 42.5), (35, 42.5), (35, 47.9), (-35, 47.9)], 'vacio'); p.eje(-62, 62)
    p.lin((-35, 40), (35, 40), 'vis').lin((-35, 40), (-35, -40), 'vis').lin((35, 40), (35, -40), 'vis')
    p.dh(-32.5, 32.5, 34, '65', (114, 114)).dh(-52.5, 52.5, 600, '105', (-114, -114)).dh(-35, 35, 572, '70 (cubo)', (-65, -65)).dh(32.5, 52.5, 34, '20')
    p.dv(60, -114, 114, 'Ø228', -52.5).dv(88, -100, 100, 'Ø200 rodadura', -32.5).dv(116, -65, 65, 'Ø130', -35)
    p.dv(400, -42.5, 42.5, 'Ø85 H7', 35).dv(430, -85, 85, 'Ø170', 52.5).dh(-27.5, 27.5, 545, '55 (alma)', (-75, -75))
    for d, c in ((228, 'vis'), (200, 'fina n'), (170, 'vis'), (130, 'vis'), (80, 'vis')): p.cir(222, 0, d, c)
    p.cir(222, 0, 105, 'aux n'); circ(p, 222, 0, 52.5, 10, (45, 135, 225, 315)); p.pol([(211, 41), (211, 47.9), (233, 47.9), (233, 41)], 'vacio b'); p.lin((214, 0), (230, 0), 'ej').lin((222, -8), (222, 8), 'ej')
    p.ref(222, 47.9, 716, 40, 'chavetero 22 P9, R 0.4 a 0.6; fondo a 90.4 del otro lado', 'middle'); p.ref(222 + 37.1, -37.1, 826, 612, '4 M10 × 25 en Ø105, para el extractor', 'middle'); p.ref(33.6, -43.1, 330, 612, 'chaflán 2 × 45°, solo de este lado (contra el collar del eje)', 'middle'); return p.svg('Rueda: corte y vista')
def eje(motriz):
    _, T = t.eje(motriz); z0 = T[0][1]; q = lambda z: z - z0; L = T[-1][2] - z0; k = 1.98 if motriz else 2.3; p = P(1040, 570 if motriz else 550, k, 90 if motriz else 270, 205)
    pr = [a for d, a_, b in T for a in ((q(a_), d / 2), (q(b), d / 2))]
    p.pol(pr + [(z, -r) for z, r in reversed(pr)], 'mat liso'); p.eje(-10, L + 10); rm = 50 * k
    for (d, a, b), (e, c, f) in zip(T, T[1:]): r = max(d, e) / 2; p.lin((q(b), r), (q(b), -r), 'vis')
    S = [t.Z_SEE - 2.65] + ([] if motriz else [t.Z_RE + 33])
    for a in S:
        for s in (1, -1): p.pol([(q(a), s * 40), (q(a), s * 38.25), (q(a) + 2.65, s * 38.25), (q(a) + 2.65, s * 40)], 'vacio')
    ch = [(q(t.Z0 - 30), q(t.Z0 + 30), 11, '60 × 22')] + ([(q(t.Z1 + t.LH - 117), L, 7, '107 × 14')] if motriz else [])
    for a, b, h, tx in ch: p.o.append(f'<rect class="hueco" x="{p.X(a)}" y="{p.Y(h)}" width="{round((b-a)*k,1)}" height="{round(2*h*k,1)}" rx="{round(h*k,1) if h == 11 else 0}"/>' if h == 11 else f'<path class="hueco" d="M{p.X(b)} {p.Y(h)}H{p.X(a+h)}A{h*k:.1f} {h*k:.1f} 0 0 0 {p.X(a+h)} {p.Y(-h)}H{p.X(b)}Z"/>'); p.txt((p.X(a) + p.X(b)) / 2, 209, tx)
    G = [q(a) for _, a, _ in T] + [L]
    yb = [340, 366]; 
    for i, (a, b) in enumerate(zip(G, G[1:])): p.dh(a, b, yb[i % 2], n(b - a), (-T[i][0] / 2, -T[i][0] / 2))
    p.dh(0, L, 400, n(L), (-37, -25)); aj = {80: 'Ø80 n6', 85: 'Ø85 p6', 100: 'Ø100', 90: 'Ø90 h8', 60: 'Ø60 h9', 50: 'Ø50 h6'}
    for i, (d, a, b) in enumerate(T): p.ref(q((a + b) / 2), d / 2, p.X(q((a + b) / 2)) + (0, 0, 14, 22, 34, 0, 0)[i], (62, 40, 40, 66, 40, 62, 62)[i], aj[d], 'start')
    Nt = [f'chavetero de la rueda: 22 P9, profundidad 9, a {n(q(t.Z0 - 30))} de la punta', 'rosca M16 × 35 en ' + ('las dos puntas; ' if motriz else 'la punta; ') + 'radios de 1.5 en los cambios de Ø y de 1.0 a 1.1 en el fondo de los chaveteros', 'Ø90: lleva calada la camisa SKF 99352, donde corre el retén; el retén se monta con manga; eje bonificado a 30 HRC o más', 'inspección visual del eje terminado, con certificado de material y dureza'] + (['chavetero del reductor: 14 P9, profundidad 5.5, abierto en la punta'] if motriz else [])
    for i, x in enumerate(Nt): p.o.append(f'<text x="60" y="{450 + 20 * i}">{x}</text>')
    p.dh(0, q(S[0]), 100, n(q(S[0]), 2), (38.25, 38.25)); p.ref(q(S[0]) + 1.3, -38.25, 60, 428, f'ranura Seeger 80: Ø76.5 × 2.65 (a {n(t.Z_SEE - 2.65 - z0, 2)} de la punta)' + ('' if motriz else f'; la otra, a {n(q(S[1]), 2)}'), 'start')
    return p.svg('Eje ' + ('motriz' if motriz else 'conducido'))
def aloj():
    p = P(980, 575, 1.9, 250, 255); pr = [(-42.9, 52), (-42.9, 80), (0, 80), (0, 111), (12, 111), (12, 79.35), (9.3, 79.35), (9.3, 74.45), (12, 74.45), (12, 70), (-27.6, 70), (-27.6, 64), (-29.6, 64), (-29.6, 55), (-39.9, 55), (-39.9, 52)]
    p.rev(pr); p.eje(-48, 24)
    for z, r in ((-42.9, 52), (-39.9, 55), (-29.6, 64), (-27.6, 70), (12, 70)): p.lin((z, r), (z, -r), 'vis')
    for s in (1, -1): p.pol([(0, s * 93 - 6.75), (12, s * 93 - 6.75), (12, s * 93 + 6.75), (0, s * 93 + 6.75)], 'vacio')
    p.dv(60, -80, 80, 'Ø160 h7', -42.9).dv(90, -55, 55, 'Ø110 H8', -39.9).dv(330, -70, 70, 'Ø140 H7', 12).dv(362, -111, 111, 'Ø222', 12).dv(135, -64, 64, 'Ø128', -29.6)
    p.dv(30, -52, 52, 'Ø104', -42.9).dh(-42.9, 0, 482, '42.9', (-80, -111)).dh(0, 12, 482, '12', (-111, -111)).dh(-27.6, 12, 30, '39.6', (70, 111)).dh(-39.9, -29.6, 72, '10.3', (55, 64)).dh(-42.9, -39.9, 52, '3', (80, 55))
    for d, c in ((222, 'vis'), (186, 'aux n'), (140, 'vis'), (128, 'vis'), (104, 'vis'), (148.9, 'vis'), (158.7, 'vis')): p.cir(240, 0, d, c)
    circ(p, 240, 0, 93, 13.5, t.ANG); p.ref(240 + 35.6, 85.9, 800, 16, '8 agujeros Ø13.5 en Ø186', 'middle').txt(490, 546, 'Fondo para el rodamiento: 39.6 0/−0.05 desde el apoyo del aro hasta la cara de la tapa').txt(490, 564, 'El del lado de la vía llega con 0.5 de más en la cara de apoyo de la brida (la que toca la pared) y se tornea a medida').txt(490, 528, 'Asiento del retén: entra desde el rodamiento hasta el resalte; boca con chaflán de 1 a 20°').txt(490, 510, 'Ranura del O-ring 2-257, en la cara de la tapa: Ø148.9 interior × 4.9 ±0.1 de ancho × 2.7 de profundidad, radio 0.2 a 0.6, Ra 0.8'); return p.svg('Alojamiento de rodamiento')
def tapa(h, paso, tit):
    p = P(420, 420, 1.6, 140, 220); f = 12 if paso else 18; c = 46 if paso else 0; pr = [(h, 64), (h, 69.9), (12, 69.9), (12, 111), (24, 111)]
    pr = pr + ([(24, 52), (21, 52), (21, 55), (10.7, 55), (10.7, 64)] if paso else [(24, 0), (18, 0), (18, 64)]); p.rev(pr); p.eje(-6, 34)
    if paso: p.lin((10.7, 64), (10.7, -64), 'vis').lin((21, 55), (21, -55), 'vis').lin((24, 52), (24, -52), 'vis')
    p.lin((h, 64), (h, -64), 'vis')
    for s in (1, -1): p.pol([(12, s * 93 - 6.75), (24, s * 93 - 6.75), (24, s * 93 + 6.75), (12, s * 93 + 6.75)], 'vacio')
    p.dv(60, -111, 111, 'Ø222', 12).dv(90, -69.9, 69.9, 'Ø140 g7', h).dv(118, -64, 64, 'Ø128', h); p.dh(12, 24, 408, '12', (-111, -111)).dh(h, 12, 16, n(12 - h) + ' +0.05/0', (69.9, 111))
    if paso: p.dv(222, -52, 52, 'Ø104', 24).dv(252, -55, 55, 'Ø110 H8', 21).dh(10.7, 21, 38, '10.3', (64, 111)).dh(21, 24, 60, '3', (111, 111))
    else: p.dh(18, 24, 38, '6', (0, 111))
    p.txt(340, 362, 'Acero F-36').txt(340, 380, '8 agujeros Ø13.5').txt(340, 398, 'en Ø186'); return p.svg(tit)
def pared():
    p = P(1040, 640, 1.9, 130, 320 + 30); a = lambda x: x - t.XL; H = t.X1 - t.XL
    e = a(t.XE); p.pol([(e, t.YLB), (H, t.YLB), (H, t.YS), (0, t.YS), (0, t.YI)] + [(e - 25 + 25 * sin(radians(q)), t.YI - 25 + 25 * cos(radians(q))) for q in range(0, 91, 10) if t.YI - 25 + 25 * cos(radians(q)) > t.YLB]); c = a(t.X0); p.cir(c, 0, 160, 'vacio'); circ(p, c, 0, 93, 10.2, t.ANG); p.cir(c, 0, 186, 'aux n').cir(c, 0, t.D_AL, 'fina n').lin((c - 125, 0), (c + 125, 0), 'ej').lin((c, -112), (c, 148), 'ej')
    for y in (-91, 125): p.pol([(H - 30, y - 3.4), (H, y - 3.4), (H, y + 3.4), (H - 30, y + 3.4)], 'hueco')
    for x in (-140, 140):
        for y in (-55, 55): p.cir(c + x, y, 16, 'vacio')
    p.ref(c + 140, -55, 500, 570, '4 M16 a ±140 y ±55, solo afuera en la motriz', 'start')
    p.dh(0, c, 598, n(c), (t.YLB, 0)).dh(c, H, 598, n(H - c), (0, t.YLB)).dh(0, H, 626, n(H), (t.YI, t.YLB)).dh(0, e, 572, n(e), (t.YI, t.YLB)).dv(62, t.YLB, t.YS, n(t.YS - t.YLB), 0).dv(90, t.YI, t.YS, n(t.YS - t.YI), 0).dv(118, 0, t.YS, n(t.YS), 0)
    p.dv(p.X(H) + 34, -91, t.YS, '229', H).dv(p.X(H) + 62, 125, t.YS, '13', H); p.ref(c - 56.6, 56.6, 150, 26, 'Ø160 H7, mecanizado con las dos paredes ya soldadas', 'start').ref(c + 35.6, 85.9, 560, 48, '8 M12 pasantes en Ø186', 'start').ref(H - 15, 125, 860, 26, '2 M8 × 25, centrados en el canto', 'middle').ref(e - 7, t.YI - 7, 250, 490, 'R25 amolado', 'middle').ref(c - 83.4, -83.4, 330, 16 + 600 - 60, 'borde del alma, Ø236', 'middle')
    return p.svg('Pared lateral')
def alma():
    p = P(1040, 300, .335, 520, 160); X = t.X1; p.pol([(-X, t.YI), (X, t.YI), (X, t.YS), (-X, t.YS)])
    for s in (1, -1):
        p.cir(s * t.X0, 0, t.D_AL, 'vacio')
        for x, y in [(t.XG, y) for y in t.G_Y] + [(t.X0 + a * t.S_B[0], b * t.S_B[1]) for a in (1, -1) for b in (1, -1)]: p.cir(s * x, y, 18, 'vacio')
    p.dh(-X, X, 288, n(2 * X), (t.YI, t.YI)).dh(-t.X0, t.X0, 262, n(2 * t.X0), (0, 0)).dh(t.X0, X, 236, n(X - t.X0), (0, t.YI)).dh(0, t.XG, 236, n(t.XG), (t.YS, t.G_Y[0])).dh(t.X0 - t.S_B[0], t.X0, 212, n(t.S_B[0]), (-t.S_B[1], 0)).dh(t.X0, t.X0 + t.S_B[0], 212, n(t.S_B[0]), (0, -t.S_B[1]))
    p.dv(26, t.YI, t.YS, '220', -X); p.lin((0, -95), (0, 155), 'ej'); p.ref(-t.X0, 78, 170, 40, 'Ø236, centro a 138 del borde superior', 'start').ref(t.XG, 85, 545, 84, 'garra: 2 Ø18 por lado, a 53 y 183 del borde superior', 'middle').ref(t.X0 - t.S_B[0], t.S_B[1], 800, 44, 'soporte: 4 Ø18 por lado, a 83 y 193, solo en la motriz', 'middle'); p.txt(520, 16, 'Los agujeros Ø18 van solo en el alma de afuera'); return p.svg('Alma')
def cajon():
    p = P(1040, 330, .335, 520, 190); X = t.X1; p.pol([(-X, t.YI), (X, t.YI), (X, t.YS), (-X, t.YS)], 'mat liso').pol([(-X, t.YS), (X, t.YS), (X, t.YT), (-X, t.YT)]).pol([(-t.XF, t.YI - t.T_FON), (t.XF, t.YI - t.T_FON), (t.XF, t.YI), (-t.XF, t.YI)])
    for x in (-t.XL + 2.4, -612.5, 0, 612.5, t.XL - 2.4): p.pol([(x - 4, t.YI), (x + 4, t.YI), (x + 4, t.YS), (x - 4, t.YS)])
    for s in (1, -1):
        a, b = sorted((s * t.XL, s * X)); m = s * t.XE; p.pol([(m, t.YLB), (s * X, t.YLB), (s * X, t.YS), (s * t.XL, t.YS), (s * t.XL, t.YI), (m, t.YI)], 'mat nuevo'); p.cir(s * t.X0, 0, 160, 'vacio')
        for x in (612.5, 1103.3): p.pol([(s * x - 110, t.YT), (s * x + 110, t.YT), (s * x + 110, t.YT + 28.575), (s * x - 110, t.YT + 28.575)])
        for y0, y1, m, h in [(*t.BG_Y, t.XG, t.B_BG / 2)]: a, c_ = s * (m - h), s * (m + h); p.pol([(a, y0), (c_, y0), (c_, y1), (a, y1)], 'oculta')
    p.dh(-t.XF, t.XF, 318, n(2 * t.XF), (t.YI, t.YI)).dh(0, 612.5, 290, '612.5', (t.YI, t.YI)).dh(612.5, t.XL - 2.4, 290, n(t.XL - 2.4 - 612.5), (t.YI, t.YI)).dh(-t.XG - 24, -t.XG + 24, 262, '48', (-70, -70)).dh(-t.XG + 24, 0, 262, n(t.XG - 24), (-70, -70))
    p.dh(0, 612.5, 90, '612.5', (t.YT, t.YT + 28)).dh(612.5, 1103.3, 90, '490.8', (t.YT + 28, t.YT + 28)).dh(-X, X, 26, n(2 * X), (t.YT, t.YT)); p.txt(p.X(612.5), 60, 'brida de la columna').txt(p.X(1103.3), 60, 'brida de la diagonal'); p.lin((0, -100), (0, 185), 'ej'); return p.svg('Conjunto soldado del cajón')
def base_larguero():
    p = P(1040, 420, 1.3, 300, 215); p.pol([(-110, t.YI), (110, t.YI), (110, t.YS), (-110, t.YS)], 'mat nuevo')
    for x in (-82, 82):
        for y in t.BL_Y: p.cir(x, y, 14, 'vacio').cir(x, y, 16, 'fina n')
    p.dh(-110, 110, 20, '220', (t.YS, t.YS)).dh(-82, 82, 384, '164', (t.BL_Y[0], t.BL_Y[0])).dv(110, t.YI, t.YS, '220', -110).dv(500, 94, t.YS, '44', 110).dv(500, t.BL_Y[0], 94, '116', 82).lin((0, -100), (0, 155), 'ej').ref(82, t.BL_Y[0], 560, 330, '4 M16 pasantes', 'start')
    q = P(1040, 420, 1.3, 760, 215); b = t.T_BL; q.pol([(0, t.YI + 4), (4, t.YI), (b, t.YI), (b, t.YS), (4, t.YS), (0, t.YS - 4)], 'mat nuevo').pol([(-60, t.YS), (4.2, t.YS), (4.2, t.YT), (-60, t.YT)]).pol([(-60, t.YI - t.T_FON), (4.2, t.YI - t.T_FON), (4.2, t.YI), (-60, t.YI)]).pol([(-4.8, t.YI), (0, t.YI), (0, t.YS), (-4.8, t.YS)])
    q.dh(0, b, 384, '22.23', (t.YI, t.YI)).ref(4.2, 141, 815, 24, 'filete de 4 contra la tapa', 'start').ref(4.2, t.YI - 3, 815, 350, 'filete de 4 contra el fondo', 'start').ref(-2.4, 30, 700, 215, 'alma', 'end').ref(2, t.YS - 2, 815, 90, 'chaflán de 4', 'start')
    p.o += q.o; return p.svg('Base roscada del larguero, solo en la testera conducida')
def seccion():
    p = P(600, 420, 1.45, 290, 235); f = lambda z: z - t.Z0
    p.pol([(-90, t.YS), (90, t.YS), (90, t.YT), (-90, t.YT)]).pol([(-90, t.YI - t.T_FON), (90, t.YI - t.T_FON), (90, t.YI), (-90, t.YI)])
    for s in (1, -1): p.pol([(s * 81, t.YI), (s * 85.8, t.YI), (s * 85.8, t.YS), (s * 81, t.YS)])
    p.pol([(81 - 19.05, t.BG_Y[0]), (81, t.BG_Y[0]), (81, t.BG_Y[1]), (81 - 19.05, t.BG_Y[1])], 'mat nuevo')
    p.dh(-90, 90, 22, '180', (t.YT, t.YT)).dh(-81, 81, 400, '162', (t.YI, t.YI)).dv(100, t.YI, t.YS, '220', -86).dv(460, -45, 85, '130', 81).dv(500, 85, t.YS, '53', 86); p.ref(-83, 40, 60, 60, 'alma 4.8', 'middle').ref(0, t.YT - 3, 240, 74, 'tapa superior 6.35', 'start').ref(0, t.YI - 2, 230, 326, 'fondo 6.35', 'middle').ref(71, -45, 270, 276, 'barra de la garra 48 × 19.05', 'middle'); return p.svg('Sección del cajón en la garra')
def diafragma():
    p = P(600, 420, 1.35, 290, 215); b = t.YI + 6.35; p.pol([(-81, b), (81, b), (81, t.YS), (-81, t.YS)], 'mat nuevo').pol([(-30, t.YI), (30, t.YI), (30, b), (-30, b)], 'mat nuevo')
    p.pol([(-90, t.YI - t.T_FON), (-21, t.YI - t.T_FON), (-21, t.YI), (-90, t.YI)]).pol([(21, t.YI - t.T_FON), (90, t.YI - t.T_FON), (90, t.YI), (21, t.YI)])
    p.dh(-81, 81, 14, '162', (t.YS, t.YS)).dv(110, b, t.YS, '213.65', -81).dh(-21, 21, 372, '42', (t.YI - t.T_FON, t.YI - t.T_FON)); p.ref(-26, t.YI + 3, 170, 395, 'platina 6.35 × 40 × 60', 'end').ref(60, t.YI - 3, 370, 400, 'fondo, agujero de 42 × 20', 'start').lin((0, -92), (0, 150), 'ej'); return p.svg('Diafragma con platina')
def cabecera():
    p = P(560, 490, 1.6, 270, 280); p.pol([(-90, t.YLB), (-50, t.YLB), (-50, -95), (50, -95), (50, t.YLB), (90, t.YLB), (90, t.YT), (-90, t.YT)])
    for z, y in t.TB: p.cir(z - t.Z0, y, 9, 'vacio')
    p.pol([(-56, -125), (-31, -125), (-31, -97), (31, -97), (31, -125), (56, -125), (56, -45), (-56, -45)], 'oculta')
    p.dh(-90, 90, 18, '180', (t.YT, t.YT)).dh(-71.5, 71.5, 40, '143', (125, 125)).dh(-50, 50, 484 - 6, '100', (-95, -95)).dv(100, t.YLB, t.YT, n(t.YT - t.YLB, 2), -90).dv(436, 125, t.YT, n(t.YT - 125, 2), 90).dv(436, -91, 125, '216', 90).dv(470, t.YLB, -95, '10', 50)
    p.ref(-71.5, -91, 56, 470, '4 Ø9', 'start').ref(0, -60, 270, 310, 'barrevías de 6.35, soldado atrás', 'middle'); return p.svg('Tapa de cabecera')
def garra():
    p = P(1040, 560, 1.5, 250, 210); b, H = 75, 115 - t.YG; f = lambda y: y
    p.pol([(-b, t.YG), (b, t.YG), (b, 115), (-b, 115)]).pol([(-b, t.YLAB - 12.7), (b, t.YLAB - 12.7), (b, t.YLAB), (-b, t.YLAB)], 'oculta')
    for y in t.G_Y: p.cir(0, y, 18, 'vacio')
    p.dh(-b, b, 20, '150', (115, 115)).dh(-b, 0, 54, '75', (85, 85)).dv(16, t.YG, 115, n(H), -b).dv(p.X(b) + 24, -45, 85, '130', 0).dv(p.X(b) + 24, 85, 115, '30', 0)
    z = lambda q: 290 + q - t.ZG; g = lambda a, c, lo, hi, k='mat': p.pol([(z(a), lo), (z(c), lo), (z(c), hi), (z(a), hi)], k)
    g(t.ZG, t.ZGE, t.YG, 115); g(t.Z0 + 35, t.ZG, t.YLAB - 12.7, t.YLAB); g(t.ZG - 4.8, t.ZG, 59.6, 110.4, 'mat nuevo'); g(t.ZG - 4.8, t.ZG, -70.4, -19.6, 'mat nuevo'); g(t.LE[1], t.LE[1] + 4.8, t.YI, t.YS, 'mat liso'); g(t.LE[1] - 19.05, t.LE[1], *t.BG_Y, 'mat nuevo')
    p.dh(z(t.ZG), z(t.ZGE), 28, '12.7', (115, 115)).dv(p.X(z(t.Z0 + 35)) - 22, t.YG, t.YLAB, n(t.YLAB - t.YG), z(t.Z0 + 35)).dh(z(t.Z0 + 35), z(t.ZG), 530, n(t.ZG - t.Z0 - 35), (t.YLAB - 12.7,) * 2)
    p.ref(z(t.ZG - 2.4), 85, 640, 56, 'suplemento 50.8 × 4.8', 'end').ref(z(t.LE[1] - 10), -45, 628, 330, 'barra roscada M16, 48 (máx.) × 186', 'end').ref(z(t.LE[1] + 2), 20, 590, 180, 'alma', 'end').ref(z(t.ZG), t.YLAB, 830, 380, 'filete de 5', 'start').ref(0, -45, 90, 330, '2 Ø18', 'end'); return p.svg('Garra antivuelco')
def soporte():
    p = P(1040, 470, 1., 230, 150); x = lambda q: q - t.X0; b = t.YP; yb = t.YP - t.S_T - t.S_N[1]; a0, a1 = x(t.S_X[0]), x(t.S_X[1])
    R = t.S_D / 2; yr = t.S_Y - t.S_R; xr = ((R + t.S_R)**2 - yr**2)**.5; g = math.atan2(yr, xr)      # punta redondeada: tangente al borde de arriba y al agujero
    rd = [(xr + t.S_R * math.sin(q), yr + t.S_R * math.cos(q)) for q in [-(math.pi / 2 + g) * i / 12 for i in range(13)]]; arco = [(R * math.cos(q), R * math.sin(q)) for q in [g - (math.pi + 2 * g) * i / 80 for i in range(81)]]
    p.pol([(t.S_W, t.S_Y)] + rd + arco + [(-x_, y_) for x_, y_ in rd[::-1]] + [(-t.S_W, t.S_Y), (-t.S_W, t.S_YW), (a0, b), (a0, yb), (a1, yb), (a1, b), (t.S_W, t.S_YW)])
    p.pol([(a0, t.YP - t.S_T), (a1, t.YP - t.S_T), (a1, t.YP), (a0, t.YP)]).pol([(a0 + t.S_N[3], yb), (a0 + t.S_N[3] + t.S_N[0], yb), (a0 + t.S_N[3] + t.S_N[0], t.YP - t.S_T), (a0 + t.S_N[3], t.YP - t.S_T)]).pol([(a1 - t.S_N[3] - t.S_N[0], yb), (a1 - t.S_N[3], yb), (a1 - t.S_N[3], t.YP - t.S_T), (a1 - t.S_N[3] - t.S_N[0], t.YP - t.S_T)]).lin((-130, 0), (130, 0), 'ej').lin((0, -130), (0, 105), 'ej')
    for u in (1, -1):
        for v in (1, -1): p.cir(u * t.S_B[0], v * t.S_B[1], 18, 'vacio')
    p.dh(-t.S_W, t.S_W, 24, n(2 * t.S_W), (t.S_Y, t.S_Y)).dh(-t.S_B[0], t.S_B[0], 50, n(2 * t.S_B[0]), (t.S_B[1], t.S_B[1])).dv(20, yb, t.S_Y, n(t.S_Y - yb), -t.S_W).dv(42, t.YP, t.S_Y, n(t.S_Y - t.YP), -t.S_W).dv(468, -t.S_B[1], t.S_B[1], n(2 * t.S_B[1]), t.S_B[0]).dv(468, t.S_YW, -t.S_B[1], n(-t.S_B[1] - t.S_YW), t.S_W).dv(438, 0, t.S_Y, n(t.S_Y), t.S_W)
    p.dh(a0, a1, 400, n(a1 - a0), (t.YP, t.YP)).dh(a1, t.S_W, 400, n(t.S_W - a1), (t.YP, t.S_YW)).ref(0, -115, 250, 308, f'Ø{t.S_D:.0f}', 'start').ref(-95, 74, 205, 120, f'2 × R{t.S_R:.0f}', 'start').ref(-t.S_B[0], -t.S_B[1], 118, 440, '4 Ø18', 'start')
    c = 560; z = lambda q: c + q - t.ZG - 230; b_ = t.YP - t.S_T - t.S_N[1]
    p.pol([(z(t.ZG), t.S_Y), (z(t.ZGE), t.S_Y), (z(t.ZGE), b_), (z(t.ZG), b_)]).pol([(z(t.ZGE), t.YP), (z(t.S_Z), t.YP), (z(t.S_Z), t.YP - t.S_T), (z(t.ZGE), t.YP - t.S_T)]).pol([(z(t.ZGE), t.YP - t.S_T), (z(t.S_Z), t.YP - t.S_T), (z(t.S_Z), t.YP - t.S_T - t.S_N[2]), (z(t.PZ[0] + 15), b_), (z(t.ZGE), b_)]).pol([(z(t.ZGE), t.YP - t.S_T), (z(t.ZGE + t.S_CH), t.YP - t.S_T), (z(t.ZGE), t.YP - t.S_T - t.S_CH)], 'vacio')
    for q in t.PZ: p.lin((z(q), t.YP + 14), (z(q), t.YP - t.S_T - 14), 'ej')
    p.dh(z(t.ZG), z(t.ZGE), 50, n(t.S_T), (t.S_Y, t.S_Y)).dh(z(t.ZG), z(t.PZ[0]), 400, n(t.PZ[0] - t.ZG), (b_, t.YP - 14)).dh(z(t.PZ[0]), z(t.PZ[1]), 400, n(t.PZ[1] - t.PZ[0]), (t.YP - 14, t.YP - 14)).dh(z(t.ZG), z(t.S_Z), 430, n(t.S_Z - t.ZG), (b_, t.YP - t.S_T - t.S_N[2])).ref(z(t.S_Z - 22), t.YP - t.S_T - 8, 880, 400, f'2 nervios {t.S_N[0]} × {t.S_N[1]:.0f}', 'start').ref(z(t.ZGE + 3), t.YP - t.S_T - 3, 700, 220, f'chaflán de {t.S_CH:.0f} × {t.S_CH:.0f} en los nervios', 'start').ref(a1 - t.S_N[3] - t.S_N[0] / 2, yb + 12, 300, 440, f'nervios a {t.S_N[3]:.0f} del borde', 'start').dv(862, t.YP - t.S_T - t.S_N[2], t.YP - t.S_T, n(t.S_N[2]), z(t.S_Z)).ref(z(t.ZGE), t.YP, 700, 250, 'filetes de 6 en todo el contacto', 'start').ref(z(t.PZ[0]), t.YP, 760, 290, '4 Ø18 para las patas', 'start')
    return p.svg('Soporte del reductor')
def planta_patas():
    a0, b0 = t.S_X[0], t.ZGE; A, B = t.S_X[1] - a0, t.S_Z - b0; p = P(1040, 460, 1.35, 330, 390); p.pol([(0, 0), (A, 0), (A, B), (0, B)])
    for x in t.PX:
        for z in t.PZ: p.cir(x - a0, z - b0, 18, 'vacio')
    xs = [t.PX[0] - a0, t.PX[1] - a0]; zs = [t.PZ[0] - b0, t.PZ[1] - b0]; e = t.X0 - a0; p.lin((e, -10), (e, B + 12), 'ej').txt(p.X(e), 14, 'eje de rueda')
    p.dh(0, xs[0], 420, n(xs[0]), (0, zs[0])).dh(xs[0], xs[1], 420, n(xs[1] - xs[0]), (zs[0], zs[0])).dh(xs[1], A, 420, n(A - xs[1]), (zs[0], 0)).dh(0, A, 448, n(A), (0, 0)).dv(300, 0, zs[0], n(zs[0]), 0).dv(300, zs[0], zs[1], n(zs[1] - zs[0]), 0).dv(268, 0, B, n(B), 0).dh(xs[0], e, 40, n(t.X0 - t.PX[0]), (zs[1], B)).ref(xs[1], zs[1], 800, 60, '4 Ø18, espesor 12.7', 'start').ref(A / 2, 0, 740, 380, 'cara vertical', 'start'); return p.svg('Cara horizontal del soporte, vista de arriba')
def anillos():
    p = P(760, 300, 1.7, 90, 150); x = 0
    for D, d, L, tx in ((90, 80, t.Z0 - 35 - t.Z_RI, 'Casquillo de la rueda'), (90, 60, t.Z1 - t.Z_RE - 33, 'Casquillo del reductor'), (70, 17, 10, 'Arandela de la punta')):
        c = 2 if d == 60 else 0      # chaflán contra el rodamiento, libra el radio del eje
        for s in (1, -1): p.pol([(x + c, s * d / 2), (x + L, s * d / 2), (x + L, s * D / 2), (x, s * D / 2), (x, s * (d / 2 + c))])
        if c: p.ref(x + 1, -d / 2 - 1, p.X(x) + 10, 22, 'chaflán 2 × 45°, solo de este lado')
        if c: p.ref(x + L - 1, D / 2 - 1, p.X(x + L) + 40, 44, 'punta libre: de Ø90 a Ø85.5 a 20°, para el labio del retén', 'middle')
        p.lin((x, d / 2), (x, -d / 2), 'vis').lin((x + L, d / 2), (x + L, -d / 2), 'vis').eje(x - 8, x + L + 8); p.dh(x, x + L, 252, n(L), (-D / 2, -D / 2)).dv(p.X(x) - 12, -D / 2, D / 2, f'Ø{D}' + (' h9' if D == 90 else ''), x).dv(p.X(x + L) + 28, -d / 2, d / 2, {80: 'Ø80.1 +0.1/0', 60: 'Ø60 H7', 17: 'Ø17'}[d], x + L); p.txt(p.X(x + L / 2), 284, tx); x += 145
    return p.svg('Casquillos y arandela')
def barras():
    p = P(1040, 330, 1.5, 230, 110)
    p.pol([(-93, -24), (93, -24), (93, 24), (-93, 24)]).cir(-68, 0, 14, 'vacio').cir(62, 0, 14, 'vacio').txt(p.X(0), 40, 'Barra roscada de la garra: 2 M16').txt(p.X(0), 58, 'espesor 19.05')
    p.dh(-93, 93, 210, '186', (-24, -24)).dh(-68, 62, 182, '130', (0, 0)).dv(20, -24, 24, '48', -93)
    c = 330; w = t.S_SY; p.pol([(c - w, -25.4), (c + w, -25.4), (c + w, 25.4), (c - w, 25.4)]).cir(c - t.S_B[1], 0, 18, 'vacio').cir(c + t.S_B[1], 0, 18, 'vacio').txt(p.X(c), 40, 'Suplemento del soporte: 2 Ø18, espesor 4.8').txt(p.X(c), 58, 'se recorta al ras del Ø236 del alma')
    p.dh(c - w, c + w, 210, n(2 * w), (-25.4, -25.4)).dh(c - t.S_B[1], c + t.S_B[1], 182, n(2 * t.S_B[1]), (0, 0)).dv(p.X(c + w) + 24, -25.4, 25.4, '50.8', c + w)
    for x0, L, b, tx, red, cf in ((-60, 60, 22, 'Chaveta de la rueda, 22 × 14, dos puntas redondas', 1, '0.6 a 0.8'), (250, 107, 14, 'Chaveta del reductor, 14 × 9, punta redonda hacia adentro', 0, '0.4 a 0.6')):
        y = 270; p.o.append(f'<rect class="mat" x="{p.X(x0)}" y="{y - b * .75}" width="{L * 1.5}" height="{b * 1.5}" rx="{b * .75}"/>' if red else f'<path class="mat" d="M{p.X(x0) + L * 1.5} {y - b * .75}H{p.X(x0) + b * .75}a{b * .75} {b * .75} 0 0 0 0 {b * 1.5}H{p.X(x0) + L * 1.5}Z"/>'); p.txt(p.X(x0 + L / 2), y - 26, tx).txt(p.X(x0 + L / 2), y + 40, f'largo {L}; lado del eje, marcado:').txt(p.X(x0 + L / 2), y + 58, f'chaflán 1.2 × 45°; lado del cubo: {cf}')
    return p.svg('Barra roscada, suplemento y chavetas')
LAM = dict(DIAF=diafragma, BASEL=base_larguero, BARRA=barras, RUEDA=rueda, EJEM=lambda: eje(True), EJEC=lambda: eje(False), ALOJ=aloj, TAPA1=lambda: tapa(5.2, False, 'Tapa ciega'), TAPA2=lambda: tapa(5.2, True, 'Tapa con paso'), ANI=anillos, PARED=pared, ALMA=alma, CAJON=cajon, SECC=seccion, CABE=cabecera, GARRA=garra, SOPO=soporte, SOPH=planta_patas)
