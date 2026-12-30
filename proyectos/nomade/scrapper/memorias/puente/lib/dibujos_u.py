"""Dibujos comunes a las uniones abulonadas y soldadas del puente. Solo dibuja: los valores entran ya calculados."""
import math
import re
from esquemas import FIGS, E, R, Z, N, diagramas

kn = lambda x, d=1: f'{x / 1e3:.{d}f}'


def registrar(nombre, codigo):
    """Suma al control por imagen una figura escrita a mano."""
    for i, c in enumerate(re.findall(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', codigo, re.S)): FIGS.append((f'{nombre} {i + 1}', c))
    return codigo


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


def apriete(Tb, V, ancho=4.4):
    """Rozamiento: el pretensado aprieta las dos chapas y la fuerza tira en el plano."""
    e = E(ancho, -75, 75, 'apriete'); e.rer(-45, 0, 45, 12.7).rer(-45, -31.75, 45, 0, ang=-45)
    e.fle((0, 40), (0, 14), f'$T_b={Tb:.0f}$ kN', Z).fle((0, -58), (0, -33), c=Z).fle((-70, 6.3), (-47, 6.3)).tex(-72, 6.3, f'$V={kn(V)}$ kN', 'east', R)
    e.linea((-45, 0), (45, 0), e='very thick', c=R).ref((38, 0), (52, -14), r'$\mu$', c=R); return e.out()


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


def chapa(L, h, N_, V_, M_, smax, nom, ancho=4.8):
    """Cartela cortada en su base, con la fuerza que baja por ella y la distribución de tensión normal en la cara del corte."""
    e = E(ancho, -.85 * L, .85 * L, 'chapa ' + nom); H = .8 * L
    e.linea((-L / 2, 0), (-L / 2, H)).linea((L / 2, 0), (L / 2, H)).zig((-L / 2, H), (L / 2, H)).linea((-L / 2, 0), (L / 2, 0), e='very thick', c=R)
    s0 = N_ / (L * 12.7); s1 = 6 * M_ / (12.7 * L**2); q = .32 * L / (s0 + s1); a, b = (s0 + s1) * q, (s0 - s1) * q
    e.macizo([(-L / 2, 0), (-L / 2, -a), (L / 2, -b), (L / 2, 0)], Z, .18).linea((-L / 2, 0), (-L / 2, -a), (L / 2, -b), (L / 2, 0), e='thin', c=Z)
    e.fle((0, H + .42 * L), (0, H + .05 * L)).tex(.05 * L, H + .3 * L, f'$N={kn(N_)}$ kN', 'west', R).fle((-.25 * L, .5 * H), (.2 * L, .5 * H)).tex(0, .54 * H, f'$V={kn(V_)}$ kN', 'south', R)
    e.tex(-.48 * L, -a - .05 * L, f'${s0 + s1:.1f}$ MPa', 'north', Z)
    e.tex(0, .1 * H, f'$M={M_ / 1e6:.2f}$ kN·m', 'south', R)
    return '% esq:tensiones\n' + e.out()


def corte_doble(V, ancho=4.8, planos=True, T=None, na=('ES', 'HS')):
    """Corte por un bulón: una chapa entre otras dos (na: nombres de la central y de las laterales)."""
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
    return e.tex(-14, -52, na[1], 'east').tex(3, 45, na[0], 'west') .out() if planos else e.out()


def desgarro(lc, V, ancho=4.0):
    e = E(ancho, -62, 62, 'desgarro llave'); b = lc + 11
    e.linea((-45, -b), (45, -b)).zig((-45, -b), (-45, 26)).zig((45, -b), (45, 26)).zig((-45, 26), (45, 26)).cir(0, 0, 11)
    e.linea((-11, 0), (-11, -b), e='thin', c=R).linea((11, 0), (11, -b), e='thin', c=R).fle((0, 20), (0, -10)).tex(4, 17, f'${kn(V)}$ kN', 'west', R)
    return e.cota((45, -11), (45, -b), f'$l_c={lc:.0f}$', .35, c=R).out()


def tension_alto(H, sN, sM, M, ancho=4.8):
    """Tensión normal en el alto de la chapa, en la cara de la columna: flexión más axial."""
    e = E(ancho, -150 * H / 250, 240 * H / 250, 'tension chapa'); h = H / 2; f = H / 250; a, b = sM + sN, sN - sM; k = 70 * f / max(abs(a), abs(b), 1e-9)
    e.linea((0, -h), (110 * f, -h)).linea((0, h), (110 * f, h)).zig((110 * f, -h), (110 * f, h)); y0 = -sN / sM * h if a * b < 0 else 0
    if a * b < 0: e.macizo([(0, y0), (-a * k, h), (0, h)], R, .18).macizo([(0, y0), (-b * k, -h), (0, -h)], Z, .18)
    else: e.macizo([(0, -h), (-b * k, -h), (-a * k, h), (0, h)], R, .18)
    e.linea((-a * k, h), (-b * k, -h), e='semithick').linea((0, -h), (0, h), e='very thick', c=R)
    e.tex(-a * k, h + 8, rf'${a:.1f}$ MPa', 'south', R).tex(-b * k, -h - 8, rf'${b:.1f}$ MPa', 'north', Z).mom(165 * f, 0, 38 * f, -80, 80)
    return '% esq:tensiones\n' + e.tex(211 * f, 0, rf'${M / 1e6:.2f}$', 'west', R).out()
