"""Plano A3 del tope de fin de carrera del carro (D-TR52, D-TR53): vista lateral, planta, corte B-B, piezas, lista y notas.
La chapa con una cartela central va soldada sobre el ala superior del HEB 120, 12 mm después del final de la barra.
Uso: python3 plano.py  ->  plano-tope-fin-carro.pdf (fuente .tex al lado). Correr después de calc.py (toma el DCR que gobierna)."""
import json, os, re, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
H, BF, TF, TW = 120.0, 120.0, 11.0, 6.5      # HEB 120 (CAD, STEP 10.03)
HB, BB = 57.15, 57.15                        # barra □2¼″: alto y ancho (CAD)
V = json.load(open(HERE / 'valores.json'))    # geometría, energía y fuerza: las mismas constantes de calc.py
L_LIBRE, L_LUZ, T, B, E, W = (V[k] for k in ('L_LIBRE', 'L_LUZ', 'T', 'B', 'E', 'W'))
TG, DG, DG_T, WG, L_CARC = (V[k] for k in ('TG', 'DG', 'DG_T', 'WG', 'L_CARC'))
TR, BR, CR, WR = (V[k] for k in ('TR', 'BR', 'CR', 'WR'))
X_P = L_LIBRE - L_LUZ                        # cara de la chapa a la punta del HEB
ZC0 = V['HB'] + V['Z_CARC']                  # banda de contacto de la carcasa sobre el ala (Fabricante, STEP DRS 200)
assert HB == V['HB']
assert X_P - T - DG >= W
f = lambda v: f"{v:.3f}".rstrip('0').rstrip('.')
c = lambda v: f"{v:.2f}".rstrip('0').rstrip('.')
GE = TG / 2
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
% ---------------- VISTA LATERAL, 1:2 (x desde la cara de la chapa hacia la punta; y desde la cara inferior del HEB) ----------------
\begin{scope}[shift={(150,110)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-250,300) {VISTA LATERAL \quad (1:2)};
\draw[perfil] (-250,0) rectangle (__XP__,__H__);
\draw[sg/fina] (-250,__TF__) -- (__XP__,__TF__) (-250,__HTF__) -- (__XP__,__HTF__);
\draw[chapa vista] (-250,__H__) rectangle (-__LUZ__,__HHB__);
\draw[sg/visible] (-250,-6) .. controls (-256,40) and (-244,120) .. (-250,__HHB6__);
\draw[chapa vista] (__T__,__H__) -- (__TD__,__H__) -- (__TDT__,__HE__) -- (__T__,__HE__) -- cycle;
\draw[chapa] (0,__H__) rectangle (__T__,__HE__);
\draw[chapa vista] (__XPR__,__TF__) rectangle (__XP__,__HTF__);
\draw[ext] (__XPRm__,40) -- (__XP10__,25) node[rotulo pieza, right] {5};
\sgcota{__XPR__,__H__}{__XP__,__H__}{1.4}{__TRt__}
\sgfilete{0,__H__}{90}{180}{__W__}
\sgfilete{__TD__,__H__}{0}{117}{__W__}
\draw[fill=orange!30,line width=0.5pt] (-__ET__,__ZB0__) rectangle (0,__HE__);
\draw[eje gris] (-__ET__,__ZBM__) ++(-8,0) -- ++(__EJL__,0);
\draw[ext] (-15,__ZBT__) -- (-90,282) node[rotulo pieza, left] {7};
\draw[ext] (__TB__,__ZBM__) -- (90,285) node[rotulo pieza, above] {8};
\draw[line width=0.5pt,fill=gray!30] (__TB0__,__ZB5__) rectangle (__TB__,__ZB6__);
\sgcota{-__ET__,__HE__}{0,__HE__}{0.6}{__ETt__}
\sgcota{-__ET__,__ZB0__}{-__ET__,__HE__}{0.9}{__BSt__}
\simfil{-2,__H4__}{z9}{z9}
\sgcota{0,__HE__}{__T__,__HE__}{1.4}{__Tt__ (¾″)}
\sgcota{__T__,__HE__}{__TDT__,__HE__}{0.6}{__DGTt__}
\sgcota{__TD__,__H__}{__T__,__H__}{0.5}{__DGt__}
\sgcota{__TD__,__HE__}{__TD__,__H__}{-1.2}{__Et__}
\sgcota{-__LUZ__,0}{0,0}{-0.6}{__LUZt__}
\sgcota{0,0}{__XP__,0}{-0.6}{__XPt__}
\sgcota{-__LUZ__,0}{__XP__,0}{-1.4}{__LLt__}
\draw[ext] (-170,150) -- (-200,205) node[rotulo pieza, above] {barra □2¼″};
\draw[ext] (-170,40) -- (-215,-12) node[rotulo pieza, left] {HEB 120};
\draw[ext] (10,200) -- (34,290) node[rotulo pieza, above] {1};
\draw[ext] (40,180) -- (70,262) node[rotulo pieza, above] {3};
\node[rotulo, anchor=north west, align=left] at (-250,-40) {Filete z9 al pie de la chapa y de la cartela sobre el ala superior:\\cara de la chapa, dorso a cada lado de la cartela, los dos lados y la punta de la cartela.};
\end{scope}
% ---------------- PLANTA, 1:2 ----------------
\begin{scope}[shift={(262,175)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-110,92) {PLANTA \quad (1:2)};
\draw[perfil] (-110,-__Y__) rectangle (__XP__,__Y__);
\draw[chapa vista] (-110,-__BBh__) rectangle (-__LUZ__,__BBh__);
\fill[soldadura] (-__W__,-__Y__) rectangle (0,__Y__);
\fill[soldadura] (__T__,__GE__) rectangle (__TW__,__Y__) (__T__,-__Y__) rectangle (__TW__,-__GE__);
\fill[soldadura] (__T__,__GE__) rectangle (__TDW__,__GEW__) (__T__,-__GE__) rectangle (__TDW__,-__GEW__);
\fill[soldadura] (__TD__,-__GE__) rectangle (__TDW__,__GE__);
\draw[chapa] (0,-__Y__) rectangle (__T__,__Y__);
\draw[chapa vista] (__T__,-__GE__) rectangle (__TD__,__GE__);
\draw[sg/oculta] (__XPR__,__TW2__) rectangle (__XP__,__TWB__) (__XPR__,-__TW2__) rectangle (__XP__,-__TWB__);
\draw[eje gris] (-115,0) -- (__XP10__,0);
\sgcota{-__LUZ__,-__Y__}{0,-__Y__}{0.6}{__LUZt__}
\sgcota{0,-__Y__}{__XP__,-__Y__}{0.6}{__XPt__}
\sgcota{__XP__,-__Y__}{__XP__,__Y__}{0.6}{__Bt__}
\node[rotulo, anchor=north west, align=left] at (-110,-80) {Relleno oscuro: filete z9 (ítem 2)};
\end{scope}
% ---------------- CORTE B-B, 1:2 ----------------
\begin{scope}[shift={(350,205)},x=0.5mm,y=0.5mm]
\node[font=\bfseries, anchor=west] at (-60,120) {CORTE B--B \quad (1:2)};
\node[font=\scriptsize, anchor=west] at (-60,111) {(sobre el ala superior, mirando hacia abajo)};
\draw[chapa corte] (-__Y__,0) rectangle (__Y__,__T__);
\draw[chapa corte] (-__GE__,__T__) rectangle (__GE__,__TD__);
\sgfilete{-__GE__,__T__}{90}{180}{__WG__}
\sgfilete{__GE__,__T__}{90}{0}{__WG__}
\simfil{-__GE2__,__T2__}{z__WGt__}{z__WGt__}
\sgcota{__Y__,0}{-__Y__,0}{0.6}{__Bt__}
\sgcota{-__Y__,0}{-__GE__,0}{-1.4}{__INSt__}
\sgcota{-__GE__,__TD__}{__GE__,__TD__}{0.6}{__TGt__}
\sgcota{__Y__,__T__}{__Y__,0}{0.6}{__Tt__}
\sgcota{__GE__,__TD__}{__GE__,__T__}{1.2}{__DGt__}
\node[rotulo, anchor=west] at (-15,8) {1}; \node[rotulo, anchor=west] at (__GE3__,50) {3};
\node[rotulo, anchor=east, align=right] at (-64,8) {lado de\\la barra};
\end{scope}
% ---------------- PIEZAS 1 Y 3, 1:2 ----------------
\begin{scope}[shift={(338,98)},x=0.25mm,y=0.25mm]
\node[font=\bfseries, anchor=west] at (-60,160) {PIEZAS 1 Y 3 \quad (1:4)};
\draw[chapa vista] (-__Y__,0) rectangle (__Y__,__E__);
\draw (-__YBu__,__ZBu__) circle (__RH__) (__YBu__,__ZBu__) circle (__RH__);
\sgcota{-__YBu__,__ZBu__}{__YBu__,__ZBu__}{-0.9}{__YB2t__}
\sgcota{__Y__,__E__}{__Y__,__ZBu__}{0.5}{__ZBTt__}
\sgcota{-__Y__,__E__}{__Y__,__E__}{0.5}{__Bt__}
\sgcota{-__Y__,0}{-__Y__,__E__}{0.6}{__Et__}
\node[rotulo, anchor=north, align=center] at (0,-30) {1: chapa ¾″\\__Bt__ × __Et__\\2 × Ø__DHt__};
\draw[chapa vista] (110,0) -- (__P3D__,0) -- (__P3T__,__E__) -- (110,__E__) -- cycle;
\sgcota{110,__E__}{__P3T__,__E__}{0.5}{__DGTt__}
\sgcota{__P3D__,0}{110,0}{0.5}{__DGt__}
\sgcota{__P3D__,__E__}{__P3D__,0}{0.6}{__Et__}
\node[rotulo, anchor=north, align=center] at (145,-30) {3: cartela ¾″\\(1 por tope)};
\end{scope}
% ---------------- PIEZA 7, 1:4 ----------------
\begin{scope}[shift={(222,100)},x=0.25mm,y=0.25mm]
\node[font=\bfseries, anchor=west] at (-60,100) {PIEZA 7: TACO \quad (1:4)};
\draw[fill=orange!30] (-__Y__,0) rectangle (__Y__,__BS__);
\draw (-__YBu__,__BS2__) circle (__RR__) (__YBu__,__BS2__) circle (__RR__) (-__YBu__,__BS2__) circle (__RH__) (__YBu__,__BS2__) circle (__RH__);
\sgcota{-__Y__,__BS__}{__Y__,__BS__}{0.5}{__Bt__}
\sgcota{-__Y__,0}{-__Y__,__BS__}{0.5}{__BSt__}
\sgcota{-__YBu__,0}{__YBu__,0}{-0.6}{__YB2t__}
\begin{scope}[shift={(110,0)}]
\draw[fill=orange!30] (0,0) rectangle (__ET__,__BS__);
\draw[sg/oculta] (0,__BS2__) ++(0,-__RR__) -- ++(__HREC__,0) -- ++(0,__DREC__) -- ++(-__HREC__,0);
\draw[sg/oculta] (__HREC__,__BS2__) ++(0,-__RH__) -- (__ET__,__BSa__) (__HREC__,__BSb__) -- (__ET__,__BSb__);
\sgcota{0,__BS__}{__ET__,__BS__}{0.5}{__ETt__}
\sgcota{__HREC__,0}{0,0}{0.6}{__HRCt__}
\node[rotulo, anchor=west, align=left] at (34,__BS2__) {2 alojamientos Ø__DRt__ × __HRCt__\\2 pasantes Ø__DHt__};
\end{scope}
\end{scope}
% ---------------- LISTA, NOTAS Y RÓTULO ----------------
\node[anchor=north west, font=\footnotesize] at (10,84) {\begin{tabular}{@{}c l c l@{}}\toprule
Ítem & Pieza & x tope & Material\\\midrule
1 & Chapa ¾″ × __Bt__ × __Et__ (corte recto), 2 agujeros Ø__DHt__ & 1 & F-24 (U 500-503)\\
2 & Filete z9 al pie de la chapa y de la cartela, sobre el ala & 1 & Alambre clase 70\\
3 & Cartela ¾″ × __DGt__ × __Et__, punta recortada a __DGTt__ (corte recto) & 1 & F-24 (U 500-503)\\
4 & Filete z__WGt__ a cada lado de la cartela, todo el alto & 2 & Alambre clase 70\\
5 & Rigidizador ⅜″ × __BRt__ × __HRt__, esquinas internas recortadas __CRt__ & 2 & F-24 (U 500-503)\\
6 & Filete z__WRt__ del rigidizador al alma y a las dos alas, de los dos lados & 2 & Alambre clase 70\\
7 & Taco __Bt__ × __BSt__ × __ETt__, 2 alojamientos Ø__DRt__ × __HRCt__ con agujero pasante Ø__DHt__ & 1 & Poliuretano 90 Shore A\\
8 & Bulón M10 × 50 con 2 arandelas y tuerca autofrenante & 2 & Clase 8.8\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize] at (10,34) {\begin{tabular}{@{}l c@{}}\toprule
Ubicación & Cantidad\\\midrule
Punta de cada riel HEB 120 del carro & 4\\\bottomrule
\end{tabular}};
\node[anchor=north west, font=\footnotesize, text width=138mm, align=left] at (160,84) {\textbf{Notas}\\[1mm]
1. La chapa se suelda sobre el ala superior del HEB 120 de cada riel del carro, en el tramo sin barra: __LUZt__ mm después del final de la barra y __XPt__ mm antes de la punta del HEB. La cartela va hacia la punta, centrada sobre el alma del HEB.\\
2. Filete z9 al pie de la chapa y de la cartela (ítem 2): no es todo alrededor, los bordes laterales de la chapa quedan a ras del ala sin soldar. Proceso MIG/MAG con mezcla argón--CO\textsubscript{2} y alambre clase 70. Calidad K3 con inspección visual (D-TR41). La chapa no se suelda a la barra.\\
3. La barra □2¼″ termina __LLt__ mm antes de la punta del HEB (D-TR48). El frente de la testera (carcasa del bloque de rueda) toca el taco; el eje de la rueda queda __RUt__ mm antes del final de la barra.\\
4. Cartela centrada en la chapa (__INSt__ mm a cada borde lateral) y a ras del borde superior. Verificación: memoria tope-fin-carro Rev. 1 (gobierna __GOVn__, DCR __GOV__ AISC). Cotas en mm.\\
5. Taco de poliuretano (ítem 7) en la cara de la chapa del lado de la barra, a ras de sus bordes superior y laterales. Bulones (ítem 8) a __YBt__ mm del eje de la cartela, con la cabeza hundida en el taco y la tuerca del lado de la cartela, apretada a tope sin aplastar el taco. Solo ablanda el contacto: el tope verifica sin él. Pieza de desgaste (D-TR69).\\
6. Par de rigidizadores (ítem 5) a ras de la punta del HEB, uno a cada lado del alma, de ala a ala (AISC 360-22 J10.7).};
\draw (245,0) rectangle (400,22);
\node[anchor=west] at (247,11) {\includegraphics[height=14mm]{__LOGO__}};
\node[anchor=west, font=\small, align=left] at (290,11) {\textbf{Tope de fin de carrera del carro}\\Scrapper · vía del carro del redler · Memoria tope-fin-carro Rev. 1\\Rev. 1 · 28 dic 2026 · Escalas indicadas · A3};
\end{tikzpicture}
\end{document}
"""
UNI = open(HERE.parents[1] / "sujecion-barra-carro/rev-0/memoria-sujecion-barra-carro.tex", encoding="utf-8").read()
UNI = "\n".join(l for l in UNI.splitlines() if l.startswith("\\DeclareUnicodeCharacter"))
MEM = (HERE / 'memoria-tope-fin-carro.tex').read_text(encoding='utf-8')
GOVn, GOV = re.search(r'\\textbf\{([^}]*)\} & ([0-9]+\.[0-9]+)', MEM).groups()
GOVn = GOVn[0].lower() + GOVn[1:]
rep = {"__UNI__": UNI, "__XPRm__": f(X_P - TR / 2), "__XPR__": f(X_P - TR), "__XP30__": f(X_P + 30), "__TRt__": "⅜″", "__TW2__": f(TW / 2), "__TWB__": f(TW / 2 + BR), "__BRt__": c(BR), "__HRt__": c(H - 2 * TF), "__CRt__": c(CR), "__WRt__": c(WR), "__GOVn__": GOVn, "__GOV__": GOV,
       "__H4__": f(H + 4), "__HHB6__": f(H + HB + 6), "__HHB__": f(H + HB), "__HTF__": f(H - TF), "__HE__": f(H + E), "__H__": f(H), "__TF__": f(TF),
       "__ZB0__": f(H + ZC0), "__ZBM__": f(H + (ZC0 + E) / 2), "__ZC0t__": c(round(ZC0)), "__BSt__": c(round(E - ZC0)),
       "__XP10__": f(X_P + 10), "__XPt__": c(X_P), "__XP__": f(X_P), "__LUZt__": c(L_LUZ), "__LUZ__": f(L_LUZ), "__LLt__": c(L_LIBRE),
       "__RUt__": c(L_CARC + V['E_TP'] - L_LUZ), "__WGt__": c(WG),
       "__TDT__": f(T + DG_T), "__TDW__": f(T + DG + W), "__TD__": f(T + DG), "__TW__": f(T + W), "__Tt__": c(T), "__T__": f(T), "__T2__": f(T + 2),
       "__DGTt__": c(DG_T), "__DGt__": c(DG), "__Et__": c(E), "__E__": f(E), "__Bt__": c(B), "__Y__": f(B / 2), "__BBh__": f(BB / 2),
       "__GE2__": f(GE + 2), "__GEW__": f(GE + W), "__GE3__": f(GE + 3), "__GE__": f(GE),
       "__WG__": f(WG), "__W__": f(W), "__INSt__": c(B / 2 - TG / 2), "__TGt__": c(TG),
       "__TB__": f(T + 13), "__TB0__": f(T), "__ZB5__": f(H + V["Z_B"] - 8.5), "__ZB6__": f(H + V["Z_B"] + 8.5), "__BS2__": f((E - ZC0) / 2), "__BSa__": f((E - ZC0) / 2 - V["D_H"] / 2), "__BSb__": f((E - ZC0) / 2 + V["D_H"] / 2), "__BS__": f(E - ZC0), "__RR__": f(V["D_REC"] / 2), "__DREC__": f(V["D_REC"]), "__HREC__": f(V["H_REC"]),
       "__ETt__": c(V["E_TP"]), "__ET__": f(V["E_TP"]), "__EJL__": f(V["E_TP"] + T + 28), "__ZBT__": f(H + E - 8), "__YBu__": f(V["Y_B"]), "__YBt__": c(V["Y_B"]), "__YB2t__": c(2 * V["Y_B"]), "__ZBu__": f(V["Z_B"]), "__ZBTt__": c(round(E - V["Z_B"])), "__RH__": f(V["D_H"] / 2), "__DHt__": c(V["D_H"]), "__DRt__": c(V["D_REC"]), "__HRCt__": c(V["H_REC"]),
       "__P3D__": f(110 + DG), "__P3T__": f(110 + DG_T),
       "__LOGO__": str(ROOT / "plantillas/marca/laurus-logo-color.png")}
tex = TEX
for k, v in rep.items(): tex = tex.replace(k, v)
assert "__" not in tex.replace("\\_", "")
out = HERE / "plano-tope-fin-carro.tex"
out.write_text(tex, encoding="utf-8")
env = dict(os.environ, TEXINPUTS=f".:{ROOT / 'plantillas'}:")
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, env=env, capture_output=True, text=True)
log = (HERE / "plano-tope-fin-carro.log").read_text(errors="ignore")
print("pdflatex", r.returncode, [l for l in log.splitlines() if l.startswith("!")][:3], 'gobierna', GOVn, GOV)
