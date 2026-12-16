"""Plano A3 del tope de fin de carrera del carro (D-TR49): vista lateral, corte A-A, pieza, lista y notas.
Uso: python3 plano.py  ->  plano-tope-fin-carro.pdf (fuente .tex al lado)."""
import os, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
H, BF, TF, TW = 120.0, 120.0, 11.0, 6.5      # HEB 120 (CAD, STEP 10.03)
HB = 57.15                                   # barra □2¼″ (CAD)
L_LIBRE = 100.0                              # HEB sin barra en la punta (D-TR48)
T, B, E, E_INF, W = 31.75, 120.0, 120.0, 15.0, 8.0   # chapa 1¼″ × 120; 120 sobre el ala; 15 bajo el ala; filete z8 (D-TR49)
HP = H + E + E_INF
assert HP == 255.0
f = lambda v: f"{v:.3f}".rstrip('0').rstrip('.')
c = lambda v: f"{v:.2f}".rstrip('0').rstrip('.').replace('.', ',')
Y = BF / 2; YW = TW / 2
TEX = r"""\documentclass[10pt]{article}
\usepackage[a3paper,landscape,margin=8mm]{geometry}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{helvet}\renewcommand{\familydefault}{\sfdefault}\usepackage{amsmath,amssymb}\usepackage[spanish]{babel}\usepackage{graphicx}
__UNI__
\usepackage{tikz}\usepackage{shigley-tikz}\usepackage{array,tabularx,booktabs}
\pagestyle{empty}\setlength{\parindent}{0pt}
\newcommand{\simfil}[3]{% filete ISO 2553 sistema A: punta (#1), texto #2 arriba, #3 abajo
\draw[ext] (#1) -- ++(-14,14) -- ++(-30,0); \draw[line width=0.5pt] ($(#1)+(-24,14)$) -- ++(0,5) -- ++(5,-5) -- cycle;
\node[font=\footnotesize, anchor=south east] at ($(#1)+(-25,14)$) {#2}; \node[font=\scriptsize, anchor=north east] at ($(#1)+(-25,13.4)$) {#3};}
\begin{document}
\noindent\begin{tikzpicture}[x=1mm,y=1mm]
\useasboundingbox (0,0) rectangle (400,277);
\draw[line width=0.8pt] (0,0) rectangle (400,277);
% ---------------- VISTA LATERAL, 1:2 ----------------
\begin{scope}[shift={(150,120)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-250,292) {VISTA LATERAL \quad (1:2)};
\draw[perfil] (-250,0) rectangle (0,__H__);
\draw[sg/fina] (-250,__TF__) -- (0,__TF__) (-250,__HTF__) -- (0,__HTF__);
\draw[chapa vista] (-250,__H__) rectangle (-__LL__,__HHB__);
\draw[sg/visible] (-250,-6) .. controls (-256,40) and (-244,120) .. (-250,__HHB6__);
\draw[chapa] (0,-__EI__) rectangle (__T__,__HE__);
\sgfilete{0,__H__}{90}{180}{__W__}
\sgfilete{0,0}{-90}{180}{__W__}
\sgfilete{0,__HTF__}{-90}{180}{__W__}
\sgfilete{0,__TF__}{90}{180}{__W__}
\draw[eje gris] (-260,60) -- (45,60);
\sgcota{0,__HE__}{__T__,__HE__}{0.6}{__Tt__ (1¼″)}
\sgcota{__T__,__HE__}{__T__,__H__}{0.8}{__Et__}
\sgcota{__T__,__H__}{__T__,0}{0.8}{__Ht__}
\sgcota{__T__,0}{__T__,-__EI__}{0.8}{__EIt__}
\sgcota{__T__,__HE__}{__T__,-__EI__}{1.6}{__HPt__}
\sgcota{-__LL__,__HHB__}{0,__HHB__}{0.5}{__LLt__}
\draw[ext] (-170,150) -- (-200,205) node[rotulo pieza, above] {barra □2¼″};
\draw[ext] (-170,40) -- (-215,-12) node[rotulo pieza, left] {HEB 120};
\draw[ext] (16,225) -- (-25,262) node[rotulo pieza, left] {1};
\draw[sg/oculta] (__T__,__ZB0__) rectangle (__TB__,__ZB1__);
\draw[ext] (__TB__,__ZBM__) -- (75,265) node[rotulo pieza, above, align=center] {paragolpe de poliuretano\\(a definir, nota 5)};
\simfil{-2,__H4__}{z8}{z8}
\node[rotulo, anchor=north west, align=left] at (-250,-28) {Filete z8 en el contorno de la punta del HEB:\\alas por fuera y por dentro y las dos caras del alma.\\Las puntas de las alas quedan a ras, sin soldar.};
\end{scope}
% ---------------- CORTE A-A, 1:2 ----------------
\begin{scope}[shift={(228,120)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-60,292) {CORTE A--A \quad (1:2)};
\node[font=\scriptsize, anchor=west] at (-60,282) {(junto a la chapa, mirando hacia la punta)};
\draw[chapa vista] (-__Y__,-__EI__) rectangle (__Y__,__HE__);
\fill[soldadura] (-__Y__,__H__) rectangle (__Y__,__H8__);
\fill[soldadura] (-__Y__,0) rectangle (__Y__,-__W__);
\fill[soldadura] (-__Y__,__HTF8__) rectangle (-__YW__,__HTF__) (__YW__,__HTF8__) rectangle (__Y__,__HTF__);
\fill[soldadura] (-__Y__,__TF__) rectangle (-__YW__,__TF8__) (__YW__,__TF__) rectangle (__Y__,__TF8__);
\fill[soldadura] (-__YW8__,__TF__) rectangle (-__YW__,__HTF__) (__YW__,__TF__) rectangle (__YW8__,__HTF__);
\draw[perfil corte] (-__Y__,0) -- (__Y__,0) -- (__Y__,__TF__) -- (__YW__,__TF__) -- (__YW__,__HTF__) -- (__Y__,__HTF__) -- (__Y__,__H__) -- (-__Y__,__H__) -- (-__Y__,__HTF__) -- (-__YW__,__HTF__) -- (-__YW__,__TF__) -- (-__Y__,__TF__) -- cycle;
\draw[sg/oculta] (-__HBh__,__H__) rectangle (__HBh__,__HHB__);
\draw[eje] (0,-30) -- (0,__HE10__);
\sgcota{-__Y__,__HE__}{__Y__,__HE__}{0.6}{__Bt__}
\sgcota{__Y__,__HE__}{__Y__,-__EI__}{0.8}{__HPt__}
\draw[ext] (__HBh__,__HHB__) -- (45,215) node[rotulo pieza, above, align=center] {barra, termina\\__LLt__ antes};
\node[rotulo, anchor=north, align=center] at (0,-28) {Relleno oscuro:\\filete z8 (ítem 2)};
\end{scope}
% ---------------- PIEZA 1, 1:2 ----------------
\begin{scope}[shift={(320,120)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-60,292) {PIEZA 1 \quad (1:2)};
\draw[chapa vista] (-__Y__,0) rectangle (__Y__,__HP__);
\draw[chapa corte] (80,0) rectangle (__T80__,__HP__);
\sgcota{-__Y__,__HP__}{__Y__,__HP__}{0.6}{__Bt__}
\sgcota{-__Y__,0}{-__Y__,__HP__}{0.8}{__HPt__}
\sgcota{80,__HP__}{__T80__,__HP__}{0.6}{__Tt__}
\node[rotulo, anchor=north] at (0,-8) {Chapa 1¼″ × __Bt__ × __HPt__};
\node[rotulo, anchor=north, align=center] at (96,-8) {espesor};
\end{scope}
% ---------------- LISTA, NOTAS Y RÓTULO ----------------
\node[anchor=north west, font=\footnotesize] at (10,84) {\begin{tabular}{@{}c l c l@{}}\toprule
Ítem & Pieza & x tope & Material\\\midrule
1 & Chapa 1¼″ × __Bt__ × __HPt__ (corte recto, sin mecanizar) & 1 & F-24 (U 500-503)\\
2 & Filete z8 en el contorno de la punta del HEB 120 & 1 & Alambre clase 70\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize] at (10,60) {\begin{tabular}{@{}l c@{}}\toprule
Ubicación & Cantidad\\\midrule
Punta de cada riel HEB 120 del carro & 4\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize, text width=150mm, align=left] at (150,84) {\textbf{Notas}\\[1mm]
1. La chapa se suelda a la punta del HEB 120 de cada riel del carro, con el borde inferior __EIt__ mm por debajo del ala inferior y el superior __Et__ mm por encima del ala superior.\\
2. Filete z8 en todo el contorno de la punta del HEB, salvo las cuatro puntas de las alas, que quedan a ras de la chapa. Proceso MIG/MAG con mezcla argón--CO\textsubscript{2} y alambre clase 70. Calidad K3 con inspección visual (D-TR41).\\
3. La barra □2¼″ termina __LLt__ mm antes de la punta del HEB (D-TR48). El bloque DRS 200 golpea la chapa con la carcasa; la rueda queda 70 mm dentro de la barra.\\
4. Verificación: memoria tope-fin-carro Rev. 0 (gobierna la flexión de la chapa, DCR 0,61 AISC). Cotas en mm.\\
5. Paragolpe de poliuretano abulonado a la cara de la chapa, en la franja de contacto de la carcasa del DRS 200 (de 184 a 240 mm sobre el ala inferior): energía $\ge$ 563\,J y fuerza final $\le$ 26\,kN. Medidas, fijación y alto de la chapa se ajustan con el dato del fabricante.};
\draw (245,0) rectangle (400,22);
\node[anchor=west] at (247,11) {\includegraphics[height=14mm]{__LOGO__}};
\node[anchor=west, font=\small, align=left] at (290,11) {\textbf{Tope de fin de carrera del carro}\\Scrapper · vía del carro del redler · Memoria tope-fin-carro Rev. 0\\Rev. 0 · 16 dic 2026 · Escalas indicadas · A3};
\end{tikzpicture}
\end{document}
"""
UNI = open(HERE.parents[1] / "sujecion-barra-carro/rev-0/memoria-sujecion-barra-carro.tex", encoding="utf-8").read()
UNI = "\n".join(l for l in UNI.splitlines() if l.startswith("\\DeclareUnicodeCharacter"))
rep = {"__UNI__": UNI, "__H4__": f(H + 4), "__ZB0__": f(H + HB + 6.8), "__ZB1__": f(H + E), "__ZBM__": f((H + HB + 6.8 + H + E) / 2), "__TB__": f(T + 60), "__HHB6__": f(H + HB + 6), "__HHB__": f(H + HB), "__HTF8__": f(H - TF - W), "__HTF__": f(H - TF), "__HE10__": f(H + E + 10),
       "__HE__": f(H + E), "__H8__": f(H + W), "__H__": f(H), "__TF8__": f(TF + W), "__TF__": f(TF), "__EIt__": c(E_INF), "__EI__": f(E_INF),
       "__LLt__": c(L_LIBRE), "__LL__": f(L_LIBRE), "__T80__": f(80 + T), "__Tt__": c(T), "__T__": f(T), "__W__": f(W), "__Et__": c(E),
       "__Ht__": c(H), "__HPt__": c(HP), "__HP__": f(HP), "__Bt__": c(B), "__YW8__": f(YW + W), "__YW__": f(YW), "__Y__": f(Y), "__HBh__": f(HB / 2),
       "__LOGO__": str(ROOT / "plantillas/marca/laurus-logo-color.png")}
tex = TEX
for k, v in rep.items(): tex = tex.replace(k, v)
assert "__" not in tex.replace("\\_", "")
out = HERE / "plano-tope-fin-carro.tex"
out.write_text(tex, encoding="utf-8")
env = dict(os.environ, TEXINPUTS=f".:{ROOT / 'plantillas'}:")
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, env=env, capture_output=True, text=True)
log = (HERE / "plano-tope-fin-carro.log").read_text(errors="ignore")
print("pdflatex", r.returncode, [l for l in log.splitlines() if l.startswith("!")][:3])
