"""Plano de detalle de la tope-grapa (sujeción de la barra □2¼″ del carro al HEB 120), A3, LaTeX + shigley-tikz.
Geometría de D-TR24 (memoria rev-0). 3 bulones por tope-grapa (D-TR27); cantidad por media barra N_MB = 3 (D-TR26).
Uso: python3 plano.py [N_MB]"""
import sys, subprocess, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
N_MB = int(sys.argv[1]) if len(sys.argv) > 1 else 3
import re
L_MB, E_P = 10800, 150          # largo de media barra (CAD, STEP 16 dic) y distancia de la tope-grapa a la punta
N_BU = int(re.search(r'^N_BU, S_BU = (\d+)', (HERE / 'calc.py').read_text(), re.M).group(1))   # una sola fuente: calc.py
assert N_MB >= 2
paso = (L_MB - 2 * E_P) / (N_MB - 1)
pos = [250, 5400, 10550] if N_MB == 3 else [round(E_P + i * paso) for i in range(N_MB)]   # ejes a 250 de cada punta y en la mitad (D-TR48)
n_carro = 4 * N_MB
fmt = lambda x: f"{x:,.0f}".replace(",", " ")

TEX = r"""\documentclass[10pt]{article}
\usepackage[a3paper,landscape,margin=8mm]{geometry}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{helvet}\renewcommand{\familydefault}{\sfdefault}\usepackage{amsmath,amssymb}\usepackage[spanish]{babel}\usepackage{graphicx}
__UNI__
\usepackage{tikz}\usepackage{shigley-tikz}\usepackage{array,tabularx,booktabs}
\pagestyle{empty}\setlength{\parindent}{0pt}
\begin{document}
\noindent\begin{tikzpicture}[x=1mm,y=1mm]
\useasboundingbox (0,0) rectangle (400,277);
% marco A3 útil 400 x 277
\draw[line width=0.8pt] (0,0) rectangle (400,277);
% ---------------- VISTA 1: corte A-A por un bulón, 1:1 ----------------
\begin{scope}[shift={(70,185)}]
\node[font=\bfseries] at (0,80) {CORTE A--A \quad (1:1)};
\fill[fijo] (-60,-11) rectangle (60,-14);
\draw[perfil corte] (-60,-11) rectangle (60,0);
\draw[chapa corte inv] (-28.575,0) rectangle (28.575,57.15);
\draw[chapa corte] (-41.275,0) rectangle (-28.575,36);
\draw[chapa corte] (28.575,0) rectangle (41.275,36);
\draw[bulon] (-43.775,12) rectangle (66.225,24);
\draw[hex] (-51.275,9) rectangle (-43.775,27); \draw[hex] (43.775,9) rectangle (55.775,27);
\draw[arandela] (-43.775,6) rectangle (-41.275,30); \draw[arandela] (41.275,6) rectangle (43.775,30);
\sgfilete{-41.275,0}{180}{90}{6}\sgfilete{41.275,0}{0}{90}{6}
\draw[eje] (-66,18) -- (66,18); \draw[eje] (0,-18) -- (0,64);
\sgcota{-28.575,57.15}{28.575,57.15}{0.8}{57,15}
\sgcota{-41.275,36}{-28.575,36}{0.6}{12,7}
\sgcota{41.275,36}{41.275,0}{3.8}{36}
\sgcota{66.225,18}{66.225,0}{0.6}{18}
\draw[ext] (-40,0) -- (-62,-24) -- (-30,-24); \fill (-55,-24) -- (-52,-21) -- (-49,-24) -- cycle;
\node[font=\footnotesize, above right] at (-48,-24) {6 \ 2$\times$95 (110)};
\draw[ext] (-22,50) -- (-50,66) node[rotulo pieza, left] {5};
\draw[ext] (-36,30) -- (-64,44) node[rotulo pieza, left] {1};
\draw[ext] (-47,26) -- (-66,34) node[rotulo pieza, left] {2};
\draw[ext] (50,26) -- (64,40) node[rotulo pieza, right] {3};
\draw[ext] (42.5,29) -- (56,52) node[rotulo pieza, right] {4};
\draw[ext] (52,-5) -- (64,-5) node[rotulo pieza, right] {ala HEB 120};
\end{scope}
% ---------------- VISTA 2: conjunto, vista lateral exterior, 1:2 ----------------
\begin{scope}[shift={(265,195)},x=0.5mm,y=0.5mm]
\node[font=\bfseries] at (0,120) {CONJUNTO \quad VISTA LATERAL EXTERIOR \quad (1:2)};
\fill[fijo] (-210,-11) rectangle (210,-15);
\draw[perfil corte] (-210,-11) rectangle (210,0);
\draw[chapa vista] (-210,0) rectangle (210,57.15);
\draw[chapa] (-150,0) rectangle (150,36);
\foreach \z in {-40,0,40}{\draw[hex] (\z-9,9) rectangle (\z+9,27); \draw[sg/fina] (\z,18) circle (7);}
\foreach \z in {-40,0,40}{\draw[eje] (\z,-20) -- (\z,70);} \draw[eje] (-170,18) -- (170,18);
\draw[soldadura] (-150,-1) rectangle (-55,1); \draw[soldadura] (55,-1) rectangle (150,1);
\draw[ext,-stealth] (-170,8) -- (-208,8); \draw[ext,-stealth] (170,8) -- (208,8);
\sgcota{-150,0}{-55,0}{-1.2}{95}\sgcota{-55,0}{55,0}{-1.2}{110}\sgcota{55,0}{150,0}{-1.2}{95}
\sgcota{-150,0}{150,0}{-2.2}{300}
\sgcota{0,0}{-40,0}{0.7}{40}\sgcota{40,0}{0,0}{0.7}{40}
\sgcota{150,36}{150,0}{1.0}{36}
\draw[corte] (0,80) -- (0,66); \node[font=\bfseries] at (-8,78) {A};
\draw[corte] (0,-25) -- (0,-35); \node[font=\bfseries] at (-8,-32) {A};
\node[rotulo pieza, anchor=south east] at (210,62) {pares de topes □⅝″ × 200 vecinos con eje a 300 (luz libre 50)};
\end{scope}
% ---------------- VISTA 3: pieza 1 chapa, 1:2 ----------------
\begin{scope}[shift={(90,110)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-150,62) {PIEZA 1 \quad CHAPA ½″ × 36 × 300 \quad F-24 \quad (1:2)};
\draw[chapa vista] (-150,0) rectangle (150,36);
\foreach \z in {-40,0,40}{\draw[sg/visible, fill=white] (\z,18) circle (7); \sgcentro{\z,18}{11}}
\sgcota{-150,36}{150,36}{1.0}{300}
\sgcota{-150,0}{-40,0}{-0.8}{110}\sgcota{-40,0}{0,0}{-0.8}{40}\sgcota{0,0}{40,0}{-0.8}{40}
\sgcota{150,36}{150,0}{0.9}{36}\sgcota{50,18}{50,0}{0.5}{18}
\node[font=\footnotesize] at (75,28) {3 $\times$ Ø14};
\begin{scope}[shift={(185,0)}]
\draw[chapa corte] (0,0) rectangle (12.7,36);
\sgcota{0,36}{12.7,36}{0.6}{12,7}
\end{scope}
\end{scope}
% ---------------- VISTA 4: pieza 5 barra, agujereado, 1:2 ----------------
\begin{scope}[shift={(105,55)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-160,74) {PIEZA 5 \quad BARRA □2¼″ SAE 1045: AGUJEREADO \quad (1:2)};
\draw[chapa vista] (-160,0) -- (160,0) -- (160,57.15) -- (-160,57.15);
\draw[sg/visible] (-160,0) -- (-160,57.15); \draw[sg/fina, decorate] (160,0) -- (160,57.15);
\foreach \z in {-40,0,40}{\draw[sg/visible, fill=white] (\z,18) circle (7); \sgcentro{\z,18}{11}}
\sgcota{0,0}{-40,0}{0.7}{40}\sgcota{40,0}{0,0}{0.7}{40}
\sgcota{140,18}{140,0}{0.5}{18}\sgcota{160,57.15}{160,0}{0.8}{57,15}
\node[font=\footnotesize, align=left, anchor=west] at (-155,30) {3 $\times$ Ø14 pasantes, perpendiculares\\a la cara lateral; desde la cara de apoyo};
\begin{scope}[shift={(205,0)}]
\draw[chapa corte inv] (0,0) rectangle (57.15,57.15);
\draw[sg/oculta] (0,11) -- (57.15,11); \draw[sg/oculta] (0,25) -- (57.15,25); \draw[eje] (-6,18) -- (63,18);
\node[font=\footnotesize] at (28.6,-8) {corte};
\end{scope}
\end{scope}
% ---------------- VISTA 5: media barra, ubicación, 1:50 ----------------
\begin{scope}[shift={(14,8)},x=0.02mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (0,58) {UBICACIÓN EN CADA MEDIA BARRA (__N__ tope-grapas; largo 1:50, alto sin escala)};
\draw[chapa vista] (0,0) rectangle (__L__,14);
\node[font=\footnotesize, anchor=north west] at (0,-1) {junta central};
\node[font=\footnotesize, anchor=north east] at (__L__,-1) {fin de vía};
__POS__
\sgcota{0,14}{__L__,14}{1.6}{__LT__}
\end{scope}
% ---------------- LISTA DE PIEZAS, NOTAS Y RÓTULO ----------------
\node[anchor=north west, font=\footnotesize] at (245,62) {\begin{tabular}{@{}c l c c l@{}}\toprule
Ítem & Pieza & x sujeción & x carro & Material\\\midrule
1 & Chapa ½″ × 36 × 300, 3 agujeros Ø14 (láser) & 2 & __C2__ & F-24 (IRAM-IAS U 500-42)\\
2 & Bulón hexagonal M12 × 110, rosca parcial & 3 & __C3__ & 10.9\\
3 & Tuerca hexagonal gruesa M12 ($m$ 12) & 3 & __C3__ & clase 10\\
4 & Arandela plana templada M12 & 6 & __C6__ & templada\\
5 & Agujeros Ø14 en la barra □2¼″ & 3 & __C3__ & SAE 1045\\
6 & Filete z6, 2 × 95 por chapa, lado exterior & 2 & __C2__ & E70\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize, text width=150mm, align=left] at (245,112) {\textbf{Notas}\\[1mm]
1. Apriete 126 N\,m con llave dinamométrica (ISO 5049-1 tabla 14). Bulón y tuerca nuevos en cada montaje; sin arandela elástica.\\
2. Caras chapa--barra sin pintura, aceite ni cascarilla suelta, cepilladas ($\mu$ 0,3).\\
3. Agujereado de la barra: con la chapa (ítem 1) como plantilla, fijada contra la barra; taladro magnético o radial, broca HSS-Co Ø14.\\
4. Las chapas se sueldan apoyadas contra la barra con los bulones apretados: el apriete no cierra ninguna luz.\\
5. Soldadura calidad K3, electrodo E70, inspección visual. Símbolo ISO 2553 (sistema A).\\
6. Cada tope-grapa reemplaza un par de topes □⅝″ × 200; el par vecino queda con su eje a 300 mm del de la chapa (50 mm libres).\\
7. Barra, HEB y ubicación medidos del STEP 10.03 (16 dic 2026). Cotas en mm.};
\draw (245,0) rectangle (400,22);
\node[anchor=west] at (247,11) {\includegraphics[height=14mm]{__LOGO__}};
\node[anchor=west, font=\small, align=left] at (290,11) {\textbf{Sujeción de la barra del carro al HEB 120: tope-grapa}\\Scrapper · carro del redler (10.04) · Memoria sujecion-barra-carro Rev. 0\\Rev. 0 · 22 dic 2026 · Escalas indicadas · A3};
\end{tikzpicture}
\end{document}
"""
UNI = open(HERE / "memoria-sujecion-barra-carro.tex", encoding="utf-8").read()
UNI = "\n".join(l for l in UNI.splitlines() if l.startswith("\\DeclareUnicodeCharacter"))
POS = "\n".join(
    rf"\draw[chapa] ({p - 150},14) rectangle ({p + 150},20); \draw[ext] ({p},20) -- ({p},30) node[above, font=\footnotesize] {{{fmt(p)}}};"
    for p in pos)
tex = (TEX.replace("__UNI__", UNI).replace("__POS__", POS).replace("__N__", str(N_MB)).replace("__C2__", str(2 * n_carro)).replace("__C3__", str(N_BU * n_carro)).replace("__C6__", str(2 * N_BU * n_carro)).replace("__LT__", fmt(L_MB)).replace("__L__", str(L_MB))
       .replace("__LOGO__", str(ROOT / "plantillas/marca/laurus-logo-color.png")))
out = HERE / "plano-sujecion-barra-carro.tex"
out.write_text(tex, encoding="utf-8")
env = dict(os.environ, TEXINPUTS=f".:{ROOT / 'plantillas'}:")
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, env=env, capture_output=True, text=True)
log = (HERE / "plano-sujecion-barra-carro.log").read_text(errors="ignore")
print("pdflatex", r.returncode, [l for l in log.splitlines() if l.startswith("!")][:3], "pos", pos, "bulones/carro", 3 * n_carro)
