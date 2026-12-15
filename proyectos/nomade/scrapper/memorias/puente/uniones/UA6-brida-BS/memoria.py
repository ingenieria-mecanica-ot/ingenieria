"""Memoria de cálculo (formato C) de la unión UA-6, brida superior a la testera (BS), a partir de datos.json (calc.py).
Uso: python3 calc.py && python3 memoria.py   ->  salida/memoria-UA6-brida-BS.pdf"""
import json, math, shutil, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
from doc import Doc, fm, pc, esc, al, paso, chequeo, estado, tabla
import base as B

D = json.load(open(AQUI / 'datos.json'))
E, E35, FAT, g = D['estatica'], D['estatica35'], D['fatiga'], D['geo']
NU = B.NU
kN = lambda x: fm(x / 1e3, 1)
kNm = lambda x: fm(x / 1e6, 2)


def comb(r):
    return (f"{esc(r['pos'].title())}, LC~{r['lc']} (caso {r['caso']}, $\\nu = {fm(NU[r['caso']], 2)}$), nudo {r['nudo']}")


def limpio(dcr, phi, caso):
    u0 = dcr * phi; nu = NU[caso]
    return paso('Factor de seguridad global limpio',
                al(rf"U_0 &= U\,\phi = {fm(dcr,3)}\cdot{fm(phi,2)} = {fm(u0,3)},\quad n = \frac{{\nu}}{{U_0}} = \frac{{{fm(nu,2)}}}{{{fm(u0,3)}}} = \boxed{{{fm(nu/u0,1)}}}"),
                'Decisión interna D-66', 'Resistencia sin $\\phi$ sobre esfuerzo sin $\\nu$.')


def dcr35(k):
    return E35[k]['dcr']


# ------------------------------------------------------------------ esquemas
S = 0.026   # cm por mm


def P(x, z):
    return f"({x*S:.3f},{z*S:.3f})"


def soldsym(x0, y0, x1, y1, txt, lados='flecha', todo=False, izq=False):
    """Símbolo ISO 2553 (sistema A): flecha de (x1,y1) a la junta (x0,y0); línea de referencia continua + de
    identificación a trazos; triángulo del filete sobre la línea continua (lado de la flecha) o a ambos lados."""
    L = 1.5; d = -1 if izq else 1
    t = [rf"\draw[line width=0.4pt,-{{Stealth[length=4pt,width=2.4pt]}}] ({x1:.3f},{y1:.3f}) -- ({x0:.3f},{y0:.3f});",
         rf"\draw[line width=0.5pt] ({x1:.3f},{y1:.3f}) -- ({x1+d*L:.3f},{y1:.3f});"]
    xt = x1 + d * 0.75
    if lados == 'ambos':
        t.append(rf"\draw[line width=0.5pt,fill=white] ({xt-0.12:.3f},{y1:.3f}) -- ({xt+0.12:.3f},{y1:.3f}) -- ({xt-0.12:.3f},{y1+0.2:.3f}) -- cycle;")
        t.append(rf"\draw[line width=0.5pt,fill=white] ({xt-0.12:.3f},{y1:.3f}) -- ({xt+0.12:.3f},{y1:.3f}) -- ({xt-0.12:.3f},{y1-0.2:.3f}) -- cycle;")
    else:
        t.append(rf"\draw[line width=0.4pt,dash pattern=on 2pt off 1pt] ({x1:.3f},{y1-0.09:.3f}) -- ({x1+d*L:.3f},{y1-0.09:.3f});")
        t.append(rf"\draw[line width=0.5pt,fill=white] ({xt-0.12:.3f},{y1:.3f}) -- ({xt+0.12:.3f},{y1:.3f}) -- ({xt-0.12:.3f},{y1+0.2:.3f}) -- cycle;")
    t.append(rf"\node[font=\scriptsize,anchor=east] at ({xt-0.14:.3f},{y1+0.12:.3f}) {{{txt}}};" if not izq else
             rf"\node[font=\scriptsize,anchor=west] at ({xt+0.14:.3f},{y1+0.12:.3f}) {{{txt}}};")
    if todo:
        t.append(rf"\draw[line width=0.5pt] ({x1:.3f},{y1:.3f}) circle (0.09);")
    return '\n'.join(t)


def planta():
    """Vista superior de BS-G (STEP, instancia x < 0, z < 0): X lateral desde el borde x = −870, Z luz desde z = −10 479."""
    t = [r"\begin{tikzpicture}"]
    R = 31.75
    t.append(rf"\draw[chapa vista] {P(R,0)} -- {P(420-R,0)} arc[start angle=-90,end angle=0,radius={R*S:.3f}] -- {P(420,220-R)} "
             rf"arc[start angle=0,end angle=90,radius={R*S:.3f}] -- {P(R,220)} arc[start angle=90,end angle=180,radius={R*S:.3f}] -- {P(0,R)} "
             rf"arc[start angle=180,end angle=270,radius={R*S:.3f}] -- cycle;")
    # columna (corte) y cartelas / rigidizadores (en corte, rayados)
    t.append(rf"\draw[perfil corte] {P(80,70)} rectangle {P(160,150)};")
    t.append(rf"\draw[sg/visible,fill=white] {P(80+6.35,70+6.35)} rectangle {P(160-6.35,150-6.35)};")
    for (a, b, c, d_) in [(113.7, -14, 126.4, 60), (170, 103.6, 417.8, 116.4), (113.7, 150, 126.4, 215), (15, 103.6, 80, 116.4),
                          (263.7, 116.4, 276.4, 181.3), (263.7, 38.6, 276.4, 103.6)]:
        t.append(rf"\draw[chapa corte fina] {P(a,b)} rectangle {P(c,d_)};")
    for x in (30, 210, 390):
        for z in (30, 190):
            t.append(rf"\draw[sg/visible,fill=white] {P(x,z)} circle ({11*S:.3f});")
            t.append(rf"\sgcentro{{{x*S:.3f},{z*S:.3f}}}{{0.4}}")
    t.append(rf"\node[rotulo pieza] at {P(55,190)} [above=6pt] {{BS-G}};")
    t.append(rf"\node[rotulo pieza,fill=white,inner sep=0.5pt] at {P(300,135)} {{G2}};")
    t.append(rf"\node[rotulo pieza,fill=white,inner sep=0.5pt] at {P(150,30)} {{G1}};")
    t.append(rf"\node[rotulo pieza,fill=white,inner sep=0.5pt] at {P(120,110)} {{CT}};")
    t.append(rf"\node[rotulo pieza,fill=white,inner sep=0.5pt] at {P(300,70)} {{N1}};")
    # cotas desde los bordes
    t.append(rf"\sgcota{{0,0}}{{{30*S:.3f},0}}{{-0.55}}{{30}}")
    t.append(rf"\sgcota{{{30*S:.3f},0}}{{{210*S:.3f},0}}{{-0.55}}{{180}}")
    t.append(rf"\sgcota{{{210*S:.3f},0}}{{{390*S:.3f},0}}{{-0.55}}{{180}}")
    t.append(rf"\sgcota{{0,0}}{{{420*S:.3f},0}}{{-1.15}}{{420}}")
    t.append(rf"\sgcota{{{420*S:.3f},0}}{{{420*S:.3f},{30*S:.3f}}}{{-0.6}}{{30}}")
    t.append(rf"\sgcota{{{420*S:.3f},{30*S:.3f}}}{{{420*S:.3f},{190*S:.3f}}}{{-0.6}}{{160}}")
    t.append(rf"\sgcota{{{420*S:.3f},0}}{{{420*S:.3f},{220*S:.3f}}}{{-1.25}}{{220}}")
    t.append(rf"\draw[cota1] ({(420-R+R*0.7071)*S+0.5:.3f},{(220-R+R*0.7071)*S+0.5:.3f}) -- ({(420-R+R*0.7071)*S:.3f},{(220-R+R*0.7071)*S:.3f}) node[pos=0,above right,font=\footnotesize,inner sep=1pt] {{R\,31,75}};")
    t.append(rf"\sgcota{{{170*S:.3f},{220*S:.3f}}}{{{418*S:.3f},{220*S:.3f}}}{{0.55}}{{248 (G2 sobre G)}}")
    t.append(rf"\node[font=\scriptsize,align=left,anchor=north west] at (0,-1.45) {{Agujeros $\varnothing$22 en BS-G; roscados M20 en BS-UT (bajo BS-G). Distancia mínima al borde: 29,3 (esquina R\,31,75).}};")
    t.append(r"\draw[-{Stealth[length=3pt]},line width=0.4pt] (-0.9,-1.0) -- (-0.3,-1.0) node[right,font=\scriptsize]{$x$}; \draw[-{Stealth[length=3pt]},line width=0.4pt] (-0.9,-1.0) -- (-0.9,-0.4) node[above,font=\scriptsize]{$z$};")
    t.append(r"\end{tikzpicture}")
    return '\n'.join(t)


def corte():
    """Corte por la fila de bulones z = −10 289 (vista desde +z, escala uniforme): BS-G, BS-UT, tapa de la testera,
    bulones; G2 y la columna quedan detrás del plano de corte."""
    s = 0.03
    Y = lambda y: (y + 790.9) * s
    Xp = lambda x: (x + 900) * s
    t = [r"\begin{tikzpicture}"]
    t.append(rf"\draw[chapa corte inv] ({Xp(-900):.3f},{Y(-790.9):.3f}) rectangle ({Xp(-410):.3f},{Y(-775):.3f});")
    t.append(rf"\draw[chapa corte] ({Xp(-870):.3f},{Y(-775):.3f}) rectangle ({Xp(-450):.3f},{Y(-743.2):.3f});")
    t.append(rf"\draw[chapa corte inv] ({Xp(-870):.3f},{Y(-743.2):.3f}) rectangle ({Xp(-450):.3f},{Y(-730.5):.3f});")
    t.append(rf"\draw[chapa vista] ({Xp(-710):.3f},{Y(-730.5):.3f}) -- ({Xp(-452.2):.3f},{Y(-730.5):.3f}) -- ({Xp(-452.2):.3f},{Y(-661.6):.3f}) -- ({Xp(-523.5):.3f},{Y(-606.7):.3f}) -- ({Xp(-710):.3f},{Y(-606.7):.3f}) -- cycle;")
    t.append(rf"\draw[perfil] ({Xp(-790):.3f},{Y(-730.5):.3f}) rectangle ({Xp(-710):.3f},{Y(-580):.3f});")
    t.append(rf"\draw[sg/fina,decorate,decoration={{zigzag,segment length=4pt,amplitude=1.2pt}}] ({Xp(-795):.3f},{Y(-580):.3f}) -- ({Xp(-705):.3f},{Y(-580):.3f});")
    for x in (-840, -660, -480):
        t.append(rf"\draw[bulon v] ({Xp(x-10):.3f},{Y(-786.5):.3f}) rectangle ({Xp(x+10):.3f},{Y(-726.5):.3f});")
        t.append(rf"\draw[arandela] ({Xp(x-18.5):.3f},{Y(-730.5):.3f}) rectangle ({Xp(x+18.5):.3f},{Y(-726.5):.3f});")
        t.append(rf"\draw[hex] ({Xp(x-15):.3f},{Y(-726.5):.3f}) rectangle ({Xp(x+15):.3f},{Y(-714):.3f});")
        t.append(rf"\draw[eje] ({Xp(x):.3f},{Y(-797):.3f}) -- ({Xp(x):.3f},{Y(-708):.3f});")
    for x, d1, d2 in ((-870, 180, 90), (-450, 0, 90)):
        t.append(rf"\sgfilete{{{Xp(x):.3f},{Y(-775):.3f}}}{{{d1}}}{{{d2}}}{{{8*s:.3f}}}")
    t.append(rf"\node[rotulo pieza,fill=white,inner sep=0.5pt] at ({Xp(-570):.3f},{Y(-759):.3f}) {{BS-UT 1¼″}};")
    t.append(rf"\node[rotulo pieza] at ({Xp(-590):.3f},{Y(-660):.3f}) {{G2}};")
    t.append(rf"\node[rotulo pieza] at ({Xp(-750):.3f},{Y(-640):.3f}) {{CT}};")
    t.append(rf"\node[rotulo pieza,anchor=north] at ({Xp(-560):.3f},{Y(-791):.3f}) {{tapa de la testera}};")
    t.append(rf"\node[rotulo pieza,anchor=south east] at ({Xp(-872):.3f},{Y(-730):.3f}) {{BS-G ½″}};")
    # cotas verticales desde las caras (a la izquierda) y punta del bulón (bulón central, a la derecha)
    t.append(rf"\sgcota{{{Xp(-900):.3f},{Y(-790.9):.3f}}}{{{Xp(-900):.3f},{Y(-775):.3f}}}{{0.5}}{{15,9}}")
    t.append(rf"\sgcota{{{Xp(-870):.3f},{Y(-775):.3f}}}{{{Xp(-870):.3f},{Y(-743.2):.3f}}}{{1.4}}{{31,75}}")
    t.append(rf"\sgcota{{{Xp(-870):.3f},{Y(-743.2):.3f}}}{{{Xp(-870):.3f},{Y(-730.5):.3f}}}{{0.75}}{{12,7}}")
    t.append(rf"\sgcota[right]{{{Xp(-650):.3f},{Y(-786.5):.3f}}}{{{Xp(-650):.3f},{Y(-775):.3f}}}{{-0.55}}{{11,5}}")
    # símbolos ISO 2553 a la derecha, sin cruces
    t.append(soldsym(Xp(-450) + 0.06, Y(-775) + 0.06, Xp(-370), Y(-760), r"z8", todo=True, izq=True))
    t.append(soldsym(Xp(-452.2) + 0.02, Y(-730.5) + 0.05, Xp(-370), Y(-705), r"z6", lados='ambos', izq=True))
    t.append(r"\end{tikzpicture}")
    return '\n'.join(t)


def picto_bulon(tipo):
    """Pictograma chico de un bulón con la magnitud del paso en rojo."""
    t = [r"\begin{tikzpicture}[scale=0.55]",
         r"\draw[chapa corte] (-1.6,-0.6) rectangle (1.6,0);", r"\draw[chapa corte inv] (-1.6,0) rectangle (1.6,0.35);",
         r"\draw[bulon v] (-0.25,-0.8) rectangle (0.25,0.55);", r"\draw[hex] (-0.4,0.55) rectangle (0.4,0.8);"]
    if tipo == 'corte':
        t.append(r"\draw[red,line width=1.2pt,-{Stealth}] (0.9,0) -- (0.3,0);")
    elif tipo == 'traccion':
        t.append(r"\draw[red,line width=1.2pt,-{Stealth}] (0,0.85) -- (0,1.5);")
    elif tipo == 'rosca':
        t.append(r"\draw[red,line width=1.2pt] (-0.27,-0.6) -- (-0.27,0); \draw[red,line width=1.2pt] (0.27,-0.6) -- (0.27,0);")
    elif tipo == 'roce':
        t.append(r"\draw[red,line width=1.2pt,{Stealth}-{Stealth}] (-1.3,0) -- (-0.5,0);")
    t.append(r"\end{tikzpicture}")
    return '\n'.join(t)


def picto_filete():
    return (r"\begin{tikzpicture}[scale=0.55]\draw[chapa corte] (-1.6,-0.35) rectangle (1.6,0);"
            r"\draw[chapa vista] (-0.12,0) rectangle (0.12,1.4);"
            r"\fill[red] (0.12,0) -- (0.5,0) -- (0.12,0.38) -- cycle; \fill[red] (-0.12,0) -- (-0.5,0) -- (-0.12,0.38) -- cycle;\end{tikzpicture}")


# ------------------------------------------------------------------ armado
def main():
    sal = AQUI / 'salida'; sal.mkdir(exist_ok=True)
    shutil.copy(AQUI / 'vista.png', sal / 'vista.png')
    d = Doc('Unión UA-6: brida superior a la testera (BS)', 'Puente recuperador Scrapper (Nómade)', 'UA-6 · Brida BS',
            fecha='15 de diciembre de 2026')
    d.pre = d.pre + "\n\\usepackage{shigley-tikz}\n"

    # filas del resumen
    filas = [
        ('B8', 'Separación y distancias a borde (J3.4--J3.6)', g['B8']['dcr'], None),
        ('R1', 'Barrido de rosca de BS-UT: el bulón rompe antes (J4.2)', g['R1']['dcr'], None),
        ('P1', 'Flexión de BS-G por la tracción del bulón (F11)', E['P1']['dcr'], E['P1']),
        ('R2', 'Barrido de rosca de BS-UT en servicio (J4.2)', E['R2']['dcr'], E['R2']),
        ('W2', 'Filete G1--BS-G (J2.4)', E['W2']['dcr'], E['W2']),
        ('P2', 'Chapa G1 en la base (J4, F11)', E['P2']['dcr'], E['P2']),
        ('W1', 'Filete BS-UT--testera (J2.4)', E['W1']['dcr'], E['W1']),
        ('W3', 'Filete G2--BS-G (J2.4)', E['W3']['dcr'], E['W3']),
        ('B5', 'Bulón pretensado, ISO 5049-1 §6.3 (control)', E['B5']['dcr'], E['B5']),
        ('B4', 'Deslizamiento (J3.9, J3.10)', E['B4']['dcr'], E['B4']),
        ('P3', 'Chapa G2 en la base (J4, F11)', E['P3']['dcr'], E['P3']),
        ('B6', 'Aplastamiento y desgarro en BS-G (J3.11)', E['B6']['dcr'], E['B6']),
        ('B1', 'Corte del bulón (J3.7)', E['B1']['dcr'], E['B1']),
        ('B2', 'Tracción del bulón (J3.7)', E['B2']['dcr'], E['B2']),
        ('B3', 'Tracción y corte del bulón (J3.8)', E['B3']['dcr'], E['B3']),
        ('B7', 'Bloque de corte de BS-G (J4.3)', E['B7']['dcr'], E['B7']),
    ]
    filas.sort(key=lambda f: -f[2])
    fat_rows = []
    for gid, nm, tit in (('G', 'g', 'BS-G junto al agujero (W12)'), ('G1', 's', 'Filete G1--BS-G, $\\sigma_\\perp$'),
                         ('G2', 's', 'Filete G2--BS-G, $\\sigma_\\perp$'), ('UT', 's', 'Filete BS-UT--testera, $\\sigma_\\perp$'),
                         ('G2', 'tp', 'Filete G2--BS-G, $\\tau_\\parallel$'), ('UT', 'tp', 'Filete BS-UT--testera, $\\tau_\\parallel$'),
                         ('UT', 'to', 'Filete BS-UT--testera, $\\tau_\\perp$'), ('G1', 'tp', 'Filete G1--BS-G, $\\tau_\\parallel$'),
                         ('G1', 'to', 'Filete G1--BS-G, $\\tau_\\perp$'), ('G2', 'to', 'Filete G2--BS-G, $\\tau_\\perp$')):
        fat_rows.append((tit, FAT[f'{gid}|{nm}|todo'], FAT[f'{gid}|{nm}|35']))
    fat_rows.sort(key=lambda f: -f[1]['dcr'])
    Umax = max(filas[0][2], fat_rows[0][1]['dcr'])
    port = [(f[1], f[2], f[2] == Umax) for f in filas[:6]]
    port += [(f"Fatiga (ISO 5049-1 §7): {f[0]}", f[1]['dcr'], f[1]['dcr'] == Umax) for f in fat_rows[:2]]
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (control y fatiga)',
              'RISA-3D V19\\_Roz (estática) y V19\\_V2 (fatiga), contrapeso 35~kN', 'STEP del 7 dic 2026 (10.03 - Scrapper)',
              'memorias/puente/uniones/UA6-brida-BS/calc.py',
              'S-UA6-01 (bulón totalmente roscado), S-UA6-02 (agujeros en la tapa de la testera o bulón M20$\\times$45), '
              'S-T07 (material de la testera), S-048 (corrimiento STEP--RISA), S-U08 (análisis directo), S-PN2 (contrapeso 40~kN en una posición); '
              'interpretaciones I-UA6-1 a I-UA6-8.')

    # 1 objeto
    d.add(r"""\section{Objeto, alcance y revisiones}
Se verifica a resistencia estática y a fatiga la brida superior que une el extremo del puente recuperador con la testera: placa BS-G de ½″ con las cartelas G1 y G2 y los rigidizadores N1, abulonada con 6 M20 10.9 a la base BS-UT de 1¼″, roscada y soldada a la tapa de la testera. Hay cuatro bridas iguales, una por esquina del puente.

\begin{itemize}[nosep]
\item \textbf{Piezas:} BS-G (F-24, 12,7~mm), BS-UT (F-36, 31,75~mm, agujeros roscados M20), G1 y G2 (F-24, 12,7~mm), N1 (F-24, 12,7~mm), 6 bulones M20$\times$60 10.9 con arandela ISO 7416.
\item \textbf{Modos de falla:} bulón (corte, tracción, interacción), deslizamiento, aplastamiento y desgarro, bloque de corte, separación y bordes, barrido de la rosca de BS-UT, flexión de BS-G, chapas G1 y G2 en su base, filetes G1--BS-G, G2--BS-G y BS-UT--testera, y fatiga.
\item \textbf{Fuera del alcance:} los filetes de las barras a sus chapas, los filetes G1--columna y G2--columna, el filete perimetral de la columna sobre BS-G y las paredes de las barras (memoria del nudo NS-8); la testera (Proveedor).
\end{itemize}
\begin{figure}[H]\centering\includegraphics[width=0.66\linewidth]{vista.png}
\caption{Brida BS sobre la testera y barras que llegan (STEP, radio de 450~mm alrededor de la brida).}\end{figure}
Nudos del modelo estructural: N17, N19, N373, N383 ($x = \pm10\,313$, $y = 250$, $z = \pm750$).
\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{table}
""")
    # 2 normas
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', [
        r'ANSI/AISC 360-22 & J2.2b, J2.4 (J2-4, t.J2.4, t.J2.5), J3.3--J3.11 (t.J3.1M, t.J3.2, t.J3.3M, t.J3.4M), J4.2, J4.3, F11.1 & Rige: resistencias (LRFD)',
        r'ISO 5049-1:1994 & §6.1 t.10, §6.3.1, §6.3.2 (t.12--t.16), §7.2.1, §7.3 (t.18, t.21, t.24) & Control estático y fatiga',
        r'IRAM-IAS U 500-42 / U 500-503 & t.~1 & Chapas F-24 y pieza roscada F-36'],
        '@{}p{3.2cm}p{6.4cm}p{5.4cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$, con el uso sin $\phi$ y el factor de seguridad global limpio $n$. ISO: esfuerzo $\times\nu$ contra la resistencia sin dividir, salvo en los bulones pretensados, donde §6.3 trae su propio coeficiente $\nu_T$ y se compara la fuerza de servicio. \hfill\textit{Decisión interna D-65, D-66, D-97, D-98}
\item Esfuerzos de extremo del modelo estructural tal cual, sin modelos propios; en la cruz vertical, N y V con momentos nulos. Cada chequeo usa una sola combinación y posición. \hfill\textit{Decisión interna D-46, D-68, D-107}
\item Estática con V19\_Roz (LC 8--68 y 97--132); fatiga con V19\_V2, LC 8--17 $\div\,1{,}5$. \hfill\textit{Decisión interna D-67, D-70}
\item Precarga de los M20 10.9: $F_p = 155$~kN (ISO 5049-1 t.14). \hfill\textit{Decisión interna (9 dic)}
\item Electrodo E70 ($F_{EXX} = 480$~MPa); filetes de cartela de 6~mm. \hfill\textit{Decisión interna D-94, D-102}
\item Las roscas de la base no pueden barrerse: el bulón tiene que romper antes que la rosca, con área nominal. \hfill\textit{Decisión interna D-19}
\item Fatiga: clase C ($N = 2{,}19\cdot10^6$); filetes con $\sigma_\perp$ en t.21 (caso 451, K4) y $\tau$ en t.24; techo $\sigma_D \le F_y/1{,}5$. \hfill\textit{Decisión interna D-105, D-101}
\item La posición «Rueda izq. -- centro derecho» lleva contrapeso de 40~kN; se informa cada resultado con y sin ella. \hfill\textit{Supuesto S-PN2}
\end{enumerate}
""")
    # interpretaciones
    d.add(r"\textbf{Interpretaciones (a aprobar)}" + "\n" + tabla('ID & Interpretación & Efecto', [
        r'I-UA6-1 & Bulón ISO 10.9 como «threaded part» de AISC t.J3.2 con $F_u = 1000$~MPa: $F_{nt} = 750$, $F_{nv} = 450$~MPa (rosca en el plano de corte). Criterio común con BLT y BSR. & B1--B3',
        r'I-UA6-2 & Deslizamiento AISC J3-4 con $D_u T_b = F_p = 155$~kN (precarga ISO) en lugar de $1{,}13\cdot179$~kN. & B4',
        r'I-UA6-3 & Barrido de rosca por rotura a corte J4.2 sobre el cilindro de la rosca interior, con el área del perfil básico M20$\times$2,5 y $L_e$ = espesor $-$ 1 paso de entrada. & R1, R2',
        r'I-UA6-4 & Tracción en bulones con giro alrededor del borde comprimido de la placa y sin acción de palanca: la tracción aplicada máxima no llega al 6\,\% de la precarga y la junta no se despega (J3.7). & B2, B3, P1',
        r'I-UA6-5 & Los filetes G1--BS-G y G2--BS-G toman todo el esfuerzo de su barra (sin descontar G1/G2--columna); los N1 son constructivos, sin carga asignada. & W2, W3, P2, P3',
        r'I-UA6-6 & Flexión de BS-G como voladizo desde el rigidizador más próximo ($b = 73{,}6$~mm) en una franja de 120~mm. & P1',
        r'I-UA6-7 & Metal base junto al agujero (t.18 W12, caso W1) con la curva K3 de t.21, que queda debajo de W1 en todo $\kappa$. & Fatiga de BS-G',
        r'I-UA6-8 & Filete BS-UT--testera calculado solo en los tramos rectos (1026~mm), con la compresión incluida. & W1'],
        '@{}p{1.5cm}p{11.2cm}p{2.2cm}@{}', 'Interpretaciones de esta memoria.'))

    # 3 datos de entrada
    d.add(r"""\section{Datos de entrada}
La geometría se mide en el STEP del CAD (7 dic 2026): contornos de chapa, agujeros (caras cilíndricas) y sólidos de bulones y arandelas. Las cuatro bridas son simétricas; se acota la de $x<0$, $z<0$ del STEP. Los ejes de la columna, la cruz vertical, el saliente y el cordón se cortan en el punto de trabajo (WP), que corresponde al nudo del modelo.
\begin{figure}[H]\centering
""" + planta() + r"""
\caption{BS-G en planta: bulones, columna (CT), cartelas G1 y G2 y rigidizadores N1 en corte. Cotas en mm desde los bordes.}\end{figure}
\begin{figure}[H]\centering
""" + corte() + r"""
\caption{Corte por una fila de bulones; G2 y la columna, detrás del plano de corte. Filete BS-UT--testera z8 todo alrededor; filetes de G1 y G2 sobre BS-G z6 a ambos lados (ISO 2553). La punta del bulón entra 11,5~mm en la tapa de la testera.}\end{figure}
""" + tabla('Pieza & Dato & Valor & Origen', [
        r'BS-G & $t^{G}$, $F_y^{G}$, $F_u^{G}$ & 12,7~mm; 235; 360~MPa & CAD; IRAM-IAS U 500-42 t.1 (D-94)',
        r'BS-G & agujero $d_h$; borde mínimo $e_{\min}$ & 22~mm; ' + fm(g['E_MIN'], 1) + r'~mm & CAD (esquina R\,31,75)',
        r'BS-UT & $t^{UT}$, $F_y^{UT}$, $F_u^{UT}$ & 31,75~mm; 345; 490~MPa & CAD; IRAM-IAS U 500-503 t.1 ($16<e\le40$)',
        r'Bulón & $d$, $P$, $A_b$, $A_s$ & 20; 2,5~mm; 314,2; 245~mm$^2$ & ISO 5049-1 t.14',
        r'Bulón & $R_{p0,2}$; $R_m$ & 900; 1000--1200~MPa & ISO 5049-1 §6.3.1.3',
        r'Bulón & $F_p$; $l_g$ & 155~kN; 16,7~mm (arandela 4 + BS-G) & Decisión interna; CAD',
        r'Unión & $\mu$; $n_s$; $h_f$ & 0,30; 1; 1 & ISO t.12 / AISC J3.9 (clase A)',
        r'G1 & base sobre BS-G; alto & 60~mm; 222,9~mm & CAD',
        r'G2 & base sobre BS-G; alto & 247,8~mm; 123,9~mm & CAD',
        r'Filetes & $h^{UT}$; $h^{G1}$, $h^{G2}$ & 8~mm; 6~mm & Criterio común UT; D-94',
        r'Tapa de la testera & $t$; $F_y$ & 15,9~mm; 235~MPa & CAD; Supuesto S-T07'],
        '@{}p{2.2cm}p{4.2cm}p{4.0cm}p{4.6cm}@{}', 'Datos por pieza (superíndice: pieza).') + r"""
\textbf{Requisitos de fabricación que esta memoria supone cumplidos}
\begin{enumerate}[nosep]
\item Caras de contacto BS-G/BS-UT sin pintura ni aceite, con laminación limpia (clase A, $\mu = 0{,}30$).
\item Apriete controlado a 155~kN con llave calibrada y marca de apriete; bulones nuevos en cada mudanza.
\item Bulón con rosca hasta a lo sumo 16,7~mm bajo la cabeza (Supuesto S-UA6-01).
\end{enumerate}
""")
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [
        r'$F$, $M$ & kN, kN\,m & Fuerza y momento de las barras sobre la brida & Modelo estructural',
        r'$\nu$ & --- & Coeficiente de la ISO incluido en la combinación & ISO 5049-1 §5',
        r'$v_i$, $t_i$ & kN & Corte y tracción del bulón $i$ ($\times\nu$) & Este cálculo',
        r'$F_{nt}$, $F_{nv}$, $F^{\prime}_{nt}$ & MPa & Tensiones nominales del bulón & AISC t.J3.2, J3-3a',
        r'$F_p$, $D_u T_b$ & kN & Precarga & ISO t.14; I-UA6-2',
        r'$k_{sc}$ & --- & Reducción del roce por tracción & AISC J3-5a',
        r'$T_a$, $N_a$ & kN & Corte y tracción admisibles del bulón pretensado & ISO §6.3.1, §6.3.2',
        r'$\nu_T$, $\varphi$ & --- & Seguridad al deslizamiento; coeficiente de alargamiento & ISO t.13, t.15',
        r'$l_c$ & mm & Distancia libre del agujero al borde & AISC J3.11',
        r'$A_{SN}$, $L_e$ & mm$^2$/mm, mm & Área de barrido por mm; largo de engrane & I-UA6-3',
        r'$b$, $p$ & mm & Brazo y ancho de la franja de BS-G & I-UA6-6; CAD',
        r'$q$, $a$, $h$ & N/mm, mm & Fuerza por mm de filete; garganta; cateto & Método elástico; AISC J2.4',
        r'$U$, $U_0$, $n$ & --- & DCR con $\phi$, sin $\phi$; factor de seguridad global limpio & Decisión interna D-66',
        r'$\sigma_{\max}$, $\kappa$, $\sigma_D$, $\tau_D$ & MPa, --- & Tensión máxima de servicio, relación del ciclo, admisibles de fatiga & ISO 5049-1 §7'],
        '@{}p{3.0cm}p{1.9cm}p{6.6cm}p{3.4cm}@{}', 'Nomenclatura.'))

    # 4 resumen
    ff = []
    for cid, tit, u, r in filas:
        cmb = '---' if r is None else f"{esc(r['pos'].title())}, LC~{r['lc']} ({r['caso']}), {r['nudo']}"
        u35 = u if r is None else dcr35(cid)
        b = (lambda s: r'\textbf{' + s + '}') if u == Umax else (lambda s: s)
        ff.append(f"{b(cid + ' ' + tit)} & {cmb} & {b(fm(u,2))} & {fm(u35,2)} & {estado(u)}")
    d.add(r"\section{Resumen de verificaciones}" + "\n" + r"\subsection{Resistencia estática}" + "\n" + tabla(
        r'Verificación & Combinación & DCR & DCR$_{35}$ & Estado', ff, '@{}p{6.4cm}p{4.6cm}ccc@{}',
        'Resistencia estática (AISC 360-22 rige). DCR$_{35}$: sin la posición con contrapeso de 40~kN (S-PN2).'))
    fr = []
    for tit, r, r35 in fat_rows:
        fr.append(f"{tit} & {esc(r['det'])} & {fm(r['smax'],1)} & {fm(r['kappa'],2)} & {fm(r['cap'],1)} & {fm(r['dcr'],2)} & {fm(r35['dcr'],2)} & {estado(r['dcr'])}")
    d.add(r"\subsection{Fatiga}" + "\n" + tabla(r'Punto & Detalle & $\sigma_{\max}$ & $\kappa$ & adm. & DCR & DCR$_{35}$ & Estado', fr,
                                              '@{}p{4.6cm}p{3.2cm}rrrrrc@{}', 'Fatiga (ISO 5049-1 §7, clase C; tensiones de servicio en MPa).')
          + r"Los bulones pretensados que cumplen §6.3 no requieren verificación a fatiga (ISO 5049-1 §7.3)." + "\n")

    # 5 demanda
    r = E['P1']; dm = r['dem']; A = dm['A']
    nom = {'col': 'Columna 80$\\times$80 (CT)', 'cv': 'Cruz vertical 80$\\times$80 (CVLT)', 'sal': 'Saliente 50$\\times$50 (S)'}
    fb = []
    for k in ('col', 'cv', 'sal'):
        Fk, Mk, vk = A[k]
        fb.append(f"{nom[k]} & {kN(Fk[0])} & {kN(Fk[1])} & {kN(Fk[2])} & {kNm(Mk[0])} & {kNm(Mk[1])} & {kNm(Mk[2])}")
    F = np.array(dm['F']); Mb = np.array(dm['Mb'])
    fb.append(rf"\textbf{{Suma}} & {kN(F[0])} & {kN(F[1])} & {kN(F[2])} & \multicolumn{{3}}{{c}}{{(en el WP)}}")
    bt = [f"{i+1} & {fm(dm['r'][i][0],0)} & {fm(dm['r'][i][2],0)} & {kN(dm['v'][i])} & {kN(dm['t'][i])}" for i in range(6)]
    d.add(r"""\section{Demanda}
Las tres barras que llegan a la brida (columna, cruz vertical y saliente) están soldadas a BS-G, G2 y G1; la brida es un cuerpo libre cargado por esas barras y apoyado en la testera. Su demanda es la suma de los esfuerzos de extremo de las tres barras en el nudo del modelo, trasladada por equilibrio al baricentro de cada grupo resistente.
""" + paso('Fuerza de cada barra sobre la brida', al(r"F_b &= s_g\,(N\,\hat x + V_y\,\hat y + V_z\,\hat z),\quad M_b = s_g\,(T\,\hat x + M_y\,\hat y + M_z\,\hat z)"),
           'Modelo estructural; Decisión interna D-107', '$s_g = -1$ en el extremo I y $+1$ en el J; $N>0$ es compresión. En la cruz vertical $T = M_y = M_z = 0$.')
          + tabla(r'Barra & $F_x$ & $F_y$ & $F_z$ & $M_x$ & $M_y$ & $M_z$', fb, '@{}p{4.6cm}rrrrrr@{}',
                  f"Esfuerzos sobre la brida en la combinación de mayor tracción en un bulón: {comb(r)} (kN, kN\\,m; ejes del modelo).")
          + paso('Traslado al baricentro de los bulones', al(r"M_C &= \sum M_b - \vec r_C \times \sum F_b",
                                                            rf"\vec r_C &= (0{{,}}0;\ 231{{,}}8;\ \pm 90{{,}}0)\mm \quad\Rightarrow\quad M_C = ({kNm(Mb[0])};\ {kNm(Mb[1])};\ {kNm(Mb[2])})\kNm"),
                 'Equilibrio del tramo de barra entre el nudo y la placa', '$\\vec r_C$: del WP al baricentro de los bulones en el plano de corte BS-G/BS-UT, medido en el CAD (Supuesto S-048: corrimiento de 56~mm entre CAD y modelo en la dirección de la luz).')
          + paso('Corte en cada bulón', al(r"\vec S_i &= -\frac{\vec F_h}{6} - \frac{M_{C,y}}{J}\,\hat y \times \vec r_i,\quad J = \sum |\vec r_i|^2 = 6\cdot80^2 + 4\cdot180^2 = " + fm(6*80**2+4*180**2, 0) + r"\mm^2"),
                 'Método elástico', 'Corte directo repartido en partes iguales más el giro alrededor del baricentro.')
          + paso('Tracción en cada bulón', al(r"t_i &= \frac{\max(F_y, 0)}{6} + \frac{|M_{C,x}|\,d_{x,i}}{\sum d_x^2} + \frac{|M_{C,z}|\,d_{z,i}}{\sum d_z^2}"),
                 'Interpretación I-UA6-4', '$d$: distancia del bulón al borde comprimido de la placa (giro alrededor del borde, lado seguro).')
          + tabla(r'Bulón & $x$ [mm] & $z$ [mm] & $v_i$ [kN] & $t_i$ [kN]', bt, '@{}ccccc@{}', 'Fuerzas por bulón ($\\times\\nu$) en la misma combinación.')
          + paso('Control de equilibrio', al(rf"\left|\sum \vec S_i + \vec F_h\right| &= {fm(dm['res_F'],3)}\N,\quad \left|\sum (\vec r_i \times \vec S_i)_y + M_{{C,y}}\right| = {fm(dm['res_M'],3)}\Nmm"),
                 'Autocontrol de calc.py (todas las combinaciones que gobiernan)', 'Los residuos son nulos: el reparto equilibra la demanda.'))

    # 6 verificaciones
    d.add(r"\section{Verificaciones de resistencia}" + "\n")
    # B1
    r = E['B1']; nu = NU[r['caso']]
    d.add(chequeo('B1 · Corte del bulón', comb(r), f"{kN(r['v'])} kN", f"{kN(r['cap'])} kN", r['dcr']))
    d.add(paso('Resistencia a corte', al(rf"\phi R_n &= 0{{,}}75\,F_{{nv}}\,A_b = 0{{,}}75\cdot450\cdot314{{,}}2/1000 = \boxed{{{kN(r['cap'])}\kN}}",
                                          rf"U &= v/\phi R_n = {kN(r['v'])}/{kN(r['cap'])} = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 J3-1, t.J3.2; I-UA6-1', 'Rosca en el plano de corte (Supuesto S-UA6-01).', ))
    d.add(limpio(r['dcr'], 0.75, r['caso']))
    # B2
    r = E['B2']
    d.add(chequeo('B2 · Tracción del bulón', comb(r), f"{kN(r['t'])} kN", f"{kN(r['cap'])} kN", r['dcr']))
    d.add(paso('Resistencia a tracción', al(rf"\phi R_n &= 0{{,}}75\,F_{{nt}}\,A_b = 0{{,}}75\cdot750\cdot314{{,}}2/1000 = \boxed{{{kN(r['cap'])}\kN}}",
                                             rf"U &= t/\phi R_n = {kN(r['t'])}/{kN(r['cap'])} = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 J3-1, t.J3.2; I-UA6-1, I-UA6-4', 'Tracción aplicada; la precarga no se suma (J3.7).'))
    d.add(limpio(r['dcr'], 0.75, r['caso']))
    # B3
    r = E['B3']
    d.add(chequeo('B3 · Tracción y corte del bulón', comb(r), f"{kN(r['t'])} kN", f"{kN(r['cap'])} kN", r['dcr']))
    d.add(paso('Tensión de tracción reducida por el corte', al(rf"f_{{rv}} &= v/A_b = {fm(r['v'],0)}/314{{,}}2 = {fm(r['frv'],1)}\MPa",
                                                               rf"F'_{{nt}} &= 1{{,}}3F_{{nt}} - \frac{{F_{{nt}}}}{{\phi F_{{nv}}}}f_{{rv}} \le F_{{nt}} \;\Rightarrow\; F'_{{nt}} = \boxed{{{fm(r['Fp'],0)}\MPa}}",
                                                               rf"U &= \frac{{t}}{{0{{,}}75\,F'_{{nt}}A_b}} = \frac{{{kN(r['t'])}}}{{{kN(r['cap'])}}} = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 J3-2, J3-3a', 'Corte y tracción del mismo bulón en la misma combinación.'))
    d.add(limpio(r['dcr'], 0.75, r['caso']))
    # B4
    r = E['B4']
    d.add(chequeo('B4 · Deslizamiento', comb(r), f"{kN(r['v'])} kN", f"{kN(r['cap'])} kN", r['dcr']))
    d.add(paso('Resistencia al deslizamiento por bulón', al(
        rf"k_{{sc}} &= 1 - \frac{{t}}{{D_u T_b n_b}} = 1 - \frac{{{kN(r['t'])}}}{{155{{,}}0}} = {fm(r['ks'],3)}",
        rf"\phi R_n &= 1{{,}}0\cdot\mu\,D_uT_b\,h_f\,n_s\,k_{{sc}} = 0{{,}}30\cdot155{{,}}0\cdot{fm(r['ks'],3)} = \boxed{{{kN(r['cap'])}\kN}}",
        rf"U &= v/\phi R_n = {kN(r['v'])}/{kN(r['cap'])} = \boxed{{{fm(r['dcr'],3)}}}"),
        'AISC 360-22 J3-4, J3-5a; I-UA6-2', 'Agujeros estándar ($\\phi = 1{,}0$), una superficie de roce, sin rellenos.'))
    d.add(limpio(r['dcr'], 1.0, r['caso']))
    # B5
    r = E['B5']; nu = NU[r['caso']]
    d.add(chequeo('B5 · Bulón pretensado (ISO 5049-1, control)', comb(r), f"{kN(r['v']/nu)} kN", f"{kN(r['Ta'])} kN", r['dcr']))
    d.add(paso('Tracción adicional admisible', al(rf"\frac{{l_g}}{{d}} &= \frac{{16{{,}}7}}{{20}} = 0{{,}}84 \Rightarrow \varphi = 0{{,}}43",
                                                  rf"N_a &= \frac{{0{{,}}12\,R_{{p0,2}}\,A_s}}{{\nu_a\,\varphi}} = \frac{{0{{,}}12\cdot900\cdot245}}{{{fm(nu,2)}\cdot0{{,}}43}} = \boxed{{{kN(r['Na'])}\kN}}"),
               'ISO 5049-1 §6.3.2, t.15', 'Entre $l_g/d = 0{,}5$ (0,43) y 1 (0,42) se toma 0,43, del lado seguro.'))
    d.add(paso('Corte admisible', al(rf"T_a &= \frac{{(F_p - N_a)\,\mu\,n}}{{\nu_T}} = \frac{{({fm(155,1)} - {kN(r['Na'])})\cdot0{{,}}30}}{{{fm({'I':1.4,'II':1.25,'III':1.1}[r['caso']],2)}}} = \boxed{{{kN(r['Ta'])}\kN}}",
                                      rf"U &= \max\left(\frac{{v/\nu}}{{T_a}};\ \frac{{t/\nu}}{{N_a}}\right) = \max({fm(r['u1'],3)};\ {fm(r['u2'],3)}) = \boxed{{{fm(r['dcr'],3)}}},\quad n = \nu/U = {fm(nu/r['dcr'],1)}"),
               'ISO 5049-1 §6.3.1, t.12, t.13', 'Fuerza de servicio por bulón contra los admisibles de la norma, que ya incluyen $\\nu_a$ y $\\nu_T$.'))
    # B6
    r = E['B6']
    d.add(chequeo('B6 · Aplastamiento y desgarro en BS-G', comb(r), f"{kN(r['v'])} kN", f"{kN(r['cap'])} kN", r['dcr']))
    d.add(paso('Resistencia en el agujero', al(rf"l_c &= e_{{\min}} - d_h/2 = {fm(g['E_MIN'],1)} - 11{{,}}0 = {fm(r['lcl'],1)}\mm",
                                               rf"R_n &= \min(2{{,}}4\,d\,t\,F_u;\ 1{{,}}2\,l_c\,t\,F_u) = \min({kN(2.4*20*12.7*360)};\ {kN(1.2*r['lcl']*12.7*360)}) = {kN(r['Rn'])}\kN",
                                               rf"U &= \frac{{v}}{{0{{,}}75\,R_n}} = \frac{{{kN(r['v'])}}}{{{kN(r['cap'])}}} = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 J3-6a, J3-6c', 'Se toma la menor $l_c$ de la placa para todos los bulones y direcciones. BS-UT: $t\\,F_u = 15\\,558$~N/mm contra 4572~N/mm de BS-G: no gobierna.'))
    d.add(limpio(r['dcr'], 0.75, r['caso']))
    # B7
    r = E['B7']; bq = g['BLQ']
    d.add(chequeo('B7 · Bloque de corte de BS-G', comb(r), 'interacción', '1,00', r['dcr']))
    d.add(paso('Bloque en la dirección lateral', al(rf"A_{{gv}} &= 2\cdot390\cdot12{{,}}7 = {fm(bq['lat']['Agv'],0)}\mm^2,\quad A_{{nv}} = 2\,(390 - 2{{,}}5\cdot22)\,12{{,}}7 = {fm(bq['lat']['Anv'],0)}\mm^2",
                                                    rf"A_{{nt}} &= (160-22)\,12{{,}}7 = {fm(bq['lat']['Ant'],0)}\mm^2",
                                                    rf"\phi R_n &= 0{{,}}75\min(0{{,}}6F_uA_{{nv}};\ 0{{,}}6F_yA_{{gv}}) + 0{{,}}75\,F_uA_{{nt}} = \boxed{{{kN(bq['lat']['phiRn'])}\kN}}"),
               'AISC 360-22 J4-5, $U_{bs} = 1$', 'Dos planos de corte por las filas de bulones hasta el borde y tracción entre filas.'))
    d.add(paso('Bloque en la dirección de la luz e interacción', al(rf"\phi R_n &= {kN(bq['luz']['phiRn'])}\kN \quad(A_{{gv}} = {fm(bq['luz']['Agv'],0)},\ A_{{nv}} = {fm(bq['luz']['Anv'],0)},\ A_{{nt}} = {fm(bq['luz']['Ant'],0)}\mm^2)",
                                                                   rf"U &= \frac{{|F_z|}}{{\phi R_{{n,lat}}}} + \frac{{|F_x|}}{{\phi R_{{n,luz}}}} = \frac{{{kN(r['Fz'])}}}{{{kN(bq['lat']['phiRn'])}}} + \frac{{{kN(r['Fx'])}}}{{{kN(bq['luz']['phiRn'])}}} = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 J4-5', 'Suma lineal de las dos componentes del corte, del lado seguro.'))
    # B8
    b8 = g['B8']
    d.add(chequeo('B8 · Separación y distancias a borde', 'Geometría (CAD)', f"{fm(b8['e_req'],1)} mm", f"{fm(b8['e_min'],1)} mm", b8['dcr']))
    d.add(paso('Separación mínima', al(rf"s_{{\min}} &= 160\mm \ge 2\tfrac{{2}}{{3}}\,d = 53{{,}}3\mm;\quad s - d_h = 138\mm \ge d = 20\mm"), 'AISC 360-22 J3.4', ''))
    d.add(paso('Distancia mínima al borde', al(rf"e_{{\min}} &= {fm(b8['e_min'],1)}\mm \ge 26\mm \Rightarrow U = 26/{fm(b8['e_min'],1)} = \boxed{{{fm(b8['dcr'],3)}}}"),
               'AISC 360-22 J3.5, t.J3.4M', 'El mínimo está en las esquinas redondeadas (R\\,31,75): agujero a 2,5~mm del centro del radio.'))
    d.add(paso('Distancia máxima al borde', al(r"e &= 30\mm \le \min(12\,t;\ 150) = 150\mm"), 'AISC 360-22 J3.6', ''))
    # R1
    d.add(chequeo('R1 · Barrido de rosca de BS-UT: jerarquía', 'Geometría y materiales', f"{kN(g['R_bulon'])} kN", f"{kN(g['R_barrido_nom']['M20x60'])} kN", g['R1']['dcr']))
    d.add(paso('Área de barrido de la rosca interior', al(rf"D_2 &= d - 0{{,}}6495\,P = 20 - 0{{,}}6495\cdot2{{,}}5 = {fm(g['D2'],3)}\mm",
                                                          rf"A_{{SN}} &= \frac{{\pi\,d\,\left[P/2 + (d - D_2)\tan30^\circ\right]}}{{P}} = \boxed{{{fm(g['A_SN'],2)}\mm^2/\mathrm{{mm}}}}"),
               'Perfil básico M20$\\times$2,5; I-UA6-3', 'Cilindro de diámetro $d$ por donde se cortan los filetes de la rosca de BS-UT.'))
    d.add(paso('Largo de engrane', al(rf"L_e &= t^{{UT}} - P = 31{{,}}75 - 2{{,}}5 = {fm(g['LE']['M20x60'],2)}\mm"),
               'CAD; I-UA6-3', 'La punta del M20$\\times$60 sale de BS-UT (Supuesto S-UA6-02); se descuenta un paso por el avellanado de entrada.'))
    d.add(paso('Rotura del bulón contra barrido de la rosca', al(rf"R_{{b}} &= A_s\,R_{{m,\max}} = 245\cdot1200 = {kN(g['R_bulon'])}\kN",
                                                                 rf"R_{{n,b}} &= 0{{,}}6\,F_u^{{UT}}A_{{SN}}L_e = 0{{,}}6\cdot490\cdot{fm(g['A_SN'],2)}\cdot{fm(g['LE']['M20x60'],2)} = {kN(g['R_barrido_nom']['M20x60'])}\kN",
                                                                 rf"U &= R_b/R_{{n,b}} = \boxed{{{fm(g['R1']['dcr'],3)}}}\quad(\text{{con M20}}\times\text{{45}}:\ L_e = {fm(g['LE']['M20x45'],1)}\mm,\ U = {fm(g['R1']['dcr45'],3)})"),
               'AISC 360-22 J4-4; ISO 5049-1 §6.3.1.3; Decisión interna D-19', 'Valores nominales: el bulón más resistente posible rompe antes que la rosca de la base.'))
    # R2
    r = E['R2']
    d.add(chequeo('R2 · Barrido de rosca de BS-UT en servicio', comb(r), f"{kN(155e3 + r['t'])} kN", f"{kN(r['cap'])} kN", r['dcr']))
    d.add(paso('Fuerza máxima en la rosca', al(rf"F_{{\max}} &= F_p + t = 155{{,}}0 + {kN(r['t'])} = {kN(155e3 + r['t'])}\kN",
                                               rf"\phi R_n &= 0{{,}}75\cdot{kN(r['Rn'])} = {kN(r['cap'])}\kN,\quad U = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 J4-4; I-UA6-3', 'La precarga se suma a la tracción aplicada (lado seguro).'))
    d.add(paso('Factor de seguridad de la rosca', al(rf"n &= \frac{{R_{{n,b}}}}{{F_p + t/\nu}} = \frac{{{kN(r['Rn'])}}}{{155{{,}}0 + {kN(r['t']/NU[r['caso']])}}} = \boxed{{{fm(r['Rn']/(155e3 + r['t']/NU[r['caso']]),2)}}}"),
               'Decisión interna D-19, D-66', 'Resistencia nominal sobre fuerza de servicio.'))
    # P1
    r = E['P1']; nu = NU[r['caso']]
    d.add(chequeo('P1 · Flexión de BS-G por la tracción del bulón', comb(r), f"{fm(r['M']/1e6,3)} kN m", f"{fm(r['cap']/1e6,3)} kN m", r['dcr']))
    d.add(paso('Momento en la cara del rigidizador', al(rf"M &= t\,b = {kN(r['t'])}\cdot73{{,}}6/1000 = \boxed{{{fm(r['M']/1e6,3)}\kNm}}"),
               'CAD; I-UA6-6', '$b$: del eje del bulón a la cara de G2, N1 o columna (el menor de los seis bulones).'))
    d.add(paso('Resistencia de la franja', al(rf"Z &= p\,t^2/4 = 120\cdot12{{,}}7^2/4 = {fm(r['Z'],0)}\mm^3 \;(\le 1{{,}}5\,S)",
                                              rf"\phi M_n &= 0{{,}}9\,F_y\,Z = 0{{,}}9\cdot235\cdot{fm(r['Z'],0)}/10^6 = {fm(r['cap']/1e6,3)}\kNm,\quad U = \boxed{{{fm(r['dcr'],3)}}}"),
               'AISC 360-22 F11-1', '$p$: 30~mm al borde más media separación de 180~mm.'))
    d.add(paso('Control ISO', al(rf"\sigma &= M/S = {fm(r['sig'],1)}\MPa,\quad U_{{ISO}} = \sigma/F_y = \boxed{{{fm(r['sig']/235,3)}}},\quad n = \nu/U_{{ISO}} = {fm(nu/(r['sig']/235),2)}"),
               'ISO 5049-1 §5.3', 'Tensión elástica $\\times\\nu$ contra $F_y$.'))
    d.add(limpio(r['dcr'], 0.9, r['caso']))
    # P2 / P3
    for cid, gn in (('P2', 'G1'), ('P3', 'G2')):
        r = E[cid]; nu = NU[r['caso']]
        d.add(chequeo(f'{cid} · Chapa {gn} en la base', comb(r), f"{fm(r['sig'],1)} MPa", f"{fm(0.9*235,1)} MPa", r['dcr']))
        d.add(paso('Esfuerzos en la sección de la base', al(rf"N &= {kN(r['N'])}\kN,\ V = {kN(math.hypot(r['Vs'], r['Vm']))}\kN,\ M_{{plano}} = {kNm(r['Min'])}\kNm,\ M_{{fuera}} = {kNm(r['Mout'])}\kNm"),
                   'Modelo estructural; I-UA6-5', f'Todo el esfuerzo de la barra trasladado al baricentro de la base de {gn} (L = {fm(r["L"],1)} mm).'))
        d.add(paso('Tensión normal y corte', al(rf"\sigma &= \frac{{N}}{{L t}} + \frac{{6M_{{plano}}}}{{t L^2}} + \frac{{6M_{{fuera}}}}{{L t^2}} = \boxed{{{fm(r['sig'],1)}\MPa}},\quad \tau = \frac{{V}}{{L t}} = {fm(r['tau'],1)}\MPa",
                                                rf"U &= \max\left(\frac{{\sigma}}{{0{{,}}9F_y}};\ \frac{{\tau}}{{1{{,}}0\cdot0{{,}}6F_y}}\right) = \boxed{{{fm(r['dcr'],3)}}},\quad U_{{ISO}} = \sigma/F_y = {fm(r['sig']/235,3)}"),
                   'AISC 360-22 J4-1, J4-3, F11-1; ISO 5049-1 §5.3', 'Suma lineal de las tensiones elásticas, del lado seguro.'))
        d.add(limpio(r['dcr'], 0.9, r['caso']))
    # W1 W2 W3
    for cid, tit, h, Lt in (('W1', 'Filete BS-UT--testera', 8, 'tramos rectos del perímetro, 1026~mm'),
                            ('W2', 'Filete G1--BS-G', 6, 'dos filetes de 60~mm'), ('W3', 'Filete G2--BS-G', 6, 'dos filetes de 247,8~mm')):
        r = E[cid]; nu = NU[r['caso']]
        d.add(chequeo(f'{cid} · {tit}', comb(r), f"{fm(r['q'],0)} N/mm", f"{fm(r['phiRn'],0)} N/mm", r['dcr']))
        d.add(r"\pasofig{Fuerza por mm de filete}{Método elástico: el grupo de filetes, de garganta unitaria, toma la fuerza y el momento respecto de su baricentro.}{" +
              al(rf"q(\vec r) &= \frac{{\vec F}}{{L}} + \vec\omega \times \vec r,\quad \vec\omega = K^{{-1}}\vec M_c,\quad L = {fm(r['L'],1)}\mm",
                 rf"q_{{\max}} &= \boxed{{{fm(r['q'],0)}\ \mathrm{{N/mm}}}}") + r"}{Manual AISC (método elástico); " + ('I-UA6-8' if cid == 'W1' else 'I-UA6-5') + r"}{" + picto_filete() + "}\n")
        d.add(paso('Resistencia del filete', al(rf"a &= 0{{,}}707\,h = 0{{,}}707\cdot{h} = {fm(r['a'],2)}\mm",
                                                rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_{{EXX}}\,a = 0{{,}}75\cdot0{{,}}60\cdot480\cdot{fm(r['a'],2)} = \boxed{{{fm(r['phiRn'],0)}\ \mathrm{{N/mm}}}}",
                                                rf"U &= q/\phi R_n = {fm(r['q'],0)}/{fm(r['phiRn'],0)} = \boxed{{{fm(r['dcr'],3)}}}"),
                   'AISC 360-22 J2-4, t.J2.5 ($k_{ds} = 1$)', f'Cateto {h} mm ({Lt}); mínimo de t.J2.4: 6 mm (testera 15,9) y 5 mm (12,7).'))
        d.add(paso('Control ISO', al(rf"\tau_w &= q/a = {fm(r['tw'],1)}\MPa,\quad \tau_{{w,adm}}\,\nu = {fm(r['iso'],1)}\MPa,\quad U_{{ISO}} = \boxed{{{fm(r['Uiso'],3)}}},\quad n = {fm(r['n'],2)}"),
                   f"ISO 5049-1 §6.1 t.10, caso {r['caso']}", 'Tensión $\\times\\nu$ contra el admisible $\\times\\nu$.'))
        d.add(limpio(r['dcr'], 0.75, r['caso']))

    # 7 fatiga
    d.add(r"""\section{Verificación a fatiga}
Clase de solicitación C (ISO 5049-1 §7.2.1). En cada punto del filete se arma el ciclo dentro de cada combinación del caso I, con las 7 posiciones del carro (batch; rige la combinación de mayor DCR) divididas por 1,5; $\sigma_{\max}$ es el valor de mayor módulo y $\kappa = \sigma_{otro}/\sigma_{\max}$. Componentes del mismo método elástico de la estática: $\sigma_\perp$ normal a la chapa de apoyo y $\tau_\parallel$, $\tau_\perp$ en su plano. Los bulones pretensados según §6.3 no requieren verificación (ISO 5049-1 §7.3).
""")
    for tit, r, r35 in fat_rows[:5]:
        d.add(chequeo(tit, f"{esc(r['pos'].title())}, LC~{r['lc']}, nudo {r['nudo']}", f"{fm(abs(r['smax']),1)} MPa", f"{fm(r['cap'],1)} MPa", r['dcr']))
        expl = ('Flexión de la franja de BS-G con la tracción de servicio del bulón (I-UA6-6, I-UA6-7).' if 'agujero' in tit
                else 'Tensión de servicio en la garganta del filete.')
        d.add(paso('Ciclo y admisible', al(rf"\sigma_{{\max}} &= {fm(r['smax'],1)}\MPa,\quad \sigma_{{otro}} = {fm(r['sotro'],1)}\MPa,\quad \kappa = {fm(r['kappa'],3)}",
                                           rf"\sigma_D &= {fm(r['cap'],1)}\MPa,\quad U = |\sigma_{{\max}}|/\sigma_D = \boxed{{{fm(r['dcr'],3)}}}\quad(\text{{sin 40 kN: }}{fm(r35['dcr'],3)})"),
                   f"ISO 5049-1 §7.3, {esc(r['det'])}", expl))
    d.add(r"Las restantes componentes de corte quedan por debajo (tabla de la sección de resumen)." + "\n")

    # 8 supuestos
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', [
        r'S-UA6-01 & Rosca del bulón & Hasta a lo sumo 16,7~mm bajo la cabeza (bulón totalmente roscado); plano de corte por la rosca & El largo roscado no figura en el CAD; con caña lisa el bulón no entra en la rosca de BS-UT & a verificar',
        r'S-UA6-02 & Punta del bulón & El M20$\times$60 entra 11,5~mm en la tapa de la testera: agujeros $\varnothing$22 en la tapa (Decisión interna D-21) o bulón M20$\times$45 (barrido verificado con ambos) & CAD: la tapa no tiene agujeros & a definir',
        r'S-T07 & Material de la tapa de la testera & F-24 ($F_y$ 235~MPa) & Proveedor, sin certificado & a verificar',
        r'S-048 & Corrimiento CAD--modelo & 56~mm en la luz & Alineación de la columna CT con el nudo & a verificar',
        r'S-U08 & Análisis del modelo & Método de Análisis Directo (rigidez 0,8) & Modelo estructural & a verificar',
        r'S-PN2 & Contrapeso en «Rueda izq. -- centro derecho» & 40~kN (no 35) & Modelo estructural & a definir'],
        '@{}p{1.6cm}p{2.6cm}p{5.0cm}p{4.0cm}p{1.4cm}@{}', 'Supuestos vigentes.'))
    d.add(r"""\section*{Referencias}
\begin{enumerate}[nosep]
\item ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}, AISC, 2022.
\item ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials — Part 1: Rules for the design of steel structures}.
\item IRAM-IAS U 500-42:2000 y U 500-503:2012, chapas y aceros estructurales.
\end{enumerate}
""")
    rc, err = d.compilar(sal, 'memoria-UA6-brida-BS')
    print('rc', rc, err[:5])


if __name__ == '__main__':
    main()
