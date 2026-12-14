"""Memoria tope de fin de vía del puente, Rev. 0 (11 dic 2026): tope abulonado a fricción sobre el patín del riel A75, sin agujerear el riel.
Rige ISO 5049-1:1994 (§3.3.4, §5.3, §6.1, §6.3, tablas 4, 10, 12, 13, 14, 15 y 16, leídas el 11/12).
Control lado a lado: CIRSOC 301-2018 J.3.1, J.3.8, J.3.9 y J.2 (leídos el 11/12). Comparación final: Shigley §9-4 (soldaduras a flexión, tabla 9-2).
Cargas: reacciones verticales Y de RISA V19_V2 (contrapeso 35 kN) de la memoria de motores Rev. 1 (reacciones_xyz_v19.json), divididas por ν.
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, shutil, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build

# ---------------- cargas: rueda de cada riel, sin ν (casos I, II y servicio)
RX = json.load(open(HERE.parents[1] / 'motores-traslacion-puente/rev-1/reacciones_xyz_v19.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.0
RIEL = {'x+ (N1, N393)': ('N1', 'N393'), 'x− (N2, N392)': ('N2', 'N392')}
LCS = list(range(8, 54)) + [94, 95, 96]          # casos I y II y servicio: estados en que el puente puede llegar al tope andando
P = None
for pos, Rp in RX.items():
    for lc in LCS:
        rr = Rp[str(lc)]
        for riel, (a, b) in RIEL.items():
            p = (rr[a][1] + rr[b][1]) / NU(lc)
            if P is None or p > P['P']:
                P = dict(P=p, pos=pos, lc=lc, riel=riel, a=rr[a][1] / NU(lc), b=rr[b][1] / NU(lc))
MU_BLOQ = 0.25                                    # ISO 5049-1 §3.3.4
F = MU_BLOQ * P['P'] * 1e3                        # N, fuerza del tope (por riel), sin ν
NU_III, NUT_III = 1.2, 1.1                        # ISO §5.3 (caso III) y tabla 13 (deslizamiento caso III)
# límite del motor a par nominal (memoria de motores Rev. 1): 2 motores por riel
M_N, I_TOT, R_RUEDA = 36.83, 30 * 58 / 38, 125.0
F_MOT_N = 2 * M_N * 1e3 * I_TOT / R_RUEDA        # N, con η = 1 (lado seguro)

# ---------------- geometría propuesta [mm]  (todo en diseño: propuesta de esta memoria)
T_BASE, T_BAR, T_CAL, T_POST, T_TACO = 31.75, 31.75, 12.7, 31.75, 31.75   # 1¼″ y ½″
L_BASE, B_BASE = 400.0, 420.0          # placa base: largo (sobre el riel) × ancho
H_RIEL = 85.0                          # A75: h1 (DIN 536-1 tabla 1)
B_PATIN = 200.0                        # A75: b1
Z_PIE, Z_BUL, Z_CAL = 90.0, 112.0, 135.0  # contacto barra–patín, bulón y calce, desde el eje del riel
X_BUL = (40.0, 360.0)                  # bulones de cada lado, desde el borde delantero de la placa base
L_POST, H_POST = 250.0, H_RIEL + 140.0 # poste: base sobre la placa y altura sobre la placa base
Z_POST = 170.0                         # eje del poste desde el eje del riel (cara de la testera: ±156)
Y_C = H_RIEL + 90.0                    # altura de la resultante en el taco sobre la placa base (taco de +40 a +140 sobre el hongo)
H_TACO, B_TACO = 100.0, 100.0
Z_PARED = 156.0                        # cara exterior de las paredes de la testera (STEP 10.03)
A_FIL = 8.0                            # lado del filete poste–placa base y taco–poste
N_BUL, FP, AS, RP_B = 4, 155e3, 245.0, 900.0   # M20 10.9: ISO tabla 14 (F = 155 kN, As = 245 mm², 610 N·m)
MU = 0.30                              # ISO tabla 12, superficies simplemente preparadas
N_SUP = 2                              # cara superior e inferior del patín
RP_PL = 235.0                          # F-24 (IRAM-IAS U 500-503), placas ≤ 40 mm
W_FIL_III = dict(corte=141.0, trac=141.0, comp=163.0)   # ISO tabla 10, Fe 360, caso III, filete

# ---------------- 1) apriete efectivo sobre el patín (barra de mordaza apoyada en el patín y en el calce)
a_, c_ = Z_BUL - Z_PIE, Z_CAL - Z_BUL
K_PIE = c_ / (a_ + c_)                 # fracción de la fuerza del bulón que aprieta el patín
# ---------------- 2) momento del poste: lo toman los bulones traseros (tracción) y el apoyo delantero de la placa base contra el patín
M_T = F * Y_C                          # N·mm, todo el tope
BRAZO = X_BUL[1] - X_BUL[0]            # de los bulones traseros al apoyo delantero (fila delantera)
dN_TRAS = M_T / BRAZO / 2              # N por bulón trasero (2 bulones traseros)
# ---------------- 3) deslizamiento ISO §6.3.1 y §6.3.2: Ta = (F − N)·μ·n / νT, por bulón
LG = T_BAR + T_CAL + T_BASE            # largo apretado
NA_T16 = {64: 67.0, 70: 69.0, 76: 71.2}   # ISO tabla 16, M20, caso III [kN]
NA = NA_T16[min(NA_T16, key=lambda k: abs(k - LG))] * 1e3
TA = [K_PIE * (FP - (dN_TRAS if i >= 2 else 0)) * MU * N_SUP / NUT_III for i in range(N_BUL)]
U_DESL = F / sum(TA)
U_NA = dN_TRAS / NA
# ---------------- 4) barra de mordaza: flexión por el apriete (estado permanente de montaje), caso I lado seguro
B_EF = 37.0 + 2 * T_BAR                # ancho que colabora por bulón: arandela Ø37 + 45° a cada lado
M_BAR = FP * a_ * c_ / (a_ + c_)       # viga apoyada en patín y calce con la carga del bulón
SIG_BAR = M_BAR / (B_EF * T_BAR ** 2 / 6)
U_BAR = SIG_BAR / (RP_PL / 1.5)
# ---------------- 5) poste: flexión y corte en la base (cada poste toma F/2)
V_P = F / 2; M_P = V_P * Y_C
SIG_P = M_P / (T_POST * L_POST ** 2 / 6); TAU_P = 1.5 * V_P / (T_POST * L_POST)
SIG_CP = math.sqrt(SIG_P ** 2 + 3 * TAU_P ** 2)     # ISO §5.3, combinación
U_POST = SIG_CP / (RP_PL / NU_III)
# ---------------- 6) filetes poste–placa base (2 filetes de L_POST): ISO §6.1 y tabla 10
a_g = A_FIL / math.sqrt(2)             # garganta
SIG_W = M_P / (2 * a_g * L_POST ** 2 / 6)           # normal a la garganta por flexión (línea de soldadura con espesor a)
TAU_W = V_P / (2 * a_g * L_POST)                    # corte paralelo
SA = RP_PL / NU_III
SIG_WCP = math.sqrt((SIG_W * SA / W_FIL_III['trac']) ** 2 + 2 * (TAU_W * SA / W_FIL_III['corte']) ** 2)
U_W = SIG_WCP / SA
# Shigley §9-4, tabla 9-2 caso 2 (dos líneas paralelas de largo d): A = 1,414 h d; Iu = d³/6; I = 0,707 h Iu
A_SH = 1.414 * A_FIL * L_POST; I_SH = 0.707 * A_FIL * L_POST ** 3 / 6
TAU_SH = math.hypot(V_P / A_SH, M_P * (L_POST / 2) / I_SH)
U_SH = TAU_SH / W_FIL_III['corte']
# ---------------- 7) taco contra la chapa frontal de la testera (contacto); el taco carga sobre la pared
B_CONT = Z_PARED - (Z_POST - B_TACO / 2)            # ancho del taco que queda sobre la chapa frontal
SIG_CONT = V_P / (B_CONT * H_TACO)
T_PARED_REQ = V_P / (H_TACO * SA)                  # espesor de pared que haría falta para tomar F/2 en compresión directa
# ---------------- 8) control CIRSOC 301 (cargas × ν del caso III contra φ·Rn)
DU, TB_C, PHI_D = 1.13, 178e3, 1.0                  # J.3.8 y tabla J.3.1 (M20 ISO 10.9)
FU = F * NU_III
KSC_TRAS = 1 - dN_TRAS * NU_III / (DU * TB_C * 2)   # J.3.5 con los 2 bulones traseros
RSTR = [PHI_D * DU * MU * 1.0 * TB_C * N_SUP * K_PIE * (KSC_TRAS if i >= 2 else 1) for i in range(N_BUL)]
U_CIR_DESL = FU / sum(RSTR)
RSTR_155 = [r * 155 / 178 for r in RSTR]            # con el apriete real del proyecto (155 kN, ISO)
U_CIR_DESL_155 = FU / sum(RSTR_155)
FEXX = 480.0                                        # electrodo E70 (SUPUESTO S3)
PHI_W = 0.75
q_u = NU_III * math.hypot(V_P / (2 * L_POST), M_P / (2 * L_POST ** 2 / 6))   # N/mm por filete (resultante)
U_CIR_W = q_u / (PHI_W * 0.6 * FEXX * a_g)
assert 150 < P['P'] < 200 and 0.4 < K_PIE < 0.6 and U_DESL < 1 and U_W < 1 and U_POST < 1 and U_BAR < 1

# ---------------- memoria
(HERE / 'marca').mkdir(exist_ok=True)
shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
UMAX = max(U_DESL, U_NA, U_BAR, U_POST, U_W)
P_ = dict(titulo='Tope de fin de vía del puente', subtitulo='Tope abulonado a fricción sobre el patín del riel A75 — ISO 5049-1 con cargas RISA V19\\_V2',
          titulo_corto='Tope de fin de vía del puente', rev='0', fecha='11 de diciembre de 2026', norma_base='ISO 5049-1:1994 §3.3.4, §5.3, §6.1 y §6.3',
          normas_compl='CIRSOC 301-2018 J.2, J.3.8 y J.3.9 (control); Shigley 9.ª ed. §9-4 (comparación); DIN 536-1 (riel A75)',
          origen_cargas='RISA V19\\_V2 (contrapeso 35\\,kN): reacciones verticales de las ruedas de cada riel, divididas por $\\nu$',
          origen_geometria='Propuesta de esta memoria (el tope está en diseño); testera del STEP 10.03 (7 dic); riel A75 de DIN 536-1',
          scripts='\\texttt{calc.py}',
          objeto=('Proponer y verificar el tope de fin de vía del puente: lo que detiene la testera si el puente llega al extremo del riel con los motores andando. '
                  'Se busca una pieza simple, que se monte y se mueva en cada mudanza sin agujerear el riel ni tocar la testera, que está en producción.'),
          fuera_alcance='final de carrera eléctrico y lógica del variador (control, de terceros); garra antivuelco; vía y durmientes (memoria propia).',
          recomendacion=(f"Tope de chapas de 1¼″ y ½″ (F-24) apretado al patín del A75 con 4 bulones M20 10.9 pretensados a 155\\,kN, sin agujerear el riel, con dos tacos que apoyan en la chapa frontal de la testera frente a sus paredes. "
                         f"Fuerza de diseño {fm(F/1e3,1)}\\,kN por riel (ruedas bloqueadas, $\\mu=0{{,}}25$). Uso máximo {pct(UMAX)}: verifica en todos los modos con amplio margen. "
                         "Falta que el proveedor de la testera confirme el espesor de la pared frontal y que la vía deje un tramo libre bajo el riel para la placa base (S1, S2)."))
B = {}
B['CASOS'] = [fila('Deslizamiento del tope sobre el patín', 'ISO §6.3.1: $T\\le\\sum T_a$'), fila('Tracción adicional en bulones', 'ISO §6.3.2, tabla 16'),
              fila('Barra de mordaza, poste y filetes', 'ISO §5.3 y §6.1, tabla 10'), fila('Contacto con la testera', 'Presión y pared')]
B['RESUMEN_PORTADA'] = [fila('Deslizamiento (ISO §6.3)', pct(U_DESL), estado(U_DESL)), fila('Poste (ISO §5.3)', pct(U_POST), estado(U_POST)),
                        fila('Filetes poste–base (ISO §6.1)', pct(U_W), estado(U_W)), fila('Barra de mordaza (apriete)', pct(U_BAR), estado(U_BAR))]
B['REVISIONES'] = [fila('0', P_['fecha'], 'Primera emisión: propuesta de tope sobre el patín, con RISA V19\\_V2.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.3.4 (bloqueo, $\\mu=0{,}25$); §3.3.7 (sin paragolpes bajo 0,5\\,m/s); tabla 4 (caso III); §5.3 ($\\sigma_a=R_{p0,2}/\\nu$); §6.1 y tabla 10 (soldaduras); §6.3, tablas 12 a 16 (bulones a fricción)', 'Leída el 11/12 (Drive, .md Docling)'),
                     fila('CIRSOC 301-2018', 'J.3.1 (tabla J.3.1), J.3.8 (ec. J.3.4), J.3.9 (ec. J.3.5), J.2 (tabla J.2.5, filete)', 'Leído el 11/12; control lado a lado'),
                     fila('Shigley, 9.ª ed. (esp.)', '§9-4, tabla 9-2 caso 2', 'Leído el 11/12; comparación'),
                     fila('DIN 536-1:1991', 'Tabla 1, A75: $h_1=85$, $b_1=200$', 'Leída el 9/12')]
B['INTERPRETACIONES'] = ['\\item I-1: la llegada al tope con los motores andando se trata como el bloqueo de ISO §3.3.4 (carga especial, caso III): la fuerza máxima que el puente puede hacer contra el tope es la de adherencia de las ruedas motrices, $\\mu=0{,}25$ por la carga de las ruedas del riel. Por §3.3.7 no hay efecto de paragolpes (0,42\\,m/s < 0,5\\,m/s). — Estado: \\conf.',
                         '\\item I-2: la carga de rueda para el tope es la mayor del riel en los casos I, II y servicio, sin $\\nu$ (estados en que el puente anda). — Estado: \\conf.',
                         '\\item I-3: en ISO §6.1 la comparación se arma con las tensiones del filete escaladas por $\\sigma_a/\\sigma_{w}$ de tabla 10, también la de corte (lado seguro). — Estado: \\conf.']
B['TABLA_DATOS'] = [fila('Carga de las ruedas del riel', f"{fm(P['P'],1)}\\,kN sin $\\nu$", f"RISA V19\\_V2, {P['pos'].replace('_',' ')}, LC {P['lc']}, riel {P['riel']}"),
                    fila('Coeficiente de bloqueo', '$\\mu=0{,}25$', 'ISO §3.3.4'),
                    fila('Bulones', 'M20 10.9, $F=155$\\,kN, 610\\,N·m', 'ISO tabla 14'),
                    fila('Rozamiento', '$\\mu=0{,}30$, 2 caras', 'ISO tabla 12'),
                    fila('Chapas', 'F-24, $R_{p0,2}=235\\MPa$', 'IRAM-IAS U 500-503'),
                    fila('Riel A75', '$h_1=85$, $b_1=200\\mm$', 'DIN 536-1 tabla 1'),
                    fila('Testera', 'chapa frontal 15,9; paredes en $\\pm156$; fondo a 20\\,mm sobre el hongo', 'STEP 10.03 (medido 9/12)')]
body = r"""
% =====================================================================
\section{Por qué este tope}
% =====================================================================
\begin{enumerate}
\item \textbf{No puede tocar la rueda.} El fondo del cajón de la testera queda a 20\,mm sobre el hongo del riel y la chapa frontal está 219\,mm delante del eje de la rueda (STEP 10.03). Un taco sobre el hongo que frene la rueda tendría que medir más de 20\,mm de alto y chocaría antes con el cajón. Por eso el tope apoya en la chapa frontal de la testera.
\item \textbf{Apoya frente a las paredes.} La chapa frontal tiene 15,9\,mm y está soldada a las paredes del cajón en $z=\pm156$. Los dos tacos del tope apoyan sobre esa línea, así la fuerza entra directo a las paredes y la chapa no trabaja a flexión.
\item \textbf{No agujerea el riel.} El A75 es acero de 690 a 880\,MPa y el taller no agujerea macizos. El tope se aprieta al patín con dos barras de mordaza y 4 bulones que pasan por fuera del patín. Se desarma y se mueve en cada mudanza.
\item \textbf{No carga la vía.} Las ruedas empujan el riel hacia atrás con la misma fuerza con que el tope empuja el riel hacia adelante: el par queda dentro del riel y no pasa a los durmientes.
\end{enumerate}

\begin{figure}[H]\centering
\begin{tikzpicture}[scale=0.016]
% corte transversal por el riel: placa base, patín, barras, calces, bulones
\fill[pattern=north east lines] (-210,0) rectangle (210,31.75);
\draw[thick] (-210,0) rectangle (210,31.75);
% riel A75
\draw[thick] (-100,31.75) -- (100,31.75) -- (100,42.75) -- (22.5,60) -- (22.5,77) -- (37.5,85) -- (37.5,116.75) -- (-37.5,116.75) -- (-37.5,85) -- (-22.5,77) -- (-22.5,60) -- (-100,42.75) -- cycle;
% barras y calces
\foreach \s in {-1,1}{
  \draw[thick] (\s*80,44.45) rectangle (\s*140,76.2);
  \draw[thick] (\s*125,31.75) rectangle (\s*145,44.45);
  \draw[dashdotted] (\s*112,-20) -- (\s*112,96);
  \draw[thick] (\s*157,31.75) rectangle (\s*183,256.75);
}
\draw[<->] (-100,-40) -- (100,-40) node[midway,below]{\scriptsize $b_1=200$};
\draw[<->] (112,-70) -- (-112,-70) node[midway,below]{\scriptsize bulones a 224};
\draw[<->] (-210,-100) -- (210,-100) node[midway,below]{\scriptsize placa base 420 × 1¼″};
\draw[<->] (240,31.75) -- (240,116.75) node[midway,right]{\scriptsize $h_1=85$};
\draw[<->] (240,116.75) -- (240,256.75) node[midway,right]{\scriptsize 140 (taco hasta +140)};
\draw[<->] (157,290) -- (183,290) node[midway,above]{\scriptsize poste 1¼″ en $z=\pm170$};
\end{tikzpicture}
\caption{Corte transversal del tope por la fila de bulones [mm]; los postes están en la parte delantera de la placa base y se dibujan proyectados. Barras de mordaza 60 × 1¼″ sobre el borde del patín; calces de ½″ por fuera del bulón; postes de 1¼″ en $z=\pm170$ que llevan los tacos de contacto. Riel esquemático (DIN 536-1).}
\end{figure}

% =====================================================================
\section{Fuerza de diseño}
% =====================================================================
ISO 5049-1 §3.3.4: con ruedas bloqueadas, el rozamiento entre ruedas motrices y riel se toma $\mu=0{,}25$, si los motores tienen potencia para hacerlo. Las 4 ruedas del puente son motrices (4 motorreductores). La mayor carga de las dos ruedas de un riel, sin $\nu$, en los casos I, II y servicio de RISA V19\_V2 es
\[
P_{riel}=""" + fm(P['a'], 1) + r"""+""" + fm(P['b'], 1) + r"""=\resultado{""" + fm(P['P'], 1) + r"""\,\text{kN}}\quad(\text{""" + P['pos'].replace('_', ' ') + r""", LC """ + str(P['lc']) + r""", riel """ + P['riel'] + r""")}
\]
\[
F=\mu\,P_{riel}=0{,}25\cdot""" + fm(P['P'], 1) + r"""=\resultado{""" + fm(F / 1e3, 1) + r"""\,\text{kN por riel}}
\]
Con el par nominal de los motores (memoria de motores Rev.~1) dos motores empujan a lo sumo $2\,M_N\,i/r=""" + fm(F_MOT_N / 1e3, 1) + r"""$\,kN con $\eta=1$; el par de arranque del motor y el límite de corriente del variador no están en el registro, así que se toma la adherencia, que es el techo físico (lado seguro). La fuerza es carga especial: caso III, $\nu=1{,}2$ en el acero (§5.3) y seguridad al deslizamiento $\nu_T=1{,}1$ (tabla 13).

% =====================================================================
\section{Factores en juego}
% =====================================================================
\begin{table}[H]\centering\small\caption{Factores de la verificación del tope.}
\begin{tabular}{@{}p{3cm}p{2cm}p{6cm}p{2.4cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra?\\\midrule
$\nu$ de RISA & I 1,5; II 1,33 & Lo traen las combinaciones; se quita para obtener la carga de rueda real & No (se divide)\\
$\mu$ de bloqueo & 0,25 & ISO §3.3.4: techo de la fuerza que hacen las ruedas & Sí\\
$\nu_{III}$ & 1,2 & ISO §5.3: $\sigma_a=R_{p0,2}/1{,}2$ en chapas y filetes; tabla 10 ya lo trae & Sí\\
$\nu_T$ & 1,1 & ISO tabla 13, deslizamiento en caso III & Sí\\
$\mu$ de rozamiento & 0,30 & ISO tabla 12, superficies cepilladas & Sí\\
$\phi$, $D_u$ & 1,0; 1,13 & CIRSOC J.3.8 (solo control) & Control\\\bottomrule
\end{tabular}\end{table}

% =====================================================================
\section{Deslizamiento del tope sobre el patín}
% =====================================================================
Cada barra de mordaza apoya en el borde del patín ($z=""" + fm(Z_PIE, 0) + r"""$) y en el calce ($z=""" + fm(Z_CAL, 0) + r"""$), con el bulón en $z=""" + fm(Z_BUL, 0) + r"""$. La parte de la fuerza del bulón que aprieta el patín es
\[
k=\frac{c}{a+c}=\frac{""" + fm(c_, 0) + r"""}{""" + fm(a_, 0) + r"""+""" + fm(c_, 0) + r"""}=""" + fm(K_PIE, 3) + r"""
\]
El patín queda apretado entre la barra (arriba) y la placa base (abajo): 2 caras de rozamiento por bulón. El momento del poste, $M=F\,y=""" + fm(F / 1e3, 1) + r"""\cdot""" + fm(Y_C, 0) + r"""=""" + fm(M_T / 1e6, 2) + r"""$\,kN·m, lo toman los 2 bulones traseros a tracción con el apoyo delantero de la placa base contra el patín, con brazo """ + fm(BRAZO, 0) + r"""\,mm: $\Delta N=""" + fm(dN_TRAS / 1e3, 2) + r"""$\,kN por bulón trasero. ISO §6.3.2: $T_a=(F-N)\,\mu\,n/\nu_T$.
\[
\sum T_a=k\,\mu\,n\,\frac{4F-2\Delta N}{\nu_T}=""" + fm(K_PIE, 3) + r"""\cdot0{,}30\cdot2\cdot\frac{4\cdot155-2\cdot""" + fm(dN_TRAS / 1e3, 2) + r"""}{1{,}1}=""" + fm(sum(TA) / 1e3, 1) + r"""\,\text{kN}\ \ge\ F=""" + fm(F / 1e3, 1) + r"""\,\text{kN}\quad(\resultado{""" + pct(U_DESL) + r"""})\quad""" + estado(U_DESL) + r"""
\]
Tracción adicional admisible (ISO tabla 16, M20, $l_g\approx""" + fm(LG, 0) + r"""$\,mm, caso III): $N_a=""" + fm(NA / 1e3, 1) + r"""$\,kN $\ge\Delta N=""" + fm(dN_TRAS / 1e3, 2) + r"""$\,kN (""" + pct(U_NA) + r""") """ + estado(U_NA) + r""".

% =====================================================================
\section{Barra de mordaza, poste y filetes}
% =====================================================================
\textbf{Barra de mordaza (apriete del bulón).} Viga apoyada en patín y calce, carga $F_p=155$\,kN en el bulón, ancho que colabora $37+2\cdot""" + fm(T_BAR, 2) + r"""=""" + fm(B_EF, 0) + r"""$\,mm. Es un estado permanente de montaje: se compara con $\sigma_a$ del caso I (lado seguro).
\[
\sigma=\frac{F_p\,a\,c/(a+c)}{b\,t^2/6}=\frac{155\,000\cdot""" + fm(a_ * c_ / (a_ + c_), 2) + r"""}{""" + fm(B_EF, 0) + r"""\cdot""" + fm(T_BAR, 2) + r"""^2/6}=""" + fm(SIG_BAR, 0) + r"""\MPa\ \le\ 235/1{,}5=156{,}7\MPa\quad(\resultado{""" + pct(U_BAR) + r"""})\quad""" + estado(U_BAR) + r"""
\]
\textbf{Poste (cada uno toma $F/2$).} Chapa de 1¼″ de """ + fm(L_POST, 0) + r"""\,mm de base: $M=""" + fm(V_P / 1e3, 2) + r"""\cdot""" + fm(Y_C, 0) + r"""=""" + fm(M_P / 1e6, 2) + r"""$\,kN·m.
\[
\sigma=\frac{M}{t\,L^2/6}=""" + fm(SIG_P, 1) + r"""\MPa;\quad\tau=1{,}5\frac{V}{t\,L}=""" + fm(TAU_P, 1) + r"""\MPa;\quad\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}=""" + fm(SIG_CP, 1) + r"""\ \le\ 235/1{,}2=195{,}8\MPa\quad(\resultado{""" + pct(U_POST) + r"""})
\]
\textbf{Filetes poste–placa base.} Dos filetes de """ + fm(A_FIL, 0) + r"""\,mm de lado ($a=""" + fm(a_g, 2) + r"""$) a lo largo de la base del poste. ISO §6.1 con tabla 10 (Fe 360, caso III, filete: 141\,MPa):
\[
\sigma_\perp=\frac{M}{2\,a\,L^2/6}=""" + fm(SIG_W, 1) + r"""\MPa;\ \ \tau_\parallel=\frac{V}{2\,a\,L}=""" + fm(TAU_W, 1) + r"""\MPa;\ \ \sigma_{wcp}=""" + fm(SIG_WCP, 1) + r"""\ \le\ \sigma_a=195{,}8\MPa\quad(\resultado{""" + pct(U_W) + r"""})\quad""" + estado(U_W) + r"""
\]
Shigley §9-4 (tabla 9-2, caso 2: $A=1{,}414\,h\,d$, $I=0{,}707\,h\,d^3/6$): $\tau=\sqrt{\tau'^2+\tau''^2}=""" + fm(TAU_SH, 1) + r"""\MPa$, """ + pct(U_SH) + r""" del corte admisible de tabla 10. Coincide en orden con ISO.

% =====================================================================
\section{Contacto con la testera}
% =====================================================================
Cada taco ($100\times100$) cae con """ + fm(B_CONT, 0) + r"""\,mm sobre la chapa frontal, frente a la pared. Presión: $\sigma=""" + fm(V_P / 1e3, 2) + r"""\,\text{kN}/(""" + fm(B_CONT, 0) + r"""\cdot100)=""" + fm(SIG_CONT, 1) + r"""\MPa$. Para que la pared tome $F/2$ en compresión directa en 100\,mm de alto alcanza un espesor de """ + fm(T_PARED_REQ, 1) + r"""\,mm con $\sigma_a$ del caso III. La pared real no está medida (S1): se pide al proveedor.

% =====================================================================
\section{Control CIRSOC 301 (lado a lado)}
% =====================================================================
Cargas con $\nu=1{,}2$: $F_u=""" + fm(FU / 1e3, 1) + r"""$\,kN. Deslizamiento J.3.8: $R_{str}=D_u\,\mu\,h_f\,T_b\,N_s$ con $D_u=1{,}13$, $\mu=0{,}30$ (clase A), $h_f=1$, $T_b=178$\,kN (tabla J.3.1), $N_s=2$, $\phi=1{,}0$, por $k$ y por $K_{sc}=1-T_u/(D_u\,T_b\,N_b)=""" + fm(KSC_TRAS, 3) + r"""$ en los bulones traseros (J.3.9): $\sum\phi R_{str}=""" + fm(sum(RSTR) / 1e3, 1) + r"""$\,kN, uso """ + pct(U_CIR_DESL) + r""". Con el apriete real del proyecto (155\,kN, menor que los 178\,kN de CIRSOC) """ + pct(U_CIR_DESL_155) + r""". Filete J.2 ($\phi=0{,}75$, $0{,}6\,F_{EXX}$, E70 S3): """ + pct(U_CIR_W) + r""".
"""
B['TABLA_RESUMEN'] = [fila('Fuerza de diseño por riel', f"{fm(F/1e3,1)} kN (μ = 0,25, sin ν)", '—'),
                      fila('Deslizamiento (ISO §6.3)', pct(U_DESL), estado(U_DESL)), fila('Tracción adicional bulón trasero (tabla 16)', pct(U_NA), estado(U_NA)),
                      fila('Barra de mordaza (apriete)', pct(U_BAR), estado(U_BAR)), fila('Poste (§5.3)', pct(U_POST), estado(U_POST)),
                      fila('Filetes poste–base (§6.1)', pct(U_W), estado(U_W)), fila('Control CIRSOC deslizamiento / filete', f"{pct(U_CIR_DESL)} / {pct(U_CIR_W)}", estado(max(U_CIR_DESL, U_CIR_W))),
                      fila('Comparación Shigley filete', pct(U_SH), estado(U_SH)), fila('Factor de seguridad global al deslizamiento (sin νT)', fm(1 / (U_DESL * NUT_III), 2), '—')]
B['PENDIENTES'] = ['\\item S1: espesor de las paredes y de la chapa frontal de la testera, y que nada sobresalga de la cara frontal en la zona de los tacos: proveedor de la testera.',
                   '\\item S2: tramo de riel sin durmiente de al menos 450\\,mm, con 60\\,mm libres bajo el patín para la placa base y las cabezas de los bulones: lo fija la memoria de la vía.',
                   '\\item S3: electrodo E70 para el control CIRSOC (lo define el responsable).',
                   '\\item Posición del tope en el riel (carrera final) y final de carrera eléctrico antes del tope: control (terceros).', '\\item Revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{calc.py}: cargas desde \\texttt{reacciones\\_xyz\\_v19.json} (memoria de motores Rev.~1), cálculo y memoria, con autocontrol (\\texttt{assert}).']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2, STEP 10.03, DIN 536-1'), fila('Cláusulas', 'ISO, CIRSOC y Shigley leídos el 11/12'),
                  fila('Unidades', 'N, mm, MPa'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho: $F\\approx0{,}25\\times$ media testera'),
                  fila('Revisión independiente', 'A hacer'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Pared y chapa frontal de la testera', valor='chapa 15,9 (STEP); pared sin medir', fuente='STEP 10.03', impacto='Contacto del taco', estado='a verificar'),
       dict(id='S2', dato='Tramo libre bajo el riel', valor='≥ 450 mm de largo, ≥ 60 mm bajo el patín', fuente='Propuesta', impacto='Montaje del tope', estado='a definir'),
       dict(id='S3', dato='Electrodo', valor='E70 ($F_{EXX}=480$ MPa)', fuente='Sin registro', impacto='Solo el control CIRSOC', estado='a definir'),
       dict(id='S4', dato='Par de arranque de los motores', valor='no se usa: manda la adherencia μ = 0,25', fuente='ISO §3.3.4', impacto='Fuerza de diseño (lado seguro)', estado='cerrado')]
build(str(HERE), 'memoria-topes-fin-via-puente-rev0', P_, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
print(f"P={P} F={F/1e3:.1f} kN Fmot={F_MOT_N/1e3:.1f} k={K_PIE:.3f} dN={dN_TRAS/1e3:.2f} sumTa={sum(TA)/1e3:.1f} U: desl {U_DESL:.3f} Na {U_NA:.3f} bar {U_BAR:.3f} post {U_POST:.3f} w {U_W:.3f} sh {U_SH:.3f} cir {U_CIR_DESL:.3f}/{U_CIR_DESL_155:.3f} cirw {U_CIR_W:.3f} cont {SIG_CONT:.1f} tpared {T_PARED_REQ:.2f}")
