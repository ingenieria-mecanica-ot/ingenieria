"""Esquemas comunes de las memorias de cálculo (TikZ). Dibujo de línea: contornos negros, lo cortado rayado, cortes en zigzag, ejes de trazo y punto.
Rojo: la magnitud del paso o la fuerza de afuera. Azul: reacción o esfuerzo interno, siempre en una cara cortada.
Cada rótulo guarda su caja: avisos() lista los que pisan otro rótulo, una flecha o una cota."""
import math, re
R, Z, N = 'bad', 'blue!75!black', 'black'
AVISOS = []
FIGS = []                                    # (nombre, código) de cada dibujo hecho, para el control por imagen
def pt(p): return f'({p[0]:.2f},{p[1]:.2f})'
def largo(s):
    """Ancho aproximado de un rótulo, en cm (letra de 7 pt)."""
    s = re.sub(r'\\(tfrac|frac)\{([^{}]*)\}\{([^{}]*)\}', lambda m: max(m[2], m[3], key=len), s); s = re.sub(r'\\(mathrm|text|textit|textbf)', '', s); s = re.sub(r'\\[,;]', '', s); s = re.sub(r'\\[a-zA-Z]+ ?', 'x', s); s = re.sub(r'[_^](\{[^{}]*\}|.)', lambda m: m[0].strip('_^{}')[::2], s)
    return .125 * len(re.sub(r'[${}\\]', '', s))
class E:
    def __init__(s, ancho, x0, x1, nombre=''): s.k = ancho / (x1 - x0); s.c = []; s.r = []; s.l = []; s.n = nombre
    def raw(s, x): s.c.append(x); return s
    def seg(s, P, tipo): s.l += [(P[i], P[i + 1], tipo) for i in range(len(P) - 1)]
    def linea(s, *P, e='thick', c=N): s.c.append(rf'\draw[{e},{c}] ' + ' -- '.join(map(pt, P)) + ';'); s.seg(P, 'l'); return s
    def pol(s, P, e='thick', f='', c=N): s.c.append(rf'\draw[{e},{c}{"," + f if f else ""}] ' + ' -- '.join(map(pt, P)) + ' -- cycle;'); s.seg(list(P) + [P[0]], 'l'); return s
    def ray(s, P, ang=45, paso=3.2, e='thick', c='black!60'):
        """Pieza cortada: contorno y rayado."""
        s.c.append(rf'\path[pattern={{Lines[angle={ang},distance={paso}pt,line width=0.3pt]}},pattern color={c}] ' + ' -- '.join(map(pt, P)) + ' -- cycle;')
        return s.pol(P, e) if e else s
    def rec(s, x0, y0, x1, y1, **k): return s.pol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)
    def rer(s, x0, y0, x1, y1, **k): return s.ray([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)
    def macizo(s, P, c=R, o=.25): s.c.append(rf'\fill[{c},opacity={o}] ' + ' -- '.join(map(pt, P)) + ' -- cycle;'); return s
    def cir(s, x, y, r, e='thick', f='', c=N): s.c.append(rf'\draw[{e},{c}{"," + f if f else ""}] {pt((x, y))} circle ({r:.2f});'); return s
    def arc(s, x, y, r, a, b, e='thick', c=N): s.c.append(rf'\draw[{e},{c}] {pt((x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))))} arc ({a}:{b}:{r:.2f});'); return s
    def eje(s, a, b): s.c.append(rf'\draw[very thin,black!65,dash pattern=on 6pt off 1.5pt on 1pt off 1.5pt] {pt(a)} -- {pt(b)};'); return s
    def zig(s, a, b, am=None):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); am = am or .09 / s.k; m = (-dy / L * am, dx / L * am); q = lambda t, g: (a[0] + dx * t + m[0] * g, a[1] + dy * t + m[1] * g)
        s.c.append(r'\draw[thin] ' + ' -- '.join(pt(p) for p in (a, q(.42, 0), q(.47, 1), q(.53, -1), q(.58, 0), b)) + ';'); return s
    def tex(s, x, y, t, a='center', c=N, f=False, w=None, libre=False):
        """Rótulo en (x, y); a: ancla de TikZ. libre: no se controla (rótulo dentro de una pieza rayada, con fondo blanco)."""
        s.c.append(rf'\node[anchor={a},{c},inner sep=1.2pt{",fill=white" if f else ""}{f",text width={w}cm,align=center" if w else ""},rotulo] at {pt((x, y))} {{{t}}};')
        L = w or max(largo(q) for q in t.split(r'\\')); h = .25 * (math.ceil(largo(t) / w) if w else 1); X, Y = x * s.k, y * s.k
        X -= L / 2 + (L / 2 if 'east' in a else -L / 2 if 'west' in a else 0); Y -= h / 2 + (h / 2 if 'north' in a else -h / 2 if 'south' in a else 0)
        s.r.append((X, Y, X + L, Y + h, t, libre)); return s
    def fle(s, a, b, t='', c=R, a_=None, e='thick'):
        """Flecha de a hacia b, con el rótulo en la cola."""
        s.c.append(rf'\draw[{e},{c},-{{Stealth[length=4.5pt,width=3.5pt]}}] {pt(a)} -- {pt(b)};'); s.seg([a, b], 'f')
        if t:
            dx, dy = a[0] - b[0], a[1] - b[1]; g = .05 / s.k; L = math.hypot(dx, dy)
            s.tex(a[0] + dx / L * g, a[1] + dy / L * g, t, a_ or (('west' if dx > 0 else 'east') if abs(dx) > abs(dy) else ('south' if dy > 0 else 'north')), c)
        return s
    def mom(s, x, y, r, a, b, t='', c=R, a_=None, en=.5):
        """Momento: arco con flecha de a hasta b (grados); rótulo a la fracción en."""
        s.c.append(rf'\draw[thick,{c},-{{Stealth[length=4.5pt,width=3.5pt]}}] {pt((x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))))} arc ({a}:{b}:{r:.2f});')
        if t:
            w = math.radians(a + (b - a) * en); g = r + .07 / s.k; q = math.degrees(w) % 360
            s.tex(x + g * math.cos(w), y + g * math.sin(w), t, a_ or ('west' if q < 45 or q > 315 else 'south' if q < 135 else 'east' if q < 225 else 'north'), c)
        return s
    def cota(s, a, b, t, off, c=N, lado=None, d=None):
        """Cota paralela a a-b, corrida off (en cm de papel) a la izquierda de a->b. Si no entra, el texto va afuera (lado: 'a' o 'b')."""
        if d: L0 = math.hypot(*d); ex = (d[0] / L0, d[1] / L0)      # d: dirección de la cota, si no es la de a-b
        else: L0 = math.hypot(b[0] - a[0], b[1] - a[1]); ex = ((b[0] - a[0]) / L0, (b[1] - a[1]) / L0)
        m = (-ex[1], ex[0]); o = off / s.k; pr = lambda p: (p[0] - a[0]) * m[0] + (p[1] - a[1]) * m[1]
        A, B = [(p[0] + m[0] * (o - pr(p)), p[1] + m[1] * (o - pr(p))) for p in (a, b)]; g = .05 / s.k * (1 if off > 0 else -1)
        s.c.append(rf'\draw[very thin,{c}!65] {pt((a[0] + m[0] * g, a[1] + m[1] * g))} -- {pt((A[0] + m[0] * g, A[1] + m[1] * g))} {pt((b[0] + m[0] * g, b[1] + m[1] * g))} -- {pt((B[0] + m[0] * g, B[1] + m[1] * g))};')
        L = math.hypot(B[0] - A[0], B[1] - A[1]) * s.k; ver = abs(ex[1]) > .7; ch = L < (.38 if not lado else 99); q = .22 / s.k; col = f'thin,{c}'
        if ch: s.c.append(rf'\draw[{col},-{{Stealth[length=3.2pt,width=2.4pt]}}] {pt((A[0] - ex[0] * q, A[1] - ex[1] * q))} -- {pt(A)}; \draw[{col},-{{Stealth[length=3.2pt,width=2.4pt]}}] {pt((B[0] + ex[0] * q, B[1] + ex[1] * q))} -- {pt(B)};')
        else: s.c.append(rf'\draw[{col},{{Stealth[length=3.2pt,width=2.4pt]}}-{{Stealth[length=3.2pt,width=2.4pt]}}] {pt(A)} -- {pt(B)};')
        s.seg([A, B], 'c'); sg = 1 if off > 0 else -1; h = .03 / s.k
        if lado in ('a', 'b'):
            p, w = (A, -1) if lado == 'a' else (B, 1); p = (p[0] + ex[0] * w * (q + h), p[1] + ex[1] * w * (q + h)); dx, dy = ex[0] * w, ex[1] * w
            return s.tex(*p, t, ('west' if dx > 0 else 'east') if abs(dx) > .7 else ('south' if dy > 0 else 'north'), c)
        if not ver and abs(off) >= .4: sg = 1 if m[1] > 0 else -1                                            # el valor va sobre la línea de cota
        M = ((A[0] + B[0]) / 2 + m[0] * h * sg, (A[1] + B[1]) / 2 + m[1] * h * sg); mx, my = m[0] * sg, m[1] * sg
        return s.tex(*M, t, ('west' if mx > 0 else 'east') if abs(mx) > .7 else ('south' if my > 0 else 'north'), c)
    def ref(s, a, b, t, an=None, c=N):
        """Línea de referencia desde el punto a de la pieza hasta el rótulo en b."""
        s.c.append(rf'\draw[very thin,{c}] {pt(a)} -- {pt(b)}; \fill[{c}] {pt(a)} circle ({.025 / s.k:.2f});'); g = .04 / s.k * (1 if b[0] >= a[0] else -1)
        return s.tex(b[0] + g, b[1], t, an or ('west' if b[0] >= a[0] else 'east'), c)
    def filete(s, x, y, z, qx, qy):
        """Filete en el rincón (x, y), cateto z, hacia el cuadrante (qx, qy)."""
        s.c.append(rf'\filldraw[thin,fill=black!75] {pt((x, y))} -- {pt((x + qx * z, y))} -- {pt((x, y + qy * z))} -- cycle;'); return s
    def iso(s, a, b, t, der=True):
        """Símbolo ISO 2553 de filete: flecha a la junta a, línea de referencia desde b, cateto t."""
        w = .95 / s.k * (1 if der else -1); s.c.append(rf'\draw[very thin,-{{Stealth[length=3pt,width=2.2pt]}}] {pt((b[0] + w, b[1]))} -- {pt(b)} -- {pt(a)};'); xc = b[0] + w * .62; q = .16 / s.k
        s.c.append(rf'\draw[thin] {pt((xc, b[1]))} -- {pt((xc, b[1] - q))} -- {pt((xc + q, b[1]))};'); s.seg([b, a], 'c')
        return s.tex(xc - .03 / s.k, b[1] - .02 / s.k, t, 'north east')
    def out(s):
        for i, a in enumerate(s.r):
            for b in s.r[i + 1:]:
                if min(a[2], b[2]) - max(a[0], b[0]) > .03 and min(a[3], b[3]) - max(a[1], b[1]) > .04: AVISOS.append((s.n, a[4], 'pisa', b[4]))
            if a[5]: continue
            for p, q, tp in s.l:
                for j in range(41):
                    x, y = [(p[g] + (q[g] - p[g]) * j / 40) * s.k for g in (0, 1)]
                    if a[0] + .05 < x < a[2] - .05 and a[1] + .05 < y < a[3] - .05: AVISOS.append((s.n, a[4], 'sobre', {'l': 'contorno', 'f': 'flecha', 'c': 'cota'}[tp])); break
        o = rf'\begin{{tikzpicture}}[x={s.k:.5f}cm,y={s.k:.5f}cm,font=\scriptsize]' + '\n' + '\n'.join(s.c) + '\n' + r'\end{tikzpicture}'; FIGS.append((s.n, o)); return o
# ---- dibujos que se repiten
def mohr(sx, txy, sy=0., ancho=5.0, n='mohr'):
    """Círculo de Mohr del punto con tensiones sx, sy, txy (MPa), con las dos principales y el corte máximo en el plano."""
    c, r, _ = principales(sx, txy, sy); x0, x1 = min(c - r, 0) - .85 * r, max(c + r, 0) + .95 * r; e = E(ancho, x0, x1, n); d = .045 / e.k
    e.fle((x0, 0), (x1, 0), c=N, e='thin').tex(x1, -.05 * r, r'$\sigma$', 'north east').fle((0, -1.15 * r), (0, 1.3 * r), c=N, e='thin').tex(.04 * r, 1.3 * r, r'$\tau$', 'north west')
    e.cir(c, 0, r).linea((sx, txy), (sy, -txy), e='thin').raw(rf'\fill[{R}] {pt((sx, txy))} circle ({d:.2f}) {pt((sy, -txy))} circle ({d:.2f});')
    corte = abs(sx) < .15 * r and txy > 0          # el punto queda bajo el rótulo del eje tau: se corre al costado del círculo
    e.tex(sx + (.72 if corte else .05) * r, txy * .75 if corte else txy + (.05 if abs(txy) > .3 * r else .6) * r, f'({sx:.0f}, {txy:.0f})', 'south west', R)
    e.raw(rf'\fill {pt((c + r, 0))} circle ({d:.2f}) {pt((c - r, 0))} circle ({d:.2f});').tex(c + r + .04 * r, .03 * r, rf'$\sigma_1={c + r:.0f}$', 'south west').tex(c - r - .04 * r, .03 * r, rf'$\sigma_2={round(c - r) + 0:.0f}$', 'south east')
    e.linea((c, 0), (c, -r), e='very thin').tex(c, -r - .04 * r, rf'$\tau_{{max}}={r:.0f}$', 'north' if abs(c) > .75 * r or abs(c) < .05 * r else 'north west' if c > 0 else 'north east'); return '% esq:mohr\n' + e.out()
def principales(sx, txy, sy=0.):
    """Centro, radio y ángulo (grados) de la dirección principal. Shigley 11.ª ed. SI, ec. 3-10, 3-13 y 3-14."""
    return (sx + sy) / 2, math.hypot((sx - sy) / 2, txy), math.degrees(math.atan2(2 * txy, sx - sy)) / 2
def elemento(sx, txy, sy=0., ancho=3.2, n='elemento'):
    """Cubito del punto con sus tensiones. Rojo: tensiones en las caras."""
    e = E(ancho, -2.6, 2.6, n); e.rec(-1, -1, 1, 1)
    for g in (1, -1):
        if sx: a, b = ((g * 1.1, 0), (g * 1.9, 0)); e.fle(*((a, b) if sx > 0 else (b, a)))
        if sy: a, b = ((0, g * 1.1), (0, g * 1.9)); e.fle(*((a, b) if sy > 0 else (b, a)))
        if txy: q = g * (1 if txy > 0 else -1); e.fle((g * 1.12, -.8 * q), (g * 1.12, .8 * q), c=Z).fle((-.8 * q, g * 1.12), (.8 * q, g * 1.12), c=Z)
    if sx: e.tex(1.95, .12, f'{abs(sx):.0f}', 'south', R)
    if sy: e.tex(.12, 1.95, f'{abs(sy):.0f}', 'west', R)
    if txy: e.tex(-1.2, 1.2, rf'$\tau={abs(txy):.0f}$', 'south east', Z)
    return '% esq:tensiones\n' + e.out()
def diagramas(curvas, ancho=11., n='diagramas', marcas=(), viga=None, todos=True):
    """Diagramas apilados de esfuerzos internos, alineados bajo el esquema de la pieza. curvas: [(símbolo, unidad, [(x, valor), ...])], x en la misma
    unidad; un salto son dos puntos con igual x. marcas: [(x, rótulo)] secciones que se verifican.
    viga: dict(apoyo='izq'|'der'|None, cargas=[(x, rótulo, +1 hacia arriba | -1 hacia abajo[, 'izq': rótulo a la izquierda])], nombre) dibuja arriba la pieza con sus cargas.
    Los valores salen del cuerpo libre o del modelo estructural; acá no se calcula nada."""
    xs = [x for _, _, P in curvas for x, _ in P]; a, b = min(xs), max(xs); L = b - a; e = E(ancho, a - .34 * L, b + .22 * L, n); u = 1 / e.k; H = .8 * u; y = 0
    if viga:
        h = .16 * u; e.rec(a, -h / 2, b, h / 2)
        if viga.get('apoyo'):
            x = a if viga['apoyo'] == 'izq' else b; g = -1 if viga['apoyo'] == 'izq' else 1
            e.linea((x, -.45 * u), (x, .45 * u)).raw(rf'\path[pattern={{Lines[angle=45,distance=3pt,line width=0.3pt]}},pattern color=black!60] {pt((x, -.45 * u))} rectangle {pt((x + g * .16 * u, .45 * u))};')
        for x, tx, sg, *iz in viga.get('cargas', ()):
            p0, p1 = ((x, h / 2 + .62 * u), (x, h / 2 + .03 * u)) if sg < 0 else ((x, -h / 2 - .62 * u), (x, -h / 2 - .03 * u)); e.fle(p0, p1)
            e.tex(x + (-.05 if iz else .05) * u, p0[1], tx, ('south' if sg < 0 else 'north') + (' east' if iz else ' west'), R)
        if viga.get('nombre'): e.tex(a - .2 * u if viga.get('apoyo') == 'izq' else a - .05 * u, 0, viga['nombre'], 'east')
        y = -.75 * u
    y0 = y
    for nom, un, P in curvas:
        m = max(abs(v) for _, v in P) or 1; up = max(max(v for _, v in P), 0) / m * H; dn = min(min(v for _, v in P), 0) / m * H
        y -= up + .5 * u; q = [(x, y + v / m * H) for x, v in P]
        e.macizo([(P[0][0], y)] + q + [(P[-1][0], y)], Z, .14).linea(*q, c=Z).linea((a, y), (b, y), e='semithick')
        e.linea((P[0][0], y), q[0], e='thin', c=Z).linea((P[-1][0], y), q[-1], e='thin', c=Z)                 # cierre vertical en los extremos
        e.tex(a - .1 * u, y + (up + dn) / 2, f'${nom}$ ({un})', 'east').tex(b + .05 * u, y, '0', 'west', 'black!60')
        vis = []; rot = P if todos and len(P) <= 8 else [P[0], P[-1], max(P, key=lambda p: abs(p[1]))]          # curva con muchos puntos, o todos=False: extremos y máximo
        for x, v in sorted(rot, key=lambda p: -abs(p[1])):
            if abs(v) > .12 * m and all(abs(v - w) > .02 * m and (abs(x - z) * e.k > 1.1 or v * w < 0) for z, w in vis):
                vis.append((x, v)); d = 2 if abs(v) < 10 else 1 if abs(v) < 100 else 0
                medio = x not in (a, b) and any(abs(x - z) < 1e-9 for z, _ in marcas)          # la línea de la sección marcada no cruza el rótulo
                op = x in (a, b) and .12 * m < abs(v) < .5 * m; s = (v > 0) != op          # valor chico en el extremo: del otro lado del eje, para no pisar la curva
                izq = x == a and any(0 < (z - a) * e.k < 1 for z, _ in marcas)          # sección marcada pegada al extremo: el rótulo va del otro lado
                e.tex(x + (-.04 * u if izq else .04 * u if x == a or medio else -.04 * u if x == b else 0), y + (0 if op else v / m * H) + (.04 if s else -.04) * u, f'${v:.{d}f}$', ('south' if s else 'north') + (' east' if izq else ' west' if x == a or medio else ' east' if x == b else ''), R if abs(v) == m else N)
        y += dn - .3 * u
    for x, tx in marcas: e.raw(rf'\draw[very thin,densely dotted] {pt((x, y0 + .2 * u))} -- {pt((x, y))};').tex(x, y - .03 * u, tx, 'north')
    return '% esq:diagramas\n' + e.out()
def hertz(F, l, d1, d2=math.inf, E1=207e3, E2=207e3, nu=.3):
    """Contacto de dos cilindros paralelos (N, mm, MPa): semiancho b y presión máxima. d2 infinito: plano; negativo: cara interior. Shigley 11.ª ed. SI, ec. 3-73 y 3-74."""
    b = math.sqrt(2 * F / (math.pi * l) * (1 - nu**2) * (1 / E1 + 1 / E2) / (1 / d1 + 1 / d2)); return b, 2 * F / (math.pi * b * l)
def hertz_z(u, nu=.3):
    """sx, sy, sz y tmax a la profundidad u = z/b, sobre la presión máxima. Shigley 11.ª ed. SI, ec. 3-75 a 3-77."""
    w = math.sqrt(1 + u * u); s = (-2 * nu * (w - u), -((1 + 2 * u * u) / w - 2 * u), -1 / w); return *s, (max(s) - min(s)) / 2
def contacto(b, p, ancho=9., nu=.3, n='contacto'):
    """Presión en la franja de contacto (izquierda) y tensiones hacia adentro sobre el eje (derecha). b en mm, p en MPa."""
    e = E(ancho, -1.9, 6.4, n); e.linea((-1.7, 0), (1.7, 0)); q = [(math.cos(math.radians(a)), 1.3 * math.sin(math.radians(a))) for a in range(0, 181, 6)]; e.macizo(q, R, .15).linea(*q, c=R)
    for i in (-.6, -.3, 0, .3, .6): e.fle((i, 1.3 * math.sqrt(1 - i * i)), (i, .03), e='thin')
    e.tex(0, 1.36, rf'$p_{{max}}={p:.0f}$ MPa', 'south', R).cota((-1, 0), (1, 0), rf'$2b={2 * b:.2f}$ mm', -.35 if ancho < 7 else -.45)
    X = 3.0; Y = -.9; g = lambda u, v: (X + u, Y + 2.6 * v); e.fle(g(0, 0), g(3.3, 0), c=N, e='thin').fle(g(0, 0), g(0, 1.15), c=N, e='thin').tex(X + 3.3, Y - .08, '$z/b$', 'north east').tex(X - .06, Y + 2.6 * 1.12, r'$\sigma/p_{max}$', 'east')
    U = [i * .05 for i in range(61)]
    for k, c, t, yy in ((2, N, r'$|\sigma_z|$', .0), (1, 'black!55', r'$|\sigma_y|$', 0), (0, 'black!55', r'$|\sigma_x|$', 0), (3, R, r'$\tau_{max}$', 0)):
        e.linea(*[g(u, abs(hertz_z(u, nu)[k])) for u in U], c=c, e='thick' if k in (2, 3) else 'thin')
    e.tex(*g(1.0, .74), r'$|\sigma_z|$', 'south west').tex(*g(.3, .56), r'$|\sigma_y|$', 'south west', 'black!55', libre=True).tex(*g(2.5, .02), r'$|\sigma_x|$', 'south west', 'black!55', libre=True)
    e.raw(rf'\draw[very thin,dashed,{R}] {pt(g(.786, 0))} -- {pt(g(.786, .3))} -- {pt(g(0, .3))};').tex(*g(.786, -.03), '0.786', 'north', R).tex(X - .06, g(0, .3)[1], '0.30', 'east', R).tex(*g(2.1, .25), r'$\tau_{max}$', 'south west', R)
    return '% esq:contacto\n' + e.out()
def sn(C, n, S, FSR, FTH, cat, ancho=5.0, exp=1 / 3, k=6900., extra=()):
    """Curva S-N de AISC 360-22, apéndice 3, con el punto verificado. Escala log-log."""
    lx = lambda v: math.log10(v) - 4.7; F = lambda q: max(k * (C / q)**exp, FTH); ymin = math.log10(min(max(S, FTH / 6), F(10**7.35)) * .6); Sd = max(S, 10**ymin * 1.05)      # un rango muy chico se dibuja al pie, con su valor
    ly = lambda v: (math.log10(v) - ymin) * 1.55; top = ly(F(10**4.9) * 1.25); e = E(ancho, -.75, 2.9, 'sn-' + cat)
    e.linea((0, top + .2), (0, 0), (2.75, 0), e='thin'); q = [10**(4.9 + i * .05) for i in range(50)]; q = [v for v in q if lx(v) <= 2.65]; e.linea(*[(lx(v), ly(F(v))) for v in q])
    for v, t in ((1e5, r'$10^5$'), (1e6, r'$10^6$'), (1e7, r'$10^7$')): e.linea((lx(v), 0), (lx(v), -.05), e='thin').tex(lx(v), -.07, t, 'north')
    e.tex(2.75, -.32, 'ciclos', 'north east').tex(.06, top + .2, r'$S$ (MPa)', 'north west')
    e.tex(2.75, top + .2, f'categoría {cat}', 'north east')
    x = lx(n); e.raw(rf'\draw[very thin,dashed] {pt((x, 0))} -- {pt((x, ly(F(n))))} -- {pt((0, ly(F(n))))};').raw(rf'\draw[very thin,dashed,{R}] {pt((0, ly(Sd)))} -- {pt((x, ly(Sd)))}; \fill[{R}] {pt((x, ly(Sd)))} circle (.045);')
    jun = abs(ly(F(n)) - ly(Sd)) < .28; ar = ly(Sd) > ly(F(n))                    # dos valores casi iguales: un rótulo arriba y otro abajo
    e.tex(-.05, ly(F(n)), f'{FSR:.0f}', ('north east' if ar else 'south east') if jun else 'east').tex(-.05, ly(Sd), f'{S:.0f}', ('south east' if ar else 'north east') if jun else 'east', R); return '% esq:fatiga\n' + e.out()
def ciclo(s, t, ancho=4.6, inv=True):
    """Tensión en una vuelta: se invierte (inv) o va de 0 al máximo."""
    e = E(ancho, -1.6, 7.2, 'ciclo'); f = (lambda x: 1.3 * math.sin(x)) if inv else (lambda x: .9 * (1 - math.cos(x))); e.fle((0, 0), (7, 0), c=N, e='thin').fle((0, -1.7 if inv else -.3), (0, 2.3), c=N, e='thin').tex(6.9, -.12, 'giro' if inv else 'tiempo', 'north east').tex(.15, 2.3, r'$\sigma$', 'north west')
    e.raw(rf'\draw[thick] plot[domain=0:6.6,samples=60] (\x,{{{"1.3*sin(deg(\\x))" if inv else "0.9*(1-cos(deg(\\x)))"}}});')
    e.raw(rf'\draw[very thin,dashed] (0,{1.3 if inv else 1.8}) -- (6.6,{1.3 if inv else 1.8});' + (r'\draw[very thin,dashed] (0,-1.3) -- (6.6,-1.3);' if inv else '')); y1, y0 = (1.3, -1.3) if inv else (1.8, 0)
    e.tex(-.1, y1, s, 'east', R)
    if inv: e.tex(-.1, y0, t, 'east', R)
    return e.out()
# ---- paso con esquema: si la ecuación no entra al lado del dibujo, va debajo, a todo el ancho
MACRO = r"""\usetikzlibrary{patterns.meta}
\tikzset{rotulo/.style={}}
\newsavebox{\cajaec}\newsavebox{\cajafig}\newlength{\anchotx}
\newcommand{\pasoesq}[5]{\par\noindent\begin{minipage}{\linewidth}\sbox{\cajaec}{#3}\sbox{\cajafig}{#5}%
  \setlength{\anchotx}{\dimexpr\linewidth-\wd\cajafig-0.02\linewidth\relax}\ifdim\anchotx>0.62\linewidth\setlength{\anchotx}{0.62\linewidth}\fi
  \begin{minipage}[t]{\anchotx}\vspace{0pt}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi \ifdim\wd\cajaec>\linewidth\else #3\fi\end{minipage}\hfill
  \begin{minipage}[t]{\dimexpr\linewidth-\anchotx-0.02\linewidth\relax}\vspace{0pt}\centering\usebox{\cajafig}\end{minipage}\par
  \ifdim\wd\cajaec>\anchotx #3\fi
  \ifx&#4&\else\vspace{1pt}\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
"""
def control_imagen(figs=None, carpeta=None, dpi=170, minimo=4):
    """Control de superposiciones por imagen. Compila cada dibujo tres veces: sin rótulos, con los rótulos en verde y sin el fondo blanco de los
    rótulos. Falla si la letra toca una línea, una flecha o un rayado, o si el fondo blanco de un rótulo tapa una línea gruesa del dibujo.
    Devuelve ([(nombre, motivo, píxeles)], carpeta) y deja en la carpeta la lámina de control `ctl_b.pdf`, con un dibujo por hoja."""
    import os, subprocess, tempfile
    from pathlib import Path
    import numpy as np
    from PIL import Image, ImageFilter
    figs = figs or FIGS; figs = [f for i, f in enumerate(figs) if f not in figs[:i]]; d = Path(carpeta or tempfile.mkdtemp()); d.mkdir(parents=True, exist_ok=True); mal = []; PLANT = Path(__file__).resolve().parents[3] / 'plantillas'
    for f in d.glob('ctl_*'): f.unlink()
    for v, est in (('a', 'text opacity=0'), ('b', 'text=green'), ('c', 'text opacity=0,fill=none')):
        (d / f'ctl_{v}.tex').write_text(r'\documentclass[tikz,border=3pt]{standalone}\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{amsmath,amssymb,pgfplots}\pgfplotsset{compat=1.18}\definecolor{bad}{HTML}{B0372B}\usetikzlibrary{patterns.meta,arrows.meta}\IfFileExists{shigley-tikz.sty}{\usepackage{shigley-tikz}}{}'
                                         + rf'\tikzset{{rotulo/.append style={{{est}}},txtcota/.append style={{{est}}},txtiso/.append style={{{est}}}}}\begin{{document}}' + '\n'.join(c for _, c in figs) + r'\end{document}', encoding='utf-8')
        p = subprocess.run(['pdflatex', '-interaction=nonstopmode', f'ctl_{v}.tex'], cwd=d, env={**os.environ, 'TEXINPUTS': f'.:{PLANT}:'}, stdout=subprocess.PIPE, text=True, errors='ignore')
        assert (d / f'ctl_{v}.pdf').exists(), p.stdout[-800:]
        subprocess.run(['pdftoppm', '-r', str(dpi), '-png', f'ctl_{v}.pdf', f'ctl_{v}'], cwd=d, check=True)
    L = [sorted(d.glob(f'ctl_{v}-*.png')) for v in 'abc']; assert all(len(l) == len(figs) for l in L), ([len(l) for l in L], len(figs))
    for (nom, _), fa, fb, fc in zip(figs, *L):
        a, b, c = (np.asarray(Image.open(f).convert('RGB')).astype(int) for f in (fa, fb, fc))
        letra = (b[..., 1] > 110) & (b[..., 0] < 110) & (b[..., 2] < 110)
        letra = np.asarray(Image.fromarray((letra * 255).astype('uint8')).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(13))) > 0; g = letra.copy()   # cierra los huecos entre letras
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0)): g |= np.roll(letra, (dy, dx), (0, 1))   # la letra, engrosada dos píxeles (0.3 mm)
        n1 = int((g & (a.min(2) < 150) & ~letra).sum()) + int((letra & (a.min(2) < 150)).sum())                # letra sobre tinta del dibujo
        n2 = int(((c.max(2) < 90) & (a.min(2) > 200)).sum())                                           # fondo blanco que tapa una línea gruesa
        if n1 >= minimo: mal.append((nom, 'letra sobre línea', n1))
        if n2 >= minimo: mal.append((nom, 'rótulo tapa línea', n2))
    for f in d.glob('ctl_*'):
        if f.name != 'ctl_b.pdf': f.unlink()
    return mal, d
class Figuras(dict):

    """{(verificación, paso): función sin argumentos}. Las claves son comienzos de título; al final no puede quedar ninguna sin usar."""
    def __init__(s, d): super().__init__(d); s.usadas, s.sin = set(), []
    def paso(s, chequeo, tit, eq, ref='', exp='', fig=None):
        if fig is None:
            k = [k for k in s if chequeo.startswith(k[0]) and tit.startswith(k[1])]; k = max(k, key=lambda q: len(q[0]) + len(q[1]), default=None)
            if k: s.usadas.add(k); fig = s[k]()
        if fig: return rf'\pasoesq{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}{{{fig}}}' + '\n'
        s.sin.append((chequeo, tit)); return rf'\paso{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}' + '\n'
    def control(s): assert set(s) == s.usadas, set(s) - s.usadas; print('pasos sin esquema:', s.sin); print('rótulos a revisar:', AVISOS)

if __name__ == '__main__':                                                   # control contra valores de Shigley
    u = max((i / 1000 for i in range(3000)), key=lambda z: hertz_z(z)[3]); assert abs(u - .786) < .003 and abs(hertz_z(u)[3] - .300) < .001
    c, r, _ = principales(80, -50); assert abs(c + r - 104.03) < .01 and abs(c - r + 24.03) < .01 and abs(r - 64.03) < .01   # ejemplo 3-4
    b, p = hertz(1e4, 50, 200); assert abs(p * math.pi * b * 50 / 2 - 1e4) < 1e-6                                            # la presión suma la fuerza
    print('esquemas.py: bien')
