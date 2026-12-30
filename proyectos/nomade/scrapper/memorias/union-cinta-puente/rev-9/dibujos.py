"""Esquemas de cada verificación (cuerpo libre, diagramas, tensiones, Mohr y curva de fatiga) con las funciones comunes esquemas.py de la skill memoria-calculo.
Uso: hacer(K, AI) -> {verificación: TikZ}. Los valores se leen de los pasos ya calculados; acá no se calcula ninguna verificación."""
import json, math, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(next(p for p in H.parents if (p / 'plugin').is_dir()) / 'plugin/skills/memoria-calculo'))
from esquemas import *          # noqa: F401,F403
import esquemas as Q
POSTES = None
def num(t): return float(re.sub(r'\\[,;]|\s', '', t).replace('{,}', '.').replace(',', '.'))
def cajas(c, tit, k=0):
    """Valor enmarcado k del paso que empieza con tit."""
    p = next(p for p in c['pasos'] if p['t'].startswith(tit)); v = re.findall(r'\\boxed\{(-?[\d\\ ,{}.]*\d)', ' '.join(p['q']))
    return num(v[k])
fila = lambda *d: r'\par\smallskip\noindent\begin{minipage}{\linewidth}\centering ' + r'\hfill '.join(
    rf'\begin{{tabular}}[b]{{@{{}}c@{{}}}}' + '\n' + rf'{x}\\[2pt]{{\footnotesize\color{{black!70}}{t}}}\end{{tabular}}' for t, x in d) + r'\end{minipage}\par\medskip' + '\n'
dcl = lambda e: '% esq:dcl\n' + e.out()
def sn(*a, **k):
    """Curva S-N común, con el rótulo de la categoría arriba a la derecha (abajo pisaba el punto cuando el rango es chico)."""
    t = Q.sn(*a, **k).replace('categoría C2', "categoría C''"); top = float(re.search(r'\\draw\[thin,black\] \(0\.00,([\d.]+)\)', t)[1])
    return re.sub(r'\\node\[anchor=south west,([^\]]*)\] at \([-\d.]+,[-\d.]+\) (\{categoría [^}]*\});', lambda m: rf'\node[anchor=north east,{m[1]}] at (2.75,{top:.2f}) {m[2]};', t)
def diagramas(curvas, ancho=11., n='diagramas', marcas=()):
    """Como el común, con rótulo solo en los extremos y en el máximo de cada curva (las curvas de muchos puntos se pisaban)."""
    t = Q.diagramas(curvas, ancho, n, marcas); ok = {f'{v:.{2 if abs(v) < 100 else 0}f}' for _, _, P in curvas for v in (P[0][1], P[-1][1], max(P, key=lambda p: abs(p[1]))[1])}
    fuera = {m for m in re.findall(r'\{(-?\d+(?:\.\d+)?)\};', t) if m not in ok}
    Q.AVISOS[:] = [a_ for a_ in Q.AVISOS if not (a_[0] == n and a_[1] in fuera)]
    return '\n'.join(l for l in t.split('\n') if not any(l.endswith('{%s};' % m) and l.startswith('\\node') for m in fuera))
g1 = lambda v, d=1: f'{v:.{d}f}'
def tension(sa, sb, rot, n, ancho=3.6, un='MPa', alto=''):
    """Tensión lineal en el espesor o ancho cortado: sa en el borde superior, sb en el inferior (tracción +)."""
    m = max(abs(sa), abs(sb)); e = E(ancho, -2.4, 2.4, n); f = lambda s: 1.3 * s / m
    e.linea((0, -1), (0, 1)).macizo([(0, 1), (f(sa), 1), (f(sb), -1), (0, -1)], R, .15).linea((0, 1), (f(sa), 1), (f(sb), -1), (0, -1), c=R, e='thin')
    for s, y in ((sa, 1), (sb, -1)):
        if abs(s) > .02 * m: e.tex(f(s) / 2, y + (.08 if y > 0 else -.08), f'{s:+.1f} {un}', 'south' if y > 0 else 'north', R)
    if alto: e.tex(-1.5 if sa > 0 else 1.5, .55, alto, 'center')
    return '% esq:tensiones\n' + e.out()
def emp(e, x0, x1, y, abajo=True):
    """Empotramiento: línea con rayado."""
    d = -.12 / e.k * (1 if abajo else -1); e.linea((x0, y), (x1, y)); return e.ray([(x0, y), (x1, y), (x1, y + d), (x0, y + d)], e='')
# ---------------------------------------------------------------- chapa vertical y su filete
def chapa(F, h, t, fijo, n, a=5.0, h0=80):
    """Chapa vertical como voladizo: F a la altura h, reacciones en el corte del pie."""
    F = abs(F); e = E(a, -62, 62, n); e.rer(0, 0, t, h0); e.zig((-6, 0), (t + 6, 0))
    e.fle((-34, h), (-1, h)).tex(-36, h + 3, rf'$F_t={F / 1e3:.2f}$ kN', 'south')
    e.cota((t, 0), (t, h), f'{h:.1f}', -.45).fle((t + 26, -7), (t - 4, -7), c=Z).tex(t + 28, -7, rf'$V={F / 1e3:.2f}$ kN', 'west', Z)
    e.mom(t / 2, -6, 15, 200, 340, c=Z).tex(-14, -12, rf'$M={F * h / 1e6:.3f}$ kN\,m', 'north east', Z).tex(t / 2, h0 + 3, f'$t={t:g}$', 'south')
    return dcl(e)
def d_chapa(i, c):
    t = 12.7 if i.endswith('A') else 9.525; F = abs(c['rz']['Ft']) * 1e3; h = cajas(c, 'Brazo') if i != 'G7' else 43.175; s = 6 * F * h / (200 * t**2)
    return fila(('Chapa cortada en el pie', chapa(F, h, t, 1, i)), ('Corte y momento en la altura', diagramas([('$V$', 'kN', [(0, F / 1e3), (h, F / 1e3)]), ('$M$', r'N\,m', [(0, F * h / 1e3), (h, 0)])], 5.2, i + 'dg', [(0, 'pie'), (h, '$F_t$')])),
                ('Tensión en el espesor (MPa)', tension(s, -s, 0, i + 't', 3.4)))
def d_s12(i, c):
    t = 12.7 if i.endswith('A') else 9.525; F = abs(c['rz']['Ft']) * 1e3; z = cajas(c, 'Brazo'); fn, fv = cajas(c, 'Tensión normal'), cajas(c, 'Corte'); h = 50. if t > 10 else 43.175; C = F * h / z / 1e3
    e = E(5.4, -46, 58, i); e.rer(0, 0, t, 52).rer(-40, -12.7, 40, 0, ang=135).filete(0, 0, 6, -1, 1).filete(t, 0, 6, 1, 1)
    e.fle((-30, 42), (-1, 42)).tex(-30, 44, rf'$F_t={F / 1e3:.2f}$ kN', 'south').fle((-3, 24), (-3, 7), c=Z).tex(-5, 20, rf'${C:.2f}$ kN', 'east', Z).fle((t + 3, 7), (t + 3, 24), c=Z).tex(t + 5, 20, rf'${C:.2f}$ kN', 'west', Z)
    e.fle((34, -20), (8, -20), c=Z).tex(36, -20, rf'${F / 1e3:.2f}$ kN', 'west', Z).cota((-2, -12.7), (t + 2, -12.7), f'$z={z:.2f}$', -.6)
    return fila(('El momento pasa como par entre los filetes', dcl(e)), ('Tensión en la garganta (MPa)', vector(fn, fv, i + 'v')))
def vector(fn, fv, n, a=4.2, iso=False):
    """Suma vectorial en la garganta; iso: con √2·f_v, como el paso que usa √(f_n² + 2 f_v²)."""
    fv *= math.sqrt(2) if iso else 1; ev = r'\sqrt2\,f_v' if iso else 'f_v'
    m = max(fn, fv); x, y = 2.2 * fn / m, max(2.2 * fv / m, .28); e = E(a, -.9, 3.5, n)
    e.fle((0, 0), (x, 0)).tex(x / 2, -.08, rf'$f_n={fn:.1f}$', 'north', R).fle((x, 0), (x, y), c=Z).tex(x + .08, y / 2, rf'${ev}={fv:.1f}$', 'west', Z).fle((0, 0), (x, y), c=N).tex(x / 2, max(y, .3) + .12, rf'$f_w={math.hypot(fn, fv):.1f}$', 'south')
    return '% esq:tensiones\n' + e.out()
# ---------------------------------------------------------------- asiento
def vol_x(i, q, S, n):
    e = E(5.2, -26, 92, n); e.rer(0, 0, 60, 12.7).rec(0, 12.7, 60, 80).zig((0, -4), (0, 84)); [e.fle((x, 100), (x, 82), e='thin') for x in range(5, 60, 10)]
    e.linea((5, 100), (55, 100), c=R, e='thin').tex(30, 102, rf'$q={q:.2f}$ N/mm', 'south').cota((0, 0), (60, 0), '60', -.4)
    e.fle((-6, 14), (-6, 44), c=Z).tex(-9, 34, rf'$V={q * .06:.2f}$ kN', 'east', Z).mom(0, 40, 14, 100, 260, c=Z).tex(-9, 66, rf'$M={q * 1.8:.0f}$ N\,m', 'east', Z).tex(62, 40, 'chapa', 'west').tex(62, 6, 'asiento', 'west')
    return dcl(e)
def d_s9b(i, c):
    q, S, s = cajas(c, 'Carga'), cajas(c, 'Sección'), cajas(c, 'Tensión'); Pq = [(x, -q * (60 - x)**2 / 2e3) for x in range(0, 61, 5)]
    return fila(('Voladizo cortado en la pared del poste', vol_x(i, q, S, i)), ('Corte y momento', diagramas([('$V$', 'kN', [(0, q * .06), (60, 0)]), ('$M$', r'N\,m', Pq)], 5.0, i + 'dg', [(0, 'pared')])), ('Tensión en el borde de la chapa (MPa)', seccion_L(i, s)))
def seccion_L(i, s, tau=None):
    e = E(3.4, -20, 112, i + 'L'); e.rer(0, 0, 100, 12.7).rer(44, 12.7, 56, 80, ang=135); e.tex(50, 84, rf'${s:.1f}$' if tau is None else rf'$\tau={tau:.1f}$', 'south', R).raw(rf'\fill[{R}] {pt((50, 80) if tau is None else (28, 0))} circle ({.05 / e.k:.2f});')
    if tau is None: e.eje((-10, 23), (110, 23))
    else: e.mom(50, 34, 26, 200, -20, c=R)
    return '% esq:tensiones\n' + e.out()
def d_s9c(i, c):
    T, tau = cajas(c, 'Momento torsor') / 1e3, cajas(c, 'Tensión'); q = cajas(c, 'Carga')
    return fila(('Voladizo de 60 con torsor', torsor(i, T)), ('Torsor a lo largo', diagramas([('$T$', r'N\,m', [(0, T), (60, 0)])], 4.4, i + 'dg', [(0, 'pared')])), ('Corte en la sección (MPa)', seccion_L(i, 0, tau)), ('Círculo de Mohr', mohr(0, tau, 0, 3.2, i + 'm')))
def torsor(i, T):
    e = E(3.6, -14, 92, i); e.rer(0, 0, 60, 12.7).zig((0, -5), (0, 18)).eje((-12, 6), (90, 6)); e.mom(70, 6, 13, 60, 300, c=R).tex(30, 22, rf'$T={T:.0f}$ N\,m', 'south', R).cota((0, 0), (60, 0), '60', -.35); return dcl(e)
def d_s9d(i, c):
    M = abs(c['rz']['Mz']); s = cajas(c, 'Tensión'); C = M * 1e3 / 120
    e = E(6.2, -115, 115, i); e.rer(-100, 0, 100, 12.7).rec(-100, 12.7, 100, 92).zig((-40, -4), (-40, -20)).linea((-40, 0), (-40, -28)).linea((40, 0), (40, -28)); [e.cir(x, 62, 7) for x in (-60, 60)]
    e.fle((-60, 62), (-60, 112)).tex(-60, 114, f'{C:.1f} kN', 'south').fle((60, 112), (60, 71)).tex(60, 114, f'{C:.1f} kN', 'south').cota((-60, 62), (60, 62), '120', -.35)
    e.mom(0, -26, 16, 200, 340, c=Z).tex(0, -46, rf'$M_z={M:.2f}$ kN\,m', 'north', Z); m = C * 20
    return fila(('El momento de la cinta entra como par en los bulones', dcl(e)), ('Momento en el voladizo', diagramas([('$M$', r'N\,m', [(0, m), (20, 0), (60, 0)])], 4.4, i + 'dg', [(0, 'pared'), (20, 'bulón')])), ('Tensión (MPa)', seccion_L(i, s)))
def d_s9e(i, c):
    q = cajas(c, 'Carga'); s = cajas(c, 'Tensión'); a, b, L = 37.325, 36.325, 73.65; m = q * a * b / L
    e = E(5.2, -58, 58, i); e.rer(-40, 0, 40, 12.7).linea((-36.8, 0), (-36.8, -24)).linea((36.8, 0), (36.8, -24)); x = -36.8 + a; e.fle((x, 40), (x, 14)).tex(x, 42, rf'$q={q:.2f}$ N/mm', 'south')
    e.fle((-36.8, -40), (-36.8, -25), c=Z).tex(-36.8, -42, f'{q * b / L:.2f} N/mm', 'north', Z).fle((36.8, -40), (36.8, -25), c=Z).tex(36.8, -42, f'{q * a / L:.2f} N/mm', 'north', Z).cota((-36.8, 0), (36.8, 0), '73.65', -.35)
    return fila(('Faja de 1 mm entre las paredes del poste', dcl(e)), ('Momento por mm', diagramas([('$M$', 'N', [(0, 0), (a, m), (L, 0)])], 4.8, i + 'dg', [(a, 'carga')])), ('Tensión en el espesor (MPa)', tension(-s, s, 0, i + 't', 3.4)))
def d_s9f(i, c):
    q = cajas(c, 'Carga'); s = cajas(c, 'Tensión'); ev = 31.35 if i.endswith('A') else 29.76; t = 12.7 if i.endswith('A') else 9.525
    e = E(5.0, -24, 70, i); e.rer(-t / 2, 12.7, t / 2, 56, ang=135).rer(-10, 0, 50, 12.7).filete(t / 2, 12.7, 6, 1, 1); e.fle((ev, 42), (ev, 14)).tex(ev, 44, rf'$q={q:.2f}$ N/mm', 'south')
    e.cota((0, 0), (ev, 0), f'$e_v={ev:.2f}$', -.35).mom(-10, 6, 12, 110, 250, c=Z).fle((-16, -14), (-16, 6), c=Z).tex(-16, -16, rf'$V={q:.2f}$', 'north', Z).tex(-24, 22, rf'$M={q * ev:.0f}$ N', 'south east', Z)
    return fila(('Franja de 1 mm de la pata horizontal', dcl(e)), ('Momento por mm', diagramas([('$M$', 'N', [(0, -q * ev), (ev, 0)])], 4.6, i + 'dg', [(0, 'chapa'), (ev, 'peso')])), ('Tensión en el espesor (MPa)', tension(s, -s, 0, i + 't', 3.4)))
def d_s9g(i, c):
    p = ' '.join(next(p for p in c['pasos'] if p['t'].startswith('Tensiones'))['q']).replace('{,}', '.')
    s, tau = [float(re.search(rf'{k}\s*(?:&)?=\s*([\d.]+)', p)[1]) for k in (r'f_\{b3\}', 'f_v')]; r = Q.principales(s, tau)
    return fila(('Punto en el pie de la chapa vertical (MPa)', elemento(s, tau, 0, 3.4, i)), (rf'Círculo de Mohr (MPa): $\sigma_1={r[0] + r[1]:.0f}$, $\sigma_2={r[0] - r[1]:.0f}$', mohr(s, tau, 0, 5.2, i + 'm')))
# ---------------------------------------------------------------- filete asiento–poste y base del poste
def d_s10(i, c):
    r = c['rz']; My, Mz, NN = abs(r['My']), abs(r['Mz']), r['N']
    if i == 'S10P': fn, fv = cajas(c, 'Tensiones en', 0), cajas(c, 'Tensiones en', 1); Lw = float(re.search(r'L_w &= ([\d.]+)', ' '.join(c['pasos'][0]['q']))[1])
    else: fn, fv = cajas(c, 'Tensión normal'), cajas(c, 'Corte')
    e = E(4.6, -72, 72, i); e.rec(-46, -46, 46, 46).rec(-40, -40, 40, 40).rec(-33.65, -33.65, 33.65, 33.65, e='thin').eje((-58, 0), (58, 0)).eje((0, -58), (0, 58)).raw(rf'\fill[{R}] {pt((40, 40))} circle ({.07 / e.k:.2f});').tex(48, 48, 'punto', 'south west', R).cota((-40, -40), (40, -40), '80', -.55)
    n = -NN * 1e3 / (4 * 54.6 * 4.242) if i != 'S10P' else -NN * 1e3 / (Lw * 4.242)
    return fila(('Contorno del filete cortado en la garganta', dcl(e)), ('Tensión normal a lo ancho (MPa)', tension(-fn, fn + 2 * n, 0, i + 't', 4.4)), ('Garganta en el punto (MPa)', vector(fn, fv, i + 'v', 4.4, i == 'S10P')))
def base(n, marca='', F=None, a=5.6):
    """Pie del poste del fijo: poste, TS cortado y las dos cartelas."""
    e = E(a, -128, 128, n); e.rec(-40, 0, 40, 122).linea((-33.65, 0), (-33.65, 122), e='thin').linea((33.65, 0), (33.65, 122), e='thin').zig((-46, 122), (46, 122))
    for g in (-1, 1): e.pol([(g * 40, 10), (g * 50, 0), (g * 105, 0), (g * 105, 32.5), (g * 72.5, 65), (g * 40, 65)], f='fill=black!7')
    e.rec(-115, -80, 115, 0, e='thick').linea((-115, -6.35), (115, -6.35), e='thin').linea((-115, -73.65), (115, -73.65), e='thin')
    if marca: x, y, t = marca; e.raw(rf'\fill[{R}] {pt((x, y))} circle ({.07 / e.k:.2f});').ref((x, y), (x + 6, y + 46 if y < 60 else y + 20), t, c=R)
    return e
def d_s3(i, c):
    r = c['rz']; NN, My = r['N'], abs(r['My'])
    A, I = 1273., 6.384e6; f = lambda x: -NN * 1e3 / A - My * 1e6 * x / I
    e = base(i); e.fle((0, 158), (0, 126)).tex(4, 146, rf'$N={NN:.1f}$ kN', 'west', R).mom(0, 128, 20, 160, 100, c=R).tex(-26, 150, rf'$M_y={My:.2f}$ kN\,m', 'east', R).fle((0, -118), (0, -84), c=Z).tex(4, -108, rf'${NN:.1f}$ kN', 'west', Z).mom(0, -100, 20, 200, 340, c=Z).tex(-26, -112, rf'${My:.2f}$ kN\,m', 'east', Z)
    d = E(5.6, -128, 128, i + 't'); k = 50 / max(abs(f(105)), abs(f(-105))); d.linea((-105, 0), (105, 0), e='thin').macizo([(-105, 0), (-105, k * f(-105)), (105, k * f(105)), (105, 0)], R, .15).linea((-105, k * f(-105)), (105, k * f(105)), c=R)
    [d.linea((x, -3), (x, 3), e='thin') for x in (-105, -50, -40, 40, 50, 105)]; d.raw(rf'\fill[{R}] {pt((40, k * f(40)))} circle ({.07 / d.k:.2f});').tex(40, k * f(40) - 6, f'{f(40):+.1f} (verificado)', 'north', R)
    return fila(('Pie del poste: fuerzas sobre los filetes', dcl(e)), (r'Tensión normal en las gargantas (MPa), con $x$ desde el eje', '% esq:tensiones\n' + d.out()))
def d_s4(i, c):
    F = cajas(c, 'Fuerza en') / 1e3; s = cajas(c, 'Tensión en la chapa'); M = abs(c['rz']['Mz'] if i == 'S4' else F * .08)
    e = E(4.6, -80, 80, i); e.rec(-40, 0, 40, 75).rec(-60, -75, 60, 0).zig((-46, 75), (46, 75)); [e.rec(g * 40 - 3.2 + (3.2 * g), -72, g * 40 + 3.2 + 3.2 * g, 72, f='fill=black!12') for g in (-1, 1)]
    e.fle((-43, 78), (-43, 104)).tex(-43, 106, f'{F:.1f} kN', 'south').fle((43, 104), (43, 78)).tex(43, 106, f'{F:.1f} kN', 'south').fle((-43, -78), (-43, -104), c=Z).fle((43, -104), (43, -78), c=Z).tex(-43, -106, f'{F:.1f} kN', 'north', Z).tex(43, -106, f'{F:.1f} kN', 'north', Z).cota((-40, 40), (40, 40), '80', 0)
    p = E(3.6, -50, 62, i + 'p'); p.rec(-25, -36, 25, 36, f='fill=black!7').linea((-25, 36), (-25, -36), (25, -36), (25, 36), e='line width=2pt', c='black!75').fle((0, 38), (0, 60)).tex(3, 54, f'{F:.1f} kN', 'west', R).fle((0, -38), (0, -60), c=Z).tex(3, -54, f'{F:.1f} kN', 'west', Z)
    return fila((rf'El momento $M_z$ entra como par en las cubrejuntas', dcl(e)), ('Media cubrejunta cortada en la junta, con su filete', dcl(p)), ('Tensión en la chapa (MPa)', tension(s, s, 0, i + 't', 3.2)))
def tubo(T, tau, n):
    e = E(4.2, -62, 62, n); e.ray([(-40, -40), (40, -40), (40, 40), (-40, 40)]).raw(rf'\filldraw[thick,fill=white] {pt((-33.65, -33.65))} rectangle {pt((33.65, 33.65))};')
    for a, b in (((-30, 47), (30, 47)), ((47, 30), (47, -30)), ((30, -47), (-30, -47)), ((-47, -30), (-47, 30))): e.fle(a, b, c=Z)
    e.mom(0, 0, 18, 150, -150, c=R).tex(0, 0, rf'$T={T:.2f}$', 'center', R).tex(0, 50, rf'$\tau={tau:.1f}$ MPa', 'south', Z); return '% esq:tensiones\n' + e.out()
def d_s5(i, c):
    T, tau = cajas(c, 'Momento torsor') if i == 'S5' else abs(cajas(c, 'Tensión de corte')) * 2 * 5424 * 6.35 / 1e6, cajas(c, 'Tensión de corte')
    return fila((r'TS cortado: flujo de corte en la pared ($T$ en kN\,m)', tubo(T, tau, i)), ('Punto de la pared (MPa)', elemento(0, tau, 0, 3.4, i + 'e')), ('Círculo de Mohr (MPa)', mohr(0, tau, 0, 4.4, i + 'm')))
def d_s6(i, c):
    F = cajas(c, 'Fuerza de la cartela'); e = base(i); e.raw(rf'\draw[{R},line width=2pt] {pt((50, 0))} -- {pt((105, 0))};').fle((77.5, 60), (77.5, 4)).tex(80, 62, f'{F:.1f} kN', 'south west', R).fle((77.5, -116), (77.5, -84), c=Z).tex(80, -112, f'{F:.1f} kN', 'west', Z).cota((50, 0), (105, 0), '$N=55$', -.55)
    p = E(4.6, -58, 58, i + 'p'); p.rer(-40, -6.35, 40, 0).linea((-40, 0), (-40, -40)).linea((40, 0), (40, -40)).linea((-33.65, -6.35), (-33.65, -40), e='thin').linea((33.65, -6.35), (33.65, -40), e='thin').rec(-3.2, 0, 3.2, 30, f='fill=black!12').fle((0, 52), (0, 32)).tex(0, 54, f'{F:.1f} kN', 'south')
    p.raw(rf'\draw[{Z},densely dashed] {pt((-37, -3))} -- {pt((0, -16))} -- {pt((37, -3))};').tex(0, -20, 'líneas de fluencia', 'north', Z); return fila(('Cartela comprimida sobre la cara del TS', dcl(e)), ('TS en corte: la cara se dobla entre paredes', dcl(p)))
def d_s7(i, c):
    F = cajas(c, 'Fuerza del'); e = base(i); e.fle((37, 100), (37, 4)).tex(37, 134, f'$C={F:.1f}$ kN', 'south', R).fle((37, -112), (37, -82), c=Z).tex(41, -100, f'{F:.1f} kN', 'west', Z).macizo([(33.65, 0), (40, 0), (72, -40), (72, -80), (0, -80), (0, -40)], R, .10)
    return fila(('El frente comprimido del poste baja por las paredes del TS', dcl(e)), ('Compresión en cada pared: reparto $5R+N$', pared(F / 2, i)))
def pared(F, i):
    p = E(4.0, -46, 46, i + 'p'); p.rec(-34, 0, 34, 60, f='fill=black!7'); [p.fle((x, 78), (x, 62), e='thin') for x in (-14, -7, 0, 7, 14)]; p.tex(0, 80, f'{F:.1f} kN', 'south', R); [p.fle((x, -18), (x, -2), c=Z, e='thin') for x in (-24, -12, 0, 12, 24)]; return dcl(p)
def cartela(i, F, n, corte=False, a=5.2):
    """Cartela G10 separada: fuerza del TS abajo, reacción en el filete con el poste."""
    e = E(a, -34, 104, n); e.pol([(0, 10), (10, 0), (65, 0), (65, 32.5), (32.5, 65), (0, 65)], f='fill=black!7').fle((37.5, -34), (37.5, -2)).tex(40, -24, f'$F_c={F:.1f}$ kN', 'west', R)
    e.linea((0, 10), (0, 65), e='line width=2pt', c='black!75').fle((-6, 58), (-6, 18), c=Z).tex(-20, 46, f'{F:.1f} kN', 'east', Z).cota((0, 65), (37.5, 65), '37.5', .35).mom(0, 37.5, 13, 250, 110, c=Z).tex(-16, 20, rf'$M={cajas(CH["S8c"], "Esfuerzos en"):.3f}$ kN\,m', 'north east', Z)
    return e
def d_s8(i, c):
    F = cajas(next(q for q in [CH['S6']]), 'Fuerza de la cartela'); s = cajas(c, 'Tensión de comp') if i == 'S8' else 0
    e = cartela(i, F, i); e.raw(rf'\draw[{R},thick,densely dashed] {pt((0, 0))} -- {pt((48.75, 48.75))};').tex(30, 24, '$b=68.9$', 'north west', R)
    p = E(4.4, -14, 90, i + 'p'); p.raw(rf'\draw[thick] {pt((0, 0))} -- {pt((68.9, 0))}; \draw[{R},thick,densely dashed] plot[domain=0:68.9,samples=30] (\x,{{9*sin(180*\x/68.9)}});').fle((-13, 0), (-1, 0)).fle((82, 0), (70, 0)).cota((0, 0), (68.9, 0), '$b=68.9$', -.45)
    return fila(('Cartela separada: ancho que pandea, del rincón al chaflán', dcl(e)), ('La franja pandea como columna de 68.9', dcl(p)))
def d_s8b(i, c):
    F = cajas(CH['S6'], 'Fuerza de la cartela')
    if i == 'S8b': fn, fv = cajas(c, 'Tensión normal'), cajas(c, 'Corte'); r = [('Tensión normal en el filete de 55 (MPa)', tension(-fn, fn, 0, i + 't', 4.2)), ('Garganta en la punta (MPa)', vector(fn, fv, i + 'v', 4.2, True))]
    else:
        s, tau = cajas(c, 'Tensiones', 0), cajas(c, 'Tensiones', 1)
        r = [('Tensión normal en el corte de 55 (MPa)', tension(-s, s, 0, i + 't', 4.2)), ('Círculo de Mohr en la punta (MPa)', mohr(s, tau, 0, 4.8, i + 'm'))]
    e = cartela(i, F, i); return fila(('Cartela separada, con la fuerza de la TS y la reacción del filete', dcl(e)), *r)
def d_barra(i, c):
    """Esfuerzos de la barra en las 5 estaciones de RISA."""
    r = c['rz']; k = next(k for k in POSTES if k.replace('_', ' ') == r['corrida'].replace('_', ' ')); L = 292.71
    if r['barra'] not in POSTES[k]: V, L = next(t for t in json.loads((H / 'v28_ts.json').read_text())[k].values() if t['barra'] == r['barra'])['est'][str(r['lc'])], 1500.
    else: V = [POSTES[k][r['barra']][s][str(r['lc'])] for s in '12345']
    d = lambda j, n, u: (n, u, [(L * s / 4, V[s][j]) for s in range(5)])
    a = [d(0, '$N$', 'kN'), d(1, '$V_y$', 'kN'), d(2, '$V_z$', 'kN')]; b = [d(3, '$T$', r'kN\,m'), d(4, '$M_y$', r'kN\,m'), d(5, '$M_z$', r'kN\,m')]; q = '' if L < 1000 else ' (entre estaciones se unen los valores)'
    return fila(('Axial y cortes' + q, diagramas(a, 7.2, i + 'a', [(0, 'base' if L < 1000 else 'extremo I'), (L, 'cabeza' if L < 1000 else 'extremo J')])), ('Torsor y momentos', diagramas(b, 7.2, i + 'b', [(0, 'base' if L < 1000 else 'extremo I'), (L, 'cabeza' if L < 1000 else 'extremo J')])))
# ---------------------------------------------------------------- bulones del fijo
def placa(n, a=5.4):
    e = E(a, -130, 130, n); e.rec(-100, 0, 100, 80); [e.cir(x, 50, 11).eje((x - 18, 50), (x + 18, 50)).eje((x, 32), (x, 68)) for x in (-60, 60)]; return e
def d_s15(i, c):
    r = c['rz']; Vy, Mz, NN = abs(r.get('Vy', 0)), abs(r['Mz']), r.get('N')
    if i == 'S15':
        R_ = cajas(c, 'Fuerza de corte'); e = placa(i); C = Mz / .12
        [e.fle((x, 50), (x + 28, 50)).tex(x + 22, 53, f'{Vy / 2:.1f}', 'south', R) for x in (-60, 60)]; e.fle((60, 50), (60, 100)).tex(60, 102, f'{C:.1f}', 'south', R).fle((-60, 50), (-60, 4)).tex(-64, 14, f'{C:.1f}', 'east', R).cota((-60, 0), (60, 0), '120', -.4)
        return fila(('Fuerzas de la cinta en cada bulón (kN)', dcl(e)), ('Suma en el bulón cargado (kN)', vector(C, Vy / 2, i + 'v').replace('f_n', r'\tfrac{|M_z|}{120}').replace('f_v', r'\tfrac{|V_y|}{2}').replace('f_w', 'R')))
    if i == 'S15t':
        e = E(6, -60, 70, i); e.rer(0, 0, 12.7, 80).rer(12.7, 14, 19.7, 86, ang=135).rec(-13, 41, 32, 59, f='fill=black!15').fle((21, 74), (52, 74)).tex(54, 74, '$F_t$', 'west', R).fle((-14, 50), (-40, 50), c=Z).tex(-42, 50, f'$T_u={cajas(c, "Tracción") / 2:.2f}$ kN', 'south', Z).tex(6, -3, 'chapa', 'north').tex(17, 89, 'alma UPN', 'south')
        return fila(('El retroceso de la cinta tracciona los bulones; la palanca duplica la fuerza', dcl(e)))
    e = placa(i, 6.4)
    if i == 'S15bs': e.raw(rf'\draw[{R},line width=1.4pt,densely dashed] {pt((-100, 50))} -- {pt((60, 50))} {pt((100, 50))} -- {pt((-60, 50))};').macizo([(-100, 30), (100, 30), (100, 70), (-100, 70)], R, .08).fle((62, 96), (110, 96)).tex(58, 96, f'$2R={cajas(c, "Demanda"):.1f}$ kN', 'east', R); return fila(('Planos de corte a lo largo de la fila de bulones', dcl(e)))
    e.cota((-60, 0), (60, 0), '$s=120$', -.4).cota((60, 80), (100, 80), '40', .4).cota((100, 50), (100, 80), '$e=30$', -.45); return fila(('Separación entre bulones y distancias a los bordes', dcl(e)))
# ---------------------------------------------------------------- clip
def clip(n, a=6.4, tapa=True, ala=True):
    """Corte del apoyo con clip; x desde el eje del poste."""
    e = E(a, -52, 122, n); e.rec(-40, -60, 40, -12.7).linea((33.65, -60), (33.65, -12.7), e='thin').linea((-33.65, -60), (-33.65, -12.7), e='thin').zig((-46, -60), (46, -60)).rer(-50, -12.7, 100, 0); e.rec(42.5, 0, 87.5, 16, f='fill=black!12').filete(87.5, 0, 6, 1, 1)
    if ala:           # UPN 140 acostada sobre el calce: ala de 60 con pendiente de 8 %, alma de 7
        e.rec(-24.5, 0, 35.5, 6.35, f='fill=black!25').pol([(-24.5, 6.35), (35.5, 6.35), (35.5, 14), (-17.5, 18.2), (-17.5, 58), (-24.5, 58)], f='fill=black!5').zig((-30, 58), (-12, 58))
    if tapa: e.rec(11.3, 16, 87, 26, f='fill=black!20').rec(56, 26, 72, 34, f='fill=white').eje((64, -4), (64, 44))
    return e
def reac(e, Fu, Ft):
    """Reacción del poste en el corte, 60 bajo el asiento."""
    M = Ft * 74 - Fu * 11.3
    if Fu: e.fle((14, -64), (14, -92), c=Z).tex(14, -94, f'{Fu:.2f} kN', 'north', Z)
    e.fle((34, -76), (-2, -76) if not Fu else (18, -76), c=Z).tex(36, -76, f'{Ft:.2f} kN', 'west', Z).mom(-22, -70, 12, 200, 340, c=Z).tex(-36, -78, rf'${M:.0f}$ N\,m', 'east', Z)
def d_clip(i, c):
    r = c['rz']; Fu, Ft = r['Fup'], r['Ft']; e = clip(i)
    if i in ('CW', 'CB'):
        e.fle((11.3, 27), (11.3, 58)).tex(11.3, 60, rf'$F_{{up}}={Fu:.2f}$ kN', 'south').fle((-56, 10), (-26, 10)).tex(-58, 10, rf'$F_t={Ft:.2f}$ kN', 'east'); reac(e, Fu, Ft)
        p = E(4.2, -12, 100, i + 'p'); p.pol([(5.5, 22), (19, 0), (45, 0), (45, 71), (0, 71), (0, 22)], f='fill=black!7'); [p.linea(a, b, e='line width=2.2pt', c=R) for a, b in (((45, 0), (45, 71)), ((4, 71), (45, 71)), ((19, 0), (45, 0)), ((19, 0), (5.5, 22)))]
        p.cota((0, 71), (45, 71), '45', .35).cota((45, 0), (45, 71), '71', -.35)
        if i == 'CW': return fila(('Levantamiento de la cinta sobre el clip', dcl(e)), ('Base en planta: cordones (rojo)', dcl(p)), )
        return fila(('Levantamiento de la cinta sobre el clip', dcl(e)), ('El cordón corta el asiento en su espesor', corte_base(cajas(c, 'Demanda'), i)))
    if i == 'CA':
        M = GEO['MA']; P_ = [(40 + 2 * k, v / 1e3) for k, v in enumerate(M)]; s = cajas(c, 'Tensión'); e.fle((11.3, 27), (11.3, 58)).tex(11.3, 60, rf'$F_{{up}}={Fu:.2f}$ kN', 'south').mom(40, -6, 13, 110, 250, c=Z).fle((31, 4), (31, -20), c=Z).tex(29, -24, rf'$V$, $M={M[0] / 1e3:.1f}$ N\,m', 'north east', Z).fle((-44, 44), (-22, 44)).tex(-46, 44, rf'$F_t={Ft:.2f}$ kN', 'south', R)
        return fila(('Asiento en voladizo desde la cara del poste', dcl(e)), ('Momento en el asiento', re.sub(r'\n[^\n]*\{%.2f\};' % (M[0] / 1e3), '', diagramas([('$M$', r'N\,m', P_)], 5.0, i + 'dg', [(40, 'poste')]))), ('Tensión (MPa)', tension(s, -s, 0, i + 't', 3.2)))
    if i in ('CT', 'CM'):
        B = Fu * (87 - 11.3) / 23; Rr = B - Fu; p = E(6.0, -8, 116, i); p.rer(11.3, 0, 87, 10).fle((11.3, -24), (11.3, -1)).tex(11.3, -26, rf'$F_{{up}}={Fu:.2f}$ kN', 'north').fle((64, 34), (64, 11) , c=Z).tex(64, 36, f'bulón {B:.1f} kN', 'south', Z).fle((87, -24), (87, -1), c=Z).tex(87, -26, f'base {Rr:.1f} kN', 'north', Z).cota((11.3, 10), (64, 10), '52.7', .3).cota((64, 10), (87, 10), '23', .3, lado='b')
        d = diagramas([('$V$', 'kN', [(11.3, Fu), (64, Fu), (64, -Rr), (87, -Rr)]), ('$M$', r'N\,m', [(11.3, 0), (64, Fu * 52.7), (87, 0)])], 5.6, i + 'dg')
        if i == 'CM': return fila(('Tapa separada: el bulón trabaja con palanca', dcl(p)), ('Corte y momento en la tapa', d))
        s = cajas(c, 'Tensión'); return fila(('Tapa separada', dcl(p)), ('Corte y momento en la tapa', d), ('Tensión en el agujero (MPa)', tension(-s, s, 0, i + 't', 3.2)))
    if i == 'CL': e.fle((-56, 10), (-26, 10)).tex(-58, 10, rf'$F_t={Ft:.2f}$ kN', 'east'); reac(e, 0, Ft); return fila(('La punta del ala empuja la base del clip', dcl(e)))
    if i == 'CC': p = cajas(c, 'Presión'); e.fle((-56, 10), (-26, 10)).tex(-58, 10, rf'$F_t={Ft:.2f}$ kN', 'east').macizo([(35.5, 6.35), (42.5, 6.35), (42.5, 14), (35.5, 14)], R, .5).tex(78, 60, f'$p={p:.1f}$ MPa', 'south', R); reac(e, 0, Ft); return fila(('Contacto entre la punta del ala y la base', dcl(e)))
    s = cajas(c, 'Tensión'); e.fle((17, 58), (17, 27)).tex(17, 60, rf'$F_{{up}}={Fu:.2f}$ kN', 'south west').fle((-21, 60), (-21, 88), c=Z).tex(-24, 78, f'{Fu:.2f} kN', 'east', Z); return fila(('La tapa frena el ala cuando la cinta se levanta', dcl(e)), ('Tensión en el espesor del ala (MPa)', tension(s, -s, 0, i + 't', 3.4)))
def corte_base(q, i):
    p = E(4.6, -40, 40, i + 'c'); p.rer(-34, -12.7, 34, 0).rec(-34, 0, 0, 16, f='fill=black!12').filete(0, 0, 6, 1, 1).fle((3, 5), (3, 30)).tex(3, 32, f'$q={q:.1f}$ N/mm', 'south').raw(rf'\draw[{R},thick,densely dashed] {pt((6, 0))} -- {pt((6, -12.7))} {pt((0, 0))} -- {pt((0, -12.7))};'); return dcl(p)
# ---------------------------------------------------------------- fatiga
CAT = {'C': (4.4, 1 / 3, 6900., 69.), 'D': (2.2, 1 / 3, 6900., 48.), 'E': (1.1, 1 / 3, 6900., 31.), 'F': (1.5, .167, 690., 55.), 'C2': (4.4, 1 / 3, 6900., None), 'G': (.39, 1 / 3, 6900., 48.)}
def rango(a, b, n):
    """Tensión de servicio entre el mínimo y el máximo de la secuencia."""
    e = E(4.8, -2.0, 6.6, n + 'r'); m = max(abs(a), abs(b), .1); f = lambda v: 2.0 * v / m; c_, h = (f(a) + f(b)) / 2, (f(b) - f(a)) / 2
    e.fle((0, 0), (6.4, 0), c=N, e='thin').fle((0, min(f(a), 0) - .3), (0, max(f(b), 0) + .6), c=N, e='thin').tex(6.4, -.1 if b > 0 else .1, 'pasadas', 'north east' if b > 0 else 'south east').raw(rf'\draw[thick,{R}] plot[domain=0:6.0,samples=80] (\x,{{{c_:.3f}-{h:.3f}*cos(120*\x)}});')
    e.tex(-.1, f(b), f'{b:.1f}', 'east', R)
    if abs(f(b) - f(a)) > .35: e.tex(-.1, f(a), f'{a:.1f}', 'east', R)
    return e.out()
def d_fat(i, c):
    cat, n = 'C' if c['cat'] == 'C2' and i[:2] == 'FI' else c['cat'], c['n']; S, FS = num(c['dem'].split('~')[0]), num(c['cap'].split('~')[0]); C, x, k, th = CAT[cat]
    if th is None: k = FS / (C / n)**x; th = k * (C / 10**7.4)**x
    assert abs(max(k * (C / n)**x, th) - FS) < .012 * FS, (i, cat, max(k * (C / n)**x, th), FS)      # la curva dibujada es la del cálculo
    t = ' '.join(' '.join(p['q']) for p in c['pasos'] if p['t'].startswith('Rango de')); m = re.search(r'=\s*(-?[\d.]+)-\(?(-?[\d.]+)\)?', t)
    d = [(r'Curva de resistencia y punto verificado', sn(C, n, S, FS, th, cat, 5.6, x, k))]
    if m: d.insert(0, ('Tensión de servicio en cada pasada (MPa)', rango(float(m[2]), float(m[1]), i)))
    d.insert(0, ('Dónde empieza la fisura', donde(i))); return fila(*d)
def donde(i):
    p = lambda e, x, y: e.raw(rf'\fill[{R}] {pt((x, y))} circle ({.08 / e.k:.2f});')
    if i in ('CTf', 'CMf', 'CWf', 'CEf', 'CAf'): return dcl(p(clip(i, 5.0), *{'CTf': (54, 16), 'CMf': (64, 16), 'CWf': (90, 3), 'CEf': (40, -12.7), 'CAf': (66, 0)}[i]))
    if i in ('F6A', 'F6bC', 'F10A', 'F10bC', 'F5A', 'F5bC'):
        t = 12.7 if i.endswith('A') else 9.525; e = E(3.6, -46, 46, i); e.rer(0, 0, t, 50).rer(-40, -12.7, 40, 0, ang=135).filete(0, 0, 6, -1, 1).filete(t, 0, 6, 1, 1); return dcl(p(e, *((0, 6) if i[1] == '6' else (-6, 0) if i[1:3] == '10' else (-3, 3))))
    if i in ('F12', 'F12b'): e = E(3.6, -62, 62, i); e.rer(-40 - (10 if i == 'F12' else 10), 0, 50, 12.7).rec(-40, -50, 40, 0).linea((-33.65, -50), (-33.65, 0), e='thin').linea((33.65, -50), (33.65, 0), e='thin').zig((-46, -50), (46, -50)).filete(-40, 0, 6, -1, -1).filete(40, 0, 6, 1, -1); return dcl(p(e, 43, -3))
    if i == 'FB': e = placa(i, 4.6); return dcl(p(e, 60, 50))
    if i in ('F1', 'F2'): return dcl(p(base(i, a=4.6), 40, 65))
    if i == 'F3': return dcl(p(base(i, a=4.6), 0, 40))
    if i == 'F11': return dcl(p(base(i, a=4.6), 105, 0))
    if i in ('FGA', 'FGb'): return dcl(p(base(i, a=4.6), 100, 2))
    return dcl(p(base(i, a=4.6), 41, 60) if i[:2] in ('FH', 'FI') else base(i, a=4.6))
CH, GEO = {}, {}
MAPA = {'S11': d_chapa, 'G7': d_chapa, 'S12': d_s12, 'S9A': d_s9b, 'S9b': d_s9b, 'S9c': d_s9c, 'S9d': d_s9d, 'S9e': d_s9e, 'S9f': d_s9f, 'S9g': d_s9g, 'S10': d_s10, 'S3': d_s3, 'S4': d_s4, 'S5': d_s5, 'F9': d_s5, 'S6': d_s6, 'S7': d_s7, 'S8': d_s8, 'S8b': d_s8b, 'S8c': d_s8b,
        'K': d_barra, 'S15': d_s15, 'C': d_clip, 'F': d_fat}
def hacer(K, AI, ids):
    """K: verificaciones; AI: sus pasos de resistencia por AISC. ids: las que lleva la memoria."""
    global POSTES
    import lzma; POSTES = json.load(lzma.open(H / 'v28_postes.json.xz', 'rt')); GEO.update(json.loads((H / 'clip.json').read_text(encoding='utf-8'))['geo']); out = {}
    for i in ids: CH[i] = dict(K[i], pasos=K[i].get('pasos', []) + (AI.get(i) or {}).get('pasos', []))
    for i in ids:
        f = d_fat if CH[i].get('cat') else MAPA[max((k for k in MAPA if i.startswith(k)), key=len)]
        try: out[i] = f(i, CH[i])
        except Exception as x: raise RuntimeError(f'esquema {i}: {x!r}') from x
    for a in Q.AVISOS: print('rótulo a revisar:', *a)
    return out
