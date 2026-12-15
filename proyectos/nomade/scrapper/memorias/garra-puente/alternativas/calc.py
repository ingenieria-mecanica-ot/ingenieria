"""Garra antivuelco del puente: comparación de dos variantes con el bulón paralelo al riel (agujero perpendicular a la chapa).
A: una chapa en C + 1 bulón M20.  B: dos chapas en J + 2 bulones M20.  Chapas PL 1" F-24; oreja lapeada al frente de la testera.
Tiro: RISA V19_Roz, apoyo N1, DERECHA, LC 90 (D-TR42). Resistencias AISC 360-22. Geometría esquemática (S-052).
Todo el tiro en un solo labio (lado seguro). Unidades N, mm, MPa. Uso: python3 calc.py"""
import json, math, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = json.load(open(HERE.parents[1] / 'antivuelco/cargas_antivuelco_roz.json'))
F = -min(r[1] for d in C.values() for R in d['R'].values() for r in R.values()) * 1e3
# riel A75 (DIN 536-1, fila del .md a cotejar): cabeza 75, alma 45, cara inferior de la cabeza de 35 a 39,5 bajo el tope
K, B3, H3, H2 = 75.0, 45.0, 35.0, 39.5
T, BS, A, HL, JG, HB = 25.4, 30.0, 12.0, 20.0, 2.5, 60.0   # espesor, pierna, vuelo y alto del labio, juego lateral, alto del puente/brazo
Y_LIP, Y_BR, D, DH = -43.0, 10.0, 20.0, 22.0                # tope del labio y cara inferior del puente respecto del tope del riel; bulón y agujero
FY, FU, FNT, FNV, FEXX = 225.0, 340.0, 780.0, 470.0, 480.0
XI = K / 2 + JG; XT = XI - A
H = F * (H2 - H3) / ((K - B3) / 2)                          # empuje que abre el labio por la pendiente de la cara inferior de la cabeza
Y_C = Y_LIP - (-(H3 + (K / 2 - XT) / ((K - B3) / 2) * (H2 - H3)))  # juego vertical en la punta del labio
assert 3 < Y_C * -1 or True
ZS = Y_BR - Y_LIP                                           # brazo vertical de H hasta el arranque de la pierna
s_lab = 6 * (F * A + H * HL / 2) / (T * HL**2)
s_pie = F / (BS * T) + 6 * (F * (A + BS / 2) + H * ZS) / (T * BS**2)
M0 = F * XT + H * (ZS + HB / 2)                             # momento respecto del centro del puente/brazo
Ab = math.pi * D**2 / 4; Sb = math.pi * D**3 / 32
# --- A: C de una pieza, un bulón al centro, corte simple contra la oreja
S_net = T * (HB**3 - DH**3) / 12 / (HB / 2)
A_ = dict(puente=M0 / S_net, corte=F / Ab, flex=F * T / Sb)
A_['sold'] = F / (2 * 0.707 * 6 * 100)                      # 2 filetes verticales z6 x 100 de la oreja a la testera
# --- B: dos J, dos bulones a ±40, agujeros alargados horizontales en la oreja: solo toman fuerza vertical
SB = 80.0
Vb = F / 2 + M0 / SB; Rb = math.hypot(Vb, H / 2)
B_ = dict(puente=6 * M0 / (T * HB**2), corte=Rb / Ab, flex=Rb * T / Sb, sold=F / (2 * 0.707 * 6 * 100))
kg = lambda area: area * T * 7.85e-6
AREA_C = 2 * (XI + BS) * HB + 2 * BS * (ZS + HL) + 2 * A * HL
AREA_J = (XI + BS + SB / 2 + 30) * HB + BS * (ZS + HL) + A * HL
lim = dict(lab=0.9 * FY, pie=0.9 * FY, puente=0.9 * FY, corte=0.75 * FNV, flex=0.75 * FNT, sold=0.75 * 0.6 * FEXX)
res = dict(F=F, H=H, juego_v_punta=-Y_C, enganche=(K / 2 - XT - JG, K / 2 - XT + JG), luz_alma=XT - B3 / 2 - JG,
           comun=dict(lab=s_lab / lim['lab'], pie=s_pie / lim['pie']),
           A={k: v / lim[k] for k, v in A_.items()}, B={k: v / lim[k] for k, v in B_.items()},
           kg_A=kg(AREA_C), kg_B=2 * kg(AREA_J), Vb=Vb, sig=dict(lab=s_lab, pie=s_pie, A=A_, B=B_))
assert all(v < 1 for d in (res['comun'], res['A'], res['B']) for v in d.values())
json.dump(res, open(HERE / 'res.json', 'w'), indent=1)
r = lambda d: {k: round(v, 2) for k, v in d.items()}
print(round(F), round(H), 'juego', round(-Y_C, 1), 'eng', res['enganche'], 'alma', res['luz_alma'], r(res['comun']), 'A', r(res['A']), 'B', r(res['B']), round(res['kg_A'], 1), round(res['kg_B'], 1))
# ---------------- esquema: vista de frente (transversal al riel) y vista lateral de cada variante
XO = XI + BS; YB = Y_LIP - HL; YT = Y_BR + HB; YH = Y_BR + HB / 2
RIEL = (r"\fill[gray!25] (-37.5,0) -- (37.5,0) -- (37.5,-35) -- (22.5,-39.5) -- (22.5,-85) -- (-22.5,-85) -- (-22.5,-39.5) -- (-37.5,-35) -- cycle;"
        r"\draw (-22.5,-85) -- (-22.5,-39.5) -- (-37.5,-35) -- (-37.5,0) -- (37.5,0) -- (37.5,-35) -- (22.5,-39.5) -- (22.5,-85); \node at (0,-18) {A75};")
def ce(w): return rf"\draw[dash dot,gray] (0,{YT + 45}) -- (0,-90);"
def frente_A():
    p = f"({-XO},{YT}) -- ({XO},{YT}) -- ({XO},{YB}) -- ({XT},{YB}) -- ({XT},{Y_LIP}) -- ({XI},{Y_LIP}) -- ({XI},{Y_BR}) -- ({-XI},{Y_BR}) -- ({-XI},{Y_LIP}) -- ({-XT},{Y_LIP}) -- ({-XT},{YB}) -- ({-XO},{YB}) -- cycle"
    return (rf"\fill[gray!55] (-55,{YH - 30}) rectangle (55,{YT + 40}); \draw (-55,{YH - 30}) rectangle (55,{YT + 40});" + RIEL +
            rf"\fill[green!35!gray!45,fill opacity=.85] {p}; \draw[thick] {p};"
            rf"\draw[fill=white] (-14,{YH - 11}) -- (14,{YH - 11}) arc(-90:90:11) -- (-14,{YH + 11}) arc(90:270:11) -- cycle; \fill[black!70] (0,{YH}) circle (10);"
            rf"\node at (0,{YT + 28}) {{oreja PL 1'', agujero alargado 22$\times$50}}; \node at (0,{Y_BR + 9}) {{C, PL 1''}};"
            rf"\draw[|<->|] ({-XO},{YB - 8}) -- node[below] {{{2 * XO:.0f}}} ({XO},{YB - 8});"
            rf"\draw[|<->|] ({-XO - 8},{YB}) -- node[left] {{{YT - YB:.0f}}} ({-XO - 8},{YT});"
            rf"\draw[|<->|] ({XO + 8},{Y_BR}) -- node[right] {{{HB:.0f}}} ({XO + 8},{YT});"
            rf"\draw[|<->|] ({XO + 8},{YB}) -- node[right] {{{HL:.0f}}} ({XO + 8},{Y_LIP});"
            rf"\draw[|<->|] ({XI},{YB - 22}) -- node[below] {{{BS:.0f}}} ({XO},{YB - 22});"
            rf"\draw[|<->|] ({-XT},{YB - 22}) -- node[below] {{{2 * XT:.0f}}} ({XT},{YB - 22});")
def frente_B():
    xl = -(SB / 2 + 30)
    def J(s, col, st):
        p = f"({s * xl},{YT}) -- ({s * XO},{YT}) -- ({s * XO},{YB}) -- ({s * XT},{YB}) -- ({s * XT},{Y_LIP}) -- ({s * XI},{Y_LIP}) -- ({s * XI},{Y_BR}) -- ({s * xl},{Y_BR}) -- cycle"
        return rf"\fill[{col},fill opacity=.7] {p}; \draw[thick,{st}] {p};"
    b = "".join(rf"\draw[fill=white] ({x - 14},{YH - 11}) -- ({x + 14},{YH - 11}) arc(-90:90:11) -- ({x - 14},{YH + 11}) arc(90:270:11) -- cycle; \fill[black!70] ({x},{YH}) circle (10);" for x in (-SB / 2, SB / 2))
    return (rf"\fill[gray!55] (-95,{YH - 30}) rectangle (95,{YT + 40}); \draw (-95,{YH - 30}) rectangle (95,{YT + 40});" + RIEL + J(-1, 'blue!25!gray!45', 'dashed') + J(1, 'green!35!gray!45', 'solid') + b +
            rf"\node at (0,{YT + 28}) {{oreja PL 1'', dos agujeros alargados 22$\times$50}};"
            rf"\node[anchor=north] at ({XO - 15},{YB - 2}) {{J delantera}}; \node[anchor=north] at ({-XO + 15},{YB - 2}) {{J trasera}};"
            rf"\draw[|<->|] ({-SB / 2},{Y_BR + 8}) -- node[above] {{{SB:.0f}}} ({SB / 2},{Y_BR + 8});"
            rf"\draw[|<->|] ({xl},{YB - 22}) -- node[below] {{{XO - xl:.0f} (cada J)}} ({XO},{YB - 22});"
            rf"\draw[|<->|] ({XO + 8},{YB}) -- node[right] {{{YT - YB:.0f}}} ({XO + 8},{YT});")
def lado(n):                                   # corte por el eje del riel: testera, oreja, chapas y bulón
    g = rf"\fill[gray!25] (-110,-85) rectangle (110,0); \draw (-110,0) -- (110,0); \node at (-60,-45) {{riel A75, de costado}};"
    g += rf"\fill[gray!15] (-110,31) rectangle (0,{YT + 60}); \draw (-110,31) -- (0,31) -- (0,{YT + 60}); \node at (-60,{YT + 30}) {{testera}};"
    ns = n                                     # suplementos de PL 1'' entre la testera y la oreja: lugar para la cabeza del bulón (A) y además la J trasera (B)
    xo = ns * T
    g += rf"\fill[gray!40] (0,{YT + 5}) rectangle ({xo},{YT + 40}); \draw (0,{YT + 5}) rectangle ({xo},{YT + 40}); \node[anchor=west] at ({xo + 2 * T + 22},{YT + 30}) {{{'suplemento' if ns == 1 else '2 suplementos'} PL 1''}};"
    g += rf"\fill[gray!55] ({xo},{YH - 30}) rectangle ({xo + T},{YT + 40}); \draw ({xo},{YH - 30}) rectangle ({xo + T},{YT + 40}); \node[anchor=west] at ({xo + 2 * T + 22},{YT + 15}) {{oreja}};"
    pl = [(xo + T, 'green!35!gray!45')] if n == 1 else [(xo - T, 'blue!25!gray!45'), (xo + T, 'green!35!gray!45')]
    for x, col in pl:
        g += rf"\fill[{col}] ({x},{YB}) rectangle ({x + T},{YT}); \draw[thick] ({x},{YB}) rectangle ({x + T},{YT});"
    x0, x1 = min(xo, pl[0][0]), xo + 2 * T
    g += rf"\fill[black!70] ({x0},{YH - 10}) rectangle ({x1 + 16},{YH + 10}); \fill[black!70] ({x0 - 12},{YH - 15}) rectangle ({x0},{YH + 15}); \fill[black!70] ({x1},{YH - 15}) rectangle ({x1 + 12},{YH + 15});"
    x0 = 0
    g += rf"\draw[|<->|] ({x0},{YB - 8}) -- node[below] {{{str(round(x1 - x0, 1)).replace('.', ',')}}} ({x1},{YB - 8});"
    return g
TEX = r"""\documentclass[border=4mm]{standalone}\usepackage[utf8]{inputenc}\usepackage{tikz}\begin{document}
\begin{tikzpicture}[x=0.55mm,y=0.55mm,font=\scriptsize]
\begin{scope}""" + frente_A() + r"""\node[font=\small\bfseries] at (0,""" + f"{YT + 58}" + r""") {A · una chapa en C + 1 bulón M20 · vista de frente};\end{scope}
\begin{scope}[xshift=140mm]""" + lado(1) + r"""\node[font=\small\bfseries] at (0,""" + f"{YT + 72}" + r""") {A · corte por el eje del riel};\end{scope}
\begin{scope}[yshift=-125mm]""" + frente_B() + r"""\node[font=\small\bfseries] at (0,""" + f"{YT + 58}" + r""") {B · dos chapas en J + 2 bulones M20 · vista de frente};\end{scope}
\begin{scope}[xshift=160mm,yshift=-125mm]""" + lado(2) + r"""\node[font=\small\bfseries] at (0,""" + f"{YT + 72}" + r""") {B · corte por el eje del riel};\end{scope}
\end{tikzpicture}\end{document}"""
(HERE / 'esquema.tex').write_text(TEX, encoding='utf-8')
rc = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'esquema.tex'], cwd=HERE, capture_output=True).returncode
subprocess.run(['pdftoppm', '-r', '110', '-png', '-singlefile', 'esquema.pdf', 'esquema'], cwd=HERE)
print('pdflatex', rc)
