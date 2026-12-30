"""Esquemas de las memorias de la testera (TikZ). Dibujo de línea: contornos negros, lo cortado rayado, cortes en zigzag, ejes de trazo y punto.
Rojo: la magnitud del paso o la fuerza de afuera. Azul: reacción o esfuerzo interno, siempre en una cara cortada.
Cada rótulo guarda su caja: avisos() lista los que pisan otro rótulo, una flecha o una cota."""
import math, re
R, Z, N = 'bad', 'blue!75!black', 'black'
AVISOS = []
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
        s.c.append(rf'\node[anchor={a},{c},inner sep=1.2pt{",fill=white" if f else ""}{f",text width={w}cm,align=center" if w else ""}] at {pt((x, y))} {{{t}}};')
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
        return rf'\begin{{tikzpicture}}[x={s.k:.5f}cm,y={s.k:.5f}cm,font=\scriptsize]' + '\n' + '\n'.join(s.c) + '\n' + r'\end{tikzpicture}'
# ---- dibujos que se repiten
def mohr(sx, txy, ancho=5.0, n='mohr', adm=None):
    """Elemento y círculo de Mohr para tensión sx con corte txy."""
    c, r = sx / 2, math.hypot(sx / 2, txy); x0, x1 = min(c - r, 0) - .35 * r, c + r + .55 * r; e = E(ancho, x0, x1, n)
    e.fle((x0, 0), (x1, 0), c=N, e='thin').tex(x1, -.05 * r, r'$\sigma$', 'north east').fle((0, -1.15 * r), (0, 1.25 * r), c=N, e='thin').tex(.04 * r, 1.25 * r, r'$\tau$', 'north west')
    e.cir(c, 0, r).linea((sx, txy), (0, -txy), e='thin').raw(rf'\fill[{R}] {pt((sx, txy))} circle ({.045 / e.k:.2f}) {pt((0, -txy))} circle ({.045 / e.k:.2f});')
    e.raw(rf'\draw[very thin,dashed] {pt((sx, txy))} -- {pt((sx, 0))};')
    e.tex(sx + .05 * r, txy + .05 * r, f'({sx:.0f}, {txy:.0f})', 'south west', R)
    e.raw(rf'\fill {pt((c + r, 0))} circle ({.04 / e.k:.2f}) {pt((c - r, 0))} circle ({.04 / e.k:.2f});').tex(c + r + .04 * r, .03 * r, f'{c + r:.0f}', 'south west').tex(c - r + .05 * r, .03 * r, f'{c - r:.0f}', 'south west'); return e.out()
def sn(C, n, S, FSR, FTH, cat, ancho=5.0, exp=1 / 3, k=6900., extra=()):
    """Curva S-N de AISC 360-22, apéndice 3, con el punto verificado. Escala log-log."""
    lx = lambda v: math.log10(v) - 4.7; F = lambda q: max(k * (C / q)**exp, FTH); ymin = math.log10(min(S, FTH) * .6); ly = lambda v: (math.log10(v) - ymin) * 1.55; top = ly(F(10**4.9) * 1.25); e = E(ancho, -.75, 2.9, 'sn-' + cat)
    e.linea((0, top + .2), (0, 0), (2.75, 0), e='thin'); q = [10**(4.9 + i * .05) for i in range(50)]; q = [v for v in q if lx(v) <= 2.65]; e.linea(*[(lx(v), ly(F(v))) for v in q])
    for v, t in ((1e5, r'$10^5$'), (1e6, r'$10^6$'), (1e7, r'$10^7$')): e.linea((lx(v), 0), (lx(v), -.05), e='thin').tex(lx(v), -.07, t, 'north')
    e.tex(2.75, -.32, 'ciclos', 'north east').tex(.06, top + .2, r'$S$ (MPa)', 'north west')
    e.tex(lx(1e5) - .1, .12, f'categoría {cat}', 'south west')
    x = lx(n); e.raw(rf'\draw[very thin,dashed] {pt((x, 0))} -- {pt((x, ly(F(n))))} -- {pt((0, ly(F(n))))};').raw(rf'\draw[very thin,dashed,{R}] {pt((0, ly(S)))} -- {pt((x, ly(S)))}; \fill[{R}] {pt((x, ly(S)))} circle (.045);')
    e.tex(-.05, ly(F(n)), f'{FSR:.0f}', 'east').tex(-.05, ly(S), f'{S:.0f}', 'east', R); return e.out()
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
\newsavebox{\cajaec}
\newcommand{\pasoesq}[5]{\par\noindent\begin{minipage}{\linewidth}\sbox{\cajaec}{#3}%
  \begin{minipage}[t]{0.62\linewidth}\vspace{0pt}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi \ifdim\wd\cajaec>\linewidth\else #3\fi\end{minipage}\hfill
  \begin{minipage}[t]{0.36\linewidth}\vspace{0pt}\centering #5\end{minipage}\par
  \ifdim\wd\cajaec>0.62\linewidth #3\fi
  \ifx&#4&\else\vspace{1pt}\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
"""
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
