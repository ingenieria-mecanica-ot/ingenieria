"""Esquemas de la memoria 1: rueda, eje, rodamientos, alojamiento y pared. z a lo largo del eje (0 = medio de la rueda), r radial. Medidas en mm, de testera.py."""
from math import *
from esquemas import *
import testera as t
W = 5.7
EJE = [(d, a - 750, b - 750) for d, a, b in t.eje(True)[1]]; ZR = 69.9; ZC, ZF = t.Z1 - 750, t.Z1 + t.LH - 750; LR = 139.8
def eje(e, zmax=1e9, zmin=-1e9, y=0., esc=1., chav=True, ls='thick'):
    S = [(d * esc, max(a, zmin), min(b, zmax)) for d, a, b in EJE if a < zmax and b > zmin]
    up = [q for d, a, b in S for q in ((a, y + d / 2), (b, y + d / 2))]; lo = [(a, 2 * y - b) for a, b in reversed(up)]
    e.pol(up + lo, e=ls)
    for (d, a, b), (d2, a2, b2) in zip(S, S[1:]): e.linea((b, y - max(d, d2) / 2), (b, y + max(d, d2) / 2), e='thin')
    if chav and zmin < -30 and zmax > 30: e.raw(rf'\draw[thin] (-19,{y - 11}) -- (19,{y - 11}) arc (-90:90:11) -- (-19,{y + 11}) arc (90:270:11);')
    if chav and zmax > 340: e.raw(rf'\draw[thin] ({ZF - 10},{y - 7}) -- ({ZF - 110},{y - 7}) arc (270:90:7) -- ({ZF - 10},{y + 7});')
    return e.eje((max(S[0][1], zmin) - 12, y), (S[-1][2] + 12, y))
def rod(e, zc, lados=(1, -1), a=0.):
    for s in lados: e.rec(zc - 16.5, s * 40, zc + 16.5, s * 70, e='thin').linea((zc - 16.5, s * 40), (zc + 16.5, s * 70), e='very thin').linea((zc - 16.5, s * 70), (zc + 16.5, s * 40), e='very thin')
    return e
RUE = [(-35, 42.5), (-35, 65), (-27.5, 65), (-27.5, 85), (-52.5, 85), (-52.5, 114), (-32.5, 114), (-32.5, 100), (32.5, 100), (32.5, 114), (52.5, 114), (52.5, 85), (27.5, 85), (27.5, 65), (35, 65), (35, 42.5)]
def rueda(e, lados=(1, -1), ray=True):
    for s in lados: (e.ray if ray else e.pol)([(z, s * r) for z, r in RUE], **({} if ray else {}))
    return e
def barra(e, y=-100): return e.pol([(-25.6, y), (25.6, y), (28.6, y - 3), (28.6, y - 40), (-28.6, y - 40), (-28.6, y - 3)])
def placa():
    e = E(W, -125, 125, 'par de placa'); e.pol([(-75, -80), (75, -80), (90, -20), (60, 75), (-60, 75), (-90, -20)]).cir(0, 0, 37, e='thin').ray([(25 * cos(radians(a)), 25 * sin(radians(a))) for a in range(0, 360, 10)]).rec(-7, 19.5, 7, 28.5, e='thin', f='fill=white')
    return e.eje((-100, 0), (100, 0)).eje((0, -90), (0, 90)).mom(0, 0, 52, 200, -20, '$T_p$', en=.42).ref((-30, -21), (-95, -92), 'eje hueco', 'north').ref((14, -14), (95, -92), 'eje Ø50', 'north').tex(-78, 62, 'reductor', 'south east').out()
def patina(Tr=True):
    e = E(W, -150, 150, 'rueda patinando'); e.cir(0, 0, 100).cir(0, 0, 114, e='thin').cir(0, 0, 65, e='thin').cir(0, 0, 42.5).rec(-150, -140, 150, -100, f='fill=white').tex(-110, -120, 'riel')
    e.eje((-125, 0), (125, 0)).fle((0, 85), (0, 6), '$N$', N, 'west').fle((128, -95), (4, -95), r'', Z).tex(128, -90, r'$\mu N$', 'south', Z).cota((0, 0), (0, -98), '', -.75).tex(-48, -30, '$D/2$', 'east')
    return e.mom(0, 0, 53, 160, 20, '').tex(-30, 72, '$T_r$', c=R).out()
def base(ancho=W, z0=-150, z1=375, n='eje', ray=False):
    e = E(ancho, z0, z1, n); eje(e, chav=False); rueda(e, ray=ray); rod(e, -ZR); rod(e, ZR); return e
def equilibrio(L):
    e = base(12.5, -190, 420, 'equilibrio'); barra(e).tex(0, -122, 'riel')
    e.fle((0, -205), (0, -143), '$N$', a_='west').fle((-120, -104), (-55, -104), '$H$').fle((255, 95), (255, 28), '$S$').mom(300, 0, 42, 60, -60, '$M_S$', en=.03)
    e.fle((-ZR, 150), (-ZR, 73), '$V_1$ punta', Z).fle((ZR, 150), (ZR, 73), '$V_2$ motor', Z)
    e.fle((-96, 55), (-150, 55), '', Z).tex(-153, 55, '$A_1$', 'east', Z).fle((150, 55), (96, 55), '$A_2$', Z, 'west').fle((412, 0), (372, 0), '', Z).tex(414, 8, '$F_z$', 'south east', Z)
    return e.cota((-ZR, -72), (ZR, -72), f'$L={L:.1f}$', -3.4).out()
def axial():
    e = base(n='a lo largo'); return e.fle((-115, -107), (-55, -107), '$H$').fle((-92, 55), (-140, 55), '', Z).tex(-118, 62, '$A_1$', 'south', Z).fle((150, 55), (96, 55), '$A_2$', Z).fle((325, 60), (270, 60), '', Z).tex(297, 66, '$F_z$', 'south', Z).out()
def vertical():
    e = base(n='vertical'); return e.fle((0, -175), (0, -116), '$N$', a_='west').fle((-ZR, 145), (-ZR, 74), '$V_1$', Z).fle((ZR, 145), (ZR, 74), '$V_2$', Z).fle((255, 100), (255, 28), '$S$').out()
def momento():
    e = base(n='momento'); return e.fle((-115, -107), (-55, -107), '$H$').fle((-ZR, 145), (-ZR, 74), '$V_1$', Z).fle((ZR, 145), (ZR, 74), '$V_2$', Z).mom(290, 0, 48, 70, -70, '$M_S$', en=.08).cota((56, -100), (56, 0), '100', -1.1).cota((-ZR, -72), (ZR, -72), '$L$', -1.55).out()
def reac2(term):
    """Apoyos del eje con la reacción buscada en rojo."""
    e = base(n='reacción ' + term); e.fle((0, -165), (0, -116), '$N$', N, 'west').fle((-115, -107), (-55, -107), '$H$', N).fle((255, 100), (255, 28), '$S$', N).mom(310, 0, 45, -70, 70, '$M$', N, en=.93)
    if term == 'R': return e.fle((ZR, 160), (ZR, 74), '$R$').cota((-ZR, -72), (ZR, -72), '$L$', -1.55).out()
    return e.fle((-ZR, 145), (-ZR, 74), '', Z).fle((ZR, 145), (ZR, 74), '', Z).raw(rf'\draw[{R},dashed,thick] (0,120) -- (0,-58);').tex(0, 124, '$M_c$', 'south', R).cota((-ZR, -72), (ZR, -72), '$L$', -1.55).out()
def rueda_riel(rojo):
    e = E(W, -120, 120, 'rueda y riel'); rueda(e, (-1,)); e.pol([(-35, 0), (35, 0), (35, -42.5), (-35, -42.5)], e='thin').eje((-70, 0), (70, 0)); barra(e).tex(0, -124, 'riel')
    if rojo == 'P': return e.fle((0, 62), (0, 4), '$P_e$').raw(rf'\draw[{R},line width=1.6pt] (-25.6,-100) -- (25.6,-100);').out()
    return e.cota((-25.6, -141), (25.6, -141), '$W$', -.25, R).cota((-52.5, 0), (-52.5, -100), r'$\frac D2$', -.75, R, d=(0, -1)).out()
def cubo(rojo):
    e = E(W, -100, 100, 'cubo'); P = [(65 * cos(radians(a)), 65 * sin(radians(a))) for a in range(0, 360, 6)]; H_ = [(42.5 * cos(radians(a)), 42.5 * sin(radians(a))) for a in range(0, 360, 6)]
    if rojo == 'p':
        e.ray(P).pol(H_, f='fill=white')
        for a in range(0, 360, 30): e.fle((26 * cos(radians(a)), 26 * sin(radians(a))), (41 * cos(radians(a)), 41 * sin(radians(a))))
        return e.tex(0, 0, '$p$', c=R).cota((-42.5, 0), (42.5, 0), '$d$', -2.3).cota((-65, 0), (65, 0), '$d_o$', 1.95).out()
    e.ray([p for p in P if p[1] >= -1e-6] + [(-65, 0), (-42.5, 0)] + [p for p in H_ if p[1] >= -1e-6][::-1] + [(42.5, 0), (65, 0)])
    for s in (1, -1):
        e.linea((s * 42.5, 0), (s * 42.5, -38), (s * 65, -24), (s * 65, 0), e='thin', c=R)
        for x, y in ((42.5, -38), (50, -33), (57.5, -28.6), (65, -24)): e.fle((s * x, 0), (s * x, y))
    return e.tex(0, -22, r'$\sigma_t$', c=R).ref((52, 38), (75, 62), 'cubo', 'south').tex(0, 18, 'mitad del cubo,\\\\cortada', w=1.6).out()
def extractor(rojo):
    e = E(W, -75, 95, 'extractor'); e.ray([(-35, 42.5), (-35, 65), (-27.5, 65), (-27.5, 85), (27.5, 85), (27.5, 65), (35, 65), (35, 42.5)]).rec(-60, 20, 65, 42.5, f='fill=white').tex(-10, 31, 'eje Ø85').zig((-60, 20), (65, 20))
    e.rec(-35 - 22, 47.5, -35 + 24, 57.5, f='fill=white').rec(-64, 44, -57, 61, f='fill=white').eje((-72, 52.5), (0, 52.5))
    if rojo == 'F':
        for z in (-25, 0, 25): e.fle((z - 9, 44.2), (z + 7, 44.2))
        return e.ref((25, 44), (50, 74), '$f\\,p$', 'south', R).out()
    if rojo == 'b': return e.fle((-64, 52.5), (-74, 52.5)).macizo([(-57, 47.5), (-35, 47.5), (-35, 57.5), (-57, 57.5)]).ref((-46, 57.5), (-52, 76), '$A_b$ de 4 M10', 'south', R).out()
    return e.raw(rf'\draw[{R},line width=1.4pt] (-35,47.5) -- (-15,47.5) (-35,57.5) -- (-15,57.5);').cota((-35, 57.5), (-15, 57.5), '20', 1.05, R, lado='b').ref((-22, 57.5), (35, 97), 'corte en el cubo', None, R).out()
def pestana():
    e = E(W, -10, 95, 'pestaña'); e.ray([(0, 114), (20, 114), (20, 100), (60, 100), (60, 85), (0, 85)]).zig((60, 85), (60, 100)).fle((52, 109), (21, 109), '$H$').cota((20, 100), (20, 114), '$h=14$', -2.35).cota((0, 114), (20, 114), '$t=20$', .3)
    return e.raw(rf'\draw[{R},line width=1.5pt] (0,100) -- (20,100);').tex(-2, 100, 'raíz', 'east', R).out()
def escalon():
    e = E(W, -45, 45, 'escalón'); e.raw(r'\draw[thick] (-38,30) -- (0,30) -- (0,26.5) arc (180:270:1.5) -- (36,25) (-38,-30) -- (0,-30) -- (0,-26.5) arc (180:90:1.5) -- (36,-25); \draw[thin] (0,-26.5) -- (0,26.5);').zig((-38, -30), (-38, 30)).zig((36, -25), (36, 25)).eje((-44, 0), (42, 0))
    e.cota((-26, -30), (-26, 30), '', -.25).tex(-23, 12, '$D=60$', 'west').cota((8, -25), (8, 25), '', -.02).tex(10, 12, '$d=50$', 'west').ref((.5, 25.5), (14, 38), '$r=1.5$', None, R); return e.out()
def corte_eje(zc, d, tM, tT, sb, tau, lab_t=None):
    """El eje cortado en zc: qué pasa por la cara, y la tensión en cada punto."""
    e = E(W, -110, 375, f'corte del eje en {zc:.0f}'); eje(e, zmax=zc, chav=False); r = d / 2
    if zc < 330: e.raw(rf'\draw[thin,densely dotted] ({zc},{r}) -- (366,{r}) -- (366,{-r}) -- ({zc},{-r});') if zc > 100 else None
    e.raw(rf'\draw[{R},line width=1.4pt] ({zc},{-r - 6}) -- ({zc},{r + 6});').mom(zc + 6, 0, 45, -75, 75, tM, Z, en=.95)
    y = -165; R_ = 52; e.cir(-40, y, R_).eje((-105, y), (25, y)).eje((-40, y - 62), (-40, y + 62)).tex(-40, y - R_ - 6, f'Ø{d:.0f}', 'north').mom(-40, y, 32, 150, 30, '', Z).tex(-34, y - 8, tT, 'north west', Z)
    x = 110; e.linea((x, y - R_), (x, y + R_), e='thin').linea((x, y + R_), (x + 45, y + R_), (x - 45, y - R_), (x, y - R_), c=R).tex(x + 2, y + R_ + 4, rf'$\sigma_b={sb:.1f}$', 'south', R).tex(x, y - R_ - 6, 'flexión', 'north')
    for q in (.33, .66): e.fle((x, y + R_ * q), (x + 45 * q, y + R_ * q), e='thin').fle((x, y - R_ * q), (x - 45 * q, y - R_ * q), e='thin')
    x = 270; e.linea((x, y - R_), (x, y + R_), e='thin').linea((x, y + R_), (x + 45, y + R_), (x - 45, y - R_), (x, y - R_), c=R).tex(x + 5, y + R_ + 4, rf'$\tau={tau:.1f}$', 'south', R).tex(x, y - R_ - 6, 'torsión', 'north'); return e.out()
def corte_v(tau, tv, D='50', V='$S$', Tq='$T_r$'):
    e = E(W, -70, 260, 'torsión más corte'); e.cir(0, 0, 50).eje((-62, 0), (62, 0)).fle((0, 45), (0, 6), '', Z).tex(6, 28, V, 'west', Z).mom(0, 0, 36, 210, 330, '', Z).tex(8, -8, Tq, 'north west', Z).tex(0, -56, 'Ø' + D, 'north')
    x = 105; e.linea((x, -50), (x, 50), e='thin').linea((x, 50), (x + 40, 50), (x - 40, -50), (x, -50), c=R).raw(rf'\fill[{R}] ({x},0) circle (3);').tex(x, 56, rf'$\tau={tau:.1f}$', 'south', R).tex(x, -56, 'torsión', 'north')
    x = 195; e.linea((x, -50), (x, 50), e='thin').raw(rf'\draw[thick,{R}] plot[domain=-50:50,samples=40] ({{{x}+34*(1-(\x/50)^2)}},\x);').tex(x + 10, 56, rf'$\tau_V={tv:.1f}$', 'south', R).tex(x + 10, -56, 'corte', 'north'); return e.out()
def chaveta(caso, rojo):
    """Sección por la chaveta; caso: rueda o reductor."""
    d, b, h, te, D = (85, 22, 14, 9, 130) if caso == 'rueda' else (50, 14, 9, 5.5, 74); r = d / 2; k = 1 if caso == 'rueda' else .62; e = E(W, -75 * k, 75 * k, f'chaveta {caso} {rojo}'); pc = lambda q, a: (q * cos(radians(a)), q * sin(radians(a))); a0 = degrees(asin(b / 2 / r)); yb, yt = r - te, r - te + h
    e.ray([pc(D / 2, a) for a in range(12, 169, 4)] + [pc(r, a) for a in range(168, 11, -4)], -45); e.ray([pc(r, a) for a in range(168, 89 + int(a0), -4)] + [(-b / 2, sqrt(r * r - b * b / 4)), (-b / 2, yb), (b / 2, yb), (b / 2, sqrt(r * r - b * b / 4))] + [pc(r, a) for a in range(88 - int(a0), 11, -4)] + [(0, r * .2)])
    e.rec(-b / 2, yb, b / 2, yt, f='fill=white').mom(0, 0, r * .55, 130, 50, '', Z).tex(0, r * .37, '$T_r$', 'center', Z, f=True, libre=True)
    if rojo == 'cubo': e.raw(rf'\draw[{R},line width=2pt] ({b / 2},{r}) -- ({b / 2},{yt});').ref((b / 2, (r + yt) / 2), (b * 1.6, D / 2 + 6 * k), "$h'$", None, R)
    elif rojo == 'corte': e.raw(rf'\draw[{R},line width=1.6pt] ({-b / 2},{r}) -- ({b / 2},{r});').cota((-b / 2, yt), (b / 2, yt), f'$b={b}$', (D / 2 - yt) * e.k + .2, R)
    else: e.raw(rf'\draw[{R},line width=2pt] ({-b / 2},{yb}) -- ({-b / 2},{r - 1});').ref((-b / 2, yb + te / 2), (-b * 1.7, D / 2 + 6 * k), 'lado del eje', None, R)
    return e.out()
def rodam(rojo, lado):
    e = E(W, -60, 60, 'rodamiento ' + rojo); e.ray([(-16.5, 70), (16.5, 70), (16.5, 61), (-16.5, 61)], 45, 2.4).ray([(-16.5, 40), (16.5, 40), (16.5, 48), (3, 46), (-3, 46), (-16.5, 48)], -45, 2.4)
    for s in (1, -1): e.raw(rf'\draw[thick,rotate around={{{-s * 12}:({s * 8.5},54)}}] ({s * 8.5 - 5.5},48.5) rectangle ({s * 8.5 + 5.5},60);')
    e.rec(-45, 18, 45, 40, e='thin').zig((-45, 18), (45, 18)).tex(0, 28, 'eje').eje((0, 44), (0, 78))
    if rojo == 'R': e.fle((0, 100), (0, 71), '$R$')
    if rojo == 'A': e.fle((-45, 65), (-17, 65), '$A$')
    if rojo == 'P': e.fle((0, 100), (0, 71), '$R$', N).fle((-45, 65), (-17, 65), '$A$', N).fle((-27, 97), (-9, 72), '$P$')
    if rojo == '0': e.fle((0, 100), (0, 71), '$R$', N).fle((-45, 65), (-17, 65), '$H$', N).fle((-27, 97), (-9, 72), '$P_0$')
    return e.out()
def vida(P, C, n, Lh=4e4):
    """Carga y vida: la recta del rodamiento y el punto pedido."""
    e = E(W, -.8, 3.4, 'vida'); lx = lambda h: (log10(h) - 3.7) * 1.55; F = lambda h: C / (60 * n * h / 1e6)**.3; y0 = log10(F(4e5)) - .02; ly = lambda p: (log10(p) - y0) * 3.2 + .1
    e.linea((0, ly(F(5e3)) + .25), (0, 0), (3.2, 0), e='thin').linea((lx(5.2e3), ly(F(5.2e3))), (lx(4e5), ly(F(4e5)))).tex(.08, ly(F(5e3)) + .25, '$P$ (kN)', 'south')
    for h, q in ((1e4, r'$10^4$'), (1e5, r'$10^5$')): e.linea((lx(h), 0), (lx(h), -.05), e='thin').tex(lx(h), -.07, q, 'north')
    e.tex(3.2, -.33, 'horas', 'north east').raw(rf'\draw[very thin,dashed] ({lx(Lh)},0) -- ({lx(Lh)},{ly(F(Lh))}) -- (0,{ly(F(Lh))}); \draw[very thin,dashed,{R}] (0,{ly(P)}) -- ({lx(Lh)},{ly(P)}); \fill[{R}] ({lx(Lh)},{ly(P)}) circle (.05);').tex(-.04, ly(F(Lh)) + .06, f'{F(Lh):.0f}', 'east').tex(-.04, ly(P) - .04, f'{P:.0f}', 'east', R).tex(lx(Lh), -.07, '40\\,000', 'north'); return e.ref((lx(9e3), ly(F(9e3))), (1.6, ly(F(5e3)) + .1), '$C=264$').out()
def seeger():
    e = E(W, -30, 42, 'ranura'); e.ray([(-28, 18), (-28, 40), (-2.65, 40), (-2.65, 38.25), (0, 38.25), (0, 40), (40, 40), (40, 18)], e=None).linea((-28, 40), (-2.65, 40), (-2.65, 38.25), (0, 38.25), (0, 40), (40, 40)).zig((-28, 18), (40, 18)).zig((-28, 18), (-28, 40)).rec(-2.55, 38.25, -.05, 46, f='fill=black!15').rec(0, 40, 33, 52, e='thin').tex(17, 46, 'aro interior').tex(8, 26, 'eje Ø80', f=True, libre=True)
    return e.raw(rf'\draw[{R},line width=2pt] (-2.65,38.25) -- (-2.65,40);').fle((26, 57), (4, 57), '$H$').ref((-2.65, 39.3), (-16, 52), 'ranura', None, R).ref((-1.3, 45), (-8, 60), 'anillo Seeger', 'south').out()
def arandela(rojo):
    e = E(W, -62, 52, 'arandela ' + rojo); e.ray([(-50, -25), (0, -25), (0, -8), (-40, -8), (-40, 8), (0, 8), (0, 25), (-50, 25)], e=None).linea((-50, -25), (0, -25), (0, 25), (-50, 25)).zig((-50, -25), (-50, 25)).ray([(-50, 25.5), (0, 25.5), (0, 37), (-50, 37)], -45).ray([(-50, -25.5), (0, -25.5), (0, -37), (-50, -37)], -45)
    for s in (1, -1): e.ray([(2, s * 8.5), (12, s * 8.5), (12, s * 35), (2, s * 35)], 45, 2.2)
    e.rec(-30, -8, 12, 8, f='fill=white').rec(12, -13, 22, 13, f='fill=white').eje((-58, 0), (30, 0)).tex(-36, 16, 'eje', f=True, libre=True).ref((-20, 34), (-32, 50), 'eje hueco', 'south')
    if rojo == 'F': return e.fle((22, 0), (42, 0), '').tex(42, 2, '$F$', 'south', R).fle((-14, 31), (1.5, 31), c=Z).fle((-14, -31), (1.5, -31), c=Z).out()
    if rojo == 't': return e.raw(rf'\draw[{R},line width=1.5pt] (2,-10) -- (12,-10) (2,10) -- (12,10);').cota((2, 35), (12, 35), '$t=10$', .3, R, lado='b').cota((12, 0), (12, 35), '$r_e$', -1.25, d=(0, 1)).cota((12, 0), (12, -8.5), '$r_c$', 1.0, d=(0, -1), lado='b').out()
    if rojo == 'b': return e.fle((22, 0), (42, 0), '').tex(42, 2, '$F$', 'south', R).macizo([(-14, -8), (2, -8), (2, 8), (-14, 8)]).ref((-6, 8), (24, 40), '$A_b$ de M16', None, R).out()
    return e.raw(rf'\draw[{R},line width=1.5pt] (-30,-8) -- (0,-8) (-30,8) -- (0,8);').cota((-30, -37), (0, -37), '30', -.3, R).ref((-15, 8), (14, 46), 'corte en el eje', None, R).out()
# ---- pared y alojamiento
def pared(rojo):
    e = E(W, -215, 215, 'pared ' + rojo); q = [(-182, 138), (190, 138), (190, -105), (-73, -105), (-73, -82), (-182, -82)]; e.pol(q).cir(0, 0, 80).zig((-182, -82), (-182, 138)).eje((-95, 0), (95, 0)).eje((0, -92), (0, 150))
    for a in t.ANG: e.cir(93 * cos(radians(a)), 93 * sin(radians(a)), 5, e='thin')
    if rojo == 'puente': return e.macizo([(80 * cos(radians(a)), 80 * sin(radians(a))) for a in range(180, -1, -6)] + [(80, 138), (-80, 138)]).fle((0, 20), (0, 78), '').tex(6, 30, '$R$', 'west', R).cota((0, 80), (0, 138), '$h=58$', -1.3, R).cota((-80, 0), (80, 0), r'\hspace{9mm}160', -.3).out()
    return e.raw(rf'\draw[{R},line width=1.4pt,dashed] (-80,0) -- (-80,138) (80,0) -- (80,138);').fle((0, 20), (0, 78), '').tex(6, 30, '$R$', 'west', R).cota((0, 80), (0, 138), '$l_c=58$', -1.3, R).out()
ALO = [(-42.9, 52), (-42.9, 80), (0, 80), (0, 111), (12, 111), (12, 70), (-27.6, 70), (-27.6, 64), (-29.6, 64), (-29.6, 55), (-39.9, 55), (-39.9, 52)]
TAP = [(24.2, 30), (24.2, 111), (12.2, 111), (12.2, 69.9), (5.4, 69.9), (5.4, 64), (18, 64), (18, 30)]
def aloj(n, z0=-62, z1=62, ancho=W, tapa=True, rodm=True, bul=True):
    """Media sección del alojamiento con su tapa. z = 0: cara de afuera de la pared."""
    e = E(ancho, z0, z1, n); e.ray([(-19.05, 80), (0, 80), (0, 138), (-19.05, 138)], 45).ray(ALO, -45, 2.6)
    if rodm: e.rec(-27.6, 40, 5.4, 70, e='thin').linea((-27.6, 40), (5.4, 70), e='very thin').linea((-27.6, 70), (5.4, 40), e='very thin')
    if tapa: e.ray([(a, max(b, 40)) for a, b in TAP], 45, 2.6)
    if bul: e.rec(-13.3, 87, 26.7, 99, e='thin', f='fill=white').rec(26.7, 83.5, 34.2, 102.5, e='thin', f='fill=white').eje((-20, 93), (42, 93))
    return e.tex(-9.5, 128, 'pared', f=True, libre=True)
def apoyo_espiga():
    e = aloj('espiga', tapa=False, bul=False, rodm=False); return e.raw(rf'\draw[{R},line width=2pt] (-12.5,80) -- (0,80);').fle((-25, 40), (-25, 66), '$R$').cota((-12.5, 80), (0, 80), '12.5', -1.9, R, lado='b').out()
def pared_planta(rojo, s1, s2, vH='$H$'):
    """La pared vista desde arriba: apoya en el diafragma y en la cabecera."""
    e = E(W, -235, 235, 'pared en planta ' + rojo); e.ray([(-s1, 0), (-111, 0), (-111, 19), (-s1, 19)]).ray([(111, 0), (s2, 0), (s2, 19), (111, 19)]).rer(-111, -23, 111, 31, ang=-45).rer(-s1 - 4, -95, -s1, 0).rer(s2, -95, s2 + 19, 19)
    e.tex(-s1 - 8, -60, 'dia-\\\\fragma', 'east', w=.9).tex(s2 - 4, -70, 'cabecera', 'east').tex(0, 4, 'alojamiento', f=True, libre=True).cota((-s1, 19), (0, 31), f'$s_1={s1:.0f}$', 1.15, d=(1, 0)).cota((0, 31), (s2, 19), f'$s_2={s2:.0f}$', 1.15 - 12 * e.k, d=(1, 0)).fle((0, -80), (0, -25), vH)
    b = -175; e.linea((-s1, b), (s2, b), e='thin').linea((-s1, b), (-111, b - 38), (111, b - 46), (s2, b), c=Z).raw(rf'\draw[thin,densely dotted] (-111,{b}) -- (-111,{b - 38}) (111,{b}) -- (111,{b - 46});').tex(0, b - 8, 'momento en la pared', 'north')
    if rojo == 'M': e.raw(rf'\draw[{R},line width=1.6pt] (111,{b}) -- (111,{b - 46});').tex(116, b - 48, '$M_u$', 'north', R)
    else: e.raw(rf'\draw[{R},line width=1.6pt] (118,{b}) -- (118,{b - 42}); \draw[{R},dashed] (118,-30) -- (118,19);').tex(122, b - 46, '$H_s\\,m$', 'north', R)
    return e.out()
def pie_cordon():
    e = E(W, -52, 48, 'pie del cordón'); e.ray([(-19.05, 70), (0, 70), (0, 150), (-19.05, 150)]).ray([(0, 118), (4.8, 118), (4.8, 150), (0, 150)], -45, 2.2).filete(0, 118, 4.8, 1, -1).zig((-19.05, 70), (0, 70)).zig((-19.05, 150), (4.8, 150)).tex(8, 140, 'alma 4.8', 'west').tex(-22, 140, 'pared', 'east')
    e.raw(rf'\draw[{R},line width=1.5pt] (-19.05,113) -- (0,113);')
    for y, x in ((-19.05, -12), (-14, -5.6), (-5, 5.6), (0, 12)): e.fle((y, 113), (y, 113 + x), e='thin')
    return e.tex(-22, 113, '$S_H$', 'east', R).iso((2.4, 116), (14, 100), '4.8').out()
def soporte_pared():
    e = E(W, -235, 235, 'momento del soporte'); e.ray([(-182, 0), (190, 0), (190, 19), (-182, 19)]).rer(-186, -70, -182, 0).rer(190, -70, 209, 19)
    e.tex(-178, -50, 'diafragma', 'west').tex(186, -50, 'cabecera', 'east').rec(-165, 24, 165, 40, e='thin').tex(130, 62, 'soporte del motor').mom(0, 32, 32, 160, 20, r'$\Delta M$')
    b = -120; return e.linea((-182, b), (190, b), e='thin').linea((-182, b), (0, b - 42), (0, b + 40), (190, b), c=Z).tex(14, b + 50, r'$\beta_v\,\Delta M$', 'west', R).tex(-90, b + 5, 'momento', 'south').out()
def circulo8(rojo, r=93):
    e = E(W, -150, 150, 'círculo de bulones ' + rojo); e.cir(0, 0, 111).cir(0, 0, 80, e='thin').cir(0, 0, r, e='very thin,dashed').eje((-125, 0), (125, 0)).eje((0, -122), (0, 122))
    for a in t.ANG:
        x, y = r * cos(radians(a)), r * sin(radians(a)); top = a in (67.5, 112.5); e.cir(x, y, 6.5, c=R if top else N, f=f'fill={R}!30' if top else '')
    return e.cota((0, 0), (r * cos(radians(337.5)), r * sin(radians(337.5))), '', .02).tex(36, -24, '$r=93$', 'north').tex(0, 126, '$T_u$ en los dos de arriba', 'south', R).out()
def vuelco():
    e = aloj('vuelco'); return e.fle((-11.1, 20), (-11.1, 39), '$R$').eje((-9.5, 74), (-9.5, 146)).fle((34.5, 93), (55, 93), '').tex(50, 96, '$T_u$', 'south', R).cota((-11.1, 146), (-9.5, 146), '1.575', .25, lado='b').out()
def cabecera_m8(rojo):
    if rojo == 'V':
        e = E(W, -150, 150, 'M8 de la cabecera'); e.rec(-90, -105, 90, 144).eje((0, -115), (0, 155))
        for z in (-71.5, 71.5):
            for y in (-91, 125): e.cir(z, y, 5, c=R if (z, y) == (71.5, 125) else N)
        e.raw(r'\fill (0,17) circle (3);').fle((-60, 0), (-8, 0), r'$\beta H$', N).cota((0, 17), (71.5, 125), r'$\rho$', .12).tex(8, 10, 'centro', 'west')
        return e.fle((71.5, 125), (112, 100), '').tex(114, 98, '$V_u$', 'west', R).tex(0, -112, 'tapa de cabecera, vista de punta', 'north').out()
    e = E(W, -60, 62, 'M8 ' + rojo); e.ray([(-52, -9.5), (0, -9.5), (0, 9.5), (-52, 9.5)]).zig((-52, -9.5), (-52, 9.5)).ray([(0, -28), (19, -28), (19, 28), (0, 28)], -45).rec(-23.4, -4, 20.6, 4, f='fill=white').rec(19, -8, 20.6, 8, f='fill=white').rec(20.6, -6.5, 26, 6.5, f='fill=white').eje((-30, 0), (36, 0)).tex(-38, 14, 'pared', 'south').tex(9.5, 31, 'cabecera', 'south')
    if rojo == 'fr': return e.raw(rf'\draw[{R},line width=1.6pt] (0,-28) -- (0,28);').fle((-14, 0), (-2, 0), c=Z).fle((14, 0), (2, 0), c=Z).tex(4, -31, r'roce $\mu\,T_b$', 'north', R).out()
    return e.raw(rf'\draw[{R},line width=1.6pt] (-23.4,-4) -- (-5,-4) (-23.4,4) -- (-5,4);').cota((-23.4, -9.5), (-5, -9.5), '16', -.35, R).fle((26, 0), (44, 0), '').tex(45, 0, '$T_b$', 'west', R).out()
def precarga(rojo):
    e = aloj('apriete ' + rojo)
    if rojo == 'F': return e.fle((34.5, 93), (52, 93)).tex(50, 96, '$F_i$', 'south', R).fle((24, 66), (6, 66), c=Z).out()
    if rojo == 'suma': return e.fle((34.5, 93), (52, 93)).tex(50, 96, '$T_{12}$', 'south', R).fle((-50, 55), (-28.5, 55), '$H$').out()
    if rojo == 'rosca': return e.raw(rf'\draw[{R},line width=1.6pt] (-13.3,87) -- (-1,87) (-13.3,99) -- (-1,99);').cota((-13.3, 138), (0, 138), '12', .3, R, lado='b').fle((34.5, 93), (52, 93)).tex(50, 96, '$T_{12}$', 'south', R).out()
    if rojo == 'aro': return e.fle((24, 66), (6, 66)).tex(27, 60, '$8\\,F_{i,min}$', 'west', R).fle((-50, 55), (-28.5, 55), '$H$').out()
    if rojo == 'At': return e.macizo([(0, 87), (12, 87), (12, 99), (0, 99)]).fle((34.5, 93), (52, 93)).tex(50, 96, '$P$', 'south', R).ref((6, 99), (22, 124), '$A_t$', None, R).out()
def flexion(p):
    """Flexión de cada aro bajo el apriete: qué empuja, dónde apoya y el brazo."""
    e = aloj('flexión ' + p, bul=False)
    if p == 'resalte': return e.fle((-14, 67), (-27, 67)).raw(rf'\draw[{R},line width=1.5pt] (-37.6,75) -- (-27.6,75);').tex(-5, 58, '$8\\,T_{12}$', 'center', R, f=True, libre=True).cota((-27.6, 67), (-27.6, 75), '$a=8$', 1.6, lado='b').cota((-39.9, 52), (-29.6, 52), '$t=10$', -.3, lado='a').out()
    if p == 'brida': return e.rec(9.3, 74.45, 12, 78, e='thin', f='fill=black!30').fle((-14, 75), (-32, 75)).tex(-22, 88, '$8\\,T_{12}$', 'east', R).raw(rf'\draw[{R},line width=1.5pt] (0,76) -- (9.3,76);').fle((-17, 93), (-1, 93), c=Z).cota((12, 75), (12, 93), '$a=18$', -2.05, d=(0, 1)).cota((0, 111), (9.3, 111), '$t_r=9.3$', .3, R, lado='b').out()
    return e.fle((-14, 67), (4.5, 67)).tex(-11, 58, '$8\\,T_{12}$', 'center', R, f=True, libre=True).fle((44, 93), (25, 93), c=Z).raw(rf'\draw[{R},line width=1.5pt] (12.2,74) -- (24.2,74);').cota((24.2, 67), (24.2, 93), '$a=26$', -1.35, d=(0, 1)).cota((12.2, 111), (24.2, 111), '$t=12$', .3, lado='b').out()
# ---- cuerpos libres: una pieza por vez, con valores
def k_(v, d=2): return f'{v:.{d}f}'
def dcl_rueda(N, H, Fx, T):
    """La rueda sola: lo que le hace el riel y lo que le hace el eje."""
    e = E(12.5, -175, 420, 'DCL rueda'); rueda(e); e.linea((-35, 42.5), (-35, -42.5), e='thin').linea((35, 42.5), (35, -42.5), e='thin').eje((-75, 0), (36, 0))
    e.fle((0, -170), (0, -103), f'$N={k_(N)}$', a_='west').fle((-100, -107), (-54, -107), f'$H={k_(H)}$')
    for z in (-28, -14, 0, 14, 28): e.fle((z, -14), (z, -41), c=Z, e='thin')
    e.linea((-28, -14), (28, -14), e='thin', c=Z).fle((105, 0), (40, 0), f'$H={k_(H)}$', Z).tex(0, 22, 'del eje: $N$', c=Z).mom(0, 0, 135, 120, 60, f'$H\\,D/2={k_(H * .1, 3)}$', Z)
    x = 300; e.cir(x, 0, 100).cir(x, 0, 114, e='thin').cir(x, 0, 42.5).eje((x - 125, 0), (x + 125, 0)).eje((x, -125), (x, 125)).fle((x + 75, -101), (x + 4, -101), '').tex(x + 80, -101, f'$F_x={k_(Fx)}$', 'west', R).fle((x, -170), (x, -103), f'$N={k_(N)}$', a_='west')
    e.fle((x, 32), (x, 3), c=Z).tex(x + 5, 24, '$N$', 'west', Z).fle((x - 34, -15), (x - 3, -15), c=Z).tex(x - 20, -26, '$F_x$', 'center', Z).mom(x, 0, 66, 40, 140, f'$T={k_(T, 3)}$', Z, a_='south'); return e.out()
def dcl_eje(N, H, Fz, A2, A1, S, V1, V2, MS, T):
    """El eje solo, y lo que pasa por cada sección: axial, corte, momento flector y momento torsor. Servicio."""
    e = E(13.2, -205, 440, 'DCL eje'); eje(e); zr = ZR; zS = ZC
    e.fle((-zr, 125), (-zr, 43), f'$V_1={k_(V1)}$', Z).fle((zr, 125), (zr, 47), f'$V_2={k_(V2)}$', Z)
    for z in (-28, -14, 14, 28): e.fle((z, -95), (z, -45), e='thin')
    e.linea((-28, -95), (28, -95), e='thin', c=R).tex(0, -100, f'de la rueda: $N={k_(N)}$', 'north', R).mom(0, 0, 56, 60, 120, '').tex(0, 62, f'${k_(H * .1, 3)}$', 'south', R)
    e.fle((-150, 0), (-100, 0), '').tex(-152, 0, f'$H={k_(H)}$', 'east', R)
    e.fle((-97, 55), (-140, 55), c=Z).tex(-143, 55, f'$A_1={k_(A1)}$', 'east', Z).fle((143, 55), (100, 55), c=Z).tex(122, 62, f'$A_2={k_(A2)}$', 'south', Z)
    e.fle((zS + 22, 95), (zS + 22, 28), '').tex(zS + 26, 92, f'$S={k_(S)}$', 'west', R).fle((412, 0), (372, 0), c=Z).tex(395, 8, f'$F_z={k_(Fz)}$', 'south', Z)
    C = S * zS / 1e3 - MS; e.mom(300, 0, 42, *((-60, 60) if C > 0 else (60, -60)), '').tex(345, 46, f'$C={k_(abs(C), 3)}$', 'south', R)
    zt = ZF - 60; D = []                                              # tramos: (nombre, unidad, [(z, valor)])
    D.append(('axial', 'kN', [(-zr, 0), (-zr, A1), (0, A1), (0, A1 - H), (zr, A1 - H), (zr, A1 - H + A2), (ZF, A1 - H + A2), (ZF, 0)]))
    D.append(('corte', 'kN', [(-zr, 0), (-zr, -V1), (0, -V1), (0, N - V1), (zr, N - V1), (zr, N - V1 - V2), (zS, N - V1 - V2), (zS, 0)]))
    m = lambda z, d: -V1 * (z + zr) / 1e3 + (N * z / 1e3 - H * .1 if d else 0) - (V2 * (z - zr) / 1e3 if z > zr else 0); D.append(('flector', 'kN·m', [(-zr, 0), (0, m(0, 0)), (0, m(0, 1)), (zr, m(zr, 1)), (zS, m(zS, 1)), (ZF, 0)]))
    D.append(('torsor', 'kN·m', [(0, 0), (0, T), (ZF - 110, T), (ZF - 10, 0)])); y = -190
    for nom, un, P in D:
        a = max(abs(v) for _, v in P); up = max(max(v for _, v in P), 0) / a * 30; dn = min(min(v for _, v in P), 0) / a * 30; y -= up + 22; q = [(z, y + v / a * 30) for z, v in P]; e.macizo(q, Z, .12).linea(*q, c=Z).linea((-105, y), (375, y), e='thin').tex(-108, y, f'{nom} ({un})', 'east')
        vis = []
        for z, v in P:
            if abs(v) > .02 * a and all(abs(v - w) > .02 * a for zz, w in vis):
                vis.append((z, v)); iz = nom == 'flector' and len(vis) == 1; e.tex(z - 5 if iz else z + (5 if z >= 0 else 3), y + v / a * 30 + (2 if v > 0 else -2), k_(v, 2 if un == 'kN' else 3), 'north east' if iz else 'south west' if v > 0 else 'north west', R if abs(v) > .999 * a else 'black')
        y += dn - 20
    e.raw(rf'\draw[very thin,densely dotted] ({-zr},-125) -- ({-zr},{y + 10}) ({zr},-125) -- ({zr},{y + 10}) ({zS},-125) -- ({zS},{y + 10});'); return e.out()
def dcl_aloj(Ra, Mv, Me, Tb, A):
    """Alojamiento con su rodamiento y su tapa, sacado de la pared. A la derecha, el tiro en cada bulón."""
    e = E(13.2, -85, 330, 'DCL alojamiento')
    for s in (1, -1):
        q = lambda P: [(z, s * r) for z, r in P]; e.ray(q(ALO), -45, 2.6).ray(q([(a, max(b, 40)) for a, b in TAP]), 45, 2.6).rec(-27.6, s * 40, 5.4, s * 70, e='thin').linea((-27.6, s * 40), (5.4, s * 70), e='very thin').linea((-27.6, s * 70), (5.4, s * 40), e='very thin').eje((-24, s * 93), (40, s * 93))
    e.eje((-55, 0), (50, 0)).fle((-11.1, 8), (-11.1, 39), '', R).tex(-7, 20, f'$R={k_(Ra)}$', 'west', R)
    for z in (-17, -11.5, -6, -1): e.fle((z, 104), (z, 81), c=Z, e='thin')
    e.linea((-17, 104), (-1, 104), e='thin', c=Z).tex(-3, 114, 'la pared: $R$', 'south east', Z)
    e.fle((-70, 50), (-29, 50), '').tex(-72, 50, f'$H={k_(A)}$', 'east', R)
    e.fle((-2, 93), (-34, 93), c=Z).tex(-36, 93, '$T_u$', 'east', Z).fle((-34, -100), (-2, -100), c=Z).tex(-36, -100, 'apoyo', 'east', Z)
    x0 = 150; e.cir(x0, 0, 111).cir(x0, 0, 70, e='thin').eje((x0 - 120, 0), (x0 + 175, 0)); b = x0 + 140; e.linea((b, -95), (b, 95), e='thin')
    for a in t.ANG:
        x, y = 93 * cos(radians(a)), 93 * sin(radians(a)); e.cir(x0 + x, y, 6.5, c=R if y > 80 else N)
    for a in (67.5, 22.5):
        y = 93 * sin(radians(a)); Ti = (Mv + Me) * y / (4 * .093 * 93); e.fle((b, y), (b + 34 * y / 86, y), '', Z).tex(b + 34 * y / 86 + 3, y, k_(Ti), 'west', Z).raw(rf'\draw[very thin,dashed] ({x0 + 93 * cos(radians(a)) + 7:.1f},{y:.1f}) -- ({b},{y:.1f}) ({x0 - 93 * cos(radians(a)) + 7:.1f},{y:.1f}) -- ({x0 + 93 * cos(radians(a)) - 7:.1f},{y:.1f});'); e.fle((b, -y), (b - 34 * y / 86, -y), '', Z)
    return e.linea((b - 34, -86), (b + 34, 86), e='thin', c=Z).tex(b, -100, 'tiro por bulón (kN)', 'north').tex(x0, 0, f'$M_v+M_e={k_(Mv + Me, 3)}$', c=N, f=True, libre=True).out()
def dcl_pared(Ra, H, ra, rb, s1, s2):
    """La pared sola: de frente, la rueda la empuja hacia arriba y el alma la sostiene; en planta, el empuje lateral."""
    e = E(13.2, -225, 690, 'DCL pared'); q = [(-182, 138), (190, 138), (190, -105), (-73, -105), (-73, -82), (-182, -82)]; e.pol(q).cir(0, 0, 80).zig((-182, -82), (-182, 138)).eje((-95, 0), (95, 0))
    for a in range(30, 151, 15): c_, s_ = cos(radians(a)), sin(radians(a)); g = 34 * s_; e.fle(((80 - g) * c_, (80 - g) * s_), (79 * c_, 79 * s_), e='thin')
    e.tex(0, 18, f'$R={k_(Ra)}$', 'center', R).raw(rf'\draw[{Z},thick,densely dashed] (118,0) arc (0:180:118);')
    for a in range(20, 161, 20): c_, s_ = cos(radians(a)), sin(radians(a)); e.fle((118 * c_, 118 * s_ + 14), (118 * c_, 118 * s_ - 14), c=Z, e='thin')
    e.tex(0, 158, 'el alma, por su cordón de Ø236: $R$', 'south', Z)
    x = 475; e.rer(x - s1, 40, x - 111, 59).rer(x + 111, 40, x + s2, 59).rer(x - 111, 17, x + 111, 71, ang=-45).tex(x, 44, 'alojamiento', f=True, libre=True).fle((x, -30), (x, 15), f'$H={k_(H)}$', a_='west')
    for xx, v, nm in ((x - s1, H * s2 / (s1 + s2), 'diafragma'), (x + s2, H * s1 / (s1 + s2), 'cabecera')): e.fle((xx, 105), (xx, 61), f'{nm}: ${k_(v)}$', Z)
    b = -85; ma, mb_ = H * s2 / (s1 + s2) * (s1 - 111) / 1e3, H * s1 / (s1 + s2) * (s2 - 111) / 1e3; f = 55 / max(ma, mb_); e.linea((x - s1, b), (x + s2, b), e='thin'); P = [(x - s1, b), (x - 111, b - ma * f), (x + 111, b - mb_ * f), (x + s2, b)]; e.macizo(P, Z, .12).linea(*P, c=Z)
    return e.tex(x - 113, b - ma * f - 3, k_(ma, 3), 'north', N).tex(x + 113, b - mb_ * f - 3, k_(mb_, 3), 'north', R).tex(x, b - 24, 'flector (kN·m)').raw(rf'\draw[very thin,densely dotted] ({x - 111},17) -- ({x - 111},{b - ma * f}) ({x + 111},17) -- ({x + 111},{b - mb_ * f});').out()
def dcl_tapa(T12, H):
    e = E(13.2, -100, 330, 'DCL tapa'); f = 8 * T12
    for s in (1, -1):
        q = lambda P: [(z, s * r) for z, r in P]; e.ray(q([(a, max(b, 52)) for a, b in TAP]), 45, 2.6).eje((2, s * 93), (40, s * 93)).fle((58, s * 93), (26, s * 93), c=Z).fle((-28, s * 67), (4, s * 67))
    e.linea((18, 52), (18, -52), e='thin').linea((24.2, 52), (24.2, -52), e='thin').eje((-20, 0), (45, 0)).tex(60, 93, f'$8\\,T_{{12}}={k_(f, 1)}$', 'west', Z).tex(-30, 67, f'aro: ${k_(f, 1)}$', 'east', R)
    x = 235; e.cir(x, 0, 111).cir(x, 0, 67, e='thin,dashed').eje((x - 120, 0), (x + 120, 0)).eje((x, -118), (x, 118))
    for a in t.ANG: e.raw(rf'\draw[{Z},thick] ({x + 93 * cos(radians(a)):.1f},{93 * sin(radians(a)):.1f}) circle (6) +(-4,-4) -- +(4,4) +(-4,4) -- +(4,-4);')
    for a in range(0, 360, 15): e.raw(rf'\fill[{R}] ({x + 67 * cos(radians(a)):.1f},{67 * sin(radians(a)):.1f}) circle (2);')
    return e.tex(x, 14, f'aro: {f * 1e3 / (pi * 134):.0f} N/mm', c=R, f=True, libre=True).out()
# ---- planos de las piezas (datos de entrada)
def plano_rueda():
    e = E(13.2, -165, 330, 'plano rueda'); rueda(e)
    for q in (-35, 35): e.linea((q, 42.5), (q, -42.5), e='thin')
    e.eje((-70, 0), (70, 0)).cota((-52.5, 114), (52.5, 114), '105', .75).cota((-32.5, 114), (32.5, 114), 'garganta 65', .28).cota((-35, -42.5), (35, -42.5), 'cubo 70', -2.6, d=(1, 0)).cota((-27.5, -85), (27.5, -85), '55', -.95)
    for d, z, o, y in ((228, -52.5, 2.6, 60), (200, -32.5, 2.1, 25), (130, -35, 1.6, -15), (85, -35, 1.1, -30)):
        e.cota((z, -d / 2), (z, d / 2), '', o + (z + 52.5) * e.k - .35, d=(0, 1)); xx = -52.5 - (o - .35) / e.k; e.raw(rf'\node[fill=white,inner sep=1pt,rotate=90,font=\scriptsize] at ({xx},{y}) {{Ø{d}{" H7" if d == 85 else ""}}};')
    x = 205; [e.cir(x, 0, q, e=w) for q, w in ((114, 'thick'), (100, 'thin'), (85, 'thin'), (65, 'thick'))]; e.arc(x, 0, 42.5, 105, 435).linea((x - 11, 41), (x - 11, 47.9), (x + 11, 47.9), (x + 11, 41)).eje((x - 122, 0), (x + 122, 0)).eje((x, -122), (x, 122))
    for a in (45, 135, 225, 315): e.cir(x + 52.5 * cos(radians(a)), 52.5 * sin(radians(a)), 5)
    return e.ref((x + 52.5 * .707 + 4, -52.5 * .707 - 4), (x + 60, -128), '4 M10 en Ø105', 'north').ref((x + 11, 46), (x + 60, 125), 'chavetero 22 P9', 'south').out()
def plano_eje():
    e = E(15.2, -125, 385, 'plano eje'); eje(e); zs = [EJE[0][1]] + [b for _, _, b in EJE]
    for i, (a, b) in enumerate(zip(zs, zs[1:])): e.cota((a, -50), (b, -50), r'\scalebox{.75}{14.4}' if abs(b - a - 14.4) < .01 else k_(b - a, 1).replace('.0', ''), -.45 if b - a > 5 else -.8, lado=None if b - a > 5 else 'a')
    e.cota((zs[0], -50), (zs[-1], -50), k_(zs[-1] - zs[0], 1).replace('.0', ''), -1.35)
    for (d, a, b), (x, y) in zip(EJE, ((-85, 80), (-52, 95), (28, 95), (62, 78), (95, 66), (125, 54), (215, 52))): e.ref(((a + b) / 2 if d != 100 else 37, d / 2), (x, y), f'Ø{d}', 'south')
    return e.ref((0, 11), (-30, 122), 'chavetero 22 P9, 9 de profundidad', 'south').ref((ZF - 60, 7), (ZF - 60, 66), 'chavetero 14 P9, 5.5 de profundidad', 'south').out()
def corte_conjunto():
    """Corte por el eje de la rueda, conjunto con motor. Lo cortado, rayado; el eje, sin rayar."""
    e = E(15.2, -215, 385, 'corte del conjunto'); eje(e); rueda(e); barra(e).tex(0, -122, 'riel')
    for m, p in ((1, 81.), (-1, -81.)):
        for v in (1, -1):
            q = lambda P: [(p + m * z, v * r_) for z, r_ in P]; w = [(-19.05, 80), (0, 80), (0, 138 if v > 0 else 105), (-19.05, 138 if v > 0 else 105)]; e.ray(q(w), 45).ray(q(ALO), -45, 2.4); T_ = [(a, max(b, 52)) for a, b in TAP] if m > 0 else [(24.2, 0), (24.2, 111), (12.2, 111), (12.2, 69.9), (5.4, 69.9), (5.4, 64), (18, 64), (18, 0)]; e.ray(q(T_), 45, 2.4)
            for A, B in (((-27.6, 40), (5.4, 70)), ((-27.6, 70), (5.4, 40))): e.linea(*q([A, B]), e='very thin')
            e.pol(q([(-27.6, 40), (5.4, 40), (5.4, 70), (-27.6, 70)]), e='thin'); e.pol(q([(-13.3, 87), (26.7, 87), (26.7, 99), (-13.3, 99)]), e='thin', f='fill=white').pol(q([(26.7, 83.5), (34.2, 83.5), (34.2, 102.5), (26.7, 102.5)]), e='thin', f='fill=white')
    for v in (1, -1): e.rer(ZR + 16.5, v * 30, ZC, v * 45, ang=-45, paso=2.2).rec(ZC, v * 25, ZF, v * 37, e='thin').rec(ZF, v * 8, ZF + 10, v * 35, e='thin')
    e.raw(rf'\draw[thick,densely dashed] ({ZC},85) -- ({ZF},85) -- ({ZF},-130) -- ({ZC},-130) -- cycle;').tex(ZC + 105, -100, 'reductor KL2'); L_ = [((0, 90), (0, 165), 'rueda'), ((-60, 60), (-95, 185), 'rodamiento'), ((-72, 128), (-140, 165), 'pared'), ((-100, 100), (-175, 145), 'tapa'), ((71, 128), (60, 185), 'pared'), ((87, 108), (110, 165), 'alojamiento'), ((99, 75), (165, 145), 'tapa'), ((110, 42), (205, 125), 'casquillo'), ((ZC + 90, 32), (ZC + 110, 105), 'eje hueco'), ((ZF + 5, 30), (ZF - 15, 125), 'arandela')]
    for a, b, q in L_: e.ref(a, b, q, 'south')
    return e.out()
def plano_pared():
    e = E(13.2, -290, 290, 'plano pared'); q = [(-182, 138), (190, 138), (190, -105), (-73, -105), (-73, -82), (-182, -82)]
    e.pol(q); e.cir(0, 0, 80).cir(0, 0, 111, e='thin,dashed').cir(0, 0, 93, e='very thin,dashed').eje((-125, 0), (125, 0)).eje((0, -118), (0, 150))
    for a in t.ANG: e.cir(93 * cos(radians(a)), 93 * sin(radians(a)), 5.1)
    e.cota((190, -105), (190, 138), '243', -1.1).cota((190, 0), (190, 138), '138', -.45, d=(0, 1)).cota((0, 138), (190, 138), '190', .4).cota((-182, 138), (0, 138), '182', .4).cota((-182, -82), (-182, 138), '220', .45).cota((-73, -105), (190, -105), '263', -.45)
    return e.ref((-80 * .87, -40), (-215, -112), 'agujero Ø160', 'north').ref((93 * .3827, 93 * .9239), (94, 118), '8 M12 en Ø186', 'south west').ref((-111 * .707, 111 * .707), (-140, 110), 'brida Ø222', 'south').tex(-140, 46, 'espesor 19.05', 'center', libre=True).out()

def _marca(f, m):
    return lambda *a, **k: m + f(*a, **k)
for _n, _m in (('dcl_rueda', 'dcl'), ('dcl_aloj', 'dcl'), ('dcl_pared', 'dcl'), ('dcl_tapa', 'dcl'), ('corte_eje', 'tensiones'), ('corte_v', 'tensiones')): globals()[_n] = _marca(globals()[_n], f'% esq:{_m}\n')
dcl_eje = _marca(dcl_eje, '% esq:dcl\n% esq:diagramas\n')
