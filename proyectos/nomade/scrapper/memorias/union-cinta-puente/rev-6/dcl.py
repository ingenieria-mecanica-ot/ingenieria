"""DCL de la unión cinta–puente en formato plano (shigley-tikz.sty), Rev. 5 (11/12/2026).
Uso: python dcl.py -> dcl-union-cinta-puente.pdf (una figura por página) y fig/dcl-N.svg para el artefacto.
Geometría D-75/D-76 (STEP UCP del 10/12 20:59): asiento 94×½″, chapa vertical 80×½″ (cara interior a 24,5 del eje del poste),
calce 20×6,35 (z −10,5…+9,5), bulón a 50 del asiento, UPN 140 (b 60, t_w 7, t_f 10). Medidas en mm.
Reglas de dibujo: cotas desde bordes de pieza con \\sgcota; ningún texto sobre flechas ni líneas: cada rótulo va en el extremo
libre de su flecha, anclado del lado opuesto (o con línea de referencia)."""
import subprocess, shutil
from pathlib import Path
H = Path(__file__).resolve().parent

def P(x, y): return f'({x:.2f},{y:.2f})'
def cota(a, b, d, txt, opt=''):
    return f'\\sgcota[{opt}]{{{a[0]:.2f},{a[1]:.2f}}}{{{b[0]:.2f},{b[1]:.2f}}}{{{d}}}{{{txt}}}'
def ref(p, q, txt, anchor):
    """Rótulo en q con línea de referencia fina hasta p."""
    return f'\\draw[sg/fina] {P(*p)}--{P(*q)}; \\node[rotulo,anchor={anchor}] at {P(*q)} {{{txt}}};'
def flecha(a, b, txt, anchor, st='fuerza'):
    """Flecha de a hacia b; el rótulo va en la cola (a), del lado de afuera."""
    return f'\\draw[{st}] {P(*a)}--{P(*b)}; \\node[rotulo,anchor={anchor},text={"sgFuerza" if "fuerza" in st else "sgReac"}] at {P(*a)} {{{txt}}};'
def fig(body, esc=0.06):
    return f'\\begin{{tikzpicture}}[x={esc}cm,y={esc}cm]\n{body}\n\\end{{tikzpicture}}\n'

XI, T, TP = -24.5, 12.7, 6.35           # cara interior de la chapa vertical, ½″, 6,35
XO = XI - T
YA = T                                   # cara superior del asiento (y = 0 en la cara superior del poste)
YB = YA + 50                             # eje del bulón
UPN_B, UPN_W, UPN_F, UPN_H = 60, 7, 10, 140

# ------------------------------------------------------------------ 1. apoyo deslizante, corte transversal
def f_apoyo():
    o = []
    o.append(f'\\draw[perfil] {P(-40,-45)} rectangle {P(40,0)}; \\draw[sg/oculta] {P(-33.65,-45)}--{P(-33.65,0)} {P(33.65,-45)}--{P(33.65,0)};')
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1.2pt,segment length=6pt}}] {P(-46,-45)}--{P(46,-45)};')
    o.append(f'\\draw[chapa corte] {P(-47,0)} rectangle {P(47,YA)};')                       # asiento
    o.append(f'\\draw[chapa corte inv] {P(XO,YA)} rectangle {P(XI,YA+80)};')                 # chapa vertical
    o.append(f'\\draw[chapa corte fina] {P(-9.5,YA)} rectangle {P(10.5,YA+TP)};')            # calce
    yb = YA + TP                                                                               # UPN, a trazos
    o.append(f'\\draw[sg/oculta] {P(XI,yb)}--{P(XI+UPN_B,yb)}--{P(XI+UPN_B,yb+UPN_F)}--{P(XI+UPN_W,yb+UPN_F)}--{P(XI+UPN_W,yb+UPN_H-UPN_F)}'
             f'--{P(XI+UPN_B,yb+UPN_H-UPN_F)}--{P(XI+UPN_B,yb+UPN_H)}--{P(XI,yb+UPN_H)}--cycle;')
    o.append(f'\\draw[bulon] {P(XO-6.35,YB-10)} rectangle {P(XI+UPN_W+3,YB+10)}; \\draw[hex] {P(XO-19.35,YB-15)} rectangle {P(XO-6.35,YB+15)};')
    o.append(f'\\draw[hex] {P(XI+UPN_W+3,YB-15)} rectangle {P(XI+UPN_W+15,YB+15)}; \\draw[arandela] {P(XO-6.35,YB-42)} rectangle {P(XO,YB+42)};')
    o.append(f'\\draw[eje gris] {P(XO-28,YB)}--{P(XI+UPN_W+20,YB)};')
    # cargas de la cinta
    o.append(flecha((4, yb + UPN_F + 68), (4, yb + UPN_F + 1), '$F_v$', 'south'))
    o.append(flecha((XI + 80, 128), (XI + UPN_W + 1, 128), '$F_t$ (empuje)', 'west'))
    # esfuerzos de RISA en la cara superior del poste (cuerpo libre cortado en y = −45)
    o.append(flecha((0, -95), (0, -47), '$N$', 'north', 'reaccion'))
    o.append(flecha((75, -45), (42, -45), '$V$', 'west', 'reaccion'))
    o.append(f'\\draw[momento,draw=sgReac] {P(-14,-60)} arc[start angle=200,end angle=340,radius=15];'
             f'\\node[rotulo,text=sgReac,anchor=east] at {P(-18,-62)} {{$M$}};')
    o.append(f'\\node[rotulo,anchor=west,text=sgReac] at {P(48,-70)} {{esfuerzos de RISA}};')
    # cotas
    o.append(cota((XO, YA), (XO, YA + 80), 2.4, '80'))
    o.append(cota((XO - 21, YB), (XO - 21, YA), -1.0, '50'))
    # rótulos de piezas con línea de referencia
    o.append(ref((30, 6), (95, 22), 'asiento', 'west'))
    o.append(ref((XO + 4, YA + 76), (-110, YA + 118), 'chapa vertical', 'east'))
    o.append(ref((5, YA + 3), (95, 45), 'calce 6,35', 'west'))
    o.append(ref((XI + 40, yb + UPN_H - 4), (95, yb + UPN_H + 12), 'UPN 140 (cinta)', 'west'))
    o.append(f'\\node[rotulo,anchor=south] at {P(XO-14,YB+18)} {{M20}};')
    o.append(ref((-38, -20), (-110, -20), 'poste 80×80', 'east'))
    return fig('\n'.join(o), 0.055)

# ------------------------------------------------------------------ 2. chapa vertical: empuje y retroceso
def f_chapa():
    o = []
    for dx, caso in ((0, 'emp'), (190, 'ret')):
        X = lambda x: x + dx
        o.append(f'\\draw[chapa corte inv] {P(X(0),0)} rectangle {P(X(T),80)};')
        o.append(f'\\sgsuelo{{{X(-35):.2f},0}}{{{X(T+35):.2f},0}}')
        o.append(f'\\draw[soldadura] {P(X(0),0)}--{P(X(-5),0)}--{P(X(0),5)}--cycle; \\draw[soldadura] {P(X(T),0)}--{P(X(T+5),0)}--{P(X(T),5)}--cycle;')
        if caso == 'emp':
            for y in range(12, 80, 8):
                o.append(f'\\draw[fuerza fina] {P(X(55),y)}--{P(X(T+1),y)};')
            o.append(f'\\draw[sg/fina] {P(X(55),TP)}--{P(X(55),80)};')
            o.append(f'\\node[rotulo,anchor=west,text=sgFuerza] at {P(X(58),70)} {{$p=\\dfrac{{F_t}}{{L\\,(80-6{{,}}35)}}$}};')
            o.append(cota((X(T + 45), 0), (X(T + 45), 43.2), -2.6, '$e_c=43{,}2$'))
            o.append(flecha((X(-50), -14), (X(-2), -14), '$V=F_t$', 'east', 'reaccion fina'))
            o.append(f'\\draw[momento,draw=sgReac] {P(X(-14)-2.28,3.88)} arc[start angle=230,end angle=120,radius=16];'
                     f'\\node[rotulo,anchor=east,text=sgReac] at {P(X(-24),18)} {{$M=F_t\\,e_c$}};')
            o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(T/2),95)} {{Empuje (contacto)}};')
        else:
            o.append(f'\\draw[hex] {P(X(-13),YB-YA-15)} rectangle {P(X(0),YB-YA+15)};')
            o.append(f'\\draw[fuerza] {P(X(T+1),YB-YA)}--{P(X(T+50),YB-YA)}; \\node[rotulo,anchor=west,text=sgFuerza] at {P(X(T+52),YB-YA)} {{$F_t$ (bulón)}};')
            o.append(cota((X(-13), YB - YA), (X(-13), 0), -0.9, '$h_b=50$'))
            o.append(flecha((X(T + 50), -14), (X(T + 2), -14), '$V=F_t$', 'west', 'reaccion fina'))
            o.append(f'\\draw[momento,draw=sgReac] {P(X(T+14)+2.28,3.88)} arc[start angle=-50,end angle=60,radius=16];'
                     f'\\node[rotulo,anchor=west,text=sgReac] at {P(X(T+30),18)} {{$M=F_t\\,h_b$}};')
            o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(T/2),95)} {{Retroceso (bulón)}};')
        o.append(cota((X(0), 80), (X(T), 80), 0.5, '$t$'))
    return fig('\n'.join(o), 0.05)

# ------------------------------------------------------------------ 3. asiento
def f_asiento():
    o = []
    for x0 in (-40, 33.65):
        o.append(f'\\draw[perfil corte] {P(x0,-22)} rectangle {P(x0+6.35,0)};')
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1.2pt,segment length=6pt}}] {P(-46,-22)}--{P(46,-22)};')
    o.append(f'\\draw[chapa corte] {P(-47,0)} rectangle {P(47,T)};')
    o.append(f'\\draw[chapa corte inv] {P(XO,T)} rectangle {P(XI,T+30)};')
    o.append(f'\\draw[chapa corte fina] {P(-9.5,T)} rectangle {P(10.5,T+TP)};')
    o.append(f'\\draw[eje gris] {P(-30.85,T-6)}--{P(-30.85,T+48)};')
    o.append(flecha((0.5, T + TP + 42), (0.5, T + TP + 1), '$F_v$ (sobre el calce, 180 de largo)', 'south'))
    for x, n in ((-36.8, 'a'), (36.8, 'b')):
        o.append(flecha((x, -62), (x, -24), f'$R_{n}$', 'north', 'reaccion'))
    o.append(cota((-36.8, -62), (0.5, -62), 0.9, '$a=37{,}3$'))
    o.append(cota((0.5, -62), (36.8, -62), 0.9, '$b=36{,}3$'))
    o.append(cota((-36.8, -62), (36.8, -62), 2.1, '$L_s=73{,}65$ (entre ejes de paredes)'))
    o.append(cota((-30.85, T + 48), (0.5, T + 48), -1.0, '$e_v=31{,}35$'))
    o.append(cota((47, 0), (47, T), -0.9, '$t_a$'))
    o.append(cota((-47, T), (47, T), 5.4, '94'))
    o.append(ref((-44, 6), (-95, 20), 'asiento', 'east'))
    o.append(ref((-36, -12), (-95, -12), 'paredes del poste', 'east'))
    return fig('\n'.join(o), 0.07)

# ------------------------------------------------------------------ 4. filete asiento–poste del fijo (W6), en planta
def f_w6():
    o = []
    w = 6
    o.append(f'\\fill[soldadura] {P(-40-w,-40-w)} rectangle {P(40+w,40+w)}; \\fill[white] {P(-40,-40)} rectangle {P(40,40)};')
    o.append(f'\\draw[perfil corte] {P(-40,-40)} rectangle {P(40,40)}; \\fill[white] {P(-33.65,-33.65)} rectangle {P(33.65,33.65)}; \\draw[sg/visible] {P(-33.65,-33.65)} rectangle {P(33.65,33.65)};')
    o.append(f'\\draw[eje] {P(-54,0)}--{P(54,0)} {P(0,-54)}--{P(0,54)};')
    o.append(f'\\node[rotulo,anchor=west] at {P(55,0)} {{$z$}}; \\node[rotulo,anchor=south west] at {P(1,54)} {{$y$}};')
    # tensión lineal por M_z: diagrama sobre el lado derecho
    o.append(f'\\draw[sg/fina] {P(85,-46)}--{P(85,46)}; \\fill[sgFuerza!20] {P(85,0)}--{P(85,46)}--{P(105,46)}--cycle; \\fill[sgReac!20] {P(85,0)}--{P(85,-46)}--{P(65,-46)}--cycle;'
             f'\\draw[sgFuerza] {P(65,-46)}--{P(105,46)}--{P(85,46)}; \\draw[sgReac] {P(65,-46)}--{P(85,-46)};')
    o.append(f'\\node[rotulo,anchor=west,text=sgFuerza] at {P(107,46)} {{$+\\sigma_{{w}}$ (tracción)}}; \\node[rotulo,anchor=east,text=sgReac] at {P(63,-46)} {{$-\\sigma_{{w}}$}};')
    o.append(f'\\node[rotulo,anchor=north,text=sgFuerza,align=center] at {P(85,-56)} {{$\\sigma_w$ lineal por $M_y$, $M_z$\\\\(más $N$ uniforme)}};')
    o.append(cota((-40, 40), (40, 40), 1.7, '80'))
    o.append(cota((-40, -40), (-40, 40), 1.7, '80'))
    o.append(ref((40 + w/2, 30), (60, 70), 'filete W6 de 6 en todo el perímetro (D-69)', 'west'))
    o.append(f'\\sgsaliente[sgReac]{{0,0}} \\node[rotulo,anchor=north east,text=sgReac] at {P(-3,-3)} {{$N$}};')
    return fig('\n'.join(o), 0.06)

# ------------------------------------------------------------------ 5. bulones del fijo (chapa vertical de frente)
def f_bulones():
    o = []
    o.append(f'\\draw[chapa vista] {P(-100,0)} rectangle {P(100,80)}; \\sgsuelo{{-112,0}}{{112,0}}')
    for x in (-60, 60):
        o.append(f'\\draw[sg/visible,fill=white] {P(x,50)} circle (0.66); \\sgcentro{{{x},50}}{{16}}')
    o.append(flecha((-60, 50), (-32, 50), '', 'west'))
    o.append(f'\\node[rotulo,anchor=north,text=sgFuerza] at {P(-46,47)} {{$V_y/2$}};')
    o.append(flecha((60, 50), (88, 50), '', 'west'))
    o.append(f'\\node[rotulo,anchor=north,text=sgFuerza] at {P(74,47)} {{$V_y/2$}};')
    o.append(f'\\draw[fuerza] {P(-60,50)}--{P(-60,22)}; \\node[rotulo,anchor=east,text=sgFuerza] at {P(-63,24)} {{$M_z/120$}};')
    o.append(f'\\draw[fuerza] {P(60,50)}--{P(60,75)}; \\node[rotulo,anchor=west,text=sgFuerza] at {P(63,72)} {{$M_z/120$}};')
    o.append(f'\\draw[momento,draw=sgReac] {P(-15,40)} arc[start angle=220,end angle=-40,radius=19];'
             f'\\node[rotulo,anchor=north,text=sgReac] at {P(0,30)} {{$M_z$ (punta del poste)}};')
    o.append(cota((-60, 80), (60, 80), 1.0, '120'))
    o.append(cota((-100, 80), (100, 80), 2.0, '200'))
    o.append(cota((100, 0), (100, 80), -1.2, '80'))
    o.append(cota((-100, 50), (-100, 0), -1.2, '50'))
    return fig('\n'.join(o), 0.06)

FIGS = [('apoyo', f_apoyo), ('chapa', f_chapa), ('asiento', f_asiento), ('w6', f_w6), ('bulones', f_bulones)]
DOC = (r"""\documentclass[tikz,border=3mm]{standalone}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{amsmath,newunicodechar}
\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{½}{\ensuremath{\tfrac12}}\newunicodechar{¼}{\ensuremath{\tfrac14}}\newunicodechar{⅜}{\ensuremath{\tfrac38}}
\newunicodechar{–}{--}\newunicodechar{Ø}{\O}
\usepackage{shigley-tikz}
\begin{document}
""" + ''.join(f() for _, f in FIGS) + r"\end{document}" + '\n')

if __name__ == '__main__':
    sty = H.parents[5] / 'plantillas' / 'shigley-tikz.sty'
    shutil.copy(sty, H / 'shigley-tikz.sty')
    (H / 'dcl-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
    r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'dcl-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-2500:]); raise SystemExit(1)
    (H / 'fig').mkdir(exist_ok=True)
    for i, (n, _) in enumerate(FIGS, 1):
        subprocess.run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), 'dcl-union-cinta-puente.pdf', f'fig/dcl-{n}.svg'], cwd=H, check=True)
    subprocess.run(['pdftocairo', '-svg', 'fig/fig_dce.pdf', 'fig/fig_dce.svg'], cwd=H, check=True)
    print('OK', [n for n, _ in FIGS])
