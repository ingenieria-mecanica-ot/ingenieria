"""Esquema de la garra antivuelco del puente colgada de un pasador (propuesta, geometría esquemática S-052).
Cotas de la testera y el riel medidas en el STEP «Testera Puente + Via + Durmiente» (cad/): y desde el tope del riel A75,
z desde el eje del riel (positivo hacia el alma lejana), x desde la cara de la punta de la testera hacia afuera."""
import subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
# STEP: tope del riel y = -1211,0; ala inferior de la testera -1191,0 a -1175,1; almas hasta -1205,0; almas en z 10228-10243,9 y 10524,1-10540; eje del riel z 10359; punta x = 1742
Y_ALA0, Y_ALA1, Y_ALMA = 20.0, 35.9, 6.0
Z_A1, Z_A2 = 10228 - 10359, 10540 - 10359          # caras exteriores de las almas
T_A = 15.9
# C (PL ¾″) y pasador
T, BS, A, HL, JG = 19.05, 30.0, 12.0, 16.0, 2.5
K, B3, H3, H2 = 75.0, 45.0, 35.0, 39.5
XI = K / 2 + JG; XT = XI - A; XO = XI + BS
Y_LIP, Y_BR, YT = -43.0, 10.0, 90.0
DP, YP, FL = 30.0, 55.0, 15.0                       # pasador Ø30 a 55 sobre el riel; flotación lateral ±15
GAP, LP = 3.0, 45.0
YB = Y_LIP - HL
RIEL = (r"\fill[gray!25] (-37.5,0) -- (37.5,0) -- (37.5,-35) -- (22.5,-39.5) -- (22.5,-85) -- (-22.5,-85) -- (-22.5,-39.5) -- (-37.5,-35) -- cycle;"
        r"\draw (-22.5,-85) -- (-22.5,-39.5) -- (-37.5,-35) -- (-37.5,0) -- (37.5,0) -- (37.5,-35) -- (22.5,-39.5) -- (22.5,-85); \node at (0,-60) {A75};")
P = f"({-XO},{YT}) -- ({XO},{YT}) -- ({XO},{YB}) -- ({XT},{YB}) -- ({XT},{Y_LIP}) -- ({XI},{Y_LIP}) -- ({XI},{Y_BR}) -- ({-XI},{Y_BR}) -- ({-XI},{Y_LIP}) -- ({-XT},{Y_LIP}) -- ({-XT},{YB}) -- ({-XO},{YB}) -- cycle"
f = lambda v: f"{v:.1f}".rstrip('0').rstrip('.').replace('.', ',')
FRENTE = (
    # testera vista desde la punta: placa de cierre, ala inferior y almas
    rf"\fill[gray!12] ({Z_A1},{Y_ALA0}) rectangle ({Z_A2},175); \fill[gray!45] ({Z_A1},{Y_ALMA}) rectangle ({Z_A1 + T_A},175) ({Z_A2 - T_A},{Y_ALMA}) rectangle ({Z_A2},175) ({Z_A1 + T_A},{Y_ALA0}) rectangle ({Z_A2 - T_A},{Y_ALA1});"
    rf"\draw ({Z_A1},175) -- ({Z_A1},{Y_ALMA}) -- ({Z_A1 + T_A},{Y_ALMA}) -- ({Z_A1 + T_A},{Y_ALA0}) -- ({Z_A2 - T_A},{Y_ALA0}) -- ({Z_A2 - T_A},{Y_ALMA}) -- ({Z_A2},{Y_ALMA}) -- ({Z_A2},175);"
    rf"\node at ({(Z_A1 + Z_A2) / 2 + 60},150) {{testera (punta)}};" + RIEL +
    rf"\fill[green!35!gray!45,fill opacity=.9] {P}; \draw[thick] {P};"
    rf"\draw[fill=white] ({-FL},{YP - DP / 2 - 1}) -- ({FL},{YP - DP / 2 - 1}) arc(-90:90:{DP / 2 + 1}) -- ({-FL},{YP + DP / 2 + 1}) arc(90:270:{DP / 2 + 1}) -- cycle;"
    rf"\fill[black!75] (0,{YP}) circle ({DP / 2}); \node[white] at (0,{YP}) {{1}};"
    rf"\draw[|<->|] ({-XO},{YB - 10}) -- node[below] {{{f(2 * XO)}}} ({XO},{YB - 10});"
    rf"\draw[|<->|] ({-FL - DP / 2 - 1},{YT + 10}) -- node[above] {{ranura {f(DP + 2)} $\times$ {f(DP + 2 + 2 * FL)}}} ({FL + DP / 2 + 1},{YT + 10});"
    rf"\draw[|<->|] ({XO + 10},0) -- node[right] {{{f(YP)}}} ({XO + 10},{YP}); \draw[thin] ({XO},0) -- ({XO + 14},0);"
    rf"\draw[|<->|] ({XO + 30},{YB}) -- node[right] {{{f(YT - YB)}}} ({XO + 30},{YT});"
    rf"\draw[|<->|] ({XI},{YB - 26}) -- node[below] {{{f(BS)}}} ({XO},{YB - 26});"
    rf"\draw[|<->|] ({-XI},{Y_BR - 5}) -- node[below] {{{f(2 * XI)}}} ({XI},{Y_BR - 5});"
    rf"\draw[|<->|] ({Z_A1},-100) -- node[below] {{{f(-Z_A1)}}} (0,-100); \draw[thin] ({Z_A1},{Y_ALMA}) -- ({Z_A1},-104) (0,-85) -- (0,-104);"
    rf"\node[anchor=east] at ({-XO - 6},{Y_BR + 30}) {{2: C ¾''}};"
    rf"\draw[dash dot,gray] (0,{YT + 30}) -- (0,-95);")
L0 = -150
LADO = (
    rf"\fill[gray!12] ({L0},{Y_ALA0}) rectangle (0,175); \fill[gray!45] ({L0},{Y_ALA0}) rectangle (0,{Y_ALA1}) (-15.9,{Y_ALA1}) rectangle (0,175);"
    rf"\draw ({L0},{Y_ALMA}) -- (0,{Y_ALMA}) -- (0,175); \draw[dashed] ({L0},{Y_ALA0}) -- (0,{Y_ALA0}); \node at ({L0 + 60},120) {{testera}};"
    rf"\node[anchor=west,font=\tiny] at ({L0 + 2},{Y_ALMA - 7}) {{almas hasta {f(Y_ALMA)} del riel}};"
    rf"\fill[green!35!gray!45] ({GAP},{YB}) rectangle ({GAP + T},{YT}); \draw[thick] ({GAP},{YB}) rectangle ({GAP + T},{YT});"
    rf"\fill[gray!25] ({L0},-85) rectangle (90,0); \draw ({L0},0) -- (90,0); \node at ({L0 + 55},-45) {{riel A75}};"
    rf"\draw[dashed] ({GAP},0) -- ({GAP},{YB}) -- ({GAP + T},{YB}) -- ({GAP + T},0); \node[font=\tiny,anchor=west] at ({GAP + T + 2},{YB + 8}) {{C, por detrás del riel}};"
    rf"\fill[black!75] (0,{YP - DP / 2}) rectangle ({LP},{YP + DP / 2}); \fill[black] (0,{YP + DP / 2}) -- (-0.01,{YP + DP / 2 + 6}) -- (6,{YP + DP / 2}) -- cycle (0,{YP - DP / 2}) -- (0,{YP - DP / 2 - 6}) -- (6,{YP - DP / 2}) -- cycle;"
    rf"\draw[red!70!black,very thick] ({GAP + T + 8},{YP - DP / 2 - 12}) -- ({GAP + T + 8},{YP + DP / 2 + 12}); \node[red!70!black,anchor=north] at ({GAP + T + 8},{YP - DP / 2 - 12}) {{3: chaveta R}};"
    rf"\draw[|<->|] (0,{YB - 10}) -- node[below] {{{f(GAP)}}} ({GAP},{YB - 10}); \draw[|<->|] ({GAP},{YB - 24}) -- node[below] {{{f(T)}}} ({GAP + T},{YB - 24});"
    rf"\draw[|<->|] (0,{YT + 12}) -- node[above] {{{f(LP)}}} ({LP},{YT + 12});"
    rf"\draw[|<->|] (70,0) -- node[right] {{{f(YP)}}} (70,{YP}); \draw[|<->|] (110,0) -- node[right] {{{f(Y_ALA0)}}} (110,{Y_ALA0}); \draw[thin] (0,{Y_ALA0}) -- (114,{Y_ALA0});"
    rf"\node[anchor=west] at ({LP + 4},{YP}) {{1: pasador Ø{f(DP)}}}; \node[anchor=west,font=\tiny] at (8,{YP + DP / 2 + 26}) {{filete todo alrededor}};")
TEX = r"""\documentclass[border=4mm]{standalone}\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{helvet}\renewcommand{\familydefault}{\sfdefault}\usepackage{tikz}\begin{document}
\begin{tikzpicture}[x=0.5mm,y=0.5mm,font=\scriptsize]
\begin{scope}""" + FRENTE + r"""\node[font=\small\bfseries] at (0,195) {VISTA DESDE LA PUNTA DE LA TESTERA};\end{scope}
\begin{scope}[xshift=185mm]""" + LADO + r"""\node[font=\small\bfseries] at (-30,195) {CORTE POR EL EJE DEL RIEL};\end{scope}
\node[anchor=north west,text width=170mm,align=left,font=\scriptsize] at (-140mm/2,-60mm) {1: pasador Ø30 F-24 soldado a la placa de la punta de la testera, paralelo al riel. 2: C de chapa ¾'' con ranura horizontal: cuelga del pasador y corre ±15 mm de costado para seguir al riel (la testera se corre ±12,5 por el juego de la rueda). 3: chaveta R en un agujero del pasador, retiene la C. Sin buje ni rosca. Se saca la chaveta y la C sale para la mudanza. Geometría esquemática (S-052); testera y riel del STEP. Cotas en mm.};
\end{tikzpicture}\end{document}"""
(HERE / 'esquema.tex').write_text(TEX, encoding='utf-8')
rc = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'esquema.tex'], cwd=HERE, capture_output=True).returncode
subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', 'esquema.pdf', 'esquema'], cwd=HERE)
print('pdflatex', rc)
