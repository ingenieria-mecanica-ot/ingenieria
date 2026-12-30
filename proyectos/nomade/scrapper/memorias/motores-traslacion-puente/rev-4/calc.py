"""Memoria potencia y motores de traslación del puente, formato C (D-89, D-95, D-96, D-TR16) (cargas RISA V28 Pistón): 4 motores TEM MS112M1-4 de 5,5 kW con caja 1:30 y corona–piñón Z58/Z38 m5 (testera comercial de 80 t).
Fuerza de traslación: suma de las reacciones Z (dirección de traslación) de los apoyos en RISA V28 Pistón, divididas por ν, tal como salen (_cargas-v28/puente.json).
FEM 2.131/2.132 (1997) §2-5 tabla T.2-5.1.3, §2-2.3.4, §2-4.2.1 y §2-2.2.5 leídas el 9 y el 14 dic 2026; ISO 5049-1:1994 §3.1.6.2, §3.1.7, §3.2.5, §3.3.4 y §5.3 leídas el 14 dic 2026.
Uso: python3 ../../_cargas-v28/extraer_v26.py (una vez) ; python3 calc.py"""
import sys, json, math, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_formatoC')); SK = HERE.parents[5] / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
import fc, subprocess, re, esquemas as es
from fc import fm, pc, paso, chequeo, al, portada, documento

R = {p: {lc: {n: q['R'][n][lc] for n in q['R']} for lc in q['R']['N1']} for p, q in json.load(open(HERE.parents[1] / '_cargas-v28/puente.json')).items()}
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2 if lc < 69 else 1.0   # 97–132: caso II con el rozamiento cinta–puente invertido (V26)
CASO = {'I': range(8, 18), 'II': [*range(18, 54), *range(97, 133)], 'III': range(56, 69), 'S': range(94, 97)}   # sin LC 54–55: BLC 25 «punta del redler apoyada» (decisión interna D-TR30)
RIEL = {'x+': ('N1', 'N393'), 'x−': ('N2', 'N392')}

# ---------------- datos
P_HP = 7.5; P_M = 5500.0                  # W: TEM MS112M1-4, 7,5 HP = 5,5 kW (responsable, 14/12)
ETA_MOT = 0.834                            # rendimiento del motor eléctrico (proveedor); no entra en el par del eje
N_MOT = 4                                  # 4 ruedas, las 4 motrices (ESTADO §3; DESCARTES: 2 motrices no alcanzan)
I_RED, Z1, Z2 = 30.0, 38, 58               # caja 1:30 y piñón Z38 / corona Z58, m5 (responsable, 9/12)
I_TOT = I_RED * Z2 / Z1
D_B = 250.0                                # banda de rodadura (D-39)
N_M = 1440.0                               # rpm, placa del TEM MS112M1-4 (responsable, 14/12; cierra S1)
V_MAX = 20.0                               # m/min, requisito R-06 (D-TR9)
MU_ISO, MU_FEM = 0.25, 0.20                # ISO 5049-1 §3.3.4 (rige, D-TR11); FEM 2-2.3.4 (control)
RUEDAS = ('N1', 'N2', 'N392', 'N393')
MU_T = 0.03                                # ISO 5049-1 §3.2.5 b): resistencia a la traslación, ruedas sobre riel (rige)
MU_T_FEM = 0.01                            # FEM 2-4.2.1: ruedas con rodamientos, valor máximo para el accionamiento (control)
A_R08 = 20 / 60 / 10                       # m/s²: rampa de 10 s a 20 m/min (R-08)
G = 9.81
r = D_B / 2000                             # m
M_N = P_M / (N_M * 2 * math.pi / 60)       # N·m nominal del motor
V_NOM = math.pi * D_B / 1000 * N_M / I_TOT # m/min a velocidad nominal del motor
assert abs(I_TOT - 45.789) < 0.01 and abs(M_N - 36.47) < 0.05 and 24 < V_NOM < 25

# ---------------- fuerzas de traslación (sin ν) y adherencia rueda por rueda (D-TR11)
def env(lcs, nu=True):
    best = None
    for p, Rp in R.items():
        for lc in lcs:
            rr = Rp[str(lc)]; k = NU(lc) if nu else 1.0
            F = abs(sum(rr[n][2] for n in rr)) / k
            if best is None or F > best['F']:
                best = dict(F=F, Fy=sum(rr[n][1] for n in rr) / k, p=p, lc=lc)
    return best
def adher(lcs, roz=0.0):
    # 4 motores iguales con el mismo par: cada rueda transmite F/4; manda la rueda menos cargada (D-TR11). roz: 0,03 en el caso I del mecanismo (interpretación 6)
    w = None
    for p, Rp in R.items():
        for lc in lcs:
            rr = Rp[str(lc)]; k = NU(lc)
            f4 = (abs(sum(rr[n][2] for n in rr)) / k + roz * sum(rr[n][1] for n in rr) / k) / N_MOT
            for n in RUEDAS:
                fy = rr[n][1] / k
                if fy > 0 and (w is None or f4 / fy > w['mu']):
                    w = dict(mu=f4 / fy, fz=f4, fy=fy, rueda=n, p=p, lc=lc)
    return w
E = {k: env(v) for k, v in CASO.items()}
# caso I del mecanismo (FEM T.2-5.1.3): RISA caso I no trae la resistencia a la traslación (ISO la pone en el caso II de la estructura): se suma 0,03·ΣP de la misma combinación (interpretación 6)
def env_I_roz():
    best = None
    for p, Rp in R.items():
        for lc in CASO['I']:
            rr = Rp[str(lc)]; k = NU(lc)
            Fz = abs(sum(rr[n][2] for n in rr)) / k; Py = sum(rr[n][1] for n in rr) / k
            if best is None or Fz + MU_T * Py > best['F']:
                best = dict(F=Fz + MU_T * Py, Fz=Fz, Fy=Py, p=p, lc=lc)
    return best
EI = env_I_roz()
RR8 = {n: [x / NU(EI['lc']) for x in R[EI['p']][str(EI['lc'])][n]] for n in RUEDAS}   # reacciones por rueda de la combinación que manda, sin ν
# desglose de la fuerza Z por carga básica de RISA (pares de combinaciones que solo difieren en el signo de una carga; RISA es lineal: se controla reconstruyendo LC 50)
def Zs(p, lc): return sum(R[p][str(lc)][n][2] for n in RUEDAS)
PD = 'RUEDA DER - CENTRO IZQUIERDO · Piston'
DES = dict(L7=(Zs(PD, 16) - Zs(PD, 17)) / 3, B35=(Zs(PD, 46) - Zs(PD, 50)) / 2.66, B33=(Zs(PD, 46) - Zs(PD, 47)) / 2.66,
           EXC=(Zs(PD, 12) - Zs(PD, 16)) / 1.5, BASE=(Zs(PD, 16) + Zs(PD, 17)) / 3,
           B41=(Zs(PD, 50) - Zs(PD, 129)) / 2.66)   # LC 97–132 = LC 18–53 con el rozamiento BLC 41 invertido
REC50 = 1.33 * (DES['BASE'] + DES['L7'] + DES['B33'] - DES['B35'] + DES['B41'])
assert abs(REC50 - Zs(PD, 50)) < 0.05
P50 = E['II']['Fy']; RAT35 = abs(DES['B35']) / P50; A_RISA = abs(DES['L7']) / sum(R[PD]['16'][n][1] for n in RUEDAS) * 1.5 * G
E_FEM2 = env(range(42, 54))                             # control: caso II sin el II-1 (excavación anormal, no figura en T.2-5.1.3 para el accionamiento)
# masas rotantes (rotor del motor): fuerza equivalente en la llanta por cada 0,01 kg·m² de J por motor
F_J01 = N_MOT * 0.01 * A_R08 * I_TOT**2 / (D_B / 2000)**2 / 1e3   # kN
# inclinación de la vía (ISO §3.1.7, +20 %): por cada 1 ‰
F_INC1 = E['II']['Fy'] * 1e-3 * 1.2
E_NU = {k: env(v, False) for k, v in CASO.items()}
A = {k: adher(v, MU_T if k == 'I' else 0.0) for k, v in CASO.items() if k in ('I', 'II', 'S')}
F_DIS = max(EI['F'], E['II']['F'])                  # fuerza de traslación de diseño de los motores [kN]
M_REQ_ETA = F_DIS * 1e3 * r / (N_MOT * I_TOT)       # N·m en el eje del motor por η
ETA_MIN = M_REQ_ETA / M_N                           # rendimiento mínimo de la transmisión para no pasar el par nominal
U = {eta: M_REQ_ETA / eta / M_N for eta in (0.9, 0.7, 0.5)}
P_REQ = F_DIS * V_MAX / 60                          # kW en la llanta
P_EJE = {eta: P_REQ / eta for eta in (0.9, 0.7)}       # kW en el eje de los motores
P_EL = {eta: P_EJE[eta] / ETA_MOT for eta in (0.9, 0.7)}  # kW eléctricos
U_ADH = max(A['I']['mu'], A['II']['mu']) / MU_ISO; U_ADH_FEM = max(A['I']['mu'], A['II']['mu']) / MU_FEM
AG = A['I'] if A['I']['mu'] > A['II']['mu'] else A['II']
assert 8 < F_DIS < 25 and ETA_MIN < 0.35 and 0.04 < RAT35 < 0.05 and 0.15 < A_RISA < 0.25
print(EI, DES, RAT35, A_RISA, E_FEM2['F'], F_J01, F_INC1, P_EJE, P_EL)
print('RES', F_DIS, U, ETA_MIN, A['I']['mu'], A['II']['mu'], U_ADH, P_REQ, P_EJE)
print(E, A, 'Mn', M_N, 'ETA_MIN', ETA_MIN, U, 'P', P_REQ, 'Uadh', U_ADH, U_ADH_FEM, 'V_NOM', V_NOM)

# ---------------- control: traslación sin excavación (I-3 con roce; II-3 tal cual), por si el puente no avanza mientras el redler excava (pregunta abierta)
def env_sin():
    best = None
    for p, Rp in R.items():
        for lc in (16, 17, *range(46, 54)):
            rr = Rp[str(lc)]; k = NU(lc)
            F = abs(sum(rr[n][2] for n in rr)) / k + (MU_T * sum(rr[n][1] for n in rr) / k if lc < 18 else 0.0)
            if best is None or F > best['F']:
                best = dict(F=F, p=p, lc=lc)
    return best
ESIN = env_sin()
print('sin excavación', ESIN)

# =============================================================== texto (formato C)
def lcn(p, lc): return f"combinación {lc}, posición «{p.split(' · ')[0].capitalize()}»"
def lado(rojo, esc=0.55, rotulo=''):
    """Una rueda vista de costado sobre su riel (traslación hacia la derecha). Solo la magnitud del paso en rojo."""
    g = [r"\draw[thick,fill=gray!25] (-1.1,-0.18) rectangle (1.1,0);", r"\draw[thick] (0,0.55) circle (0.55);", r"\fill (0,0.55) circle (0.05);",
         r"\node[font=\tiny,anchor=north] at (0,-0.2) {riel};"]
    if rotulo: g.append(r"\node[font=\tiny,anchor=south] at (0,1.12) {%s};" % rotulo)
    if rojo in ('P', 'mu'): g.append(r"\draw[-latex,very thick,bad] (0,1.75) -- (0,1.12) node[pos=0,above,font=\scriptsize] {$P_r$};")
    if rojo == 'mu': g.append(r"\draw[-latex,very thick,bad] (0,0) -- (0.9,0) node[above right,font=\scriptsize] {$F_r$};")
    if rojo == 'M': g.append(r"\draw[bad,very thick,-latex] (0.3,0.55) arc (0:300:0.3); \node[bad,font=\scriptsize,anchor=west] at (0.62,0.75) {$M$};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

def picto(rojo, esc=0.55):
    """Puente en planta: dos rieles (x+ arriba, x− abajo), testera con 2 ruedas en cada riel. Solo la magnitud del paso en rojo."""
    g = [r"\draw[dash dot,gray] (-0.4,0) -- (3.4,0) (-0.4,2) -- (3.4,2);", r"\draw[thick] (0.2,0) -- (0.2,2) (2.8,0) -- (2.8,2);",
         r"\draw[thick] (0,-0.12) rectangle (3,0.12) (0,1.88) rectangle (3,2.12);"]
    for x in (0.2, 2.8):
        for y in (0, 2):
            g.append(rf"\draw[fill=black] ({x-0.16},{y-0.08}) rectangle ({x+0.16},{y+0.08});")
    g.append(r"\node[font=\tiny,anchor=south] at (1.5,2.15) {riel $x+$}; \node[font=\tiny,anchor=north] at (1.5,-0.15) {riel $x-$};")
    if rojo == 'F': g.append(r"\draw[-latex,very thick,bad] (3.1,1) -- (3.9,1) node[right,font=\scriptsize] {$F$};")
    if rojo == 'P': g.append(r"\draw[-latex,very thick,bad] (2.8,2.7) -- (2.8,2.2) node[pos=0,above,font=\scriptsize] {$P_r$};")
    if rojo == 'mu': g.append(r"\draw[-latex,very thick,bad] (2.8,2) -- (3.6,2) node[right,font=\scriptsize] {$F/4$};")
    if rojo == 'M': g.append(r"\draw[bad,very thick,-latex] (2.8,0.45) arc (90:-200:0.3); \node[bad,font=\scriptsize] at (2.2,0.5) {$M$};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

ETA_REF = 0.7
chk = [('Par de cada motor', U[ETA_REF], lcn(EI['p'], EI['lc'])),
       ('Adherencia rueda--riel', U_ADH, lcn(AG['p'], AG['lc'])),
       ('Potencia en los ejes de los motores', P_EJE[ETA_REF] / (N_MOT * P_M / 1000), lcn(EI['p'], EI['lc']))]
gob = max(range(3), key=lambda i: chk[i][1])
tx = []
tx.append(r"""
\section{Objeto, alcance y revisiones}
Se verifica que los 4 motorreductores de la testera comercial de 80\,t mueven el puente: par del motor, potencia y adherencia rueda--riel, con las fuerzas de traslación del modelo estructural.

\textbf{Fuera del alcance:} dientes de la corona y el piñón, caja reductora, rodamientos y eje (componentes comerciales del Proveedor); variador (sin freno mecánico, decisión interna D-TR21); rueda--riel (memoria propia).

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 22 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas del modelo anterior\\
2 & 30 dic 2026 & Cargas RISA V28 y esquemas por verificación\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
ISO 5049-1:1994 & §3.2.5 b): resistencia a la traslación $\mu_t=0.03$; §3.3.4: adherencia $\mu=0.25$; §3.1.7: inclinación; §5.3: factores $\nu$ & Rige\\
FEM 2.131/2.132 (1997) & T.2-5.1.3: casos de carga del mecanismo de traslación; 2-2.3.4: adherencia $\mu=0.20$; 2-4.2.1: roces del mecanismo & Control\\
RISA-3D V28 Pistón & Reacciones X, Y, Z de los 4 apoyos de rueda, 7 corridas (7 posiciones del carro), con rozamiento cinta--puente (BLC 41), ya $\times\nu$ & Modelo estructural\\\bottomrule
\end{tabularx}\end{center}

\textbf{Criterios de cálculo} (decisiones internas D-TR12, D-TR22):
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{C-1} (D-TR12): la fuerza de los motores es la suma de las reacciones Z (dirección de traslación) de los apoyos de RISA, dividida por $\nu$.
\item \textbf{C-2} (D-TR12): los casos I y II del mecanismo (FEM 2.131 T.2-5.1.3) son los casos I y II de RISA. El caso III (bloqueo de una rueda) no es demanda de los motores.
\item \textbf{C-3} (D-TR12): el límite del motor es su par nominal $M_N$, sin el extra de arranque del variador.
\item \textbf{C-4} (D-TR11): 4 motores iguales en un variador: cada rueda transmite $F/4$; manda la rueda menos cargada de la misma combinación. RISA restringe Z solo en N1 y N2: es una condición de borde del modelo, no del mecanismo.
\item \textbf{C-6} (aprobada, decisión interna D-TR22): el caso I de RISA no trae la resistencia a la traslación (ISO la pone en el caso II de la estructura). Para el caso I del mecanismo se suma $\mu_t\sum P$ de la misma combinación.
\end{itemize}
""")
tx.append(r"""
\section{Datos de entrada}
\begin{center}""" + picto(None, 1.4) + r"""\end{center}
{\footnotesize Puente en planta. Una testera por riel con 2 ruedas motrices cada una (rectángulos llenos). Luz 20.5\,m; entre ejes de la testera 2594\,mm.}

\medskip\noindent
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Motor y transmisión}
$P_M$ & """ + fm(P_M / 1000, 1) + r""" & kW\\
$n_m$ & """ + fm(N_M, 0) + r""" & rpm\\
$\eta_{mot}$ & """ + fm(ETA_MOT, 3) + r""" & --\\
$i$ & """ + fm(I_TOT, 3) + r""" & --\\
$N$ (motores) & """ + str(N_MOT) + r""" & --\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Rueda y servicio}
$D$ (banda) & """ + fm(D_B, 0) + r""" & mm\\
$v$ & """ + fm(V_MAX, 0) + r""" & m/min\\
$\mu_t$ & 0.03 & --\\
$\mu$ (ISO / FEM 2.131) & 0.25 / 0.20 & --\\
$\eta$ & """ + fm(ETA_REF, 1) + r""" & --\\
\end{tabular}\end{minipage}

\subsection*{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule
Símbolo & Qué es & Unidad & Origen\\\midrule
$P_M$, $n_m$ & Potencia y velocidad nominal de cada motor (TEM MS112M1-4, 7.5\,HP) & kW, rpm & Proveedor\\
$\eta_{mot}$ & Rendimiento del motor eléctrico & -- & Proveedor\\
$i$ & Relación total: caja 1:30 y corona--piñón Z58/Z38 ($30\cdot58/38$) & -- & Proveedor\\
$\eta$ & Rendimiento de la transmisión adoptado para el chequeo & -- & decisión interna D-TR22\\
$D$, $r$ & Diámetro y radio de la banda de rodadura & mm, m & CAD (D-39)\\
$v$ & Velocidad de trabajo & m/min & Decisión interna D-TR9 (requisito R-06)\\
$\nu$ & Coeficiente del caso de carga (I: 1.5; II: 1,33); la ISO lo usa para dividir $R_{p0.2}$ y el modelo lo aplica a las cargas & -- & ISO 5049-1 §5.3; decisiones internas D-65, D-66\\
$F_Z$ & Reacción en Z del modelo, sin $\nu$ & kN & Modelo estructural\\
$R_t$ & Resistencia a la traslación del caso I ($\mu_t\sum P$) & kN & ISO 5049-1 §3.2.5 b)\\
$F_{II}$ & Fuerza de traslación del caso II del modelo, sin $\nu$ & kN & Modelo estructural\\
$F_r$, $\mu_{nec}$ & Fuerza por rueda motriz; adherencia necesaria & kN, -- & Cálculo\\
$v_N$ & Velocidad a la frecuencia nominal (50\,Hz) & m/min & Cálculo\\
$P_{ll}$, $P_{eje}$ & Potencia en las llantas; en los ejes de los motores & kW & Cálculo\\
$N$ & Cantidad de motores (4) & -- & Proveedor\\
$J$ & Inercia del rotor de cada motor & kg\,m$^2$ & Supuesto S-M03\\
$a_R$ & Aceleración de la rampa: 20\,m/min en 10\,s, 0.0333\,m/s$^2$ & m/s$^2$ & Decisión interna D-TR9 (requisito R-08)\\
$R_Z$, $R_Y$ & Reacciones de apoyo en Z (traslación) y en Y (vertical), ya $\times\nu$ & kN & Modelo estructural\\
$\sum P$, $P_r$ & Carga vertical total y de la rueda que manda, sin $\nu$ & kN & Modelo estructural\\
$\mu_t$, $\mu$ & Resistencia a la traslación y adherencia rueda--riel & -- & ISO 5049-1 §3.2.5 b) y §3.3.4\\
$F$ & Fuerza de traslación del puente, sin $\nu$ & kN & Paso 5.2\\
$M_N$, $M$ & Par nominal del motor y par pedido & N\,m & Pasos 6.1 y 6.2\\
DCR & Relación demanda/capacidad; verifica si es $\le 1$ & -- & --\\\bottomrule
\end{tabularx}}
""")
tx.append(r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Estado que gobierna & Demanda & Capacidad & DCR & \\\midrule
""" + "".join(f"{('\\textbf{'+t+'}') if i == gob else t} & \\textit{{\\footnotesize {e}}} & {dm} & {cp} & {fm(d, 2)} & {'\\okbox' if d <= 1 else '\\nobox'}\\\\\n"
              for i, ((t, d, e), dm, cp) in enumerate(zip(chk, [f"{fm(M_REQ_ETA / ETA_REF, 1)}\\,N\\,m", f"$\\mu$ {fm(AG['mu'], 3)}", f"{fm(P_EJE[ETA_REF], 1)}\\,kW"],
                                                           [f"{fm(M_N, 1)}\\,N\\,m", fm(MU_ISO, 2), f"{fm(N_MOT * P_M / 1000, 1)}\\,kW"]))) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR con $\eta=0.7$ (decisión interna D-TR22). Fuerzas del modelo divididas por $\nu$: los motores son un mecanismo y el $\nu$ de la estructura no les corresponde (decisión interna D-TR12). El par verifica con cualquier transmisión de rendimiento mayor que """ + fm(ETA_MIN, 2) + r""".}
""")
tx.append(r"""
\section{Demanda}
\subsection{Combinaciones de RISA que se usan}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}p{2.4cm} p{3.3cm} X p{2.1cm}@{}}\toprule
Situación & Combinaciones & Cargas básicas & Uso\\\midrule
Caso I & I-1 (LC 8--13), I-3 (LC 16--17) & Pesos, inercia Z de puente y carro (L7); en I-1, excavación normal & Motor y adherencia\\
Caso II & II-1 (LC 18--41 y 97--120), II-3 (LC 46--53 y 125--132) & Pesos, inercia, esviaje (BLC 33), resistencia a la traslación (BLC 35) y rozamiento cinta--puente (BLC 41, con los dos signos); en II-1, excavación anormal & Motor y adherencia\\\bottomrule
\end{tabularx}\end{center}
{\footnotesize Fuente: tabla de combinaciones de los reportes RISA V28 Pistón. El caso III (choques y bloqueo, LC 54--68) no es demanda de los motores (C-2); la punta del redler apoyada (BLC 25, LC 54, 55, 89 y 90) es nula en estas corridas (Decisión interna D-CR7).}

\subsection{Fuerza de traslación}
""" + paso('Reacción en Z del modelo', al(r"F_Z=\frac{\left|\sum R_Z\right|}{\nu}", r"F_Z=\boxed{" + fm(EI['Fz'], 2) + r"\kN}"),
           'Modelo estructural; C-1', 'Lo que las ruedas le pasan a la vía en la dirección de traslación: avance contra la pila e inercia.', picto('F'))
   + paso('Resistencia a la traslación del caso I', al(r"R_t=\mu_t\sum P", r"R_t=0.03\cdot" + fm(EI['Fy'], 1) + r"\kN", r"R_t=\boxed{" + fm(MU_T * EI['Fy'], 2) + r"\kN}"),
          'ISO 5049-1 §3.2.5 b); C-6', 'El caso I del modelo no la trae. El caso II ya la tiene: BLC 35 del modelo, 0.045$\\,\\sum P$, mayor que el 0.03 de la ISO (del lado seguro).')
   + paso('Fuerza de traslación', al(r"F=\max\left(F_Z+R_t;\ F_{II}\right)", r"F=\max\left(" + fm(EI['F'], 2) + ";\\ " + fm(E['II']['F'], 2) + r"\right)", r"F=\boxed{" + fm(F_DIS, 2) + r"\kN}"),
          lcn(EI['p'], EI['lc']), 'La mayor de los casos I y II del mecanismo.')
   + r"""{\small Sin excavación (I-3 con roce, II-3): $F=""" + fm(ESIN['F'], 2) + r"""$\,kN (""" + lcn(ESIN['p'], ESIN['lc']) + r"""). No rige: el puente avanza mientras el redler excava (decisión interna D-TR22).}


\subsection{Control: la misma fuerza vista desde la estructura y rueda por rueda}
Las dos lecturas usan la misma combinación (""" + lcn(EI['p'], EI['lc']) + r"""), sin $\nu$. Por rueda: $P_i$ es la reacción vertical de RISA en su nudo, $R_{Z,i}$ la reacción en Z, $\mu_t P_i$ su resistencia a la traslación, y $F_i=F/4$ lo que empuja su motor (C-4). Par y potencia en el eje de cada motor con $\eta=0.7$.
\begin{center}\small\begin{tabular}{@{}l r r r r r r@{}}\toprule
Rueda & $P_i$ [kN] & $R_{Z,i}$ [kN] & $\mu_t P_i$ [kN] & $F_i$ [kN] & $M_i$ [N\,m] & $P_{eje,i}$ [kW]\\\midrule
""" + "".join(f"{n} & {fm(RR8[n][1], 1)} & {fm(RR8[n][2], 2)} & {fm(MU_T * RR8[n][1], 2)} & {fm(F_DIS / 4, 2)} & {fm(F_DIS / 4 * 1e3 * r / (I_TOT * ETA_REF), 2)} & {fm(F_DIS / 4 * V_MAX / 60 / ETA_REF, 2)}\\\\\n" for n in RUEDAS) + r"""\midrule
Suma (estructura) & """ + fm(sum(RR8[n][1] for n in RUEDAS), 1) + " & " + fm(sum(RR8[n][2] for n in RUEDAS), 2) + " & " + fm(MU_T * sum(RR8[n][1] for n in RUEDAS), 2) + " & " + fm(F_DIS, 2) + " & " + fm(F_DIS * 1e3 * r / (I_TOT * ETA_REF), 2) + " & " + fm(P_EJE[ETA_REF], 2) + r"""\\\bottomrule
\end{tabular}\end{center}
{\footnotesize Las sumas por rueda dan lo mismo que la estructura: $\sum F_i=F=|\sum R_Z|+\mu_t\sum P$, $\sum M_i$ es el par total y $\sum P_{eje,i}$ la potencia de la sección~6. Tres lecturas dan distinto y no corresponden: (1) tomar $R_{Z,i}$ como la fuerza de cada motor: RISA restringe Z solo en N1 y N2 (condición de borde del modelo, C-4), así que reparte la fuerza entre esas dos ruedas y deja cero en las otras; con 4 motores iguales cada uno empuja $F/4$; (2) tomar en cada rueda su peor combinación y sumarlas: mezcla estados que no ocurren juntos y da más que la estructura; (3) sumar $\mu_t\sum P$ en el caso II: el modelo ya trae la resistencia a la traslación (BLC 35, $0.045\sum P$) y se contaría dos veces. La adherencia sí se mira rueda por rueda, porque patina primero la menos cargada (sección~6).}

\subsection{Lo que el modelo no tiene}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Efecto & Cómo entra & Origen\\\midrule
Masas rotantes & """ + fm(F_J01, 3) + r"""\,kN en la llanta por cada 0.01\,kg\,m² de rotor por motor ($N\,J\,a_R\,i^2/r^2$) & Supuesto S-M03; decisión interna D-TR9\\
Inclinación de la vía & """ + fm(F_INC1, 3) + r"""\,kN por cada 1\,‰ de pendiente; vía nivelada, 0\,‰: no suma & ISO 5049-1 §3.1.7; decisión interna D-TR22\\
Viento & No hay: todo va bajo la carpa & Decisión interna (criterio de planta)\\\bottomrule
\end{tabularx}\end{center}
""")
tx.append(r"""
\section{Verificaciones}
""" + chequeo('Par de cada motor', lcn(EI['p'], EI['lc']), f"{fm(M_REQ_ETA / ETA_REF, 1)}\\,N\\,m", f"{fm(M_N, 1)}\\,N\\,m", U[ETA_REF])
   + paso('Par nominal del motor', al(r"M_N=\frac{P_M}{2\pi\,n_m/60}", r"M_N=\frac{" + fm(P_M, 0) + r"\,\mathrm{W}}{2\pi\cdot" + fm(N_M, 0) + r"/60\,\mathrm{rad/s}}", r"M_N=\boxed{" + fm(M_N, 2) + r"\,\mathrm{N\,m}}"),
          'Proveedor (placa del motor)', 'Par que el motor da en servicio continuo (C-3).')
   + paso('Par pedido en cada motor', al(r"M=\frac{F\,r}{N\,i\,\eta}", r"M=\frac{" + fm(F_DIS * 1e3, 0) + r"\cdot" + fm(r, 3) + "}{" + str(N_MOT) + r"\cdot" + fm(I_TOT, 2) + r"\cdot" + fm(ETA_REF, 1) + "}",
                                       r"M=\boxed{" + fm(M_REQ_ETA / ETA_REF, 1) + r"\,\mathrm{N\,m}}\le" + fm(M_N, 1) + r"\,\mathrm{N\,m}"),
          'Paso 5.2; decisión interna D-TR22', f'Rendimiento mínimo que verifica: {fm(ETA_MIN, 2)}. Con $\\eta=0.9$, DCR {fm(U[0.9], 2)}.', lado('M'))
   + paso('Velocidad a la frecuencia nominal', al(r"v_N=\frac{\pi D\,n_m}{i}", r"v_N=\frac{\pi\cdot0.250\cdot" + fm(N_M, 0) + "}{" + fm(I_TOT, 2) + "}", r"v_N=\boxed{" + fm(V_NOM, 1) + r"\,\mathrm{m/min}}"),
          'Proveedor; CAD', f'Mayor que la de trabajo ({fm(V_MAX, 0)}\\,m/min): el variador trabaja a unos {fm(50 * V_MAX / V_NOM, 1)}\\,Hz.')
   + chequeo('Adherencia rueda--riel', lcn(AG['p'], AG['lc']), f"$\\mu={fm(AG['mu'], 3)}$", f"$\\mu={fm(MU_ISO, 2)}$", U_ADH)
   + paso('Fuerza por rueda', al(r"F_r=\frac{F}{4}", r"F_r=\boxed{" + fm(AG['fz'], 2) + r"\kN}"), 'C-4', 'Los 4 motores, iguales y en un variador, se reparten la fuerza.', picto('mu'))
   + paso('Adherencia necesaria', al(r"\mu_{nec}=\frac{F_r}{P_r}", r"\mu_{nec}=\frac{" + fm(AG['fz'], 2) + "}{" + fm(AG['fy'], 1) + "}", r"\mu_{nec}=\boxed{" + fm(AG['mu'], 3) + r"}\le0.25"),
          'ISO 5049-1 §3.3.4 (D-TR11)', f"$P_r$: rueda {AG['rueda']}, la menos cargada; se descarga con el carro y el contrapeso en el extremo opuesto. Control FEM 2.131 ($\\mu=0.20$): DCR {fm(U_ADH_FEM, 2)}.", lado('mu'))
   + chequeo('Potencia en los ejes de los motores', lcn(EI['p'], EI['lc']), f"{fm(P_EJE[ETA_REF], 1)}\\,kW", f"{fm(N_MOT * P_M / 1000, 1)}\\,kW", P_EJE[ETA_REF] / (N_MOT * P_M / 1000))
   + paso('Potencia en las llantas', al(r"P_{ll}=F\,v", r"P_{ll}=" + fm(F_DIS, 2) + r"\kN\cdot" + fm(V_MAX / 60, 3) + r"\,\mathrm{m/s}", r"P_{ll}=\boxed{" + fm(P_REQ, 2) + r"\kW}"), 'Paso 5.2; requisito R-06', 'Potencia mecánica que llega a la vía.')
   + paso('Potencia en los ejes', al(r"P_{eje}=\frac{P_{ll}}{\eta}", r"P_{eje}=\frac{" + fm(P_REQ, 2) + "}{" + fm(ETA_REF, 1) + "}", r"P_{eje}=\boxed{" + fm(P_EJE[ETA_REF], 2) + r"\kW}\le" + fm(N_MOT * P_M / 1000, 1) + r"\kW"),
          'decisión interna D-TR22', f'En la red, con $\\eta_{{mot}}$: {fm(P_EL[ETA_REF], 2)}\\,kW.'))
tx.append(r"""
\section{Referencias}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item ISO 5049-1:1994. Mobile equipment for continuous handling of bulk materials. Part 1: Rules for the design of steel structures. §3.1.7, §3.2.5 b), §3.3.4, §5.3.
\item FEM 2.131/2.132 (1997). Rules for the design of mobile equipment for continuous handling of bulk materials. §2-2.3.4, tabla T.2-5.1.3 (control). La nota (3) de esa tabla (freno de la unidad motriz con la máquina fuera de servicio) no se aplica: el puente no lleva freno y se retiene con variador y encoder (decisión interna D-TR21).
\item Modelo estructural RISA-3D V28 Pistón: reacciones de apoyo de las 7 posiciones del carro.
\item Proveedor: motor TEM MS112M1-4 (placa): 5.5\,kW, 1440\,rpm, $\eta_{mot}$ 83.4\,\%; testera comercial de 80\,t, caja 1:30 y corona--piñón Z58/Z38.
\item Registro del subproyecto: decisiones internas D-39, D-65, D-66, D-TR9, D-TR11, D-TR12, D-TR21, D-TR22.
\end{itemize}
\section{Supuestos y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X l@{}}\toprule
ID & Dato & Valor adoptado & Estado\\\midrule
S-M03 & Inercia del rotor del motor & """ + fm(F_J01, 3) + r"""\,kN por cada 0.01\,kg\,m² & aceptado; a confirmar por el Fabricante\\
\bottomrule
\end{tabularx}\end{center}
\textbf{Datos cerrados por decisión interna D-TR22:} el puente avanza mientras el redler excava (rige $F=""" + fm(F_DIS, 2) + r"""$\,kN; con el puente en marcha los motores no retienen parados); vía nivelada (0\,‰); rendimiento de la transmisión $\eta=0.7$ (verifica con $\eta\ge""" + fm(ETA_MIN, 2) + r"""$). Sin freno mecánico: variador con encoder (decisión interna D-TR21).

\textbf{Interfaz con el Proveedor:}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Transmisión al par de deslizamiento de la rueda, $0.20\,P$ (FEM 2.131 T.2-5.1.3, caso II): la garantiza el Proveedor del equipo comprado.
\end{itemize}
""")
porta = portada([(c[0], c[1]) for c in chk], gob,
                [('Cargas', 'RISA-3D V28 Pistón (rozamiento cinta--puente), dividido por $\\nu$'), ('Norma', 'ISO 5049-1:1994 (rige); FEM 2.131/2.132 (control)')],
                'memorias/motores-traslacion-puente/rev-4/calc.py', 'S-M03 (inercia del rotor, a confirmar por el Fabricante).')
vals = dict(titulo='Potencia y motores de traslación del puente', subtitulo='Scrapper · testera comercial de 80\\,t, 4 motores TEM de 5.5\\,kW',
            titulo_corto='Potencia de traslación del puente', rev='2', fecha='30 de diciembre de 2026', clave='')
def completar(t):
    """Cuerpo libre antes de las verificaciones y un dibujo por verificación, con la magnitud en rojo."""
    from control_memoria import args
    t = t.replace(r"\section{Verificaciones}", r"\begin{center}" + "\n% esq:dcl\n" + picto('F', 1.3) + r"\hspace{12mm}" + lado('mu', 1.1, 'rueda motriz') + r"\end{center}{\footnotesize Cuerpo libre. Izquierda: el puente en planta, con la fuerza de traslación $F$ que deben vencer los 4 motores. Derecha: una rueda motriz, con su carga $P_r$ y la fuerza $F_r$ que le pasa al riel por adherencia.}" + "\n" + r"\section{Verificaciones}", 1)
    out, i = [], 0
    for k, m in enumerate(re.finditer(r'\\chequeo(?![a-zA-Z])', t)):
        j = args(t, m.end(), 6)[1]; out.append(t[i:j] + r'\begin{center}' + (lado('M', 1.0, 'rueda motriz'), lado('mu', 1.0, 'rueda motriz'), picto('F', 1.0))[k] + r'\end{center}' + '\n'); i = j
    return ''.join(out) + t[i:]
T = "".join(tx)
if '%% contenido' not in T: T = "%% contenido: union\n" + T
fc.CAB += es.MACRO
rc, err, ovf = documento(HERE, 'memoria-potencia-traslacion-puente', vals, porta, completar(T))
print('pdflatex', rc, err[:3], 'overfull', ovf)
print('AVISOS', es.AVISOS)
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-potencia-traslacion-puente.tex')]).returncode)
