"""Memoria de la garra antivuelco del puente contra el riel A75 (variante adoptada, D-TR43): una chapa de 1" cortada en C
que abraza la cabeza del riel y cuelga de una oreja al frente de la testera con un bulón M20 10.9 paralelo al riel.
Formato C (D-89). Tiro = reacción vertical negativa del apoyo en RISA V19_Roz con la punta apoyada (ISO 5049-1 §3.3.2, D-TR42).
Resistencias AISC 360-22 (D-98). Geometría y cuentas base: ../alternativas/calc.py. Unidades: N, mm, MPa. Uso: python3 calc.py"""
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
f_v, M_B = F / Ab, F * T; s_b = M_B / Sb
Z_W, L_W = 6.0, 100.0; E_W = 2 * T                                    # filetes verticales de la oreja y del suplemento; brazo del tiro al frente de la testera
AW = 2 * 0.707 * Z_W * L_W; SW = 2 * 0.707 * Z_W * L_W**2 / 6
f_w = math.hypot(F / AW, F * E_W / SW); RN_W = 0.75 * 0.60 * FEXX
CH = [('Labio de la C, flexión (AISC F11)', s_lab, 0.9 * FY, FY),
      ('Pierna de la C, tracción y flexión (AISC D2, F11 y H2)', s_pie, 0.9 * FY, FY),
      ('Puente de la C en el agujero, flexión (AISC F11)', s_pu, 0.9 * FY, FY),
      ('Bulón M20, corte simple (AISC J3.7)', f_v, 0.75 * FNV, FNV),
      ('Bulón M20, flexión (Interpretación I-G1)', s_b, 0.75 * FNT, FNT),
      ('Filetes de la oreja y del suplemento (AISC J2.4)', f_w, RN_W, 0.60 * FEXX)]
U = [d / c for _, d, c, _ in CH]; GOB = max(range(len(CH)), key=lambda i: U[i]); assert max(U) < 1
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
COMB = f"{POS[:-3]}, LC {LC}"
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + MPt(d) + " & " + MPt(cp, 0) + " & "
              + (("\\textbf{" + fm(U[i], 2) + "}") if i == GOB else fm(U[i], 2)) + " & " + fm(d / rn, 2) + " & \\okbox\\\\\n"
              for i, (n, d, cp, rn) in enumerate(CH))
FIG = (r"\begin{tikzpicture}[x=0.36mm,y=0.36mm,font=\scriptsize]\begin{scope}" + g('frente_A')() +
       rf"\draw[red,thick,-stealth] ({XT + 2},{g('Y_LIP') + 14}) -- ({XT + 2},{g('Y_LIP')}) node[pos=0,above] {{$F$}}; \draw[red,thick,-stealth] ({XT + 2},{g('Y_LIP') + 2}) -- ({XT + 14},{g('Y_LIP') + 2}) node[right] {{$H$}};"
       r"\end{scope}\begin{scope}[xshift=84mm]" + g('lado')(1) + r"\end{scope}\end{tikzpicture}")
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la garra antivuelco del puente. Impide que una rueda se levante del riel A75 cuando la punta del redler queda apoyada.

La garra es una chapa cortada en C que abraza la cabeza del riel. Cuelga de una oreja fijada al frente de la testera, con un bulón paralelo al riel. El bulón corre en un agujero alargado de la oreja: así la garra sigue el juego lateral de la rueda.

Fuera del alcance: la pared de la testera detrás de la oreja (Proveedor) y la fatiga, porque la garra no trabaja en servicio (C-2).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige las cargas: §3.3.2, punta apoyada con el peso completo (Decisión interna D-TR42); combinación tal como la reporta el Modelo estructural (Decisión interna D-TR31)\\
AISC 360-22 & Resistencia: D2 (tracción), F11 (flexión de chapas), H2 (suma de tensiones), J3.7 y tabla J3.2 (bulón), J2.4 (filete) (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24, chapa de 1″ ($16<e\le40$)\\
DIN 536-1 & Medidas del riel A75\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Tiro de la garra: la reacción vertical negativa del apoyo en el Modelo estructural, en una sola combinación.
\item C-2. El apoyo solo se levanta en las combinaciones """ + " y ".join(N_LEV) + r""" (vuelco con la punta apoyada). En las demás queda comprimido: la garra no trabaja en servicio y no se verifica a fatiga.
\item C-3. Todo el tiro se asigna a un solo labio y a su punta (lado seguro).
\item C-4. La cara inferior de la cabeza del riel es inclinada. El labio recibe además un empuje horizontal que lo abre, igual al tiro por la pendiente de esa cara. No se cuenta el rozamiento.
\item C-5. Flexión de chapas con el módulo elástico (lado seguro respecto de AISC F11).
\item C-6. Filetes: tensiones elásticas de corte y de flexión compuestas, sin el aumento por dirección.
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + FIG + r"""\\[2pt]{\footnotesize Vista de frente y corte por el eje del riel (mm). Geometría esquemática (Supuesto S-052). Enganche del labio bajo la cabeza: """ + fm(K / 2 - XT - JG, 0) + r""" a """ + fm(K / 2 - XT + JG, 0) + r"""\,mm. Luz mínima del labio al alma: """ + fm(XT - B3 / 2 - JG, 0) + r"""\,mm.}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$F$ & Tiro de la garra & """ + fm(F / 1e3, 2) + r"""\,kN & Modelo estructural\\
$H$ & Empuje que abre el labio (C-4) & """ + fm(H / 1e3, 2) + r"""\,kN & Cálculo\\
$k,\ b_3$ & A75: ancho de la cabeza y del alma & """ + fm(K, 0) + " / " + fm(B3, 0) + r"""\,mm & Norma (DIN 536-1), Supuesto S-052\\
$h_3,\ h_2$ & A75: altura de la cara inferior de la cabeza, en el borde y en el alma & """ + fm(H3, 0) + " / " + fm(H2, 1) + r"""\,mm & Norma (DIN 536-1), Supuesto S-052\\
$t$ & Espesor de la C, la oreja y el suplemento (1″) & """ + fm(T, 1) + r"""\,mm & Supuesto S-052\\
$a,\ h_l$ & Labio: vuelo y alto & """ + fm(A, 0) + " / " + fm(HL, 0) + r"""\,mm & Supuesto S-052\\
$b_s$ & Ancho de la pierna & """ + fm(BS, 0) + r"""\,mm & Supuesto S-052\\
$z_s$ & Altura del labio al arranque de la pierna & """ + fm(ZS, 0) + r"""\,mm & Supuesto S-052\\
$h_b$ & Alto del puente de la C & """ + fm(HB, 0) + r"""\,mm & Supuesto S-052\\
$x_t$ & Distancia de la punta del labio al eje del riel & """ + fm(XT, 0) + r"""\,mm & Supuesto S-052\\
$d,\ d_h$ & Bulón M20 10.9 y su agujero & """ + fm(D, 0) + " / " + fm(DH, 0) + r"""\,mm & Supuesto S-052; AISC t.J3.3M\\
$z,\ l_w,\ e_w$ & Filetes: cateto, largo y brazo del tiro al frente de la testera & """ + fm(Z_W, 0) + " / " + fm(L_W, 0) + " / " + fm(E_W, 1) + r"""\,mm & Supuesto S-052\\
$F_y$ & F-24, $16<e\le40$ & """ + fm(FY, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$F_{nt},\ F_{nv}$ & Bulón Group 150: tracción y corte nominales & """ + fm(FNT, 0) + " / " + fm(FNV, 0) + r"""\,MPa & Norma (AISC t.J3.2); Decisión interna D-93\\
$F_{EXX}$ & Metal de aporte clase 70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\phi$ & Factor de resistencia: chapas 0,90; bulón y filete 0,75 & --- & Norma (AISC)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
Todas con la combinación """ + COMB + r""", apoyo """ + NUDO + r""".
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r r c@{}}\toprule
Verificación & Demanda & Capacidad & DCR & Uso sin $\phi$ & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}

\section{Demanda}
"""]
tx.append(paso('Tiro de la garra', al(r"F=|R_Y|=\boxed{" + kN(F) + "}"), f"Modelo estructural RISA V19\\_Roz: {COMB}, apoyo {NUDO}",
               'Única reacción vertical negativa de los cuatro apoyos en las siete posiciones del carro (C-1).'))
tx.append(paso('Empuje que abre el labio', al(r"H=F\,\frac{h_2-h_3}{(k-b_3)/2}", "H=" + fm(F, 0) + r"\cdot\frac{" + fm(H2, 1) + "-" + fm(H3, 0) + "}{(" + fm(K, 0) + "-" + fm(B3, 0) + r")/2}=\boxed{" + kN(H) + "}"),
               'Criterio C-4', 'La cara inclinada de la cabeza empuja el labio hacia afuera.'))
tx.append(r"\section{Verificaciones}" + "\n")
hd = lambda i: chequeo(CH[i][0], COMB, MPt(CH[i][1]), MPt(CH[i][2], 0), U[i])
tx.append(hd(0)); tx.append(paso('Flexión del labio', al(r"\sigma_l=\frac{6\,(F\,a+H\,h_l/2)}{t\,h_l^{\,2}}", r"\sigma_l=\frac{6\,(" + fm(F, 0) + r"\cdot" + fm(A, 0) + "+" + fm(H, 0) + r"\cdot" + fm(HL / 2, 0) + ")}{" + fm(T, 1) + r"\cdot" + fm(HL, 0) + r"^2}=\boxed{" + MPa(s_lab) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11; C-3, C-5', 'El labio es un voladizo desde la cara de la pierna.'))
tx.append(hd(1)); tx.append(paso('Tracción y flexión de la pierna', al(r"M_s=F\,(a+b_s/2)+H\,z_s\qquad\sigma_s=\frac{F}{b_s\,t}+\frac{6\,M_s}{t\,b_s^{\,2}}", r"M_s=" + fm(F, 0) + r"\cdot" + fm(A + BS / 2, 0) + "+" + fm(H, 0) + r"\cdot" + fm(ZS, 0) + "=" + fm(M_P / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_s=\boxed{" + MPa(s_pie) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 D2, F11 y H2 (H2-1); C-5', 'Sección en el arranque de la pierna, bajo el puente. Tracción y flexión tienen la misma tensión disponible.'))
tx.append(hd(2)); tx.append(paso('Flexión del puente en el agujero', al(r"M_0=F\,x_t+H\,(z_s+h_b/2)\qquad S_n=\frac{t\,(h_b^{\,3}-d_h^{\,3})}{6\,h_b}", r"M_0=" + fm(M0 / 1e3, 0) + r"\,\mathrm{N\,m}\qquad S_n=" + fm(S_net, 0) + r"\,\mathrm{mm^3}", r"\sigma_p=\frac{M_0}{S_n}=\boxed{" + MPa(s_pu) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11; C-3, C-5', 'Momento del tiro de un solo labio respecto del bulón, sobre la sección neta.'))
tx.append(hd(3)); tx.append(paso('Corte del bulón', al(r"f_v=\frac{F}{\pi d^2/4}", r"f_v=\frac{" + fm(F, 0) + "}{" + fm(Ab, 0) + r"}=\boxed{" + MPa(f_v) + r"}\le\phi F_{nv}=" + MPa(0.75 * FNV, 0)),
               'AISC 360-22 J3.7 (J3-1), t.J3.2, rosca en el plano de corte', 'Un plano de corte, entre la oreja y la C.'))
tx.append(hd(4)); tx.append(paso('Flexión del bulón', al(r"M_b=F\,t\qquad\sigma_b=\frac{32\,M_b}{\pi\,d^3}", r"M_b=" + fm(F, 0) + r"\cdot" + fm(T, 1) + "=" + fm(M_B / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_b=\boxed{" + MPa(s_b) + r"}\le\phi F_{nt}=" + MPa(0.75 * FNT, 0)),
               'Interpretación I-G1; AISC 360-22 t.J3.2', 'El tiro pasa de la C a la oreja con un brazo igual a la distancia entre sus planos medios.'))
tx.append(hd(5)); tx.append(paso('Filetes de la oreja y del suplemento', al(r"f=\sqrt{\left(\frac{F}{2\cdot0{,}707\,z\,l_w}\right)^2+\left(\frac{6\,F\,e_w}{2\cdot0{,}707\,z\,l_w^{\,2}}\right)^2}", r"f=\sqrt{" + fm(F / AW, 1) + "^2+" + fm(F * E_W / SW, 1) + r"^2}=\boxed{" + MPa(f_w) + r"}\le\phi\,0{,}60\,F_{EXX}=" + MPa(RN_W, 0)),
               'AISC 360-22 J2.4 (J2-4); C-6', 'Dos filetes verticales por pieza. Se verifica la unión del suplemento a la testera, que tiene el brazo mayor.'))
tx.append(r"""\section{Detalle y piezas}
\begin{itemize}\itemsep0pt
\item Cuatro garras, una en cada extremo de testera.
\item C: chapa de 1″ F-24 de 140 $\times$ 133\,mm, cortada en una pieza, con un agujero de 22\,mm.
\item Oreja: chapa de 1″ de 110\,mm de ancho con un agujero alargado de 22 $\times$ 50\,mm, horizontal.
\item Suplemento: chapa de 1″ entre la testera y la oreja, por encima del bulón. Deja lugar para la cabeza del bulón.
\item Bulón M20 10.9 con arandelas y dos tuercas, sin apretar contra las chapas: la C tiene que poder correrse.
\item La C se enhebra por la punta del riel: su boca mide """ + fm(2 * XT, 0) + r"""\,mm y la cabeza del riel """ + fm(K, 0) + r"""\,mm.
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-052 (Supuesto): geometría de la garra, de la oreja y del frente de la testera, esquemáticas. Faltan el plano del extremo de la testera (Proveedor) y el cotejo de las medidas del A75 con la DIN 536-1.
\item I-G1 (Interpretación, sin aprobar): la AISC no trae la flexión de un bulón. Se limita su tensión elástica de flexión a la tensión nominal de tracción de la tabla J3.2 con $\phi=0{,}75$.
\item Aplastamiento y desgarro en el agujero alargado de la oreja (AISC J3.11a(2)): sin verificar; las ecuaciones no son legibles en la copia disponible de la norma. Referencia: la presión del bulón sobre la chapa es """ + fm(F / (D * T), 0) + r"""\,MPa.
\item Rosca del bulón al barrido y longitud de caña: a definir con el largo comercial del bulón.
\item Cateto mínimo del filete según el espesor de la pared de la testera (AISC t.J2.4) y esa pared: sin verificar (Proveedor).
\item Paso de la C sobre las grampas del riel y los topes de fin de vía: a comprobar con el CAD de la vía.
\end{itemize}
""")
porta = portada([(c[0], u) for c, u in zip(CH, U)], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/garra-puente/rev-0/calc.py', 'S-052 (geometría esquemática; medidas del A75 a cotejar); I-G1 (flexión del bulón, sin aprobar); aplastamiento del agujero alargado sin verificar.')
vals = dict(titulo='Garra antivuelco del puente', subtitulo='Scrapper · chapa en C sobre la cabeza del riel A75',
            titulo_corto='Garra antivuelco del puente', rev='0', fecha='15 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-garra-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, COMB, NUDO, [(c[0][:18], round(u, 2)) for c, u in zip(CH, U)])
