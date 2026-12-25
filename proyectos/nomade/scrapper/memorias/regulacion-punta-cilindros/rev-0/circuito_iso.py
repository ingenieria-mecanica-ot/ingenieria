"""Circuito hidráulico de la regulación de la punta, con símbolos ISO 1219-1 (plantillas/iso1219-tikz.sty).
Disposición según ISO 1219-2:1995 §4.3.5: fuente de energía abajo a la izquierda, mando hacia arriba,
actuadores arriba. Los componentes se identifican con códigos (tabla COMPONENTES).
circuito('reg'): montaje, regulando (se acorta el vínculo, sube la punta). circuito('serv'): servicio.
"""

PRES, RET = 'line width=1.5pt,red!75!black', 'line width=1.3pt,blue!65!black'
TRABA_OFF, TRABA_ON = 'black!30', 'green!45!black'

COMPONENTES = [  # (código, componente, dato)
    ('1', 'Grupo de bomba de mano Moro 60133', 'doble efecto, 25 cm³ por bombeada, depósito 5 l'),
    ('1.1', 'Depósito', 'del grupo de bomba'),
    ('1.2', 'Bomba manual de cilindrada fija', 'hasta 300 bar'),
    ('1.3', 'Antirretorno de la bomba', 'del grupo de bomba'),
    ('1.4', 'Limitadora de presión', 'tarada a 150 bar'),
    ('1.5', 'Distribuidor 4/3 de palanca, centrado por muelles', 'centro: A, B y T unidos; P bloqueada'),
    ('2', 'Acoples rápidos con antirretorno (2)', 'se cierran solos al desacoplar'),
    ('3', 'Manómetro', '0 a 250 bar, en la línea A'),
    ('4', 'Llaves de paso (2 por cilindro)', 'aíslan un lado para corregirlo'),
    ('5', 'Bloqueo doble pilotado (1 por cilindro)', 'atornillado en los puertos del cilindro'),
    ('6', 'Cilindro de doble efecto ALECAR CD 6020 H 80/36/220 (1 por lado)', 'ISO 6020/2, horquillas Ø28, G¾'),
    ('7', 'Traba mecánica (no hidráulica)', '2 PL 2½″ × ½″ + M20, entre los mismos pernos'),
]


def tag(x, y, t, pos='right'):
    return rf"\node[fp etiqueta,{pos}] at ({x},{y}) {{\textbf{{{t}}}}};"


def rama(c, y0, a, b, reg, primera):
    """Una rama por cilindro. c = eje del cilindro; y0 = base de los antirretornos pilotados."""
    t = y0 + 0.9                       # salida superior del bloqueo
    base = t + 1.0                     # base del cilindro
    g = [  # líneas desde la distribución hasta el bloqueo, con llaves de paso
        rf"\draw[{a}] ({c-0.6},8.2) -- ({c-0.6},{y0}); \draw[{b}] ({c+0.6},8.6) -- ({c+0.6},{y0});",
        rf"\fpllave{{({c-0.6},{y0-0.9})}}{{1}} \fpllave{{({c+0.6},{y0-0.9})}}{{1}}",
        tag(c + 0.75, y0 - 0.9, '4'),
        # bloqueo doble pilotado: el antirretorno de A lo pilota B y viceversa
        rf"\draw[fp conjunto] ({c-1.15},{y0-0.5}) rectangle ({c+1.15},{y0+0.85});",
        rf"\fpantirretornopil{{({c-0.6},{y0+0.35})}}{{-1}} \fpantirretornopil{{({c+0.6},{y0+0.35})}}{{1}}",
        rf"\draw[fp piloto] ({c+0.6},{y0-0.15}) -- ({c-1.0},{y0-0.15}) -- ({c-1.0},{y0+0.25}) -- ({c-0.95},{y0+0.25});",
        rf"\draw[fp piloto] ({c-0.6},{y0-0.4}) -- ({c+1.0},{y0-0.4}) -- ({c+1.0},{y0+0.25}) -- ({c+0.95},{y0+0.25});",
        rf"\fpunion{{{c+0.6},{y0-0.15}}} \fpunion{{{c-0.6},{y0-0.4}}}",
        tag(c + 1.15, y0 + 0.65, '5'),
        # del bloqueo al cilindro: A a la cámara anular, B a la cámara del pistón (puertos a la izquierda)
        rf"\draw[{a}] ({c-0.6},{y0+0.7}) -- ({c-0.6},{t+0.25}) -- ({c-1.3},{t+0.25}) -- ({c-1.3},{base+2.6}) -- ({c-0.5},{base+2.6});",
        rf"\draw[{b}] ({c+0.6},{y0+0.7}) -- ({c+0.6},{t+0.55}) -- ({c-0.9},{t+0.55}) -- ({c-0.9},{base+0.3}) -- ({c-0.5},{base+0.3});",
        rf"\fpcilindro{{({c},{base})}}{{0.45}}{{{'red!18' if reg else 'white'}}}",
        tag(c - 0.05, base + 4.25, '6', 'above'),
        # traba mecánica en paralelo con el cilindro, entre el ojo de la base y el del vástago
        rf"\draw[line width=2.6pt,{TRABA_OFF if reg else TRABA_ON}] ({c+0.1},{base-0.2}) -- ({c+1.2},{base-0.2}) -- ({c+1.2},{base+4.0}) -- ({c+0.1},{base+4.0});",
        rf"\fill[{TRABA_OFF if reg else TRABA_ON}] ({c+1.2},{base+1.2}) circle (2.6pt) ({c+1.2},{base+2.6}) circle (2.6pt);",
        tag(c + 1.3, base + 1.9, r"7}\\{\mdseries " + ('floja' if reg else 'apretada')),
    ]
    if primera:
        g.append(rf"\fpunion{{{c-0.6},8.2}} \fpunion{{{c+0.6},8.6}}")
    return g


def circuito(modo):
    reg = modo == 'reg'
    a = PRES if reg else 'fp trabajo'          # línea A: cámara anular (sostiene la carga al regular)
    b = RET if reg else 'fp trabajo'           # línea B: cámara del pistón
    g = [r"\begin{tikzpicture}[x=1.0cm,y=1.0cm]"]
    if reg:
        g += [r"\draw[fp conjunto] (-0.6,-0.1) rectangle (5.1,5.8);", tag(-0.55, 5.55, '1'),
              r"\fpdeposito{(0.9,0.3)} \fpbombamano{(0.9,1.3)} \draw[fp trabajo] (0.9,0.55) -- (0.9,0.75);",
              tag(1.2, 0.2, '1.1'), tag(1.3, 1.3, '1.2'),
              r"\fpantirretorno{(0.9,2.45)}{0}", tag(0.75, 2.45, '1.3', 'left'),
              rf"\draw[{a}] (0.9,1.85) -- (0.9,2.1); \draw[{a}] (0.9,2.8) -- (0.9,3.4) -- (2.75,3.4) -- (2.75,4.3);",
              r"\fpunion{2.2,3.4} \draw[fp trabajo] (2.2,3.4) -- (2.2,2.85); \begin{scope}[rotate around={180:(2.2,2.35)}]\fplimitadora{(2.2,2.35)}\end{scope}",
              r"\draw[fp trabajo] (2.2,1.85) -- (2.2,0.55); \fpdeposito{(2.2,0.3)}", tag(2.3, 1.55, '1.4'),
              rf"\draw[{b}] (3.25,4.3) -- (3.25,0.55); \fpdeposito{{(3.25,0.3)}}",
              r"\fpdistcuatrotres{(3.0,4.8)}{1}", tag(4.5, 5.5, '1.5', 'above')]
    else:
        g += [r"\node[fp etiqueta,draw,fp conjunto,align=center] at (1.3,5.4) {grupo de bomba 1\\y mangueras\\retirados};"]
    g += [rf"\draw[{a}] (2.75,5.3) -- (2.75,6.6); \draw[{b}] (3.25,5.3) -- (3.25,6.6);" if reg else "",
          rf"\fpacople{{(2.75,7.0)}}{{{1 if reg else 0}}} \fpacople{{(3.25,7.0)}}{{{1 if reg else 0}}}",
          tag(3.4, 7.0, '2'),
          rf"\draw[{a}] (2.75,7.4) -- (2.75,8.2); \draw[{b}] (3.25,7.4) -- (3.25,8.6);",
          r"\fpunion{2.75,7.8} \draw[fp trabajo] (2.75,7.8) -- (2.0,7.8); \fpmanometro{(1.78,7.8)}",
          tag(1.5, 7.8, '3', 'left')]
    xs = (6.6, 11.6)
    g += [rf"\draw[{a}] (2.75,8.2) -- ({xs[1]-0.6},8.2); \draw[{b}] (3.25,8.6) -- ({xs[1]+0.6},8.6);"]
    for k, c in enumerate(xs):
        g += rama(c, 10.0, a, b, reg, k == 0)
    g += [r"\node[fp etiqueta] at (6.6,17.2) {lado $+x$}; \node[fp etiqueta] at (11.6,17.2) {lado $-x$};"]
    if reg:
        g += [r"\draw[line width=1.5pt,red!75!black] (6.4,1.4) -- (7.0,1.4); \node[fp etiqueta,right] at (7.0,1.4) {presión (línea A: cámara anular, sostiene la carga)};",
              r"\draw[line width=1.3pt,blue!65!black] (6.4,0.9) -- (7.0,0.9); \node[fp etiqueta,right] at (7.0,0.9) {retorno al depósito (línea B)};",
              r"\draw[fp piloto] (6.4,0.4) -- (7.0,0.4); \node[fp etiqueta,right] at (7.0,0.4) {pilotaje};",
              r"\draw[fp conjunto] (6.4,-0.1) -- (7.0,-0.1); \node[fp etiqueta,right] at (7.0,-0.1) {límite de conjunto};"]
    g.append(r"\end{tikzpicture}")
    return "\n".join(x for x in g if x)


def tabla_componentes():
    filas = "\n".join(rf"{c} & {n} & {d}\\" for c, n, d in COMPONENTES)
    return (r"\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule Código & Componente & Dato\\\midrule"
            + "\n" + filas + r"\bottomrule\end{tabularx}\end{center}")


if __name__ == '__main__':
    import subprocess, os, sys
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    doc = (r"\documentclass{article}\usepackage[a4paper,margin=1.5cm]{geometry}\usepackage[utf8]{inputenc}"
           r"\usepackage{iso1219-tikz,booktabs,tabularx}\begin{document}\centering "
           + circuito('reg') + r"\par\vspace{5mm}" + circuito('serv') + r"\end{document}")
    open(os.path.join(out, 'prueba_circuito.tex'), 'w').write(doc)
    pl = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../../../plantillas'))
    r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'prueba_circuito.tex'], cwd=out,
                       env=dict(os.environ, TEXINPUTS='.:' + pl + ':'), capture_output=True, text=True)
    print('rc', r.returncode, [l for l in r.stdout.split('\n') if l.startswith('!')][:3])
