"""Esquemas tipo plano (shigley-tikz.sty) del nudo G: elevación en el plano de G9, corte transversal en el plano de
G7 y G6, y planta en el plano de G5. Geometría del STEP (calc.py), mm; origen en el punto de trabajo (PT).
Soldaduras con símbolo ISO 2553 (sistema A): cateto z, largo, ambos lados cuando la chapa lleva filete en sus dos caras."""
import math
import calc as K

S = 0.017                       # cm por mm
f = lambda v: f'{v:.2f}'


def pt(x, y): return f'({f(x*S)},{f(y*S)})'
def poly(P, st): return f'\\draw[{st}] ' + '--'.join(pt(*p) for p in P) + '--cycle;'
def rect(x0, y0, x1, y1, st): return f'\\draw[{st}] {pt(x0,y0)} rectangle {pt(x1,y1)};'
def linea(P, st='sg/visible'): return f'\\draw[{st}] ' + '--'.join(pt(*p) for p in P) + ';'
def cota(a, b, d, txt, opt=''): return f'\\sgcota[{opt}]{{{f(a[0]*S)},{f(a[1]*S)}}}{{{f(b[0]*S)},{f(b[1]*S)}}}{{{d}}}{{{txt}}}'
def cordon(a, b): return f'\\draw[soldadura,line width=2.2pt,draw=sgSold!80!black] {pt(*a)}--{pt(*b)};'


def lbl(p, q, txt):
    """Rótulo en q con flecha a p; el texto queda del lado opuesto a la flecha."""
    anchor = 'east' if p[0] > q[0] else 'west'
    return (f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {pt(*q)}--{pt(*p)};'
            f'\\node[rotulo pieza,anchor={anchor}] at {pt(*q)} {{{txt}}};')


def simb(flecha, q, izq, der, largo=2.3, ambos=True, alrededor=False):
    """ISO 2553 sistema A: flecha a la junta desde un extremo de la línea de referencia llena (largo en cm). Filete
    (triángulo) del lado de la flecha, debajo de la línea; si la soldadura es simétrica (las dos caras de la chapa),
    también arriba y sin línea de identificación de trazos. Cateto a la izquierda del símbolo, largo a la derecha."""
    sg = 1 if flecha[0] <= q[0] else -1                  # la línea de referencia sale hacia el lado opuesto a la flecha
    x0 = 0 if sg > 0 else -largo
    o = [f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {pt(*q)}--{pt(*flecha)};',
         f'\\begin{{scope}}[shift={{{pt(*q)}}}]',
         f'\\draw[sg/fina] ({x0:.2f},0)--({x0+largo:.2f},0);']
    if not ambos:
        o.append(f'\\draw[sg/fina,dashed] ({x0:.2f},0.07)--({x0+largo:.2f},0.07);')
    xt = x0 + 0.42 * largo
    o.append(f'\\filldraw[sg/fina,fill=white] ({xt:.2f},0)--({xt:.2f},-0.17)--({xt+0.17:.2f},0)--cycle;')
    if ambos:
        o.append(f'\\filldraw[sg/fina,fill=white] ({xt:.2f},0)--({xt:.2f},0.17)--({xt+0.17:.2f},0)--cycle;')
    if alrededor:
        o.append(f'\\draw[sg/fina] ({0:.2f},0) circle (0.07);')
    o.append(f'\\node[anchor=north east,font=\\scriptsize,inner sep=1pt] at ({xt-0.03:.2f},-0.02) {{{izq}}};')
    o.append(f'\\node[anchor=north west,font=\\scriptsize,inner sep=1pt] at ({xt+0.2:.2f},-0.02) {{{der}}};')
    o.append('\\end{scope}')
    return '\n'.join(o)


def tubo(u, s0, s1, B):
    """Contorno de un tubo de lado B sobre el eje u desde s0 hasta s1 (línea de corte en s1)."""
    n = (-u[1], u[0])
    P = [(s0 * u[0] + k * B / 2 * n[0], s0 * u[1] + k * B / 2 * n[1]) for k in (-1, 1)]
    Q = [(s1 * u[0] + k * B / 2 * n[0], s1 * u[1] + k * B / 2 * n[1]) for k in (1, -1)]
    return (f'\\draw[sg/visible,fill=sgAcero!25] {pt(*P[0])}--{pt(*P[1])}--{pt(*Q[0])} '
            f'decorate[decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}]{{--{pt(*Q[1])}}}--cycle;'
            f'\\draw[eje] {pt(0,0)}--{pt((s1+15)*u[0], (s1+15)*u[1])};')


def eje_dir(th, sx=1, sy=-1):
    return (sx * math.sin(math.radians(th)), sy * math.cos(math.radians(th)))


def vista_long():
    """Elevación en el plano del alma del HEB (G9): u hacia la luz, v hacia arriba."""
    o = [r'\begin{tikzpicture}']
    o.append(rect(-170, -60, 330, 60, 'perfil'))
    o.append(linea([(-170, 49), (330, 49)])); o.append(linea([(-170, -49), (330, -49)]))
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] {pt(330,-60)}--{pt(330,60)};')
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] {pt(-170,-60)}--{pt(-170,60)};')
    o.append(rect(-40, -300, 40, -60, 'perfil'))
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] {pt(-40,-300)}--{pt(40,-300)};')
    P = [(x, -y) for x, y in K.G9['poli']]
    o.append(poly(P, 'chapa vista'))
    u = eje_dir(K.TH_RISA['G9'])
    o.append(tubo(u, K.S_END['G9'], 330, 80))
    o.append(cordon((50, -60), (211.3, -60))); o.append(cordon((40, -70), (40, -204.5)))
    o.append(cordon((-40, -60), (40, -60)))
    o.append(f'\\draw[eje] {pt(0,-345)}--{pt(0,80)};'); o.append(f'\\draw[eje] {pt(-185,0)}--{pt(345,0)};')
    o.append(f'\\fill {pt(0,0)} circle (1.3pt); \\node[rotulo,anchor=south east] at {pt(-3,2)} {{PT}};')
    o.append(simb((150, -60), (230, 110), 'z6', '161,3'))
    o.append(simb((40, -150), (-110, -170), 'z6', '134,5'))
    o.append(simb((-20, -60), (-110, -95), 'z6', '4$\\times$80', ambos=False, alrededor=True))
    o.append(simb((172.6, -108.8), (300, -340), 'z6', f'4$\\times${K.G9["Lov"]:.1f}'.replace('.', ',')))
    o.append(cota((40, -204.5), (211.3, -204.5), -1.2, '171,3'))
    o.append(cota((211.3, -60), (211.3, -204.5), 1.6, '144,5'))
    o.append(lbl((-120, 30), (-200, 110), 'riel HEB 120'))
    o.append(lbl((-20, -260), (-110, -260), 'columna 80'))
    o.append(lbl((190, -80), (390, -100), 'G9'))
    o.append(lbl((240, -200), (390, -170), 'diagonal Pratt 80'))
    o.append(f'\\draw[sg/fina] {pt(0,-110)} arc[start angle=-90, end angle={-90+K.TH_RISA["G9"]:.2f}, radius={f(110*S)}];')
    ang = f'{K.TH_RISA["G9"]:.1f}'.replace('.', '{,}')
    o.append(f'\\node[rotulo,font=\\scriptsize] at {pt(40,-130)} {{{ang}°}};')
    o.append(r'\end{tikzpicture}')
    return '\n'.join(o)


def vista_trans():
    """Corte transversal en el plano de la columna (G7 y G6): u hacia el exterior del puente, v hacia arriba."""
    o = [r'\begin{tikzpicture}']
    o.append(rect(-60, 49, 60, 60, 'perfil corte')); o.append(rect(-60, -60, 60, -49, 'perfil corte'))
    o.append(rect(-3.25, -49, 3.25, 49, 'perfil corte'))
    o.append(rect(-66.35, -47, -60, 47, 'chapa corte inv'))
    o.append(poly([(-16.2, -47), (-5.2, -36), (-5.2, 36), (-16.2, 47), (-60, 47), (-60, -47)], 'chapa vista'))
    o.append(rect(-260, -40, -66.35, 40, 'perfil'))
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] {pt(-260,-40)}--{pt(-260,40)};')
    o.append(rect(-40, -470, 40, -60, 'perfil'))
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] {pt(-40,-470)}--{pt(40,-470)};')
    o.append(poly([(-x, -y) for x, y in K.G7['poli']], 'chapa vista'))
    o.append(poly([(x, -y) for x, y in K.G6['poli']], 'chapa vista'))
    o.append(tubo(eje_dir(K.TH_RISA['G7'], sx=-1), K.S_END['G7'], 420, 80))
    o.append(tubo(eje_dir(K.TH_G6_CAD), K.S_END['G6'], 480, 80))
    o.append(cordon((-74.4, -40), (-158.1, -40))); o.append(cordon((-40, -68), (-40, -187.7)))
    o.append(cordon((40, -70), (40, -421)))
    o.append(f'\\draw[eje] {pt(0,-485)}--{pt(0,80)};')
    o.append(f'\\fill {pt(0,0)} circle (1.3pt); \\node[rotulo,anchor=south west] at {pt(5,2)} {{PT}};')
    o.append(simb((-120, -40), (-300, 120), 'z6', '83,7'))
    o.append(simb((-40, -175), (-300, -165), 'z6', '119,7'))
    o.append(simb((40, -200), (260, -120), 'z6', '351'))
    o.append(simb((-66.35, 30), (-160, 170), 'z6', 'K5', ambos=False, alrededor=True))
    o.append(simb((-180, -200), (-330, -400), 'z6', f'4$\\times${K.G7["Lov"]:.1f}'.replace('.', ',')))
    o.append(simb((150, -400), (260, -440), 'z6', f'4$\\times${K.G6["Lov"]:.1f}'.replace('.', ',')))
    o.append(cota((-40, -187.7), (-158.1, -187.7), 2.0, '118,1'))
    o.append(cota((-158.1, -40), (-158.1, -187.7), -1.0, '147,7'))
    o.append(cota((40, -421), (168.4, -421), -1.6, '128,4'))
    o.append(cota((168.4, -60), (168.4, -421), 1.0, '361'))
    o.append(lbl((30, 55), (120, 120), 'riel HEB 120'))
    o.append(lbl((-63, 40), (-100, 90), 'R-ALA'))
    o.append(lbl((-30, 10), (110, 30), 'R-AL'))
    o.append(lbl((-230, 20), (-300, 60), 'transversal 80'))
    o.append(lbl((-140, -60), (-300, -40), 'G7'))
    o.append(poly([(40, -225.5), (140, -225.5), (140, -231.9), (40, -231.9)], 'chapa vista'))      # nervio D-130
    o.append(lbl((130, -228.7), (260, -185), 'nervios 25$\\times$6,35'))
    o.append(lbl((60, -300), (260, -300), 'G6 (N43, N47)'))
    o.append(lbl((-20, -440), (-160, -470), 'columna 80'))
    o.append(lbl((-230, -300), (-330, -300), 'cruz vertical 80'))
    o.append(lbl((120, -440), (260, -500), 'refuerzo 80'))
    o.append(r'\end{tikzpicture}')
    return '\n'.join(o)


def vista_planta():
    """Planta en el plano de G5 (eje del HEB): u hacia la luz, w hacia el interior del puente."""
    o = [r'\begin{tikzpicture}']
    o.append(rect(-120, -3.25, 300, 3.25, 'perfil corte'))
    o.append(rect(-100, 60, 250, 66.35, 'chapa corte inv'))
    o.append(rect(-40, 66.35, 40, 260, 'perfil'))
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] {pt(-40,260)}--{pt(40,260)};')
    o.append(rect(-40, -40, 40, 40, 'sg/oculta'))
    o.append(poly(K.G5['poli'], 'chapa vista'))
    o.append(tubo(eje_dir(K.TH_RISA['G5'], sy=1), K.S_END['G5'], 380, 50))
    o.append(cordon((50, 66.4), (190.2, 66.4))); o.append(cordon((40, 76.4), (40, 156.4)))
    o.append(f'\\fill {pt(0,0)} circle (1.3pt); \\node[rotulo,anchor=north east] at {pt(-3,-6)} {{PT}};')
    o.append(simb((120, 66.4), (230, -60), 'z6', '140,2'))
    o.append(simb((40, 120), (-60, 300), 'z6', '80'))
    o.append(simb((230, 200), (340, 120), 'z6', f'4$\\times${K.G5["Lov"]:.1f}'.replace('.', ',')))
    o.append(cota((40, 156.4), (190.2, 156.4), 1.0, '150,2'))
    o.append(cota((190.2, 66.4), (190.2, 156.4), -1.6, '90'))
    o.append(lbl((-90, 0), (-160, -50), 'alma del HEB'))
    o.append(lbl((-80, 63), (-170, 70), 'R-ALA'))
    o.append(lbl((-20, 200), (-150, 230), 'transversal 80'))
    o.append(lbl((100, 100), (140, 300), 'G5'))
    o.append(lbl((300, 230), (380, 260), 'cruz 50'))
    o.append(r'\end{tikzpicture}')
    return '\n'.join(o)


def figura():
    fig = lambda body, cap, lab: (r"\begin{figure}[H]\centering" + "\n" + body + "\n" + rf"\caption{{{cap}}}\label{{{lab}}}\end{{figure}}" + "\n")
    nota = (r' Cotas en mm desde bordes de pieza; geometría del STEP. Soldaduras: símbolo ISO 2553, sistema A ($z$ = cateto; a la '
            r'derecha, largo del filete; doble triángulo: filete en las dos caras de la chapa; círculo: todo alrededor).')
    return (fig(vista_long(), 'Nudo NS-7, elevación en el plano del alma del riel (chapa G9).' + nota, 'fig:esqG1') +
            fig(vista_trans(), 'Nudo NS-7, corte transversal por el eje de la columna (chapas G7 y G6; G6 y el refuerzo solo en N43 y N47).' + nota, 'fig:esqG2') +
            fig(vista_planta(), 'Nudo NS-7, planta por el eje del riel (chapa G5).' + nota, 'fig:esqG3'))


if __name__ == '__main__':
    print(figura())
