"""Esquemas de las memorias de nudos soldados: cada función recibe la geometría y el resultado de datos.json; acá no se calcula ninguna verificación.
Ejes de la chapa: x a lo largo de la cara «viga», y a lo largo de la cara «columna», origen en el punto de trabajo (mm)."""
import math
import numpy as np
from esquemas import E, R, Z, N
from dibujos_u import tension_alto
from esquemas import mohr, diagramas                                       # noqa: F401

kn = lambda v: f'{v:.1f}'                                                  # acá todo entra en kN


def _ej(g):
    th = math.radians(g['th']); u = np.array([math.sin(th), math.cos(th)])
    return u, np.array([-u[1], u[0]]), PERF[g['barra']][0]


PERF = {'80X80X6.35': (80, 6.35), '50X50X4.75': (50, 4.75), '120X120X6.35': (120, 6.35)}


def chapa(g, n, ancho=4.8, tubo=True, apoyos=True, largo=55, dx=(0, 0), tenue=False):
    """Chapa del nudo en su plano, con el tubo ranurado y las dos caras de apoyo."""
    u, nn, Bt = _ej(g); P = np.array(g['poli'], float); s1 = g['sW'] + g['Lov']; far = (s1 + largo) * u
    xs = [*P[:, 0], *(far[0] + k * Bt / 2 * nn[0] for k in (-1, 1)), g['ec'] - 18]
    e = E(ancho, min(xs) - 8 + dx[0], max(xs) + 8 + dx[1], n)
    e.pol([tuple(p) for p in P], e='thin' if tenue else 'thick', f='fill=black!4')
    if apoyos:
        (a, b), (c, d) = g['viga'], g['columna']; h = 12
        if b - a > 15: e.rer(a - 6, g['eb'] - h, b + 10, g['eb'], e='').linea((a - 6, g['eb']), (b + 10, g['eb']), e='semithick')
        if d - c > 15: e.rer(g['ec'] - h, c - 6, g['ec'], d + 10, e='').linea((g['ec'], c - 6), (g['ec'], d + 10), e='semithick')
    if tubo:
        q = lambda s, k: tuple(s * u + k * Bt / 2 * nn)
        e.linea(q(s1 + largo, 1), q(g['sW'], 1), q(g['sW'], -1), q(s1 + largo, -1), e='thin').zig(q(s1 + largo, 1), q(s1 + largo, -1))
        e.q = q
    e.u, e.nn, e.Bt, e.s1, e.far = u, nn, Bt, s1, s1 + largo
    return e


def _axil(e, N_, c=R):
    """Axil de la barra en el extremo cortado (N>0: compresión)."""
    L = 1.0 / e.k; g = .06 / e.k; a, b = (e.far + g) * e.u, (e.far + g + L) * e.u
    p, q = (b, a) if N_ > 0 else (a, b)
    e.fle(tuple(p), tuple(q), '', c); m = (e.far + g + .55 * L) * e.u - e.nn * .12 / e.k
    return e.tex(*m, f'${kn(abs(N_))}$ kN', 'west' if e.u[1] > .35 or e.nn[0] < 0 else 'north', c)


def rotura(g, T):
    e = chapa(g, 'rotura', largo=30); e.linea(e.q(e.s1, 1.25), e.q(e.s1, -1.25), e='very thick', c=R); return _axil(e, -max(T, .01)).out()


def seccion(g, que, ancho=3.6, xb=None):
    """Sección del tubo en la ranura. que: 'neta' (retraso de corte) o 'corte' (cuatro planos)."""
    Bt, t = PERF[g['barra']]; t *= .93; H = Bt / 2; w = (g['t'] + 2) / 2; e = E(ancho, -H * 1.75, H * (1.75 if que == 'corte' else 2.6), 'seccion ' + que)
    for s in (1, -1):                                          # dos mitades en C, separadas por la chapa
        e.ray([(-H, s * w), (-H, s * H), (H, s * H), (H, s * w), (H - t, s * w), (H - t, s * (H - t)), (-H + t, s * (H - t)), (-H + t, s * w)])
    e.rec(-H * 1.3, -g['t'] / 2, H * 1.3, g['t'] / 2, f='fill=black!15')
    if que == 'corte':
        for sx in (1, -1):
            for sy in (1, -1): e.linea((sx * (H + 1.5), sy * (w + 2)), (sx * (H - t - 1.5), sy * (w + 2)), e='very thick', c=R)
        return e.tex(0, -H - .08 / e.k, r'4 planos $L_{ov}\,t_d$', 'north', R).out()
    e.eje((-H * .75, xb), (H * .75, xb))
    return e.cota((H, 0), (H, xb), '', -.42, c=R).tex(H + .55 / e.k, xb / 2, rf'$\bar x={xb:.1f}$', 'west', R).out()


def cordones(g, q, n='filete tubo'):
    e = chapa(g, n, largo=25)
    for k in (1, -1): e.linea(e.q(g['sW'], k), e.q(e.s1, k), e='line width=1.8pt', c=R)
    m = (e.far + 12) * e.u; return e.tex(*m, f'${q:.0f}$ N/mm', 'south west', R).out()


def whitmore(g, x):
    e = chapa(g, 'whitmore', largo=25); H = x['bW'] / 2
    a = lambda s, v: tuple(s * e.u + v * e.nn)
    for k in (1, -1): e.linea(a(e.s1, k * e.Bt / 2), a(g['sW'], k * (e.Bt / 2 + g['Lov'] * math.tan(math.pi / 6))), e='thin,dashed')
    e.linea(a(g['sW'], H), a(g['sW'], -H), e='very thick', c=R); m = (e.far + 12) * e.u
    return e.tex(*m, rf'$b_W={x["bW"]:.0f}$ mm', 'south west', R).out()


def bloque(g, T):
    e = chapa(g, 'bloque', largo=25)
    for k in (1, -1): e.linea(e.q(g['sW'], k), e.q(e.s1, k), e='very thick', c=R)
    e.linea(e.q(g['sW'], 1), e.q(g['sW'], -1), e='very thick', c=Z); m = (e.far + 12) * e.u
    return e.tex(*m, r'corte', 'south west', R).tex(*(m + [0, -.3 / e.k]), 'tracción', 'south west', Z).out()


def reparto(g, ac):
    """Fuerza de la barra en ejes de la chapa y su reparto entre los dos filetes (kN, sobre la chapa)."""
    u, nn, _ = _ej(g); return -ac['N'] * u + ac['Vip'] * nn


def dcl(g, x):
    """Cuerpo libre de la chapa: barra (rojo) y reacciones de los dos filetes (azul). x: resultado del filete «viga»."""
    F = reparto(g, x['ac']); Fb = np.array(x['F'][:2]); Fc = F - Fb; ufm = x['ufm']
    u, nn, _ = _ej(g); b0 = np.array([sum(g['viga']) / 2, g['eb']]); c0 = np.array([g['ec'], sum(g['columna']) / 2])
    Mb, Mc = x['M'][2], -ufm['Mc']; cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
    ext = cr(g['sW'] * u, x['ac']['Vip'] * nn) / 1e3 + x['ac']['Mip']; r = cr(b0, Fb) / 1e3 + Mb + cr(c0, Fc) / 1e3 + Mc - ext      # momentos en el PT
    esc = max(1., np.linalg.norm(F)); assert abs(r) < 1e-3 * esc and np.allclose(Fc, [ufm['Hc'], ufm['Vc']], atol=1e-6 * esc), (r, Fc, ufm)
    e = chapa(g, 'dcl', ancho=6.6, apoyos=False, largo=25, dx=(-75, 45)); _axil(e, x['ac']['N'])
    L = .85 / e.k; o = .06 / e.k
    def fl(p, s, v, nom, anc):                                 # flecha apoyada en p, sentido s, del lado de afuera de la chapa
        if abs(v) < .05: return
        a, b = (p, p + s * L); e.fle(tuple(b if v > 0 else a), tuple(a if v > 0 else b), '', Z); e.tex(*(b + anc[1]), f'${nom}={kn(abs(v))}$', anc[0], Z)
    # reacciones: −F; hacia adentro de la chapa (+y, +x) es compresión contra el apoyo
    fl(b0 + [-6, -o], np.array([0, -1.]), -Fb[1], 'V_b', ('north', np.array([0, -o])))
    q = b0 + [18, -.22 / e.k]; s = -np.sign(Fb[0]) or 1
    if abs(Fb[0]) >= .05: e.fle(tuple(q + [(0 if s > 0 else L), 0]), tuple(q + [(L if s > 0 else 0), 0]), '', Z).tex(q[0] + L + o, q[1], f'$H_b={kn(abs(Fb[0]))}$', 'west', Z)
    fl(c0 + [-o, 6], np.array([-1., 0]), -Fc[0], 'H_c', ('south east', np.array([L * .8, o])))
    q = c0 + [-.22 / e.k, -14]; s = -np.sign(Fc[1]) or 1
    if abs(Fc[1]) >= .05: e.fle(tuple(q + [0, 0 if s < 0 else -L]), tuple(q + [0, -L if s < 0 else 0]), '', Z).tex(q[0] - o, q[1] - L * .6, f'$V_c={kn(abs(Fc[1]))}$', 'east', Z)
    return '% esq:dcl\n' + e.linea((g['viga'][0], g['eb']), (g['viga'][1], g['eb']), e='line width=1.6pt', c=Z).linea((g['ec'], g['columna'][0]), (g['ec'], g['columna'][1]), e='line width=1.6pt', c=Z).out()


def reparto_filete(x, viga, ancho=5.0):
    """Fuerza normal a la cara por unidad de largo, a lo largo del filete doble (reparto elástico de Fn y Mz)."""
    l = x['l']; Fn = x['F'][1 if viga else 0]; M = x['M'][2]; q0 = -Fn * 1e3 / (2 * l); dq = 3 * M * 1e6 / l ** 2      # + compresión contra la cara
    a, b = (q0 + dq, q0 - dq) if viga else (q0 - dq, q0 + dq); mx = max(abs(a), abs(b), 1e-6); k = .23 * l / mx
    e = E(ancho, -.22 * l, 1.22 * l, 'reparto filete'); e.linea((0, 0), (l, 0), e='line width=1.6pt', c=R)
    e.macizo([(0, 0), (0, k * a), (l, k * b), (l, 0)], Z, .16).linea((0, 0), (0, k * a), (l, k * b), (l, 0), e='semithick', c=Z)
    o = .06 / e.k
    for p, v, an in ((0, a, 'east'), (l, b, 'west')): e.tex(p + (-o if p == 0 else o), k * v * .5, f'${v:.0f}$', an, Z)
    y = min(0, k * a, k * b) - .12 / e.k; return '% esq:tensiones\n' + e.tex(l / 2, y, 'N/mm por filete, normal a la cara', 'north').out()


def base(x):
    """Unión en T: chapa con dos filetes contra la cara; planos de rotura del metal base."""
    c = 'pieza que recibe' if x['rige'] != 'cartela' else 'cartela'; e = E(3.6, -30, 30, 'metal base'); t = 5; z = 7
    e.rer(-24, -8, 24, 0, ang=-45).rer(-t, 0, t, 26); e.zig((-t, 26), (t, 26))
    for s in (1, -1): e.pol([(s * t, 0), (s * (t + z), 0), (s * t, z)], f='fill=black!55')
    if c == 'cartela':
        for s in (1, -1): e.linea((s * (t - .6), 0), (s * (t - .6), z + 2), e='very thick', c=R)
    else:
        for s in (1, -1): e.linea((s * (t + z + 1), -8), (s * (t + z + 1), 0), e='very thick', c=R)
    return e.tex(8, 18, f'${x["q"]:.0f}$ N/mm', 'west', R).out()


def borde(x, t):
    """Tensión normal en el borde de la chapa: axil más flexión en el plano, sobre el largo l."""
    l = x['l']; sN = x['Pr'] * 1e3 / (l * t); sM = x['Mr'] * 1e6 * 6 / (t * l * l)
    return tension_alto(l, sN, sM, x['Mr'] * 1e6, 4.6)


def cara(x, ancho=4.4):
    """Pared del tubo bajo la chapa longitudinal: sección con la deformada (trazos)."""
    H = x['B'] / 2; t = x['t']; e = E(ancho, -H * 1.55, H * 1.55, 'pared bajo chapa'); y = -.55 * x['B']
    e.ray([(-H, y), (-H, 0), (H, 0), (H, y), (H - t, y), (H - t, -t), (-H + t, -t), (-H + t, y)]).zig((-H, y), (-H + t, y)).zig((H - t, y), (H, y))
    e.rer(-3.2, 0, 3.2, .3 * x['B'], ang=-45).raw(rf'\draw[dashed,thin,{Z}] ({-H + t:.1f},{-t - 1:.1f}) .. controls ({-H * .3:.1f},{-t - 1:.1f}) and ({-H * .3:.1f},{-t - .13 * x["B"]:.1f}) .. (0,{-t - .13 * x["B"]:.1f}) .. controls ({H * .3:.1f},{-t - .13 * x["B"]:.1f}) and ({H * .3:.1f},{-t - 1:.1f}) .. ({H - t:.1f},{-t - 1:.1f});')
    L = .8 / e.k; y0 = .3 * x['B']; up = x.get('Rk', -1) > 0
    e.fle((0, y0 + .05 / e.k + (0 if up else L)), (0, y0 + .05 / e.k + (L if up else 0)), '').tex(.12 / e.k, y0 + .55 / e.k, f'${kn(x["R"] / 1e3)}$ kN', 'west', R)
    return e.cota((-H, y), (H, y), f'$B={x["B"]:.0f}$', -.3).out()


def k5(x, B_, Bb, ancho=4.0):
    """Planta de la barra soldada en todo su contorno sobre la cara del tubo pasante: largos efectivos en rojo."""
    H = B_ / 2; h = Bb / 2; e = E(ancho, -H * 1.75, H * 1.75, 'filete k5'); L = Bb * 1.05; be = min(x['Be'], Bb) / 2
    for s in (1, -1): e.linea((s * H, -L), (s * H, L), e='semithick')
    e.zig((-H, L), (H, L)).zig((-H, -L), (H, -L)).rec(-h, -h, h, h, f='fill=black!8')
    for s in (1, -1):
        e.linea((s * h, -h), (s * h, h), e='line width=1.8pt', c=R)
        for q in (1, -1): e.linea((s * h, q * h), (s * (h - be), q * h), e='line width=1.8pt', c=R)
    return e.tex(0, 0, rf'$l_e={x["le"]:.0f}$', 'center', R).cota((-H, -L), (H, -L), f'${B_:.0f}$', -.3).out()


def pared_T(x, B_, Bb, X=False, ancho=5.0):
    """Barra (rama) sobre la cara del tubo pasante, vista de costado: axil y momento en la cara."""
    H = B_ / 2; h = Bb / 2; e = E(ancho, -2.1 * B_, 2.1 * B_, 'pared del pasante'); W = 1.35 * B_
    e.linea((-W, H), (W, H)).linea((-W, -H), (W, -H)).zig((-W, -H), (-W, H)).zig((W, -H), (W, H)).eje((-W, 0), (W, 0))
    for s in ((1, -1) if X else (1,)):
        y = s * (H + 1.0 * B_); e.linea((-h, s * H), (-h, y)).linea((h, s * H), (h, y)).zig((-h, y), (h, y)).linea((-h, s * H), (h, s * H), e='very thick', c=R)
    y = H + 1.0 * B_ + .06 / e.k; L = .7 / e.k; c = x['P'] > 0
    e.fle((0, y + (L if c else 0)), (0, y + (0 if c else L)), '').tex(.12 / e.k, y + L * .6, f'${kn(abs(x["P"]) / 1e3)}$ kN', 'west', R)
    return e.cota((-h, H + .55 * B_), (h, H + .55 * B_), f'${Bb:.0f}$', 0, lado='b').cota((W, -H), (W, H), f'${B_:.0f}$', -.3).out()


def alma(x, ancho=5.0):
    """HEB 120 visto de costado: la fuerza entra por l_b y se abre 2.5k por lado hasta el pie del radio."""
    lb = x['lb']; k = 23; W = lb / 2 + 2.5 * k + 25; e = E(ancho, -W - 12, W + 12, 'alma')
    for y in (0, -11, -109, -120): e.linea((-W, y), (W, y), e='thick' if y in (0, -120) else 'thin')
    e.zig((-W, -120), (-W, 0)).zig((W, -120), (W, 0)); L = .75 / e.k; up = x.get('Rk', -1) > 0; o = .05 / e.k
    for s in (1, -1): e.linea((s * lb / 2, 0), (s * (lb / 2 + 2.5 * k), -k), e='thin,dashed')
    e.linea((-lb / 2 - 2.5 * k, -k), (lb / 2 + 2.5 * k, -k), e='very thick', c=R).linea((-lb / 2, 0), (lb / 2, 0), e='line width=1.8pt', c=N)
    e.fle((0, o + (0 if up else L)), (0, o + (L if up else 0)), '').tex(.12 / e.k, o + .6 * L, f'${kn(x["R"] / 1e3)}$ kN', 'west', R)
    return e.tex(0, -k - .08 / e.k, r'$l_b+5k$', 'north', R).out()


def perimetral(q, b=50, ancho=3.4):
    e = E(ancho, -b * 1.05, b * 1.05, 'filete perimetral'); h = b / 2
    e.rec(-h, -h, h, h, e='line width=2pt', c=R).rec(-h + 4.4, -h + 4.4, h - 4.4, h - 4.4, e='thin')
    return e.tex(0, 0, r'$4\cdot %d$' % b, 'center').tex(0, -h - .1 / e.k, f'${q:.0f}$ N/mm', 'north', R).out()


def nudo_dcl(bar, ancho=9.):
    """Cuerpo libre del nudo en el plano x–y del puente. bar: [(número, dirección 3D saliente, N kN)]; las barras fuera del plano, con un punto."""
    e = E(ancho, -100, 100, 'dcl nudo'); fuera = []; vist = []
    for i, a, N_ in sorted(bar, key=lambda b: -np.hypot(b[1][0], b[1][1]).round(2)):      # mandan las más paralelas al plano
        p = np.array(a[:2], float); m = np.linalg.norm(p)
        if m < .75: fuera.append(i); continue
        p /= m
        if any(np.dot(p, q) > .93 for q in vist): fuera.append(i); continue
        ce = [q for q in vist if np.dot(p, q) > .9]; dy = 0 if not ce else 7 if p[1] > ce[0][1] else -7
        vist.append(p); t = np.array([-p[1], p[0]]) * 3.2
        for s in (1, -1): e.linea(tuple(9 * p + s * t), tuple(42 * p + s * t), e='thin')
        e.zig(tuple(42 * p - t), tuple(42 * p + t)); q = (46 * p, 66 * p); q = q if N_ < 0 else q[::-1]
        if abs(N_) >= .05: e.fle(tuple(q[0]), tuple(q[1]), '')
        u = .15 if ce else .4; A = 'west' if p[0] > u else 'east' if p[0] < -u else 'south' if p[1] > 0 else 'north'
        e.tex(*(69 * p + np.array([0, dy])), rf'{i}: ${kn(abs(N_))}$', A, R)
    e.cir(0, 0, 3, f='fill=black!70'); return '% esq:dcl\n' + e.out(), sorted(fuera)


def plano(g, ancho=6.6):
    """Chapa acotada: filetes de interfaz (rojo), solape del tubo, punto de trabajo y ejes."""
    e = chapa(g, 'plano chapa', ancho, largo=25, dx=(-34, 8)); (a, b), (c, d) = g['viga'], g['columna']; P = np.array(g['poli'], float)
    if b - a > 15:
        e.linea((a, g['eb']), (b, g['eb']), e='line width=1.8pt', c=R).cota((a, g['eb']), (b, g['eb']), f'${b - a:.0f}$', -.8)
        e.tex((a + b) / 2, g['eb'] - 1.1 / e.k, esc_(g['viga_n']), 'north')
    if d - c > 15: e.linea((g['ec'], c), (g['ec'], d), e='line width=1.8pt', c=R).cota((g['ec'], c), (g['ec'], d), f'${d - c:.0f}$', .8)
    if d - c > 15: e.tex(g['ec'], max(P[:, 1].max(), d + 10) + .1 / e.k, esc_(g['col_n']), 'south')
    return e.out()


def esc_(s): return s.replace('_', r'\_')


def punz(x, B, tp=12.7):
    """Pared del tubo bajo la chapa: los dos planos de corte (rojo), uno a cada lado de la chapa."""
    H = B / 2; t = x['t']; e = E(4.4, -H * 1.55, H * 1.55, 'corte de la pared'); y = -.5 * B; h = .3 * B
    e.ray([(-H, y), (-H, 0), (H, 0), (H, y), (H - t, y), (H - t, -t), (-H + t, -t), (-H + t, y)]).zig((-H, y), (-H + t, y)).zig((H - t, y), (H, y))
    e.rer(-tp / 2, 0, tp / 2, h, ang=-45)
    for s in (1, -1): e.linea((s * tp / 2, -t - 1), (s * tp / 2, 0), e='line width=1.8pt', c=R)
    return e.tex(tp / 2 + .12 / e.k, h * .6, f'$q_n={x["q"]:.0f}$ N/mm', 'west', R).cota((-H, y), (H, y), f'$B={B:.0f}$', -.3).out()


def nervio(x):
    """Nervios y chapa como ménsula desde la columna: fuerza en la punta y sección resistente."""
    l = x['ln']; b = x['bn']; t = x['hs'] - 2 * b; e = E(5.6, -22, l + 75, 'nervio'); h = x['hs'] / 2
    e.rer(-14, -h - 14, 0, h + 14).rec(0, -h, l, h, f='fill=black!5').rec(0, -t / 2, l, t / 2)
    L = .8 / e.k; e.fle((l, h + L + .05 / e.k), (l, h + .05 / e.k), '').tex(l + .1 / e.k, h + .6 * L, f'${kn(x["Pbr"])}$ kN', 'west', R)
    e.cota((0, -h), (l, -h), f'$l_n={l:.0f}$', -.35)
    X = l + 48; w = x['tn'] / 2; e.rer(X - 13, -t / 2, X + 13, t / 2).rer(X - w, t / 2, X + w, h).rer(X - w, -h, X + w, -t / 2)
    return e.cota((X + 13, -h), (X + 13, h), f'${x["hs"]:.1f}$', -.35).out()
