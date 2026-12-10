"""Detalles tipo plano (esquema Shigley) de los dos apoyos de la cinta: deslizante (opción C) y fijo (½″, D-72).
Uso: python3 detalles.py  -> detalles-union-cinta-puente.tex / .pdf (shigley-tikz.sty, logo Laurus).
Geometría: STEP UCP del 9 dic + decisiones D-69, D-71, D-72 y opción C. Medidas en mm; escala de dibujo S cm/mm.
Ejes del dibujo: corte transversal = mirando a lo largo de la cinta (x = transversal del puente, a lo largo del TS);
vista lateral = mirando a lo largo del TS desde el lado de la UPN (x = a lo largo de la cinta)."""
import subprocess, shutil
from pathlib import Path
H = Path(__file__).resolve().parent
S = 0.027                        # cm por mm
f = lambda v: f'{v:.2f}'
def pt(x, y): return f'({f(x*S)},{f(y*S)})'
def rect(x0, y0, x1, y1, st): return f'\\draw[{st}] {pt(x0,y0)} rectangle {pt(x1,y1)};'
def tri(a, b, c, st='soldadura'): return f'\\filldraw[{st}] {pt(*a)}--{pt(*b)}--{pt(*c)}--cycle;'
def cota(a, b, d, txt, opt=''): return f'\\sgcota[{opt}]{{{f(a[0]*S)},{f(a[1]*S)}}}{{{f(b[0]*S)},{f(b[1]*S)}}}{{{d}}}{{{txt}}}'
def lbl(p, q, txt, anchor=None):
    # el texto queda del lado opuesto a la flecha, para que la línea guía no lo cruce
    anchor = anchor or ('east' if p[0] > q[0] else 'west')
    return (f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {pt(*q)}--{pt(*p)};'
            f'\\node[rotulo,anchor={anchor},align=left,fill=white,fill opacity=.85,text opacity=1] at {pt(*q)} {{{txt}}};')
def wsym(p, q, z, z2=None, ref='', todo=False, d=None):
    """Símbolo de soldadura de filete (convención ISO 2553, sistema A). p: junta (mm de modelo); q: codo (mm de modelo).
    z: cateto del lado de la flecha; z2: cateto del lado opuesto (None = solo lado de la flecha); ref: texto en la cola."""
    d = d or (1 if q[0] >= p[0] else -1)          # la línea de referencia sale hacia afuera de la junta
    X, Y = q[0]*S, q[1]*S; L = 1.45; h = 0.17; g = 0.07
    xe = X + d*L
    o = [f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] ({X:.3f},{Y:.3f})--{pt(*p)};',
         f'\\draw[line width=0.45pt] ({X:.3f},{Y:.3f})--({xe:.3f},{Y:.3f});',
         ]
    if z2:
        g = 0.0                                    # filete a los dos lados (simétrico): sin línea de identificación
    else:
        o.append(f'\\draw[line width=0.35pt,dash pattern=on 1.2pt off 0.8pt] ({X:.3f},{Y-g:.3f})--({xe:.3f},{Y-g:.3f});')
    xt = X + d*0.62                                # pierna vertical del triángulo; hipotenusa hacia la cola
    o.append(f'\\draw[line width=0.45pt] ({xt:.3f},{Y:.3f})--({xt:.3f},{Y+h:.3f})--({xt+h:.3f},{Y:.3f});')
    o.append(f'\\node[font=\\scriptsize,anchor=south east,inner sep=0.5pt] at ({xt-0.03:.3f},{Y:.3f}) {{z{z}}};')
    if z2:
        o.append(f'\\draw[line width=0.45pt] ({xt:.3f},{Y-g:.3f})--({xt:.3f},{Y-g-h:.3f})--({xt+h:.3f},{Y-g:.3f});')
        o.append(f'\\node[font=\\scriptsize,anchor=north east,inner sep=0.5pt] at ({xt-0.03:.3f},{Y-g:.3f}) {{z{z2}}};')
    if todo:
        o.append(f'\\draw[line width=0.45pt] ({X:.3f},{Y:.3f}) circle (0.07);')
    if ref:
        o.append(f'\\draw[line width=0.45pt] ({xe:.3f},{Y:.3f})--({xe+d*0.12:.3f},{Y+0.1:.3f}) ({xe:.3f},{Y:.3f})--({xe+d*0.12:.3f},{Y-0.1:.3f});')
        o.append(f'\\node[font=\\scriptsize,anchor={"west" if d > 0 else "east"},align=left,inner sep=1pt] at ({xe+d*0.14:.3f},{Y:.3f}) {{{ref}}};')
    return '\n'.join(o)

TS = 80.0                       # TS 80×80×6,35; el alto del poste (cara del TS a cara inferior del asiento) va en cada tipo: T['HP']
TP = 6.35
UPN = dict(h=140, b=60, tw=7, tf=10)

def corte(T):
    """Corte transversal (mirando a lo largo de la cinta)."""
    t, (xa0, xa1), xc = T['t'], T['asiento_x'], T['chapa_x']; HP = T['HP']
    ya = HP + t                                   # cara superior del asiento
    o = []
    o.append(rect(-170, -TS, 170, 0, 'perfil'))                      # TS a lo largo (vista)
    o.append(f'\\draw[sg/oculta] {pt(-170,-TS+TP)}--{pt(170,-TS+TP)} {pt(-170,-TP)}--{pt(170,-TP)};')
    o.append(f'\\node[rotulo pieza] at {pt(120,-TS/2)} {{TS 80×80×6,35}};')
    o.append(rect(-25, -60, 25, 90, 'chapa vista'))                  # cubrejunta (cara del poste, frente)
    o.append(rect(-40, 0, 40, HP, 'perfil'))                         # poste
    o.append(rect(-25, -60, 25, 90, 'sg/fina'))
    for s in (1, -1):                                                # cartelas 65×65 (G10)
        o.append(f'\\filldraw[chapa vista] {pt(40*s,0)}--{pt(105*s,0)}--{pt(40*s,65)}--cycle;')
    o.append(rect(xa0, HP, xa1, ya, 'chapa corte'))                  # asiento
    o.append(rect(xc[0], ya, xc[1], ya + 80, 'chapa corte inv'))     # chapa vertical
    # filetes chapa–asiento y asiento–poste
    wi, wo, wp = T['w_in'], T['w_out'], T['w_poste']
    yb = ya                                                          # base de la UPN
    if T.get('calce'):
        c0, c1 = T['calce']
        o.append(rect(c0, ya, c1, ya + TP, 'chapa corte fina'))
        yb = ya + TP
    xw = xc[1]                                                       # alma de la UPN contra la chapa vertical
    u = UPN
    o.append(f'\\draw[sg/oculta] {pt(xw,yb)}--{pt(xw+u["b"],yb)}--{pt(xw+u["b"],yb+u["tf"])}--{pt(xw+u["tw"],yb+u["tf"])}--'
             f'{pt(xw+u["tw"],yb+u["h"]-u["tf"])}--{pt(xw+u["b"],yb+u["h"]-u["tf"])}--{pt(xw+u["b"],yb+u["h"])}--{pt(xw,yb+u["h"])}--cycle;')
    o.append(f'\\node[rotulo pieza] at {pt(xw+38,yb+u["h"]/2)} {{UPN 140}};')
    o.append(f'\\node[rotulo,text=black!60] at {pt(xw+38,yb+u["h"]/2-14)} {{(cinta)}};')
    # bulón horizontal a 40 sobre la base de la UPN (con calce: 46,35 sobre el asiento; la arandela libra el radio de raíz del ala)
    yB = yb + 40; L0 = xc[0] - (8 if T['arandela'] else 0)
    if T['arandela']:
        o.append(rect(L0, yB - 25, xc[0], yB + 25, 'arandela'))
    o.append(rect(L0 - 13, yB - 15, L0, yB + 15, 'hex'))
    o.append(rect(L0, yB - 10, xw + u['tw'] + 22, yB + 10, 'bulon'))
    o.append(rect(xw + u['tw'], yB - 15, xw + u['tw'] + 16, yB + 15, 'hex'))
    o.append(f'\\draw[eje] {pt(L0-20,yB)}--{pt(xw+u["tw"]+30,yB)};')
    o.append(f'\\draw[eje] {pt(0,-TS-12)}--{pt(0,ya+95)};')
    # cotas (desde bordes de pieza)
    o.append(cota((xa0, HP), (xa1, HP), -0.35, f'{xa1-xa0:g}', 'pos=1,right=2pt'))
    o.append(cota((-40, 0), (40, 0), -0.0001 - 3.0, '80'))
    o.append(cota((xa1, HP), (xa1, ya), -0.45, T['t_txt'], 'right'))
    o.append(cota((xc[0], ya), (xc[0], ya + 80), 0.0001 + 1.9, '80'))
    o.append(cota((xc[0], ya), (xc[0], yB), 0.0001 + 0.9, f'{yB-ya:g}'.replace('.', ',')))
    o.append(cota((-40, 0), (-40, HP), 0.0001 + 2.4, f'{HP:g}'.replace('.', ',')))
    o.append(cota((-105, 0), (-40, 0), 0.0001 + 0.45, '65'))
    o.append(cota((-40, 0), (-40, 65), 0.0001 + 0.5, '65'))
    o.append(cota((40, ya), (xa1, ya), 0.0001 + 0.1, f'{xa1-40:g}') if xa1 - 40 > 1 else '')
    # rótulos de piezas (el texto queda del lado opuesto a la flecha)
    o.append(lbl((xa1 - 5, HP + t/2), (xa1 + 60, HP - 30), T['asiento_txt']))
    o.append(lbl((xc[0] + 2, ya + 70), (-115, ya + 150), T['chapa_txt']))
    o.append(lbl((L0 - 6, yB + 14), (-115, ya + 112), T['bulon_txt']))
    o.append(lbl((80, 15), (150, 40), 'cartela 65×65×6,35 (×2)'))
    o.append(lbl((0, -40), (60, -128), 'cubrejunta 50×150×6,35 (×2): 60 sobre el TS, 90 sobre el poste'))
    if T.get('calce'):
        c0, c1 = T['calce']
        o.append(lbl((c1 - 4, ya + TP/2), (xa1 + 60, ya + 35), 'calce 20×180×6,35, a 1 del filete de la chapa'))
    # soldaduras: símbolo ISO 2553 (z = cateto del filete, en mm)
    o.append(wsym((xc[0] - 1, ya + 1.5), (xc[0] - 55, ya - 32), T['w_out'], T['w_in'], 'W7/W8 (chapa vertical–asiento, 200)'))
    o.append(wsym((-41, HP - 1.5), (-95, HP - 75), T['w_poste'], None, T['w6_ref'], todo=T['w6_todo']))
    if T.get('calce'):
        o.append(wsym((c1 + 1, ya + 1.5), (xa1 + 60, ya + 85), 5, None, 'W9 (calce–asiento)'))
    o.append(wsym((41, 40), (115, 115), 5, 5, 'W2/W3 (cartela–poste y –TS)'))
    o.append(wsym((32, 0.8), (195, -25), 6, None, 'W1 (poste–TS)', todo=True))
    o.append(wsym((-25, -30), (-195, -45), 5, None, 'W4/W5 (cubrejunta)', d=-1))
    return '\n'.join(x for x in o if x)

def lateral(T):
    """Vista lateral (mirando a lo largo del TS, desde el lado de la UPN)."""
    t = T['t']; HP = T['HP']; ya = HP + t
    o = []
    o.append(rect(-40, -TS, 40, 0, 'perfil corte'))                  # TS en corte
    o.append(rect(-40 + TP, -TS + TP, 40 - TP, -TP, 'chapa vista'))
    o.append(f'\\fill[white] {pt(-40+TP,-TS+TP)} rectangle {pt(40-TP,-TP)}; \\draw[sg/visible] {pt(-40+TP,-TS+TP)} rectangle {pt(40-TP,-TP)};')
    o.append(rect(-40, 0, 40, HP, 'perfil'))                         # poste
    for s in (1, -1):                                                # cubrejuntas de canto
        o.append(rect(40*s, -60, (40 + TP)*s, 90, 'chapa corte'))
    o.append(rect(-TP/2, 0, TP/2, 65, 'sg/oculta'))                  # cartela del lado de la vista (de canto)
    o.append(rect(-100, HP, 100, ya, 'chapa vista'))                 # asiento
    o.append(rect(-100, ya, 100, ya + 80, 'chapa vista'))            # chapa vertical (de frente)
    yB = ya + 40 + (TP if T.get('calce') else 0)
    for xb in T['bulones_x']:
        if T['colisa']:
            L = T['colisa']; r = 11
            o.append(f'\\draw[sg/visible,fill=white] {pt(xb-L/2+r,yB-r)}--{pt(xb+L/2-r,yB-r)} arc[start angle=-90,end angle=90,radius={f(r*S)}]'
                     f'--{pt(xb-L/2+r,yB+r)} arc[start angle=90,end angle=270,radius={f(r*S)}]--cycle;')
        else:
            o.append(f'\\draw[sg/visible,fill=white] {pt(xb,yB)} circle ({f(11*S)});')
        o.append(f'\\sgcentro{{{f(xb*S)},{f(yB*S)}}}{{{f(18*S)}}}')
    if T.get('calce'):
        o.append(rect(-90, ya, 90, ya + TP, 'chapa vista'))
        o.append(cota((-90, ya + TP), (90, ya + TP), 0.0001 + 0.35, '180'))
    o.append(f'\\draw[eje] {pt(0,-TS-12)}--{pt(0,ya+95)};')
    o.append(cota((-100, ya + 80), (100, ya + 80), 0.0001 + 0.55, '200'))
    o.append(cota((-40, -TS), (40, -TS), -0.0001 - 0.5, '80'))
    o.append(cota((40 + TP, -60), (40 + TP, 0), -0.0001 - 0.6, '60'))
    o.append(cota((40 + TP, 0), (40 + TP, 90), -0.0001 - 0.6, '90'))
    if len(T['bulones_x']) == 2:
        o.append(cota((-60, yB), (60, yB), 0.75, '120'))
        o.append(cota((-100, yB), (-60, yB), 0.75, '40'))
    else:
        o.append(cota((-T['colisa']/2, yB), (T['colisa']/2, yB), 0.75, f'{T["colisa"]:g}'))
        o.append(cota((-100, yB), (-T['colisa']/2, yB), 0.75, f'{100 - T["colisa"]/2:g}'))
    o.append(lbl((-60, ya + 70), (110, ya + 120), 'chapa vertical (de frente)' + (f'\\\\colisa 22×{T["colisa"]:g} centrada' if T['colisa'] else f'\\\\2 agujeros Ø22'), 'west'))
    o.append(lbl((35, 110), (110, 140), 'poste 80×80×6,35'))
    o.append(lbl((44, 75), (110, 40), 'cubrejunta (de canto)'))
    o.append(lbl((30, -40), (110, -45), 'TS 80×80×6,35 (corte)'))
    return '\n'.join(o)

DESL = dict(nombre='Apoyo deslizante (20)', t=6.35, t_txt='6,35', asiento_x=(-47, 47), chapa_x=(-47, -40.65), w_in=5, w_out=5, w_poste=5,
            calce=(-34.65, -14.65), arandela=True, bulones_x=[0], colisa=50,
            asiento_txt='asiento 94×200×6,35\\\\(tubo 120×120×6,35)', chapa_txt='chapa vertical 80×200×6,35 (tubo 120)', HP=197.3,
            w6_ref='W6 (asiento–poste):\\\\caras planas, 4 × 54,6', w6_todo=False, bulon_txt='1 M20 10.9 sin pretensar (D-71)\\\\arandela-placa 8 sobre la colisa')
FIJO = dict(nombre='Apoyo fijo (2, extremo H: M306/M308)', t=12.7, t_txt='12,7', asiento_x=(-40, 60), chapa_x=(-40, -27.3), w_in=5, w_out=8, w_poste=6,
            calce=(-21.3, -1.3), arandela=False, bulones_x=[-60, 60], colisa=None,   # D-73: calce también en los fijos (la UPN chocaba con el filete 5)
            asiento_txt='asiento 100×200×½″ (D-72)', chapa_txt='chapa vertical 80×200×½″', HP=190.95,
            w6_ref='W6 (asiento–poste): todo el\\\\perímetro, sin cortar (D-69)', w6_todo=True, bulon_txt='2 M20 10.9 pretensados a 0,7\\,$R_{p0,2}$ (D-71)\\\\agujeros Ø22; caras sin pintura')

TAB = {
 'DESL': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, 197,3 sobre la cara del TS & F-24 & tubo 80×80\\
Cartelas G10 (2) & triángulo 65×65×6,35 & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 94×200×6,35 & F-24 & cara del tubo 120×120\\
Chapa vertical & 80×200×6,35, 1 colisa horizontal 22×50 centrada a 46,35 del asiento & F-24 & cara del tubo 120×120\\
Calce & 20×180×6,35, a 1 del filete 5 de la chapa & F-24 & tubo 120×120\\
Arandela-placa & 8 sobre la colisa (S-027) & F-24 & chapa 8\\
Bulón & 1 M20 10.9 + tuerca + arandela, sin pretensar & 10.9 & comercial\\\bottomrule\end{tabular}""",
 'FIJO': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, \textbf{190,95} sobre la cara del TS (6,35 menos que los deslizantes: la UPN queda a la misma altura, D-73) & F-24 & tubo 80×80\\
Cartelas G10 (2) & triángulo 65×65×6,35 & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 100×200×12,7 (½″) & F-24 & chapa láser\\
Chapa vertical & 80×200×12,7 (½″), 2 agujeros Ø22 a ±60 y 46,35 del asiento & F-24 & chapa láser\\
Calce & 20×180×6,35, a 1 del filete 5 de la chapa (D-73) & F-24 & tubo 120×120\\
Bulones & 2 M20 10.9 + tuerca + arandela, pretensados a 0,7\,$R_{p0,2}$ & 10.9 & comercial\\\bottomrule\end{tabular}""",
 'SOLD': r"""\begin{tabular}{@{}lllll@{}}\toprule N.º & Unión & Filete [mm] & Largo & Nota\\\midrule
W1 & Poste – cara superior del TS & 6 & perímetro & \\
W2/W3 & Cartela – TS / cartela – poste & 5 doble & 65 / 65 & calidad especial en la punta (fatiga K3)\\
W4/W5 & Cubrejunta – TS / – poste & 5 & 50 + 2×47 / 2×90 & calidad especial en el fin de la cubrejunta\\
W6 & Asiento – poste & \textbf{deslizantes 5} (caras planas); \textbf{fijos 6 perimetral} & & fijo: sin cortar en las esquinas (D-69)\\
W7/W8 & Chapa vertical – asiento & deslizantes 5 + 5; fijos 8 + 5 & 200 & \\
W9 & Calce – asiento (todos) & 5 & lado exterior 180 + 2 extremos 20 & mínimo CIRSOC 301 t.J.2.4 para 6,35; del lado de la chapa no entra\\\bottomrule\end{tabular}""",
}

def pagina(T, tab):
    return (f"\\section*{{{T['nombre']}}}\n\\begin{{center}}\n"
            "\\begin{tikzpicture}\n\\begin{scope}\n" + corte(T) + "\n\\node[font=\\bfseries\\small] at (0,"
            + f(380*S) + ") {Corte transversal (mirando a lo largo de la cinta)};\n\\end{scope}\n"
            "\\begin{scope}[xshift=15.2cm]\n" + lateral(T) + "\n\\node[font=\\bfseries\\small] at (0," + f(380*S)
            + ") {Vista lateral (desde la UPN)};\n\\end{scope}\n\\end{tikzpicture}\n\\end{center}\n"
            "\\clearpage\n{\\small " + TAB[tab] + "}\n\\clearpage\n")

DOC = r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm,top=1.6cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{graphicx,booktabs,xcolor,fancyhdr,amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}
\usepackage{shigley-tikz}
\definecolor{laurus}{HTML}{0A6836}
\pagestyle{fancy}\fancyhf{}
\lhead{\includegraphics[height=0.55cm]{laurus-logo-sin-bajada.pdf}\quad\small Nómade · Scrapper · Unión cinta–puente: detalles (esquema, no es plano)}
\rhead{\small 10 dic 2026 · borrador · A VERIFICAR}\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\begin{document}
\noindent{\small\textbf{CONTIENE SUPUESTOS A VERIFICAR:} S-U14 (UPN apoyada sobre el calce), S-U11 (contacto UPN–chapa), S-027 (arandela-placa 8), largo de la colisa 22×50 (recorrido ±14; RISA da hasta 6,9 de corrimiento cinta–poste), bulón a 40 sobre la base de la UPN (STEP UCP; en el deslizante, con el calce, 46,35 sobre el asiento para que la arandela libre el radio de raíz del ala). Geometría del STEP UCP del 9 dic y de las decisiones D-69, D-71 y D-72; \textbf{esquemática} donde el CAD todavía no la tiene (calce, asiento 94). Cotas en mm desde bordes de pieza. Los planos de taller van en las hojas Laurus de SolidWorks (D-64). Calidad K3, inspección visual; acero F-24; electrodo E70. Soldaduras con símbolo de la convención ISO 2553, sistema A (F.~Allegri 10/12; la norma no está en la biblioteca: símbolos a verificar contra el texto): z = cateto del filete en mm; triángulo sobre la línea llena = lado de la flecha; bajo la de trazos = lado opuesto; dos triángulos sin línea de trazos = los dos lados; círculo en el codo = todo alrededor.}
""" + pagina(DESL, 'DESL') + pagina(FIJO, 'FIJO') + r"""\section*{Tabla de soldaduras (los dos tipos)}
{\small """ + TAB['SOLD'] + r"""}

\medskip\noindent{\small Notas: 1) todo lo que esté en contacto o a $\le$ 2~mm se suelda, salvo las placas abulonadas (regla de taller). 2) Fijos: caras de contacto del par abulonado sin pintura ni óxido ($\mu = 0{,}30$, ISO 5049-1 t.12). 3) Deslizantes: bulón sin pretensar con arandela-placa; el apriete lo define el responsable. 4) La UPN es de la cinta (tercero): se dibuja en trazos.}
\end{document}
"""
if __name__ == '__main__':
    shutil.copy(H.parents[1] / 'rev-4' / 'marca' / 'laurus-logo-sin-bajada.pdf', H)
    (H / 'detalles-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'detalles-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
    print('OK' if (H / 'detalles-union-cinta-puente.pdf').exists() and r.returncode == 0 else r.stdout[-1500:])
