"""Dibujos de la memoria de barras. Solo dibuja: los valores entran ya calculados."""
from dibujos_u import E, R, Z, N, diagramas, kn


def esfuerzos(r, ancho=5.4):
    """N, My y Mz en las cinco secciones que informa el modelo, con la sección verificada."""
    f, L = r['f5'], r['Lb']; x = [i * L / (len(f) - 1) for i in range(len(f))]
    c = [(s, u, [(x[0], 0)] + [(a, q[k]) for a, q in zip(x, f)] + [(x[-1], 0)]) for s, u, k in (('N', 'kN', 0), ('M_y', 'kN·m', 4), ('M_z', 'kN·m', 5)) if max(abs(q[k]) for q in f) > .005]
    return diagramas(c, ancho, 'esfuerzos ' + r['barra'], [(x[r['est'] - 1], f"sec. {r['est']}")], todos=False)


def pandeo(Fn, P, ancho=6.2):
    """Curva de pandeo E3 (Fy = 220 MPa) con las barras comprimidas verificadas. P: [(número, Lc/r, N/A)]."""
    e = E(ancho, -.75, 5.2, 'pandeo'); X = lambda v: v / 200 * 5; Y = lambda v: v / 220 * 3
    e.fle((0, 0), (5.2, 0), c=N, e='thin').fle((0, 0), (0, 3.5), c=N, e='thin')
    e.linea(*[(X(v), Y(Fn(v))) for v in range(0, 201, 5)])
    for v in (50, 100, 150, 200): e.linea((X(v), 0), (X(v), -.06), e='thin').tex(X(v), -.09, str(v), 'north')
    for v in (100, 200): e.linea((-.06, Y(v)), (0, Y(v)), e='thin').tex(-.09, Y(v), str(v), 'east')
    e.tex(5.2, -.5, '$L_c/r$', 'north east').tex(.08, 3.5, '$F_n$, $N/(\\phi A)$ (MPa)', 'north west')
    return _puntos(e, [(n, X(a), Y(b)) for n, a, b in P]).out()


def _puntos(e, P):
    """Puntos numerados; el rótulo va al lado libre más cercano."""
    o = [(.12, .0, 'west'), (-.12, 0, 'east'), (0, .12, 'south'), (0, -.12, 'north'), (.12, .16, 'south west'), (-.12, -.16, 'north east')]; T = [(x, y) for _, x, y in P]
    for n, x, y in P:
        e.raw(rf'\fill[{R}] ({x:.2f},{y:.2f}) circle (0.05);')
        if n == '': continue
        v_ = [q for q in o if (x > .4 or q[0] >= 0) and (y > .4 or q[1] >= 0)]      # cerca de un eje, el rótulo va del lado libre
        a = max(v_, key=lambda q: min([((x + q[0] * 1.8 - u) ** 2 + (y + q[1] * 1.8 - v) ** 2) ** .5 for u, v in T if (u, v) != (x, y)] + [9]))
        T.append((x + a[0] * 1.8, y + a[1] * 1.8)); e.tex(x + a[0], y + a[1], str(n), a[2], R)
    return e


def interaccion(P, ancho=6.2):
    """Frontera H1-1 y puntos de las barras. P: [(número, suma de Mr/Mc, Pr/Pc)]."""
    e = E(ancho, -.75, 4.4, 'interaccion'); k = 3.8
    e.fle((0, 0), (4.4, 0), c=N, e='thin').fle((0, 0), (0, 4.3), c=N, e='thin').linea((k, 0), (.9 * k, .2 * k), (0, k))
    for v in (.5, 1): e.linea((v * k, 0), (v * k, -.06), e='thin').tex(v * k, -.09, f'{v}', 'north').linea((-.06, v * k), (0, v * k), e='thin').tex(-.09, v * k, f'{v}', 'east')
    e.tex(4.4, -.5, r'$M_{ry}/M_{cy}+M_{rz}/M_{cz}$', 'north east').tex(.08, 4.3, '$P_r/P_c$', 'north west').tex(2.35, 2.0, '$U=1$', 'south west')
    return _puntos(e, [(n, a * k, b * k) for n, a, b in P]).out()


def esquinas(sec, f, ancho=5.0):
    """Tensión normal en las cuatro esquinas: axil más flexión en los dos planos. Compresión positiva."""
    n, my, mz = f[0] * 1e3 / sec['A'], abs(f[4]) * 1e6 / sec['Sy'], abs(f[5]) * 1e6 / sec['Sz']; b = 60; e = E(ancho, -125, 125, 'esquinas ' + sec.get('tipo', 'tubo'))
    if sec.get('tipo') == 'HEB': e.pol([(-b, 60), (b, 60), (b, 49), (3.25, 49), (3.25, -49), (b, -49), (b, -60), (-b, -60), (-b, -49), (-3.25, -49), (-3.25, 49), (-b, 49)], f='fill=black!12')
    else: e.rec(-b, -b, b, b, f='fill=black!12').rec(-b + 6, -b + 6, b - 6, b - 6, f='fill=white')
    e.eje((-82, 0), (82, 0)).eje((0, -82), (0, 82)).tex(84, 0, '$z$', 'west').tex(0, 84, '$y$', 'south')
    s = 1 if n >= 0 else -1; q = [(sx, sy, n + s * (sx * my + sy * mz)) for sx in (1, -1) for sy in (1, -1)]; m = max(q, key=lambda v: abs(v[2]))
    for sx, sy, v in q:
        c = R if (sx, sy, v) == m else N; e.cir(sx * b, sy * b, 2.5, f=f'fill={c}', c=c)
        e.tex(sx * (b + 6), sy * (b + 5), f'${v:.0f}$', ('south' if sy > 0 else 'north') + (' west' if sx > 0 else ' east'), c)
    return '% esq:tensiones\n' + e.out()


def rueda(Q, ancho=5.4):
    """Extremo del riel HEB 120 visto de costado, con la fuerza de la rueda en el borde (l_b = 0)."""
    e = E(ancho, -30, 190, 'rueda'); k = 23; o = .05 / e.k
    for y in (0, -11, -109, -120): e.linea((0, y), (160, y), e='thick' if y in (0, -120) else 'thin')
    e.linea((0, 0), (0, -120)).zig((160, -120), (160, 0)).fle((0, .8 / e.k), (0, o)).tex(.12 / e.k, .55 / e.k, f'$R={Q:.1f}$ kN', 'west', R)
    e.linea((0, 0), (2.5 * k, -k), e='thin,dashed').linea((0, -k), (2.5 * k, -k), e='very thick', c=R).tex(2.5 * k + .1 / e.k, -k - .02 / e.k, r'$2.5\,k+l_b$', 'north west', R)
    return e.cota((160, 0), (160, -120), '120', -.5).out()


def alabeo(sig, sw, ancho=5.2):
    """Un ala del riel vista de arriba: tensión de alabeo, lineal en el ancho, sumada a la uniforme del punto más exigido."""
    e = E(ancho, -100, 130, 'alabeo'); h = 45 / max(sig + sw, 1); e.rec(-60, -9, 60, 0, f='fill=black!12').eje((0, -20), (0, 60))
    e.pol([(-60, 4), (60, 4), (60, 4 + h * (sig + sw)), (-60, 4 + h * (sig + sw))], e='thin', f=f'fill={R}!12', c=R)
    e.linea((-60, 4 + h * sig), (60, 4 + h * sig), e='thin,dashed', c=Z)
    e.tex(64, 4 + h * (sig + sw), rf'$\sigma+\sigma_w={sig + sw:.1f}$', 'west', R).tex(64, 4 + h * sig * .5, rf'$\sigma={sig:.1f}$', 'west', Z).tex(0, -14, 'ala, $b_f=120$ mm', 'north')
    return '% esq:tensiones\n' + e.out()


def cuerpo_libre(q, ancho=8.6):
    """Tramo del riel aislado entre nudos: fuerzas de extremo que informa el modelo, nudo intermedio y rueda. q: ver equilibrio() en memoria.py."""
    L = q['L']; e = E(ancho, -.42 * L, 1.42 * L, 'cuerpo libre riel'); u = 1 / e.k; h = .13 * u; o = .04 * u; e.rec(0, -h, L, h, f='fill=black!8')
    e.fle((-1.1 * u, 0), (-.08 * u, 0)).tex(-1.15 * u, 0, f"${q['N1']:.1f}$ kN", 'east', R).fle((L + 1.1 * u, 0), (L + .08 * u, 0)).tex(L + 1.15 * u, 0, f"${q['N5']:.1f}$ kN", 'west', R)
    for x, F, an, s in ((0, q['F1'], 'north east', -1), (L, q['F5'], 'north west', 1), (q['xn'], q['R'], 'north east', -1)):
        a, b = (x, -.95 * u), (x, -h - o); e.fle(*((a, b) if F > 0 else (b, a))).tex(x + s * .08 * u, -.6 * u, f'${abs(F):.1f}$ kN', an, R)
    e.fle((q['xw'], 1.0 * u), (q['xw'], h + o)).tex(q['xw'] - .08 * u, .8 * u, f"$P={q['P']:.1f}$ kN", 'east', R)
    e.mom(q['xn'], 0, .3 * u, *((50, 130) if q['Mn'] > 0 else (130, 50))).tex(q['xn'], .36 * u, f"${abs(q['Mn']):.2f}$ kN·m", 'south', R)
    for x, M, s in ((0, q['M1'], -1), (L, -q['M5'], 1)):      # M > 0: antihorario
        e.tex(x + s * .12 * u, .36 * u, f'${abs(M):.2f}$ kN·m', 'south ' + ('east' if s < 0 else 'west'), R)
        a = (-60, 60) if s > 0 else (120, 240); e.mom(x, 0, .34 * u, *(a if M > 0 else a[::-1]))
    e.cota((0, -h), (q['xn'], -h), f"{q['xn']:.0f}", -1.25).cota((q['xn'], -h), (q['xw'], -h), f"{q['xw'] - q['xn']:.0f}", -1.25).cota((q['xw'], -h), (L, -h), f"{L - q['xw']:.0f}", -1.25)
    for i in range(9): e.fle((L * (i + .5) / 9, h + .26 * u), (L * (i + .5) / 9, h + .03 * u), c=Z, e='very thin')
    e.linea((0, h + .26 * u), (L, h + .26 * u), e='very thin', c=Z).tex(L * .2, h + .28 * u, f"$w={q['w']:.2f}$ kN/m", 'south', Z)
    return '% esq:dcl\n' + e.out()
