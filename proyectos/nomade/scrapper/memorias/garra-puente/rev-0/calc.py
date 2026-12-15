"""Memoria de la garra antivuelco del puente contra el riel A75 (variante adoptada, D-TR43): una chapa de 1" cortada en C
que abraza la cabeza del riel. Cuelga de un bulón M20 10.9 paralelo al riel, roscado en una placa F-36 soldada al frente de la testera.
Formato C (D-89). Tiro = reacción vertical negativa del apoyo en RISA V19_Roz con la punta apoyada (ISO 5049-1 §3.3.2, D-TR42).
Resistencias AISC 360-22 (D-98). Testera y riel medidos en el STEP del 15 dic 2026. Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento
ALT = HERE.parent / 'alternativas/calc.py'
V = {'__file__': str(ALT)}
exec(ALT.read_text(encoding='utf-8').split('TEX = r')[0], V)          # geometría, tensiones y esquemas de la comparación
g = lambda k: V[k]
C = g('C')
RY, POS, NUDO, LC = min((r[1], p, n, lc) for p, d in C.items() for n, R in d['R'].items() for lc, r in R.items())
F, H = g('F'), g('H'); assert abs(F + RY * 1e3) < 1e-6
N_LEV = sorted({lc for d in C.values() for R in d['R'].values() for lc, r in R.items() if r[1] < 0}, key=int)
T, BS, A, HL, HB, ZS, XT, XI, D, DH, K, B3, H2, H3, JG = (g(k) for k in ('T', 'BS', 'A', 'HL', 'HB', 'ZS', 'XT', 'XI', 'D', 'DH', 'K', 'B3', 'H2', 'H3', 'JG'))
FY, FU, FNT, FNV, FEXX, Ab, Sb, S_net, M0 = (g(k) for k in ('FY', 'FU', 'FNT', 'FNV', 'FEXX', 'Ab', 'Sb', 'S_net', 'M0'))
s_lab, s_pie, s_pu = g('s_lab'), g('s_pie'), M0 / S_net
M_P = F * (A + BS / 2) + H * ZS
# ---------------- fijación a la testera (STEP "Testera Puente + Via + Durmiente", 15 dic 2026; y desde el tope del riel, z desde su eje)
Z_WI, Z_WO, T_W = 131.0, 181.0, 15.9          # caras exteriores de las almas; espesor de almas, alas y tapa
Y_W, Y_F = 6.0, 20.0                          # borde inferior de las almas y cara inferior del ala inferior
TP, BP, HP, Y_P = 31.75, 110.0, 110.0, 10.0   # placa roscada PL 1¼" F-36: espesor, ancho, alto, borde inferior
FYP, FUP = 345.0, 490.0                       # F-36, 16 < e <= 40 (IRAM-IAS U 500-503 t.1)
DS, LS, WS, LSL = 26.7, 26.5, 28.0, 58.0      # buje: diámetro exterior y largo; ranura del puente de la C: alto y largo
TW, LB, P_R, D2, D3, RM_MAX = 4.0, 60.0, 2.5, 18.376, 16.933, 1200.0
ZW, LW = 6.0, HP + Y_P - Y_F                  # filetes verticales placa-testera: cateto y largo en contacto
YH = g('Y_BR') + HB / 2
assert HP + Y_P - YH >= 26 and YH - Y_P >= 26 and BP / 2 < Z_WI - T_W and abs(LS - T - 1.1) < 1e-9
LE = LB - TW - LS; assert 0 < TP - LE < 3     # rosca engranada; el bulón no llega a la tapa de la testera
S_N2 = T * (HB**3 - WS**3) / (6 * HB); s_pu = M0 / S_N2
L_C = (HB - WS) / 2
R_AP = 0.75 * min(2.0 * DS * T * FU, 1.0 * L_C * T * FU)               # ranura larga normal a la fuerza (J3-6e, J3-6f)
f_v = F / Ab
EB = LS - T / 2; M_B = F * EB; S3 = math.pi * D3**3 / 32; s_b = M_B / S3   # la C contra la arandela; sección de fondo de rosca
A_SN = math.pi * D * (P_R / 2 + (D - D2) * math.tan(math.radians(30))) / P_R   # área de corte de la rosca hembra por mm (criterio del proyecto, S-T06)
FU_REQ = Ab * RM_MAX / (0.6 * A_SN * (LE - P_R))                       # la rosca de la placa no se barre antes de romper el bulón
EW = TP + EB; AW = 0.707 * ZW
f_w = math.hypot(F / (2 * AW * LW), F * EW / (2 * AW * LW**2 / 6))
R_W = 0.75 * 0.6 * FEXX
q_w = f_w * AW; R_MB = 0.75 * 0.6 * FU * T_W                           # metal base de la tapa, por mm de cordón (J4-4)
CH = [('Labio de la C, flexión (AISC F11)', s_lab, 0.9 * FY, FY),
      ('Pierna de la C, tracción y flexión (AISC D2, F11 y H2)', s_pie, 0.9 * FY, FY),
      ('Puente de la C en la ranura, flexión (AISC F11)', s_pu, 0.9 * FY, FY),
      ('Puente de la C, aplastamiento y desgarro en la ranura (AISC J3.11)', F / (DS * T), R_AP / (DS * T), R_AP / 0.75 / (DS * T)),
      ('Bulón M20, corte simple (AISC J3.7)', f_v, 0.75 * FNV, FNV),
      ('Bulón M20, flexión (Interpretación I-G1)', s_b, 0.75 * FNT, FNT),
      ('Rosca de la placa al barrido (criterio del proyecto)', FU_REQ, FUP, FUP),
      ('Filetes de la placa a la testera (AISC J2.4)', f_w, R_W, 0.6 * FEXX),
      ('Tapa de la testera junto al filete, corte (AISC J4.2)', q_w / T_W, R_MB / T_W, 0.6 * FU)]
U = [d / c for _, d, c, _ in CH]; GOB = max(range(len(CH)), key=lambda i: U[i]); assert max(U) < 1
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
COMB = f"{POS[:-3]}, LC {LC}"
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + MPt(d) + " & " + MPt(cp, 0) + " & "
              + (("\\textbf{" + fm(U[i], 2) + "}") if i == GOB else fm(U[i], 2)) + " & " + fm(d / rn, 2) + " & \\okbox\\\\\n"
              for i, (n, d, cp, rn) in enumerate(CH))
# ---------------- esquema: vista de frente (desde la punta del riel) y corte por el eje del riel
XO, YB, YT, YL, YBR = XI + BS, g('Y_LIP') - HL, g('Y_BR') + HB, g('Y_LIP'), g('Y_BR')
cp_ = f"({-XO},{YT}) -- ({XO},{YT}) -- ({XO},{YB}) -- ({XT},{YB}) -- ({XT},{YL}) -- ({XI},{YL}) -- ({XI},{YBR}) -- ({-XI},{YBR}) -- ({-XI},{YL}) -- ({-XT},{YL}) -- ({-XT},{YB}) -- ({-XO},{YB}) -- cycle"
co = lambda a, b, t, pos='below': rf"\draw[stealth-stealth] {a} -- node[{pos},inner sep=1.5pt] {{{t}}} {b};"
YC = 170.0
FR = (rf"\fill[gray!15] ({-Z_WI},{Y_W}) rectangle ({-Z_WI + T_W},{YC}); \fill[gray!15] ({Z_WO - T_W},{Y_W}) rectangle ({Z_WO},{YC}); \fill[gray!15] ({-Z_WI + T_W},{Y_F}) rectangle ({Z_WO - T_W},{YC});"
      rf"\draw ({-Z_WI},{YC}) -- ({-Z_WI},{Y_W}) -- ({-Z_WI + T_W},{Y_W}) -- ({-Z_WI + T_W},{Y_F}) -- ({Z_WO - T_W},{Y_F}) -- ({Z_WO - T_W},{Y_W}) -- ({Z_WO},{Y_W}) -- ({Z_WO},{YC});"
      rf"\draw[gray] ({-Z_WI + T_W},{Y_F + T_W}) -- ({Z_WO - T_W},{Y_F + T_W}); \node[anchor=west] at ({BP / 2 + 6},{YC - 12}) {{frente de la testera}};"
      + g('RIEL') +
      rf"\fill[orange!35] ({-BP / 2},{Y_P}) rectangle ({BP / 2},{Y_P + HP}); \draw ({-BP / 2},{Y_P}) rectangle ({BP / 2},{Y_P + HP}); \node at (0,{Y_P + HP - 10}) {{placa F-36 1\textonequarter''}};"
      rf"\fill[green!35!gray!45,fill opacity=.85] {cp_}; \draw[thick] {cp_}; \node[anchor=east] at ({-XO - 3},{YB + 12}) {{C, PL 1''}};"
      rf"\draw[fill=white] ({-(LSL - WS) / 2},{YH - WS / 2}) -- ({(LSL - WS) / 2},{YH - WS / 2}) arc(-90:90:{WS / 2}) -- ({-(LSL - WS) / 2},{YH + WS / 2}) arc(90:270:{WS / 2}) -- cycle;"
      rf"\draw[fill=gray!30] (0,{YH}) circle ({DS / 2}); \fill[black!70] (0,{YH}) circle ({D / 2});"
      rf"\draw[dash dot,gray] (0,{YC}) -- (0,-90);"
      rf"\draw ({-BP / 2},{Y_P + 75}) -- ++(-22,22) -- ++(-34,0) node[midway,above,inner sep=1.5pt] {{z6}}; \draw ({-BP / 2 - 40},{Y_P + 97}) -- ++(0,-7) -- ++(7,7);"
      + co(f"({-XO},{YB - 8})", f"({XO},{YB - 8})", f"{2 * XO:.0f}") + co(f"({-XT},{YB - 24})", f"({XT},{YB - 24})", f"{2 * XT:.0f}")
      + co(f"({XO + 8},{YB})", f"({XO + 8},{YT})", f"{YT - YB:.0f}", 'right') + co(f"({XO + 30},{YBR})", f"({XO + 30},{YT})", f"{HB:.0f}", 'right')
      + co(f"({-Z_WI},{YC + 8})", f"(0,{YC + 8})", f"{Z_WI:.0f}", 'above') + co(f"(0,{YC + 8})", f"({Z_WO},{YC + 8})", f"{Z_WO:.0f}", 'above')
      + co(f"({-BP / 2},{Y_P + HP + 8})", f"({BP / 2},{Y_P + HP + 8})", f"{BP:.0f}", 'above') + co(f"({-XO - 10},0)", f"({-XO - 10},{Y_P})", f"{Y_P:.0f}", 'left')
      + co(f"({-XO - 30},{Y_P})", f"({-XO - 30},{Y_P + HP})", f"{HP:.0f}", 'left'))
X1 = TP + LS
LA = (rf"\fill[gray!25] (-60,-85) rectangle (105,0); \draw (-60,0) -- (105,0); \node[anchor=west] at ({X1 + 6},-70) {{riel A75}};"
      rf"\fill[gray!15] (-60,{Y_F}) rectangle (0,{Y_F + T_W}); \fill[gray!15] ({-T_W},{Y_F + T_W}) rectangle (0,{YC}); \draw (-60,{Y_F}) -- (0,{Y_F}) -- (0,{YC}); \draw (-60,{Y_F + T_W}) -- ({-T_W},{Y_F + T_W}) -- ({-T_W},{YC}); \node[anchor=east] at ({-T_W - 4},{YC - 12}) {{testera}};"
      rf"\fill[orange!35] (0,{Y_P}) rectangle ({TP},{Y_P + HP}); \draw (0,{Y_P}) rectangle ({TP},{Y_P + HP});"
      rf"\fill[green!35!gray!45] ({X1 - T},{YB}) rectangle ({X1},{YT}); \draw[thick] ({X1 - T},{YB}) rectangle ({X1},{YT});"
      rf"\fill[gray!30] ({TP},{YH - DS / 2}) rectangle ({X1},{YH + DS / 2}); \draw ({TP},{YH - DS / 2}) rectangle ({X1},{YH + DS / 2});"
      rf"\fill[black!70] ({TP - LE},{YH - D / 2}) rectangle ({X1 + TW},{YH + D / 2}); \fill[black!45] ({X1},{YH - 18.5}) rectangle ({X1 + TW},{YH + 18.5}); \fill[black!70] ({X1 + TW},{YH - 15}) rectangle ({X1 + TW + 12.5},{YH + 15});"
      rf"\draw (0,{Y_P + HP}) -- ++(-12,14) -- ++(-30,0) node[midway,above,inner sep=1.5pt] {{z6}};"
      rf"\node[anchor=west] at ({X1 + 16},{YH + 30}) {{buje}}; \draw ({X1 + 15},{YH + 28}) -- ({TP + 10},{YH + DS / 2});"
      rf"\node[anchor=west] at ({X1 + 16},{YH}) {{M20$\times${LB:.0f} 10.9}};"
      rf"\node[anchor=west] at ({X1 + 16},{Y_P + HP - 8}) {{placa roscada}}; \draw ({X1 + 15},{Y_P + HP - 8}) -- ({TP},{Y_P + HP - 8});"
      + co(f"(0,{YB - 8})", f"({TP},{YB - 8})", fm(TP, 2)) + co(f"({TP},{YB - 8})", f"({X1},{YB - 8})", fm(LS, 1))
      + co(f"(0,{YB - 26})", f"({X1 + TW + 12.5},{YB - 26})", fm(X1 + TW + 12.5, 0)))
FIG = r"\begin{tikzpicture}[x=0.27mm,y=0.27mm,font=\scriptsize]\begin{scope}" + FR + r"\end{scope}\begin{scope}[xshift=80mm]" + LA + r"\end{scope}\end{tikzpicture}"
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la garra antivuelco del puente. Impide que una rueda se levante del riel A75 cuando la punta del redler queda apoyada.

La garra es una chapa cortada en C que abraza la cabeza del riel. Cuelga de un bulón paralelo al riel, roscado en una placa soldada al frente de la testera. El bulón aprieta un buje contra la placa. La C corre sobre el buje por una ranura horizontal: así sigue el juego lateral de la rueda.

Fuera del alcance: la fatiga, porque la garra no trabaja en servicio (C-2), y los efectos locales en la tapa de la testera (Decisión interna D-TR40).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige las cargas: §3.3.2, punta apoyada con el peso completo (Decisión interna D-TR42); combinación tal como la reporta el Modelo estructural (Decisión interna D-TR31). §6.3.1.3: resistencia máxima del bulón 10.9\\
AISC 360-22 & Resistencia: D2 (tracción), F11 (flexión de chapas), H2 (suma de tensiones), J2.4 (filetes), J3.7 y tabla J3.2 (bulón), J3.11 (ranura), J4.2 (metal base) (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24 en la C y F-36 en la placa roscada, $16<e\le40$\\
DIN 536-1 & Riel A75\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Tiro de la garra: la reacción vertical negativa del apoyo en el Modelo estructural, en una sola combinación.
\item C-2. El apoyo solo se levanta en las combinaciones """ + " y ".join(N_LEV) + r""" (vuelco con la punta apoyada). En las demás queda comprimido: la garra no trabaja en servicio y no se verifica a fatiga.
\item C-3. Todo el tiro se asigna a un solo labio y a su punta. Es una envolvente: la C cuelga de un bulón y en la realidad gira hasta apoyar los dos labios, con la mitad del tiro en cada uno.
\item C-4. La cara inferior de la cabeza del riel es inclinada. El labio recibe además un empuje horizontal que lo abre, igual al tiro por la pendiente de esa cara. No se cuenta el rozamiento.
\item C-5. Flexión de chapas con el módulo elástico (lado seguro respecto de AISC F11).
\item C-6. El bulón se calcula como voladizo desde la cara de la placa, sin contar el buje, con la C apoyada contra la arandela y con la sección del fondo de la rosca (lado seguro).
\item C-7. La rosca de la placa no se barre: debe resistir la rotura del bulón, calculada con su área nominal y su resistencia máxima (criterio del subproyecto; Supuesto S-T06 para el área de corte de la rosca).
\item C-8. Filetes de la placa: solo los dos verticales, con reparto elástico del momento y sin el aumento por dirección de la carga (lado seguro).
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + FIG + r"""\\[2pt]{\footnotesize Vista desde la punta del riel y corte por el eje del riel (mm). Testera y riel: CAD. Enganche del labio bajo la cabeza: """ + fm(K / 2 - XT - JG, 0) + r""" a """ + fm(K / 2 - XT + JG, 0) + r"""\,mm. Luz mínima del labio al alma: """ + fm(XT - B3 / 2 - JG, 0) + r"""\,mm.}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$F$ & Tiro de la garra & """ + fm(F / 1e3, 2) + r"""\,kN & Modelo estructural\\
$H$ & Empuje que abre el labio (C-4) & """ + fm(H / 1e3, 2) + r"""\,kN & Cálculo\\
$k,\ b_3$ & A75: ancho de la cabeza y del alma & """ + fm(K, 0) + " / " + fm(B3, 0) + r"""\,mm & CAD; Norma (DIN 536-1)\\
$h_3,\ h_2$ & A75: altura de la cara inferior de la cabeza, en el borde y en el alma & """ + fm(H3, 0) + " / " + fm(H2, 1) + r"""\,mm & CAD; Norma (DIN 536-1)\\
$t$ & Espesor de la C (1″) & """ + fm(T, 1) + r"""\,mm & Supuesto S-052\\
$a,\ h_l$ & Labio: vuelo y alto & """ + fm(A, 0) + " / " + fm(HL, 0) + r"""\,mm & Supuesto S-052\\
$b_s$ & Ancho de la pierna & """ + fm(BS, 0) + r"""\,mm & Supuesto S-052\\
$z_s$ & Altura del labio al arranque de la pierna & """ + fm(ZS, 0) + r"""\,mm & Supuesto S-052\\
$h_b$ & Alto del puente de la C & """ + fm(HB, 0) + r"""\,mm & Supuesto S-052\\
$x_t$ & Distancia de la punta del labio al eje del riel & """ + fm(XT, 0) + r"""\,mm & Supuesto S-052\\
$h_r,\ l_r$ & Ranura del puente de la C: alto y largo & """ + fm(WS, 0) + " / " + fm(LSL, 0) + r"""\,mm & Supuesto S-052\\
$l_c$ & Distancia libre de la ranura al borde del puente & """ + fm(L_C, 0) + r"""\,mm & Cálculo\\
$d_s,\ l_s$ & Buje: diámetro exterior y largo & """ + fm(DS, 1) + " / " + fm(LS, 1) + r"""\,mm & Supuesto S-052 (Proveedor)\\
$d,\ d_3,\ p$ & Bulón M20: diámetro nominal, de fondo de rosca y paso & """ + fm(D, 0) + " / " + fm(D3, 2) + " / " + fm(P_R, 1) + r"""\,mm & Supuesto S-T06\\
$e_b$ & Brazo del tiro sobre el bulón: de la cara de la placa al plano medio de la C & """ + fm(EB, 1) + r"""\,mm & Cálculo (C-6)\\
$t_p$ & Espesor de la placa roscada (1\textonequarter″) & """ + fm(TP, 2) + r"""\,mm & Supuesto S-052\\
$l_e$ & Rosca engranada en la placa & """ + fm(LE, 1) + r"""\,mm & Cálculo\\
$a_r$ & Área de corte de la rosca de la placa por milímetro engranado & """ + fm(A_SN, 1) + r"""\,mm & Supuesto S-T06\\
$z,\ l_w$ & Filetes verticales de la placa: cateto y largo & """ + fm(ZW, 0) + " / " + fm(LW, 0) + r"""\,mm & Supuesto S-052\\
$e_w$ & Brazo del tiro sobre los filetes & """ + fm(EW, 1) + r"""\,mm & Cálculo\\
$t_t$ & Espesor de la tapa y del ala inferior de la testera & """ + fm(T_W, 1) + r"""\,mm & CAD\\
$F_y,\ F_u$ & F-24, $16<e\le40$ & """ + fm(FY, 0) + " / " + fm(FU, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$F_{u,p}$ & F-36, $16<e\le40$ & """ + fm(FUP, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$R_{m,\max}$ & Bulón 10.9: resistencia máxima & """ + fm(RM_MAX, 0) + r"""\,MPa & Norma (ISO 5049-1 §6.3.1.3)\\
$F_{nt},\ F_{nv}$ & Bulón Group 150: tracción y corte nominales & """ + fm(FNT, 0) + " / " + fm(FNV, 0) + r"""\,MPa & Norma (AISC t.J3.2); Decisión interna D-93\\
$F_{EXX}$ & Electrodo E70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\phi$ & Factor de resistencia: chapas 0,90; bulón, ranura, filete y metal base 0,75 & --- & Norma (AISC)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
Todas con la combinación """ + COMB + r""", apoyo """ + NUDO + r""".
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r r c@{}}\toprule
Verificación & Demanda & Capacidad & DCR & Uso sin $\phi$ & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}

\section{Demanda}
"""]
tx.append(paso('Tiro de la garra', al(r"F=|R_Y|=\boxed{" + kN(F) + "}"), f"Modelo estructural RISA V19\\_Roz: {COMB}, apoyo {NUDO}",
               'Mayor reacción vertical negativa de los cuatro apoyos en las siete posiciones del carro (C-1).'))
tx.append(paso('Empuje que abre el labio', al(r"H=F\,\frac{h_2-h_3}{(k-b_3)/2}", "H=" + fm(F, 0) + r"\cdot\frac{" + fm(H2, 1) + "-" + fm(H3, 0) + "}{(" + fm(K, 0) + "-" + fm(B3, 0) + r")/2}=\boxed{" + kN(H) + "}"),
               'Criterio C-4', 'La cara inclinada de la cabeza empuja el labio hacia afuera.'))
tx.append(r"\section{Verificaciones}" + "\n")
hd = lambda i: chequeo(CH[i][0], COMB, MPt(CH[i][1]), MPt(CH[i][2], 0), U[i])
tx.append(hd(0)); tx.append(paso('Flexión del labio', al(r"\sigma_l=\frac{6\,(F\,a+H\,h_l/2)}{t\,h_l^{\,2}}", r"\sigma_l=\frac{6\,(" + fm(F, 0) + r"\cdot" + fm(A, 0) + "+" + fm(H, 0) + r"\cdot" + fm(HL / 2, 0) + ")}{" + fm(T, 1) + r"\cdot" + fm(HL, 0) + r"^2}=\boxed{" + MPa(s_lab) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11; C-3, C-5', 'El labio es un voladizo desde la cara de la pierna.'))
tx.append(hd(1)); tx.append(paso('Tracción y flexión de la pierna', al(r"M_s=F\,(a+b_s/2)+H\,z_s\qquad\sigma_s=\frac{F}{b_s\,t}+\frac{6\,M_s}{t\,b_s^{\,2}}", r"M_s=" + fm(F, 0) + r"\cdot" + fm(A + BS / 2, 0) + "+" + fm(H, 0) + r"\cdot" + fm(ZS, 0) + "=" + fm(M_P / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_s=\boxed{" + MPa(s_pie) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 D2, F11 y H2 (H2-1); C-5', 'Sección en el arranque de la pierna, bajo el puente. Tracción y flexión tienen la misma tensión disponible.'))
tx.append(hd(2)); tx.append(paso('Flexión del puente en la ranura', al(r"M_0=F\,x_t+H\,(z_s+h_b/2)\qquad S_n=\frac{t\,(h_b^{\,3}-h_r^{\,3})}{6\,h_b}", r"M_0=" + fm(M0 / 1e3, 0) + r"\,\mathrm{N\,m}\qquad S_n=" + fm(S_N2, 0) + r"\,\mathrm{mm^3}", r"\sigma_p=\frac{M_0}{S_n}=\boxed{" + MPa(s_pu) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11; C-3, C-5', 'Momento del tiro de un solo labio respecto del bulón, sobre la sección neta en la ranura.'))
tx.append(hd(3)); tx.append(paso('Aplastamiento y desgarro del puente', al(r"\phi R_n=\phi\,\min(2{,}0\,d_s\,t\,F_u;\ 1{,}0\,l_c\,t\,F_u)", r"\phi R_n=0{,}75\cdot\min(" + fm(2.0 * DS * T * FU / 1e3, 0) + r";\ " + fm(L_C * T * FU / 1e3, 0) + r")\,\mathrm{kN}=\boxed{" + kN(R_AP) + r"}\ge F=" + kN(F)),
               'AISC 360-22 J3.11a(2), (J3-6e) y (J3-6f)', 'Ranura larga con el largo normal a la fuerza. El buje apoya en el borde superior de la ranura. Gobierna el desgarro hacia el borde del puente.'))
tx.append(hd(4)); tx.append(paso('Corte del bulón', al(r"f_v=\frac{F}{\pi d^2/4}", r"f_v=\frac{" + fm(F, 0) + "}{" + fm(Ab, 0) + r"}=\boxed{" + MPa(f_v) + r"}\le\phi F_{nv}=" + MPa(0.75 * FNV, 0)),
               'AISC 360-22 J3.7 (J3-1), t.J3.2, rosca en el plano de corte', 'Un plano de corte, en la cara de la placa.'))
tx.append(hd(5)); tx.append(paso('Flexión del bulón', al(r"M_b=F\,e_b\qquad\sigma_b=\frac{32\,M_b}{\pi\,d_3^{\,3}}", r"M_b=" + fm(F, 0) + r"\cdot" + fm(EB, 1) + "=" + fm(M_B / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_b=\boxed{" + MPa(s_b) + r"}\le\phi F_{nt}=" + MPa(0.75 * FNT, 0)),
               'Interpretación I-G1; AISC 360-22 t.J3.2; C-6', 'El bulón sale en voladizo de la placa. El buje apretado lo ayuda, pero no se cuenta.'))
tx.append(hd(6)); tx.append(paso('Resistencia que la rosca le pide a la placa', al(r"F_{u,req}=\frac{(\pi d^2/4)\,R_{m,\max}}{0{,}6\,a_r\,(l_e-p)}", r"F_{u,req}=\frac{" + fm(Ab, 0) + r"\cdot" + fm(RM_MAX, 0) + r"}{0{,}6\cdot" + fm(A_SN, 1) + r"\cdot(" + fm(LE, 1) + "-" + fm(P_R, 1) + r")}=\boxed{" + MPa(FU_REQ, 0) + r"}\le F_{u,p}=" + MPa(FUP, 0)),
               'Criterio C-7; Supuesto S-T06', 'El bulón rompe antes de que se barra la rosca de la placa. Se descuenta un paso de rosca incompleta.'))
tx.append(hd(7)); tx.append(paso('Tensión en la garganta de los filetes', al(r"f_w=\sqrt{\left(\frac{F}{2\cdot0{,}707\,z\,l_w}\right)^2+\left(\frac{6\,F\,e_w}{2\cdot0{,}707\,z\,l_w^{\,2}}\right)^2}", r"f_w=\sqrt{" + fm(F / (2 * AW * LW), 1) + r"^2+" + fm(F * EW / (2 * AW * LW**2 / 6), 1) + r"^2}=\boxed{" + MPa(f_w) + r"}\le\phi\,0{,}6\,F_{EXX}=" + MPa(R_W, 0)),
               'AISC 360-22 J2.4 (J2-4), t.J2.5; C-8', 'El tiro baja paralelo a los filetes y los flexiona fuera del plano con el brazo hasta la C.'))
tx.append(hd(8)); tx.append(paso('Corte de la tapa junto al filete', al(r"\tau_t=\frac{0{,}707\,z\,f_w}{t_t}", r"\tau_t=\frac{" + fm(AW, 2) + r"\cdot" + fm(f_w, 1) + "}{" + fm(T_W, 1) + r"}=\boxed{" + MPa(q_w / T_W) + r"}\le\phi\,0{,}6\,F_u=" + MPa(R_MB / T_W, 0)),
               'AISC 360-22 J4.2 (J4-4)', 'Rotura por corte del metal base, con el espesor de la tapa.'))
tx.append(r"""\section{Detalle y piezas}
\begin{itemize}\itemsep0pt
\item Cuatro garras, una en cada extremo de testera.
\item C: chapa de 1″ F-24 de 140 $\times$ 133\,mm, cortada en una pieza, con una ranura horizontal de 28 $\times$ 58\,mm al centro del puente.
\item Placa roscada: chapa de 1\textonequarter″ F-36 de 110 $\times$ 110\,mm, con una rosca M20 pasante a 30\,mm de su borde inferior. Centrada en el eje del riel, con el borde inferior a 10\,mm sobre el riel.
\item Soldadura de la placa al frente de la testera: filete de 6\,mm en los dos lados verticales y en el lado superior. La placa apoya sobre el canto del ala inferior y sobre la tapa.
\item Buje: caño de 26,7\,mm de diámetro exterior y 26,5\,mm de largo. Es 1,1\,mm más largo que el espesor de la C: la C queda suelta y se corre """ + fm((LSL - DS) / 2, 0) + r"""\,mm a cada lado.
\item Bulón M20 $\times$ 60 clase 10.9 con arandela de 37\,mm, colocado desde el frente y apretado contra el buje. Queda a """ + fm(TP - LE, 1) + r"""\,mm de la tapa de la testera: la testera no se agujerea ni se rosca.
\item El conjunto sobresale """ + fm(X1 + TW + 12.5, 0) + r"""\,mm del frente de la testera.
\item La C se enhebra por la punta del riel: su boca mide """ + fm(2 * XT, 0) + r"""\,mm y la cabeza del riel """ + fm(K, 0) + r"""\,mm.
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-052 (Supuesto): medidas de la C, de la placa y del buje, a confirmar en el CAD; medidas comerciales del caño del buje, del bulón y de la arandela (Proveedor).
\item S-T06 (Supuesto): geometría de la rosca M20 y área de corte de la rosca, de fuente secundaria.
\item I-G1 (Interpretación, sin aprobar): la AISC no trae la flexión de un bulón. Se limita su tensión elástica de flexión a la tensión nominal de tracción de la tabla J3.2 con $\phi=0{,}75$.
\item I-G2 (Interpretación, sin aprobar): la ranura larga del puente se verifica con AISC J3.11 usando el diámetro del buje. AISC J3.2 pide aprobación para las ranuras largas.
\item Cateto mínimo del filete para la tapa de """ + fm(T_W, 1) + r"""\,mm (AISC t.J2.4): a cotejar con el PDF de la norma.
\item Paso de la C sobre las grampas del riel: a comprobar con el CAD de la vía, que no las trae.
\end{itemize}
""")
porta = portada([(c[0], u) for c, u in zip(CH, U)], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/garra-puente/rev-0/calc.py', 'S-052 (medidas de la garra y de las piezas comerciales); S-T06 (rosca); I-G1 e I-G2 (sin aprobar); cateto mínimo del filete; paso sobre las grampas.')
vals = dict(titulo='Garra antivuelco del puente', subtitulo='Scrapper · chapa en C sobre la cabeza del riel A75',
            titulo_corto='Garra antivuelco del puente', rev='0', fecha='15 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-garra-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, COMB, NUDO, [(c[0][:14], round(u, 2)) for c, u in zip(CH, U)])
