"""Planos 2D en LaTeX/TikZ con plantillas/shigley-tikz.sty (D-74): cotas desde bordes, símbolos ISO 2553.

Uso: from tikz_plano import P
    p = P('nombre', escala)        # escala: cm de papel por metro real (p. ej. 5 -> 1:20)
    p.chapa_corte([...]); p.cota((x1,y1),(x2,y2),0.6,'120'); p.sold((x,y),(xk,yk),'b','z6')
    svg = p.compilar(dir_salida)   # compila con pdflatex y convierte a SVG con pdftocairo
Coordenadas en mm reales, y hacia arriba. Tamaños de texto, flechas y símbolos en papel (no escalan).
"""
import os, re, shutil, subprocess, tempfile

STY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'plantillas', 'shigley-tikz.sty')

PRE = r"""\documentclass[border=3mm]{standalone}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern}
\usepackage{shigley-tikz}\usepackage{newunicodechar}\usepackage{textcomp}\usepackage{amssymb}
\newunicodechar{□}{\ensuremath{\square}}\newunicodechar{″}{\ensuremath{''}}\newunicodechar{¼}{\textonequarter}
\newunicodechar{½}{\textonehalf}\newunicodechar{¾}{\textthreequarters}\newunicodechar{⅝}{\ensuremath{^5\!/\!_8}}
\newunicodechar{⅜}{\ensuremath{^3\!/\!_8}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{≥}{\ensuremath{\geq}}\newunicodechar{≤}{\ensuremath{\leq}}\newunicodechar{·}{\ensuremath{\cdot}}
\newunicodechar{≈}{\ensuremath{\approx}}\newunicodechar{→}{\ensuremath{\to}}\newunicodechar{²}{\ensuremath{^2}}\newunicodechar{³}{\ensuremath{^3}}\newunicodechar{⁴}{\ensuremath{^4}}\newunicodechar{°}{\ensuremath{^\circ}}\newunicodechar{Δ}{\ensuremath{\Delta}}\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{−}{\ensuremath{-}}
\tikzset{sold iso/.style={line width=0.45pt, draw=black},
  ref/.style={line width=0.35pt, draw=black},
  nueva/.style={sg/visible, fill=sgChapa!70},
  ajena/.style={sg/fina, fill=black!6},
  fantasma/.style={line width=0.4pt, draw=black!55, dash pattern=on 6pt off 1.5pt on 1.5pt off 1.5pt on 1.5pt off 1.5pt}}
\begin{document}
"""


def _n(v):
    return f'{v:.2f}'


def _pt(p):
    return f'({_n(p[0])},{_n(p[1])})'


class P:
    def __init__(self, nombre, escala_cm_por_m):
        self.nombre = nombre
        k = escala_cm_por_m / 1000.0               # cm de papel por mm real
        self.k = k
        self.o = [f'\\begin{{tikzpicture}}[x={k:.5f}cm,y={k:.5f}cm]']

    # ------------------------------------------------------------ piezas
    def _path(self, pts):
        return ' -- '.join(_pt(p) for p in pts) + ' -- cycle'

    def rect_pts(self, x, y, w, h):
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

    def pieza(self, pts, estilo='nueva'):
        """estilo: nueva (vista), corte, corte inv, ajena (pieza de terceros en vista), oculta, fantasma."""
        st = {'corte': 'chapa corte', 'corte inv': 'chapa corte inv', 'corte fina': 'chapa corte fina',
              'oculta': 'sg/oculta', 'fantasma': 'fantasma', 'perfil': 'perfil'}.get(estilo, estilo)
        self.o.append(f'\\draw[{st}] {self._path(pts)};')

    def rect(self, x, y, w, h, estilo='nueva'):
        self.pieza(self.rect_pts(x, y, w, h), estilo)

    def circ(self, c, r, estilo='sg/visible', fill='white'):
        f = f', fill={fill}' if fill else ''
        self.o.append(f'\\draw[{estilo}{f}] {_pt(c)} circle[radius={_n(r)}];')

    def linea(self, a, b, estilo='sg/visible'):
        self.o.append(f'\\draw[{estilo}] {_pt(a)} -- {_pt(b)};')

    def polilinea(self, pts, estilo='sg/visible'):
        self.o.append(f'\\draw[{estilo}] ' + ' -- '.join(_pt(p) for p in pts) + ';')

    def eje(self, a, b):
        self.linea(a, b, 'eje')

    def filete(self, p, d1, d2, z):
        """Triángulo de filete en el rincón p, catetos z (mm reales) en las direcciones unitarias d1, d2."""
        a = (p[0] + d1[0] * z, p[1] + d1[1] * z); b = (p[0] + d2[0] * z, p[1] + d2[1] * z)
        self.o.append(f'\\fill[soldadura] {_pt(p)} -- {_pt(a)} -- {_pt(b)} -- cycle;')

    # ------------------------------------------------------------ texto
    def texto(self, p, t, anchor='center', italic=False, size='footnotesize'):
        st = f'font=\\{size}' + ('\\itshape' if italic else '')
        self.o.append(f'\\node[{st}, inner sep=1pt, anchor={anchor}, align=left] at {_pt(p)} {{{t}}};')

    def rotulo(self, t, p, dx, dy):
        """Rótulo con flecha a p; el texto va en p + (dx, dy) cm de papel, del lado opuesto a la flecha."""
        if abs(dx) >= abs(dy):
            anchor = 'west' if dx > 0 else 'east'
        else:
            anchor = ('south ' if dy > 0 else 'north ') + ('west' if dx >= 0 else 'east')
        self.o.append(f'\\draw[sg/fina,-{{Stealth[length=3pt,width=2pt]}}] ($ {_pt(p)} + ({dx}cm,{dy}cm) $) -- {_pt(p)};')
        self.o.append(f'\\node[rotulo pieza, anchor={anchor}, align=left] at ($ {_pt(p)} + ({dx}cm,{dy}cm) $) {{{t}}};')

    # ------------------------------------------------------------ cotas (shigley: \sgcota, distancia en cm de papel)
    def cota(self, a, b, dist_cm, t, pos=''):
        self.o.append(f'\\coordinate (cA) at {_pt(a)}; \\coordinate (cB) at {_pt(b)}; \\sgcota[{pos}]{{cA}}{{cB}}{{{dist_cm}}}{{{t}}}')

    def cotav(self, pa, pb, x_linea, t, pos='right'):
        """Cota vertical entre las alturas de pa y pb, con línea de cota en x = x_linea (mm reales) y
        líneas de extensión horizontales desde cada rasgo."""
        for q in (pa, pb):
            sg = 1 if x_linea >= q[0] else -1
            self.o.append(f'\\draw[ext] ($ {_pt(q)} + ({sg}*1mm,0) $) -- ($ {_pt((x_linea, q[1]))} + ({sg}*1.5mm,0) $);')
        self.o.append(f'\\draw[cota] {_pt((x_linea, pa[1]))} -- node[txtcota,{pos}] {{{t}}} {_pt((x_linea, pb[1]))};')

    def cotah(self, pa, pb, y_linea, t, pos='above'):
        for q in (pa, pb):
            sg = 1 if y_linea >= q[1] else -1
            self.o.append(f'\\draw[ext] ($ {_pt(q)} + (0,{sg}*1mm) $) -- ($ {_pt((q[0], y_linea))} + (0,{sg}*1.5mm) $);')
        self.o.append(f'\\draw[cota] {_pt((pa[0], y_linea))} -- node[txtcota,{pos}] {{{t}}} {_pt((pb[0], y_linea))};')

    def diam(self, c, r, ang, t, largo_cm=1.0):
        """Cota de diámetro: flecha desde afuera al borde, texto en la punta exterior."""
        import math
        a = math.radians(ang)
        p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
        dx, dy = largo_cm * math.cos(a), largo_cm * math.sin(a)
        anchor = 'west' if dx >= 0 else 'east'
        self.o.append(f'\\draw[cota1] ($ {_pt(p)} + ({dx:.2f}cm,{dy:.2f}cm) $) -- {_pt(p)};')
        self.o.append(f'\\node[txtcota, anchor={anchor}] at ($ {_pt(p)} + ({dx:.2f}cm,{dy:.2f}cm) $) {{{t}}};')

    # ------------------------------------------------------------ símbolo de soldadura ISO 2553 (sistema A)
    def sold(self, p, dx_cm, dy_cm, lado='a', z='z6', todo_alrededor=False, cola=None, tipo='filete', largo_cm=1.5, der=None):
        """Flecha desde la unión p a un codo en p + (dx, dy) cm; línea de referencia horizontal hacia afuera.
        lado: 'a' lado de la flecha (símbolo sobre la línea llena), 'o' lado opuesto (bajo la línea de trazos),
        'b' ambos lados (símbolos simétricos, sin línea de trazos). tipo: 'filete' o 'hv' (bisel simple, ½V).
        """
        s = 1 if dx_cm >= 0 else -1
        K = f'($ {_pt(p)} + ({dx_cm}cm,{dy_cm}cm) $)'
        L = largo_cm * s
        o = self.o
        o.append(f'\\coordinate (sK) at {K};')
        o.append(f'\\draw[sold iso,-{{Stealth[length=3.2pt,width=2.2pt]}}] (sK) -- {_pt(p)};')
        o.append(f'\\draw[sold iso] (sK) -- ++({L}cm,0);')
        if lado in ('a', 'o'):
            o.append(f'\\draw[ref, dash pattern=on 1.8pt off 1pt] ($(sK)+(0,-0.9mm)$) -- ++({L}cm,0);')
        x0 = 0.55 * s if s > 0 else -0.55 - 0.22                    # cm, arranque del símbolo sobre la referencia
        def tri(y0, arriba):
            h = 0.22 * (1 if arriba else -1)
            if tipo == 'filete':
                o.append(f'\\draw[sold iso, fill=white] ($(sK)+({x0}cm,{y0}cm)$) -- ++(0,{h}cm) -- ++(0.22cm,{-h}cm) -- cycle;')
            else:   # HV: trazo vertical + trazo inclinado
                o.append(f'\\draw[sold iso] ($(sK)+({x0}cm,{y0}cm)$) -- ++(0,{h}cm) ($(sK)+({x0}cm,{y0}cm)$) -- ++(0.2cm,{h}cm);')
            anc = 'south east' if arriba else 'north east'
            o.append(f'\\node[font=\\scriptsize, inner sep=0.6pt, anchor={anc}] at ($(sK)+({x0 - 0.03}cm,{y0}cm)$) {{{z}}};')
            if der:   # longitud de tramo y paso (intermitente), a la derecha del símbolo
                anc2 = 'south west' if arriba else 'north west'
                o.append(f'\\node[font=\\scriptsize, inner sep=0.6pt, anchor={anc2}] at ($(sK)+({x0 + 0.25}cm,{y0}cm)$) {{{der}}};')
        if lado == 'a':
            tri(0, True)
        elif lado == 'o':
            tri(-0.09, False)
        else:
            tri(0, True); tri(0, False)
        if todo_alrededor:
            o.append('\\draw[sold iso] (sK) circle[radius=0.75mm];')
        if cola:
            o.append(f'\\draw[sold iso] ($(sK)+({L}cm,0)$) -- ++({0.18 * s}cm,0.18cm) ($(sK)+({L}cm,0)$) -- ++({0.18 * s}cm,-0.18cm);')
            anc = 'west' if s > 0 else 'east'
            o.append(f'\\node[font=\\scriptsize, inner sep=1pt, anchor={anc}] at ($(sK)+({L + 0.2 * s}cm,0)$) {{{cola}}};')

    # ------------------------------------------------------------ salida
    def tex(self):
        return PRE + '\n'.join(self.o) + '\n\\end{tikzpicture}\n\\end{document}\n'

    def compilar(self, dir_salida):
        os.makedirs(dir_salida, exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            shutil.copy(STY, td)
            open(os.path.join(td, 'f.tex'), 'w', encoding='utf-8').write(self.tex())
            r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'f.tex'], cwd=td, capture_output=True, text=True)
            if r.returncode:
                err = [l for l in r.stdout.splitlines() if l.startswith('!') or 'line' in l[:6]]
                open(os.path.join(dir_salida, self.nombre + '.log'), 'w').write(r.stdout)
                raise RuntimeError(f'{self.nombre}: ' + ' | '.join(err[:4]))
            # PNG a 200 ppp: el SVG de pdftocairo con rayados pesa ~1 MB por plano
            base = os.path.join(dir_salida, self.nombre)
            subprocess.run(['pdftocairo', '-png', '-r', '200', '-singlefile', os.path.join(td, 'f.pdf'), base], check=True)
            shutil.copy(os.path.join(td, 'f.tex'), base + '.tex')
            shutil.copy(os.path.join(td, 'f.pdf'), base + '.pdf')
        from PIL import Image
        w, h = Image.open(base + '.png').size
        return w, h
