"""Esquemas de cada verificación de la brida BLT (UA-5). Coordenadas locales de la placa G: origen en el centro del grupo de bulones,
u hacia el interior del puente, v hacia arriba [mm]. Solo dibuja: los valores entran ya calculados."""
import math
import numpy as np
from esquemas import FIGS, E, R, Z, N, mohr, elemento, diagramas

U0, U1, V0, V1, BC, EV = -150, 150, -137.5, 187.5, 60, -12.5              # placa G, medio cordón y altura de su eje
kn = lambda x, d=1: f'{x / 1e3:.{d}f}'


def registrar(nombre, codigo):
    """Suma al control por imagen una figura escrita a mano."""
    FIGS.append((nombre, codigo)); return codigo


def frente(P, ancho=4.6, nom='', tubo=True, m=60):
    e = E(ancho, U0 - m, U1 + m, nom); e.rec(U0, V0, U1, V1, e=f'thick,rounded corners={31.75 * e.k:.3f}cm')
    if tubo:
        e.rer(-BC, EV - BC, BC, EV + BC, paso=2.4).rec(-BC + 6, EV - BC + 6, BC - 6, EV + BC - 6, f='fill=white', e='thin')
        e.rer(-6.35, V0 + 5, 6.35, EV - BC, paso=2, e='thin').rer(-BC - 60, EV - 6.35, -BC, EV + 6.35, paso=2, e='thin')
        e.rer(-6.35, EV + BC, 6.35, V1, paso=2, e='thin').rer(BC, EV - 6.35, U1, EV + 6.35, paso=2, e='thin')
    for u, v in P: e.cir(u, v, 11, f='fill=white')
    return e


def tracciones(P, T, i, ancho=5.0):
    """La placa G de frente, con la tracción de cada bulón."""
    e = frente(P, ancho, 'tracciones', m=25)
    for k, (u, v) in enumerate(P):
        c = R if k == i else N
        e.cir(u, v, 11, f=f'fill={c}!{40 if k == i else 0}', c=c)
        if abs(u) < BC: e.tex(u, v + (13 if v < 0 else -13), kn(T[k]), 'south' if v < 0 else 'north', c)        # fila de afuera: rótulo hacia adentro, lejos del borde
        else: e.tex(u, v - 13 if v < 0 else v + 13, kn(T[k]), 'north' if v < 0 else 'south', c)
    return e.out()


def giro(P, N_, Mu, dv, ancho=5.0, T=None):
    """Corte vertical: la placa gira alrededor de la fila extrema comprimida y cada fila toma en proporción a su distancia."""
    e = E(ancho, -150, 230, 'giro'); vs = sorted({v for _, v in P}); g = 1 if dv > 0 else -1; piv = -g * max(abs(v) for v in vs)
    e.rer(-45, V0, -13, V1 - 50, ang=-45, paso=2.6).rer(-12.7, V0, 0, V1, paso=2.2)
    e.linea((0, EV + BC), (75, EV + BC)).linea((0, EV - BC), (75, EV - BC)).zig((75, EV - BC), (75, EV + BC))
    e.linea((-60, piv), (-60, -piv), e='very thin', c=Z); tm = {v: sum(t for (_, w), t in zip(P, T) if w == v) for v in vs}; tx = max(tm.values())   # tracción real de cada fila, con N incluida
    for v in vs: x = 80 * tm[v] / tx; e.eje((-55, v), (12, v)); (x > 2 and e.fle((-60, v), (-60 - x, v), c=Z))
    e.fle((-90, piv - 18 * g), (-48, piv - 18 * g), '$C_u$', Z).fle((80, EV), (185, EV)).tex(190, EV, f'$N={kn(N_)}$ kN', 'west', R)
    e.mom(100, EV, 62, 50 * g, -50 * g, '', R).tex(150, EV + 62, f'$|M_u|={abs(Mu) / 1e6:.2f}$ kN·m', 'south', R).tex(-100, -piv + 6 * g, '$T_i$', 'south' if g > 0 else 'north', Z)
    e.cota((0, piv), (0, -piv), f'{2 * abs(piv):.0f}', -.55 if g > 0 else .55)
    return e.out()


def bulon(T=None, V=None, lg=False, area=None, ancho=4.4, rosca=False, nom='bulon'):
    """Bulón M20 en corte: cabeza, arandela, placa G y base roscada."""
    e = E(ancho, -62, 78, nom)
    e.rer(-50, 0, -10, 12.7, paso=2.4).rer(10, 0, 50, 12.7, paso=2.4).rer(-50, -31.75, -10, 0, ang=-45, paso=2.4).rer(10, -31.75, 50, 0, ang=-45, paso=2.4)
    e.rec(-18.5, 12.7, 18.5, 16.8, e='thin').rec(-16, 16.8, 16, 29.3).rec(-10, -28.2, 10, 16.8, f='fill=white')
    for y in range(-27, 0, 3): e.linea((-10, y), (-8, y + 1.5), (-10, y + 3), e='very thin').linea((10, y), (8, y + 1.5), (10, y + 3), e='very thin')
    e.eje((0, -40), (0, 38)).tex(52, 6, 'G', 'west').tex(52, -11, 'UT', 'west')
    if T: e.fle((0, 30), (0, 56)).tex(4, 50, f'$T={kn(T)}$ kN', 'west', R)
    if V: e.fle((-62, 6.3), (-51, 6.3)).tex(-64, 6.3, f'$V={kn(V)}$ kN', 'east', R).fle((62, -26), (51, -26))
    if lg: e.cota((-18.5, 0), (-18.5, 16.8), '$l_g=16.8$', .75, c=R, lado='b')
    if area: e.linea((-12, 0), (12, 0), e='very thick', c=R).ref((8, 0), (30, 40), area, c=R)
    if rosca: e.linea((-10, -27.7), (-10, -4), e='very thick', c=R).linea((10, -27.7), (10, -4), e='very thick', c=R).cota((-50, -27.7), (-50, -4.4), rosca, .3, c=R)
    return e.out()


def corte(P, Vu, Vv, i, Vt, ancho=5.0):
    """Corte de cada bulón, a escala, sobre el patrón."""
    e = frente(P, ancho, 'corte', tubo=False, m=30); s = 45 / max(math.hypot(a, b) for a, b in zip(Vu, Vv))
    for k, (u, v) in enumerate(P): e.fle((u, v), (u + Vu[k] * s, v + Vv[k] * s), c=R if k == i else Z)
    u, v = P[i]; e.tex(u + (15 if u < 0 else -15), v + 6, f'$V_{{{i + 1}}}={kn(math.hypot(Vu[i], Vv[i]))}$', 'west' if u < 0 else 'east', R, f=True, libre=True).tex(0, 0, f'$V_u={kn(Vt[0])}$', 'south').tex(0, -4, f'$V_v={kn(Vt[1])}$', 'north')
    return e.out()


def apriete(Tb, V, ancho=4.4):
    """Rozamiento: el pretensado aprieta las dos chapas y la fuerza tira en el plano."""
    e = E(ancho, -75, 75, 'apriete'); e.rer(-45, 0, 45, 12.7).rer(-45, -31.75, 45, 0, ang=-45)
    e.fle((0, 40), (0, 14), f'$T_b={Tb:.0f}$ kN', Z).fle((0, -58), (0, -33), c=Z).fle((-70, 6.3), (-47, 6.3)).tex(-72, 6.3, f'$V={kn(V)}$ kN', 'east', R)
    e.linea((-45, 0), (45, 0), e='very thick', c=R).ref((38, 0), (52, -14), r'$\mu$', c=R); return e.out()


def borde(P, i, lc, d, ancho=4.0):
    """Agujero más exigido: distancia libre en la dirección de la fuerza."""
    u, v = P[i]; e = E(ancho, u - 62, u + 62, 'borde'); y = min(v - 45, V0) if d[1] < 0 else max(v + 45, V1); b = V0 if d[1] < 0 else V1
    e.linea((u - 55, b), (u + 55, b)).zig((u - 55, b), (u - 55, v + 40)).zig((u + 55, b), (u + 55, v + 40)).zig((u - 55, v + 40), (u + 55, v + 40)).cir(u, v, 11)
    q = (u + d[0] * 11, v + d[1] * 11); w = (u + d[0] * (11 + lc), v + d[1] * (11 + lc)); e.linea(q, w, e='very thick', c=R).tex((q[0] + w[0]) / 2 + 5, (q[1] + w[1]) / 2, f'$l_c={lc:.1f}$', 'west', R)
    e.fle((u - d[0] * 34, v - d[1] * 34), (u, v), '$V_i$', a_='west'); return e.out()


def seccion_g(P, Vt, ancho=4.6):
    """Sección bruta de la placa G que toma el corte."""
    e = frente(P, ancho, 'seccion', m=30); e.linea((U0 - 12, 40), (U1 + 12, 40), e='very thick', c=R).cota((U0, V0), (U1, V0), '300', -.5).fle((U1 + 14, 25 if Vt[1] < 0 else -20), (U1 + 14, -20 if Vt[1] < 0 else 25)).tex(U1 + 20, 2, f'${kn(math.hypot(*Vt), 1)}$ kN', 'west', R)
    return e.out()


def linea_flex(P, lin, beff, bmax, ini, ancho=4.8):
    """Franja de la placa G fuera de la cara del cordón, con su ancho eficaz."""
    e = frente(P, ancho, 'linea', m=45); h = lin in ('abajo', 'arriba'); s = -1 if lin in ('abajo', 'afuera') else 1; c = (EV + s * BC) if h else s * BC
    a, b = ini, ini + beff; f = V0 if lin == 'abajo' else V1 if lin == 'arriba' else U0 if lin == 'afuera' else U1
    q = [(a, c), (b, c), (b, f), (a, f)] if h else [(c, a), (c, b), (f, b), (f, a)]
    e.macizo(q, R, .18).linea(q[0], q[1], e='very thick', c=R)
    if h: e.cota((a, f), (b, f), f'$b_{{ef}}={beff:.0f}$', -.5 if s < 0 else .5, c=R)
    else: e.cota((f, a), (f, b), f'$b_{{ef}}={beff:.0f}$', .35 if s < 0 else -.35, c=R)
    return e.out()


def voladizo(T, b, M, ancho=5.2, apoyo='cara del cordón', carga='bulones', pieza='franja'):
    """Ménsula desde la cara del cordón: carga, corte y momento. Convención: dM/dx = V, con la carga hacia arriba en la punta."""
    v = [(0, 0), (0, -T / 1e3), (b, -T / 1e3), (b, 0)]; m = [(0, 0), (0, M / 1e6), (b, 0)]
    return diagramas([('V', 'kN', v), ('M', 'kN·m', m)], ancho, 'voladizo', [(0, apoyo), (b, carga)], dict(apoyo='izq', cargas=[(b, f'${kn(T)}$ kN', 1)], nombre=pieza))


def espesor(sig, fy, ancho=5.0):
    """Distribución de la tensión en el espesor: elástica (la que hay) y plástica (la que resiste)."""
    e = E(ancho, -78, 132, 'espesor'); e.rer(-66, -20, -50, 20, paso=2.4).cota((-66, -20), (-66, 20), '12.7', .3)
    e.macizo([(0, 0), (0, 20), (28, 20)], R, .2).macizo([(0, 0), (0, -20), (-28, -20)], Z, .2).linea((0, 20), (28, 20), (-28, -20), (0, -20), e='semithick').linea((0, -23), (0, 23), e='thin')
    e.macizo([(92, 0), (92, 20), (120, 20), (120, 0)], R, .2).macizo([(92, 0), (92, -20), (64, -20), (64, 0)], Z, .2).linea((92, 20), (120, 20), (120, 0), (64, 0), (64, -20), (92, -20), e='semithick').linea((92, -23), (92, 23), e='thin')
    e.tex(16, 24, f'${sig:.0f}$ MPa', 'south', R).tex(106, 24, f'$F_y={fy:.0f}$ MPa', 'south', R).tex(0, -27, 'elástica', 'north').tex(92, -27, 'plástica', 'north')
    return '% esq:tensiones\n' + e.out()


CONT = lambda H, L, c, f: [(c, 0), (H, 0), (H, f), (f, L), (0, L), (0, c)]


def nervio(n, F, M, qp=None, qv=None, qm=None, rk=None, metal=None, ancho=4.8, nom='nervio'):
    """Nervio G3 de costado. Horizontal: contra la placa G (abajo). Vertical: contra el cordón (izquierda)."""
    H, L, c, f = n['H'], n['L'], n['c'], n['fin']; e = E(ancho, -62, H + 62, nom); e.ray(CONT(H, L, c, f), paso=3.4)
    e.rec(-14, -13, H + 22, -.3, e='thin').rec(-9, 0, -.3, L + 14, e='thin').tex(H + 24, -7, 'placa G', 'west').tex(-5, L + 16, 'cordón', 'south')
    if F is not None: e.fle((H * .62, -15), (H * .62, -48)).tex(H * .62 + 4, -42, f'$F_z={kn(F)}$ kN', 'west', R)
    if M is not None and rk is None: e.tex(H + 4, L * .62, f'$M={M / 1e6:.2f}$ kN·m', 'west', R).mom(H * .3, L * .45, 17, 200, -20, '', R)
    if qp: e.linea((c, 0), (H, 0), e='very thick', c=R).tex(H + 4, 14, f'$q_p={qp:.0f}$ N/mm', 'west', R).cota((c, 0), (H, 0), f'{H - c:.0f}', -1.25 if F is None else -.95)
    if qv:
        e.linea((0, c), (0, L), e='very thick', c=R)
        for y in (25, 55, 85): e.fle((-14, y + 18), (-14, y), c=Z)
        e.tex(-17, 48, f'$q_v={qv:.0f}$', 'east', Z).tex(-17, L - 6, f'$q_m={qm:.0f}$', 'east', R).fle((-40, L - 16), (-11, L - 16)).fle((-11, c + 6), (-40, c + 6))
    if rk:
        e.linea((0, c), (0, L), e='very thick', c=R); a = (L - c) / 4
        e.fle((-46, L - a), (-11, L - a), f'').tex(-46, L - a + 3, f'$R={kn(rk)}$ kN', 'south', R).fle((-11, c + a), (-46, c + a)).tex(-46, c + a - 3, '$R$', 'north', R).cota((H, c + a), (H, L - a), f'$L/2={2 * a:.0f}$', -.5)
    if metal: e.linea((metal, 0 if metal > 0 else c), (metal, L), e='very thick', c=R) if metal > 0 else e.linea((c, 5), (H, 5), e='very thick', c=R)
    return '% esq:dcl\n' + e.out()


def pared(rk, ancho=4.4):
    """Pared del tubo bajo el nervio, en corte transversal: la chapa tira de la pared y la pandea hacia adentro o hacia afuera."""
    e = E(ancho, -95, 95, 'pared'); e.rer(-60, -60, 60, 60, paso=2.6).rec(-54, -54, 54, 54, f='fill=white', e='thin').rer(-6.35, -95, 6.35, -60, paso=2.2)
    e.filete(6.35, -60, 7, 1, -1).filete(-6.35, -60, 7, -1, -1).raw(rf'\draw[thick,dashed,{R}] (-57,-57) .. controls (-25,-57) and (-15,-38) .. (0,-38) .. controls (15,-38) and (25,-57) .. (57,-57);')
    e.fle((0, -128), (0, -97), f'$R={kn(rk)}$ kN', a_='west').cota((-60, 60), (60, 60), '$B=120$', .3); return e.out()


def grupo(segs, h, q, lados, ancho=4.4, nom='grupo', marca=None):
    """Grupo de filetes: tramos (en el plano) y el punto más exigido."""
    xs = [p[0] for s in segs for p in s]; ys = [p[1] for s in segs for p in s]; L = max(max(xs) - min(xs), max(ys) - min(ys)); xm, ym = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    e = E(ancho, xm - .8 * L, xm + .8 * L, nom)
    for a, b in segs: e.linea(a, b, e='line width=2pt')
    if marca: e.raw(rf'\fill[{R}] ({marca[0]:.1f},{marca[1]:.1f}) circle ({.07 / e.k:.1f});').ref(marca, (marca[0] + .12 * L, marca[1] + .16 * L), f'$q={q:.0f}$ N/mm', c=R)
    a, b = segs[lados]; e.cota(a, b, f'{math.hypot(b[0] - a[0], b[1] - a[1]):.0f}', -.5 if a[1] == b[1] else .3)
    e.tex(min(xs) - .1 * L, max(ys) + .1 * L, f'$\\triangle\\,z{h:.0f}$', 'south east'); return e.out()


def filete(h, ancho=3.8):
    """Garganta del filete."""
    e = E(ancho, -30, 34, 'filete'); e.rer(-26, -12, 26, 0, paso=2.4).rer(-26, 0, -14 + 8, 26, ang=-45, paso=2.4)
    e.pol([(-6, 0), (10, 0), (-6, 16)], f='fill=black!15').linea((-6, 0), (2, 8), e='very thick', c=R).ref((-1, 5), (10, 18), f'$a=0.707\\cdot{h:.0f}$', c=R).cota((-6, 0), (10, 0), f'$z={h:.0f}$', -1.05); return e.out()


def seccion_nervio(s, t, ancho=4.8):
    """Nervio cortado junto al cordón, con las tensiones en la cara del corte."""
    e = E(ancho, -75, 95, 'seccion nervio'); e.ray([(0, 10), (0, 120), (20, 120), (60, 20), (60, 0), (10, 0)], paso=3.4)
    e.macizo([(-4, 65), (-4, 120), (-44, 120)], R, .2).macizo([(-4, 65), (-4, 10), (36 - 80, 10)], Z, .15).linea((-4, 10), (-4, 120), e='thin')
    for y in (120, 102, 84): e.fle((-4, y), (-4 - 40 * (y - 65) / 55, y), e='thin')
    for y in (10, 28, 46): e.fle((-4 - 40 * (65 - y) / 55, y), (-4, y), c=Z, e='thin')
    e.tex(-46, 120, f'$\\sigma_A={s:.0f}$', 'east', R).tex(-46, 10, f'$\\sigma_B=-{s:.0f}$', 'east', Z).tex(4, 122, 'A', 'south', R).tex(4, 5, 'B', 'north east', Z)
    for y in (95, 65, 35): e.fle((74, y + 12), (74, y - 12), c=Z)
    e.tex(80, 65, f'$\\tau={t:.0f}$', 'west', Z); return '% esq:tensiones\n' + e.out()
