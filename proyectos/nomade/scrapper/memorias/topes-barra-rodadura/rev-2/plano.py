"""Plano A3 de los topes laterales □⅝″ de la barra del carro (D-TR35, D-TR39): corte, planta, pieza, lista y notas.
Uso: python3 plano.py  ->  plano-topes-barra.pdf (fuente .tex al lado)."""
import os, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
B, BISEL, LUZ, L = 15.875, 7.0, 6.0, 200.0   # doble bisel (K) de 7 nominal (mínimo 6,5, el de cálculo) a 45° por lado (D-TR39)
RAIZ = B - 2 * BISEL              # talón central
XB = 57.15 / 2                    # media barra □2¼″ (STEP 10.03)
XI = XB + LUZ                     # cara interior del tope
XO = XI + B                       # cara exterior del tope
XR = XO - BISEL                   # fin del talón, lado exterior
XQ = XI + BISEL                   # inicio del talón, lado interior
HB = BISEL                        # altura del bisel a 45°
assert abs((XO - XR) - HB) < 1e-9 and 60 - XO > 0 and RAIZ < 3   # bisel a 45° y tope dentro del ala (120/2)
f = lambda v: f"{v:.3f}".rstrip('0').rstrip('.')
c = lambda v: f"{v:.2f}".rstrip('0').rstrip('.').replace('.', ',')
TEX = r"""\documentclass[10pt]{article}
\usepackage[a3paper,landscape,margin=8mm]{geometry}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{helvet}\renewcommand{\familydefault}{\sfdefault}\usepackage{amsmath,amssymb}\usepackage[spanish]{babel}\usepackage{graphicx}
__UNI__
\usepackage{tikz}\usepackage{shigley-tikz}\usepackage{array,tabularx,booktabs}
\pagestyle{empty}\setlength{\parindent}{0pt}
\newcommand{\simHV}[1]{\draw[line width=0.5pt] (#1) ++(0,0) -- ++(0,-3.2) ++(0,3.2) ++(0,0) -- ++(3.2,-3.2);}
\begin{document}
\noindent\begin{tikzpicture}[x=1mm,y=1mm]
\useasboundingbox (0,0) rectangle (400,277);
\draw[line width=0.8pt] (0,0) rectangle (400,277);
% ---------------- VISTA 1: corte B-B por el tope, 2:1 ----------------
\begin{scope}[shift={(40,190)},x=2mm,y=2mm]
\node[font=\bfseries, anchor=west] at (-14,36) {CORTE B--B \quad (2:1)};
\draw[perfil corte] (-12,-11) -- (60,-11) -- (60,0) -- (-12,0);
\draw[sg/visible] (-12,0) .. controls (-13,-4) and (-11,-7) .. (-12,-11);
\draw[chapa corte inv] (-12,0) -- (__XB__,0) -- (__XB__,30) -- (-12,30);
\draw[sg/visible] (-12,30) .. controls (-13,26) and (-11,22) .. (-12,0);
\draw[chapa corte] (__XI__,__HB__) -- (__XQ__,0) -- (__XR__,0) -- (__XO__,__HB__) -- (__XO__,__B__) -- (__XI__,__B__) -- cycle;
\fill[soldadura] (__XR__,0) -- (__XO__,__HB__) -- (__XW__,0) -- cycle;
\fill[soldadura] (__XQ__,0) -- (__XI__,__HB__) -- (__XI__,0) -- cycle;
\draw[eje] (0,-14) -- (0,33); \node[font=\scriptsize, anchor=south, fill=white, inner sep=1pt] at (0,33) {eje de la barra};
% cotas desde bordes
\sgcota{__XB__,__B__}{__XI__,__B__}{1.4}{__LUZt__}
\sgcota{__XI__,__B__}{__XO__,__B__}{1.4}{__Bt__}
\sgcota{__XO__,__B__}{__XO__,0}{1.2}{__Bt__}
\sgcota{__XO__,__HB__}{__XO__,0}{1.7}{__HBt__}
\sgcota{__XQ__,0}{__XR__,0}{-1.6}{__RAt__}
\sgcota{__XO__,0}{60,0}{-1.6}{__Rt__}
\draw[ext] (__XR__,0) ++(0.6,0) arc (0:45:2.4) node[midway, right, font=\scriptsize] {$45^\circ$};
% símbolo ISO 2553 (sistema A): doble bisel K, garganta s
\draw[ext] (__XWm__,2) -- (54,20) -- (70,20);
\draw[line width=0.5pt] (60.5,16.5) -- (60.5,23.5) (60.5,20) -- (64,23.5) (60.5,20) -- (64,16.5);
\node[font=\footnotesize, anchor=south east] at (60.2,20) {s6,5};
\node[font=\footnotesize, anchor=south west] at (64.5,20) {200};
\node[font=\scriptsize, anchor=north west] at (54,19.4) {s6,5};
\draw[ext] (__XIm__,1.5) -- (20,8) node[rotulo pieza, left] {enrasada};
\draw[ext] (20,-6) -- (26,-16) node[rotulo pieza, right] {ala HEB 120 ($t_f$ 11)};
\draw[ext] (8,24) -- (-2,40) node[rotulo pieza, left] {barra □2¼″};
\draw[ext] (40,12) -- (32,26) node[rotulo pieza, above] {1};
\end{scope}
% ---------------- VISTA 2: planta de un par de topes, 1:2 ----------------
\begin{scope}[shift={(270,190)},x=0.5mm,y=0.5mm]
\node[font=\bfseries] at (0,105) {VISTA C \quad PLANTA DE UN PAR DE TOPES \quad (1:2)};
\draw[chapa vista] (-160,-60) rectangle (160,60);
\draw[chapa vista, fill=gray!35] (-160,-__XB__) rectangle (160,__XB__);
\foreach \s in {1,-1}{
 \draw[chapa vista, fill=gray!55] (-100,\s*__XI__) rectangle (100,\s*__XO__);
 \fill[soldadura] (-100,\s*__XO__) rectangle (100,\s*__XO__+2*\s); \fill[soldadura] (-100,\s*__XI__) rectangle (100,\s*__XI__+1.5*\s);
 \fill[soldadura] (-106,\s*__XI__) rectangle (-100,\s*__XO__) (100,\s*__XI__) rectangle (106,\s*__XO__);}
\draw[eje] (-170,0) -- (170,0) (0,-70) -- (0,70);
\node[font=\footnotesize, fill=gray!35, inner sep=1pt] at (70,10) {barra};
\sgcota{-100,__XO__}{100,__XO__}{1.4}{200}
\sgcota{160,60}{160,-60}{1.0}{120}
\sgcota{-160,__XB__}{-160,-__XB__}{1.0}{57,15}
\draw[corte] (40,75) -- (40,62); \draw[corte] (40,-75) -- (40,-62);
\node[font=\bfseries] at (46,72) {B}; \node[font=\bfseries] at (46,-72) {B};
\draw[ext] (-60,__XOw__) -- (-80,86) -- (-130,86);
\draw[line width=0.5pt] (-110,79) -- (-110,93) (-110,86) -- (-103,93) (-110,86) -- (-103,79);
\node[font=\footnotesize, anchor=south east] at (-111,86) {s6,5};
\node[font=\footnotesize, anchor=south west] at (-102,86) {200};
\draw[ext] (103,-__XOw__) -- (125,-82) -- (150,-82);
\fill (133,-82) -- (133,-75) -- (140,-82) -- cycle;
\node[font=\footnotesize, anchor=south west] at (141,-82) {z6};
\node[font=\footnotesize, anchor=north west, align=left] at (-160,-66) {par siguiente a 1212,5 (eje a eje), ver nota 4};
\draw[ext] (-40,-__XI__) ++(0,-3) -- (-30,-50) node[rotulo pieza, right] {1};
\end{scope}
% ---------------- VISTA 3: pieza 1, 1:1 ----------------
\begin{scope}[shift={(20,62)}]
\node[font=\bfseries, anchor=west] at (-6,40) {PIEZA 1 \quad TOPE □⅝″ × 200 \quad F-24 laminado \quad (1:1)};
\draw[chapa vista, fill=gray!55] (0,0) rectangle (200,__B__);
\draw[sg/visible] (0,__HB__) -- (200,__HB__);
\sgcota{0,__B__}{200,__B__}{1.0}{200}
\sgcota{200,__B__}{200,0}{1.0}{__Bt__}
\sgcota{0,__HB__}{0,0}{-1.0}{__HBt__}
\node[font=\footnotesize, anchor=north west] at (0,-3) {vista lateral: bisel a 45° en las dos aristas inferiores, en toda la longitud};
\begin{scope}[shift={(218,0)},x=2mm,y=2mm]
\draw[chapa corte] (0,__HB__) -- (__HB__,0) -- (__BR__,0) -- (__B__,__HB__) -- (__B__,__B__) -- (0,__B__) -- cycle;
\sgcota{__HB__,0}{__BR__,0}{-0.8}{__RAt__}
\sgcota{0,__B__}{__B__,__B__}{0.8}{__Bt__}
\node[font=\footnotesize] at (__Bh__,-6) {sección (2:1)};
\end{scope}
\end{scope}
% ---------------- UBICACIÓN DE LOS PARES EN CADA MEDIA BARRA, 1:50 ----------------
\begin{scope}[shift={(14,10)},x=0.02mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (0,52) {UBICACIÓN EN CADA MEDIA BARRA \quad (largo 1:50, alto sin escala) \quad 8 pares de topes + 3 tope-grapas};
\draw (0,4) rectangle (10800,10);\fill[black!75] (100,-3) rectangle (400,17);\fill[black!75] (5250,-3) rectangle (5550,17);\fill[black!75] (10400,-3) rectangle (10700,17);\draw[fill=gray!35] (450,0) rectangle (650,14);\draw[fill=gray!35] (1662.5,0) rectangle (1862.5,14);\draw[fill=gray!35] (2875,0) rectangle (3075,14);\draw[fill=gray!35] (4087.5,0) rectangle (4287.5,14);\draw[fill=gray!35] (6512.5,0) rectangle (6712.5,14);\draw[fill=gray!35] (7725,0) rectangle (7925,14);\draw[fill=gray!35] (8937.5,0) rectangle (9137.5,14);\draw[fill=gray!35] (10150,0) rectangle (10350,14);
\node[font=\footnotesize, anchor=north west] at (0,-5) {junta central}; \node[font=\footnotesize, anchor=north east] at (10800,-5) {fin de vía};\node[font=\footnotesize, anchor=north] at (5400,-5) {negro: tope-grapa \quad gris: par de topes □⅝″ \quad eje: mitad de la media barra};\draw[dash dot,red!70!black] (5400,-3) -- (5400,22);\foreach \x in {0,250,550,4187.5,5400,6612.5,10250,10550,10800} \draw[thin] (\x,19) -- (\x,44);\draw[stealth-stealth,thin] (0,42) -- node[font=\footnotesize,above,inner sep=1pt] {250} (250,42);\draw[stealth-stealth,thin] (250,34) -- node[font=\footnotesize,above,inner sep=1pt] {300} (550,34);\draw[stealth-stealth,thin] (550,42) -- node[font=\footnotesize,above,inner sep=1pt] {3 $\times$ 1212,5} (4187.5,42);\draw[stealth-stealth,thin] (4187.5,34) -- node[font=\footnotesize,above,inner sep=1pt] {1212,5} (5400,34);\draw[stealth-stealth,thin] (5400,34) -- node[font=\footnotesize,above,inner sep=1pt] {1212,5} (6612.5,34);\draw[stealth-stealth,thin] (6612.5,42) -- node[font=\footnotesize,above,inner sep=1pt] {3 $\times$ 1212,5} (10250,42);\draw[stealth-stealth,thin] (10250,34) -- node[font=\footnotesize,above,inner sep=1pt] {300} (10550,34);\draw[stealth-stealth,thin] (10550,42) -- node[font=\footnotesize,above,inner sep=1pt] {250} (10800,42);\draw[stealth-stealth,thin] (250,26) -- node[font=\footnotesize,above,inner sep=1pt] {5150} (5400,26);\draw[stealth-stealth,thin] (5400,26) -- node[font=\footnotesize,above,inner sep=1pt] {5150} (10550,26);
\end{scope}
% ---------------- DETALLE DEL ARRANQUE, PLANTA 1:10 ----------------
\begin{scope}[shift={(40,131.5)},x=0.065mm,y=0.1mm]
\node[font=\bfseries, anchor=west] at (-400,215) {DETALLE DEL ARRANQUE \quad planta, largo 1:15 \quad cotas desde la punta, lado junta central};
\fill[blue!6] (0,-60) rectangle (2100,60); \draw (2100,-60) -- (0,-60) -- (0,60) -- (2100,60); \fill[gray!30] (0,-28.6) rectangle (2100,28.6); \draw (2100,-28.6) -- (0,-28.6) -- (0,28.6) -- (2100,28.6);\fill[black!75] (100,34.6) rectangle (400,60); \fill[black!75] (100,-60) rectangle (400,-34.6);\draw[fill=gray!55] (450,34.6) rectangle (650,50.5); \draw[fill=gray!55] (450,-50.5) rectangle (650,-34.6);\draw[fill=gray!55] (1662.5,34.6) rectangle (1862.5,50.5); \draw[fill=gray!55] (1662.5,-50.5) rectangle (1862.5,-34.6);\draw[thin] (0,-75) -- (0,160);\draw[thin,dash dot,red!70!black] (250,-75) -- (250,160);\draw[thin,dash dot,red!70!black] (550,-75) -- (550,160);\draw[thin,dash dot,red!70!black] (1762.5,-75) -- (1762.5,160);\draw[stealth-stealth,thin] (0,110) -- node[font=\footnotesize,above,inner sep=1pt] {250} (250,110);\draw[stealth-stealth,thin] (250,110) -- node[font=\footnotesize,above,inner sep=1pt] {300} (550,110);\draw[stealth-stealth,thin] (550,110) -- node[font=\footnotesize,above,inner sep=1pt] {1212,5} (1762.5,110);\draw[stealth-stealth,thin] (0,150) -- node[font=\footnotesize,above,inner sep=1pt] {siguen cada 1212,5 hasta 4187,5; tope-grapa central en 5400} (1762.5,150);\draw[thin] (0,-75) -- (0,-122);\draw[thin] (100,-75) -- (100,-122);\draw[thin] (400,-75) -- (400,-122);\draw[thin] (450,-75) -- (450,-122);\draw[thin] (650,-75) -- (650,-122);\draw[thin] (1662.5,-75) -- (1662.5,-122);\draw[thin] (1862.5,-75) -- (1862.5,-122);\draw[stealth-stealth,thin] (0,-110) -- node[font=\footnotesize,below,inner sep=1pt] {100} (100,-110);\draw[stealth-stealth,thin] (100,-110) -- node[font=\footnotesize,below,inner sep=1pt] {300} (400,-110);\draw[stealth-stealth,thin] (400,-110) -- node[font=\footnotesize,below,inner sep=1pt] {50} (450,-110);\draw[stealth-stealth,thin] (450,-110) -- node[font=\footnotesize,below,inner sep=1pt] {200} (650,-110);\draw[stealth-stealth,thin] (650,-110) -- node[font=\footnotesize,below,inner sep=1pt] {1012,5} (1662.5,-110);\draw[stealth-stealth,thin] (1662.5,-110) -- node[font=\footnotesize,below,inner sep=1pt] {200} (1862.5,-110);\node[font=\footnotesize,anchor=east] at (-20,0) {punta de la barra}; \node[font=\footnotesize,anchor=west] at (2130,0) {barra}; \node[font=\footnotesize,anchor=west] at (2130,47) {ala HEB 120};\node[font=\footnotesize,anchor=west] at (2130,110) {arriba: ejes}; \node[font=\footnotesize,anchor=west] at (2130,-110) {abajo: largos y luces};\node[font=\footnotesize,anchor=south west] at (110,62) {tope-grapa}; \node[font=\footnotesize,anchor=south west] at (460,62) {par 1}; \node[font=\footnotesize,anchor=south west] at (1672,62) {par 2};
\end{scope}
% ---------------- LISTA, NOTAS Y RÓTULO ----------------
\node[anchor=north west, font=\footnotesize] at (278,128) {\begin{tabular}{@{}c l c l@{}}\toprule
Ítem & Pieza & x par & Material\\\midrule
1 & Tope □⅝″ × 200, doble bisel 45° de __HBt__ (mín. 6,5), talón __RAt__ & 2 & F-24 (U 500-503)\\
2 & Soldadura K s6,5 × 200, una por lado & 4 & Alambre clase 70\\
3 & Filete z6 en las dos puntas de cada tope & 4 & Alambre clase 70\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize, text width=118mm, align=left] at (278,92) {\textbf{Notas}\\[1mm]
1. Bisel a 45° de __HBt__ mm (mínimo 6,5), amolado en las dos aristas inferiores del tope; queda un talón central de __RAt__ (máximo 2,9).\\
2. Soldadura interior enrasada con la cara interior del tope: amolar lo que sobresalga hacia la barra. Luz __LUZt__ entre barra y tope. Soldar los topes sin la barra puesta, ubicados con plantilla.\\
3. Soldadura de doble bisel (K): el cálculo toma 6,5 mm de cada bisel (talón sin fundir). Proceso MIG/MAG (GMAW) con mezcla argón–CO\textsubscript{2} y alambre clase 70, solo en posición plana u horizontal (AISC 360-22 t.J2.1): no soldar en vertical ni sobre cabeza, ni con electrodo revestido. Inspección visual (Decisión interna D-TR41). Símbolos ISO 2553, sistema A.\\
4. Un solo patrón de 1212,5 mm eje a eje, que sale de la mitad de la media barra (5400 desde la punta del lado de la junta central, donde va una tope-grapa) hacia los dos extremos: pares en 550, 1762,5, 2975, 4187,5 y simétricos. Tope-grapas en 250, 5400 y 10 550 (ver plano de la sujeción). Media barra de 10 800. Por media barra: 8 pares (16 topes) y 3 tope-grapas (Decisión interna D-TR48, CAD).\\
5. Barra, HEB y ubicación medidos del STEP 10.03 (16 dic 2026). Cotas en mm.};
\draw (245,0) rectangle (400,22);
\node[anchor=west] at (247,11) {\includegraphics[height=14mm]{__LOGO__}};
\node[anchor=west, font=\small, align=left] at (290,11) {\textbf{Topes laterales □⅝″ de la barra del carro}\\Scrapper · vía del carro del redler · Memoria topes-barra-rodadura Rev. 2\\Rev. 2 · 22 dic 2026 · Escalas indicadas · A3};
\end{tikzpicture}
\end{document}
"""
UNI = open(HERE.parents[1] / "sujecion-barra-carro/rev-0/memoria-sujecion-barra-carro.tex", encoding="utf-8").read()
UNI = "\n".join(l for l in UNI.splitlines() if l.startswith("\\DeclareUnicodeCharacter"))
rep = {"__UNI__": UNI, "__XB__": f(XB), "__XI__": f(XI), "__XO__": f(XO), "__XR__": f(XR), "__XQ__": f(XQ), "__XIm__": f(XI + 1.5), "__BR__": f(B - BISEL), "__HB__": f(HB), "__B__": f(B),
       "__XW__": f(XO + 2), "__XWm__": f(XO + 0.7), "__XRm__": f(XI + RAIZ / 2), "__XOw__": f(XO + 2),
       "__RA__": f(RAIZ), "__RAt__": c(round(RAIZ, 1)), "__Bh__": f(B / 2), "__LUZt__": c(LUZ), "__Bt__": c(B), "__HBt__": c(HB), "__Rt__": c(60 - XO),
       "__LOGO__": str(ROOT / "plantillas/marca/laurus-logo-color.png")}
tex = TEX
for k, v in rep.items(): tex = tex.replace(k, v)
out = HERE / "plano-topes-barra.tex"
out.write_text(tex, encoding="utf-8")
env = dict(os.environ, TEXINPUTS=f".:{ROOT / 'plantillas'}:")
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, env=env, capture_output=True, text=True)
log = (HERE / "plano-topes-barra.log").read_text(errors="ignore")
print("pdflatex", r.returncode, [l for l in log.splitlines() if l.startswith("!")][:3])
