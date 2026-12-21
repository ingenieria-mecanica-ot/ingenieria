"""Plano A3 del tope de fin de vía del puente (D-TR13, D-TR33, D-TR50): corte, vista lateral, planta, lista y notas.
Geometría: la de calc.py (concepto A). Uso: python3 plano.py  ->  plano-tope-fin-via-puente.pdf (fuente .tex al lado)."""
import os, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
TEX = r"""\documentclass[10pt]{article}
\usepackage[a3paper,landscape,margin=8mm]{geometry}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{helvet}\renewcommand{\familydefault}{\sfdefault}\usepackage{amsmath,amssymb}\usepackage[spanish]{babel}\usepackage{graphicx}
__UNI__
\usepackage{tikz}\usepackage{shigley-tikz}\usepackage{array,tabularx,booktabs}
\pagestyle{empty}\setlength{\parindent}{0pt}
\begin{document}
\noindent\begin{tikzpicture}[x=1mm,y=1mm]
\useasboundingbox (0,0) rectangle (400,277);
\draw[line width=0.8pt] (0,0) rectangle (400,277);
% ---------------- CORTE TRANSVERSAL B-B por un bulón, 1:5 ----------------
\begin{scope}[shift={(70,150)},x=0.2mm,y=0.2mm]
\node[font=\bfseries, anchor=west] at (-230,420) {CORTE B--B \quad (1:5)};
\node[font=\scriptsize, anchor=west] at (-230,400) {por los bulones, mirando hacia el extremo del riel};
\draw[chapa corte] (-210,-38.1) rectangle (210,0);
\draw[perfil] (-100,0) -- (100,0) -- (100,11) -- (45,15.4) -- (22.5,22) -- (22.5,45.5) -- (37.5,50) -- (37.5,85) -- (-37.5,85) -- (-37.5,50) -- (-22.5,45.5) -- (-22.5,22) -- (-45,15.4) -- (-100,11) -- cycle;
\foreach \s in {-1,1}{
  \draw[chapa corte inv] (\s*132,0) rectangle (\s*150,9.525);
  \draw[chapa corte,rotate around={\s*-2.17:(\s*90,11.8)}] (\s*90,11.8) rectangle (\s*150,49.9);
  \draw[chapa vista] (\s*154,0) rectangle (\s*186,285);
  \draw[eje] (\s*120,-70) -- (\s*120,90);
  \sgfilete{\s*186,0}{90}{\s*90-90}{8}
  \draw[bulon v] (\s*120-10,-42) rectangle (\s*120+10,85);
  \draw[hex] (\s*120-15,-42) rectangle (\s*120+15,-55);
  \draw[arandela] (\s*120-18,-38.1) rectangle (\s*120+18,-42);
  \draw[arandela] (\s*120-18,52) rectangle (\s*120+18,56);
  \draw[hex] (\s*120-15,56) rectangle (\s*120+15,74);
  \sgfilete{\s*154,0}{90}{\s*90+90}{8}
}
\sgcota{-100,-38.1}{100,-38.1}{-0.9}{200 (patín A75)}
\sgcota{-120,-38.1}{120,-38.1}{-1.7}{240}
\sgcota{-210,-38.1}{210,-38.1}{-2.5}{420}
\sgcota{90,49.9}{150,49.9}{0.9}{60}
\sgcota{154,285}{186,285}{0.6}{31,75}
\sgcota{0,285}{154,285}{1.4}{154}
\sgcota{186,285}{186,0}{0.6}{285}
\sgcota{210,0}{210,-38.1}{0.5}{38,1}
\draw[ext] (141,5) -- (175,-60) node[rotulo pieza, below] {3};
\draw[ext] (130,40) -- (120,120) node[rotulo pieza, above] {2};
\draw[ext] (-170,-20) -- (-200,-70) node[rotulo pieza, below] {1};
\draw[ext] (-170,120) -- (-215,150) node[rotulo pieza, left] {4};
\draw[ext] (0,70) -- (-40,135) node[rotulo pieza, above] {riel A75};
\end{scope}
% ---------------- VISTA LATERAL, 1:5 ----------------
\begin{scope}[shift={(140,150)},x=0.2mm,y=0.2mm]
\node[font=\bfseries, anchor=west] at (0,420) {VISTA LATERAL \quad (1:5)};
\draw[chapa vista] (0,-38.1) rectangle (500,0);
\draw[chapa vista] (0,0) -- (500,0) -- (500,285) -- (380,285) -- cycle;
\draw[chapa corte] (500,225) rectangle (576.2,285); \draw[sg/oculta] (512.7,106) rectangle (576.2,216); \node[font=\scriptsize, anchor=north] at (544,104) {garra};
\draw[sg/oculta] (576.2,105) rectangle (664,400); \node[font=\scriptsize] at (620,380) {testera};
\draw[eje] (60,-70) -- (60,40); \draw[eje] (440,-70) -- (440,40);
\sgfilete{500,285}{90}{180}{14}
\sgfilete{500,225}{-90}{180}{14}
\sgcota{0,-38.1}{60,-38.1}{-0.9}{60}
\sgcota{60,-38.1}{440,-38.1}{-0.9}{380}
\sgcota{440,-38.1}{500,-38.1}{-0.9}{60}
\sgcota{380,285}{500,285}{0.7}{120}
\sgcota{500,0}{500,225}{-1.2}{225}
\sgcota{500,225}{500,285}{-1.2}{60}
\sgcota{500,285}{576.2,285}{1.5}{76,2}
\draw[ext] (300,60) -- (260,330) node[rotulo pieza, above] {4};
\draw[ext] (540,255) -- (570,180) node[rotulo pieza, below right] {5};
\node[font=\scriptsize, anchor=north west, align=left] at (0,-130) {Extremo del riel a la izquierda; la testera llega desde la derecha.};
\end{scope}
% ---------------- PLANTA, 1:6 ----------------
\begin{scope}[shift={(292,175)},x=0.1667mm,y=0.1667mm]
\node[font=\bfseries, anchor=west] at (-60,375) {PLANTA \quad (1:6)};
\fill[gray!20] (-60,-100) rectangle (570,100);
\draw[sg/fina] (-60,-100) -- (570,-100) (-60,100) -- (570,100) (-60,-37.5) -- (570,-37.5) (-60,37.5) -- (570,37.5);
\draw[chapa vista] (0,-210) rectangle (500,210);
\foreach \s in {-1,1}{
  \draw[chapa vista] (0,\s*90) rectangle (500,\s*150);
  \draw[chapa vista] (0,\s*154) rectangle (500,\s*186);
  \draw[chapa vista] (500,\s*110) rectangle (576.2,\s*210);
  \foreach \x in {60,440}{ \draw[sg/visible, fill=white] (\x,\s*120) circle (16); \draw[sg/fina] (\x,\s*120) circle (10); }
}
\sgcota{0,210}{500,210}{0.7}{500}
\sgcota{500,210}{576.2,210}{0.7}{76,2}
\sgcota{576.2,110}{576.2,210}{-0.7}{100}
\sgcota{576.2,-210}{576.2,210}{-1.0}{420}
\node[font=\scriptsize, rotate=90] at (-80,0) {extremo del riel};
\draw[ext] (200,190) -- (230,260) node[rotulo pieza, above] {4};
\draw[ext] (200,140) -- (150,260) node[rotulo pieza, above] {2};
\end{scope}
% ---------------- LISTA, NOTAS Y RÓTULO ----------------
\node[anchor=north west, font=\footnotesize] at (10,95) {\begin{tabular}{@{}c l c l@{}}\toprule
Ítem & Pieza & x tope & Material\\\midrule
1 & Placa base 1½″ × 500 × 420, 4 agujeros Ø22 & 1 & F-24\\[-1pt] & (IRAM-IAS U 500-503) & &\\
2 & Barra 1½″ × 60 × 500, 2 agujeros Ø22 & 2 & F-24\\
3 & Calce ⅜″ × 18 × 500 (filete z6 a la placa base) & 2 & F-24\\
4 & Poste 1¼″, trapecio 500 / 120 × 285 (filete z8, ambas caras) & 2 & F-24\\
5 & Taco 3″ × 100 × 60 (filete z14 al poste) & 2 & F-24\\
6 & Bulón ISO 4014 M20 × 120 10.9 & 4 & ---\\
7 & Tuerca ISO 4775 M20 clase 10 & 4 & ---\\
8 & Arandela ISO 7416 M20 & 8 & ---\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize, text width=140mm, align=left] at (178,95) {\textbf{Notas}\\[1mm]
1. El tope abraza el patín del riel A75 entre la placa base (abajo) y las dos barras (arriba), con 4 bulones M20 10.9 apretados con llave dinamométrica a 610\,N\,m (155\,kN). Bulones nuevos en cada mudanza; cabeza abajo, tuerca sobre la barra.\\
2. La barra apoya en el ala del riel por su arista interior y en el borde exterior del calce. Caras de contacto cepilladas y desengrasadas en cada montaje.\\
3. La cara del taco queda a 781\,mm o más del extremo del riel (la rueda a 1000\,mm o más del extremo, D-TR33). Libre bajo el patín: 60\,mm o más. El taco apoya de 140 a 200\,mm sobre el riel, por encima de la garra antivuelco; el taco de 3″ deja 12,7\,mm entre el poste y las planchuelas de la garra (D-TR59).\\
4. Soldaduras con proceso MIG/MAG, mezcla argón--CO\textsubscript{2} y alambre clase 70; calidad K3 con inspección visual (D-TR41).\\
5. Perfil del riel según DIN 536-1, dibujado simplificado. Verificación: memoria topes-fin-via-puente Rev. 0 (gobierna la tuerca entera sobre la rosca, 0,98, y el bulón a rotura, 0,93). Cotas en mm.};
\draw (245,0) rectangle (400,22);
\node[anchor=west] at (247,11) {\includegraphics[height=14mm]{__LOGO__}};
\node[anchor=west, font=\small, align=left] at (290,11) {\textbf{Tope de fin de vía del puente}\\Scrapper · vía del puente · Memoria topes-fin-via-puente Rev. 0\\Rev. 0 · 21 dic 2026 · Escalas indicadas · A3};
\end{tikzpicture}
\end{document}
"""
UNI = open(HERE.parents[1] / "sujecion-barra-carro/rev-0/memoria-sujecion-barra-carro.tex", encoding="utf-8").read()
UNI = "\n".join(l for l in UNI.splitlines() if l.startswith("\\DeclareUnicodeCharacter"))
tex = TEX.replace("__UNI__", UNI).replace("__LOGO__", str(ROOT / "plantillas/marca/laurus-logo-color.png"))
out = HERE / "plano-tope-fin-via-puente.tex"
out.write_text(tex, encoding="utf-8")
env = dict(os.environ, TEXINPUTS=f".:{ROOT / 'plantillas'}:")
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, env=env, capture_output=True, text=True)
log = (HERE / "plano-tope-fin-via-puente.log").read_text(errors="ignore")
print("pdflatex", r.returncode, [l for l in log.splitlines() if l.startswith("!")][:3])
