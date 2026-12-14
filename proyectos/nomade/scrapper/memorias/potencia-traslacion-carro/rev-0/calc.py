"""Memoria de potencia de traslación del carro del redler, formato C (D-89, D-95, D-96, D-TR16).
Cargas: RISA V19_V2, contrapeso 35 kN, 4 vínculos de rueda M508–M511 (cargas_carro_v19v2.py), divididas por ν.
Criterio D-TR17: el carro está quieto mientras el redler excava. La traslación son las combinaciones de RISA con la
inercia del carro (BLC 15): I-2 (LC 14–15) y II-2 (LC 42–45). La excavación (I-1, LC 8–13; II-1, LC 18–41) la toman
los frenos con el carro quieto.
Normas leídas el 14 dic 2026: ISO 5049-1:1994 §3.1.7, §3.2.5 b), §3.3.4, §5.3; FEM 2.131/2.132 (1997) §2-2.3.4, T.2-5.1.3.
Uso: python3 cargas_carro_v19v2.py (una vez) ; python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, pc, paso, chequeo, al, portada, documento

C = json.load(open(HERE / 'cargas_carro_v19v2.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.33   # 97–132: casos II con rozamiento (corrida _Roz)
B = ('M508', 'M509', 'M510', 'M511')
LADO_MAS, LADO_MENOS = ('M508', 'M511'), ('M509', 'M510')       # z = +750 y z = −750 en RISA
CONF = {'4 ruedas': B, '2 del lado z = +750': LADO_MAS, '2 del lado z = −750': LADO_MENOS, '2 en diagonal': ('M508', 'M510')}
REC = '4 ruedas'                  # D-TR20: 4 motores con freno, 2 por testera
FRENO = '2 del lado z = +750'      # I-T6: al excavar se cuentan solo los frenos del lado cargado
TRAS = {'I': (14, 15), 'II': (42, 43, 44, 45)}                  # I-2 y II-2: L1/L2 + L4/L5 + BLC 15 (+ BLC 21)
EXC = {'I': tuple(range(8, 14)), 'II': tuple(range(18, 42)) + tuple(range(97, 121))}   # I-1 y II-1 (y II-1 con rozamiento cinta–puente, corrida _Roz)
QUIETO = {'I-3': (16, 17), 'II-3': tuple(range(46, 54)) + tuple(range(125, 133)), 'III-3': tuple(range(56, 62))}   # carro frenado sin excavar o con limitador fallado (control)
ROZ = (121, 122, 123, 124)                                       # II-2 con rozamiento cinta–puente (control)

# ---------------- datos
V = 20.0 / 60                 # m/s, R-07 (D-43, D-TR9)
D_R = 200.0                   # mm, rueda Demag DRS 200
r = D_R / 2000                # m
MU_T = 0.03                   # ISO 5049-1 §3.2.5 b)
MU_A, MU_A_FEM = 0.25, 0.20   # ISO §3.3.4 (rige, D-TR11); FEM 2-2.3.4 (control)
ETA = 0.7                     # rendimiento mínimo admitido del motorreductor (S-C01)
N_M = 1440.0                  # rpm, motor de 4 polos a 50 Hz
IEC = (0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3.0)
T, BB = 1.5, 2.5              # m, trocha y entre ejes (nudos de RISA, S-C04)

def ee(p, lc): return {m: C[p]['E'][m][str(lc)]['I'] for m in B}
def tiene(p, lc): return str(lc) in C[p]['E']['M508']
def esf(p, lc):
    e, k = ee(p, lc), NU(lc)
    return dict(p=p, lc=lc, k=k, Vx={m: e[m][1] / k for m in B}, P={m: e[m][0] / k for m in B})

def todos(lcs): return [esf(p, lc) for p in C for lc in lcs if tiene(p, lc)]

# ---------------- demanda: traslación (con rodadura) y excavación (carro quieto, sin rodadura)
def fuerza(s, roz): return abs(sum(s['Vx'].values())) + roz * sum(s['P'].values())
def maxF(lcs, roz):
    s = max(todos(lcs), key=lambda s: fuerza(s, roz)); return dict(s, F=fuerza(s, roz), SX=abs(sum(s['Vx'].values())), SP=sum(s['P'].values()))
FT = {k: maxF(v, MU_T) for k, v in TRAS.items()}
FE = {k: maxF(v, 0.0) for k, v in EXC.items()}
F_T = max(FT['I']['F'], FT['II']['F']); GT = max(FT.values(), key=lambda d: d['F'])
F_E = max(FE['I']['F'], FE['II']['F']); GE = max(FE.values(), key=lambda d: d['F'])
F_ROZ = maxF(ROZ, MU_T)['F']

# ---------------- adherencia: cada rueda motriz (o frenada) transmite F/n; manda la menos cargada de la misma combinación (D-TR11)
def adher(dr, lcs, roz):
    w = None
    for s in todos(lcs):
        F = fuerza(s, roz)
        for m in dr:
            mu = F / len(dr) / s['P'][m] if s['P'][m] > 0 else float('inf')
            if w is None or mu > w['mu']:
                w = dict(s, mu=mu, f=F / len(dr), Pm=s['P'][m], m=m, F=F)
    return w
AT = {c: adher(dr, TRAS['I'] + TRAS['II'], MU_T) for c, dr in CONF.items()}
AE = {c: adher(dr, EXC['I'] + EXC['II'], 0.0) for c, dr in CONF.items()}
U_T, U_E = AT[REC]['mu'] / MU_A, AE[FRENO]['mu'] / MU_A
AQ = {k: adher(LADO_MAS, v, 0.0) for k, v in QUIETO.items()}
# frenos que sostienen: margen real Σ min(μ·P_i, F_E/2) − |ΣV_X| con 4 frenos dimensionados cada uno para F_E/2 (control del arreglo de 4)
CAP4 = min(sum(min(MU_A * s['P'][m], F_E / 2) for m in B) - abs(sum(s['Vx'].values())) for s in todos(EXC['I'] + EXC['II']))

# ---------------- giro con las motrices (y frenos) en un solo riel: lo que RISA pone en el otro riel lo toman las pestañas como par
def giro(lcs, roz):
    w = None
    for s in todos(lcs):
        vx = sum(s['Vx'][m] for m in LADO_MENOS); pr = roz * sum(s['P'][m] for m in LADO_MENOS)
        dr = fuerza(s, roz) / 2 if roz else 0.0    # traslación: los motores del riel −750 dan F/2 (D-TR20); excavación: sus frenos no se cuentan (I-T6)
        H = abs(abs(vx) + pr - dr) * T / BB
        if w is None or H > w['H']:
            w = dict(s, H=H, vx=vx, pr=pr)
    return w
GIT, GIE = giro(TRAS['I'] + TRAS['II'], MU_T), giro(EXC['I'] + EXC['II'], 0.0)

# ---------------- potencia, par y freno
N_D = 4                                        # motrices (D-TR20)
N_F = 2                                        # frenos que se cuentan al excavar (I-T6)
P_LL = F_T * V                                 # kW
P_MOT = P_LL / N_D / ETA
P_SEL = min(p for p in IEC if p >= P_MOT)
ETA_MIN = P_LL / N_D / P_SEL
M_R = F_T / N_D * r * 1e3                      # N·m por rueda motriz
N_R = V * 60 / (math.pi * D_R / 1000)          # rpm
I_REF = N_M / N_R
M_FR = F_E / N_F * r * 1e3                     # N·m por rueda frenada
M_FR_MOT = M_FR / I_REF                        # N·m en el eje del motor (sin rendimiento)
F_INC1 = 1.2 * GT['SP'] * 1e-3                 # kN por cada 1 ‰ de pendiente (ISO §3.1.7)

assert 3 < F_T < 8 and 3 < F_E < 8 and U_T < 1 and U_E < 1 and AE['4 ruedas']['mu'] > MU_A and P_MOT <= P_SEL
print(f"F_T {F_T:.2f} ({GT['p']} LC{GT['lc']}) F_E {F_E:.2f} ({GE['p']} LC{GE['lc']}) Roz {F_ROZ:.2f}")
print({c: (round(AT[c]['mu'], 3), round(AE[c]['mu'], 3)) for c in CONF})
print(f"P_LL {P_LL:.2f} P_MOT {P_MOT:.2f} -> {P_SEL} eta_min {ETA_MIN:.2f} M_R {M_R:.0f} n_R {N_R:.1f} i {I_REF:.1f} M_FR {M_FR:.0f} motor {M_FR_MOT:.2f} H {GIT['H']:.2f}/{GIE['H']:.2f}")

# =============================================================== texto
def lcn(s): return f"{s['p'].replace('_35', '').replace('_', ' ')}, LC~{s['lc']}"
def picto(rojo, esc=0.62):
    """Carro en planta (2500 × 1500), ruedas en las esquinas; motrices del lado z = +750 rellenas. Solo la magnitud del paso en rojo."""
    g = [r"\draw[thick] (0,0) rectangle (2.5,1.5);", r"\draw[dash dot,gray] (-0.3,1.5) -- (2.8,1.5) (-0.3,0) -- (2.8,0);"]
    for x, y, mot in ((0, 1.5, 1), (2.5, 1.5, 1), (0, 0, 1), (2.5, 0, 1)):
        g.append(rf"\draw[{'fill=black' if mot else 'fill=white'}] ({x-0.18},{y-0.07}) rectangle ({x+0.18},{y+0.07});")
    g.append(r"\node[font=\tiny,anchor=south] at (1.25,1.55) {$z=+750$}; \node[font=\tiny,anchor=north] at (1.25,-0.05) {$z=-750$};")
    if rojo == 'F': g.append(r"\draw[-latex,very thick,bad] (2.6,0.75) -- (3.4,0.75) node[right,font=\scriptsize] {$F$};")
    if rojo == 'P': g.append(r"\draw[-latex,very thick,bad] (0,2.1) -- (0,1.6) node[pos=0,above,font=\scriptsize] {$P_m$};")
    if rojo == 'H': g.append(r"\draw[-latex,very thick,bad] (0,2.0) -- (0,1.6); \draw[-latex,very thick,bad] (2.5,1.0) -- (2.5,1.4); \node[bad,font=\scriptsize] at (1.25,0.75) {$H$};")
    if rojo == 'mu': g.append(r"\draw[-latex,very thick,bad] (2.5,1.5) -- (3.2,1.5) node[right,font=\scriptsize] {$F/n$};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

chk = [('Adherencia de las ruedas motrices en la traslación', U_T, lcn(AT[REC])),
       ('Adherencia de las ruedas frenadas al excavar', U_E, lcn(AE[FRENO])),
       ('Potencia de cada motor', P_MOT / P_SEL, lcn(GT))]
gob = max(range(len(chk)), key=lambda i: chk[i][1])
SUPS = 'S-C01 (rendimiento e inercia del motorreductor), S-C02 (pendiente de la vía del carro), S-C04 (trocha y entre ejes).'

tx = []
tx.append(r"""
\section{Objeto, alcance y revisiones}
Se calcula la fuerza y la potencia que pide la traslación del carro del redler, se elige qué ruedas son motrices y se verifica la adherencia de esas ruedas al trasladar y al frenar.

El carro está quieto mientras el redler excava (decisión interna D-TR17). Por eso la excavación no entra en la potencia: la toman los frenos.

\textbf{Fuera del alcance:} caja reductora, rodamientos y eje (comerciales); variador; rueda--riel y pestañas (memoria propia); topes del carro.

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 14 dic 2026 & Emisión.\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
ISO 5049-1:1994 & §3.2.5 b): resistencia a la traslación $\mu_t=0{,}03$; §3.3.4: adherencia rueda--riel $\mu=0{,}25$; §3.1.7: inclinación; §5.3: factores $\nu$ & Rige\\
FEM 2.131/2.132 (1997) & T.2-5.1.3: casos de carga del mecanismo de traslación; 2-2.3.4: adherencia $\mu=0{,}20$ & Control\\
RISA-3D V19\_V2 & Fuerzas en los 4 vínculos de rueda M508--M511, 7 corridas, contrapeso 35\,kN, ya $\times\nu$ & Modelo estructural\\\bottomrule
\end{tabularx}\end{center}

\textbf{Interpretaciones de la norma} (I-T1 a I-T5 aprobadas, decisión interna D-TR18; I-T6 a aprobar):
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{I-T1}: la fuerza de traslación es la suma de los cortes en X de los 4 vínculos de rueda de RISA, dividida por $\nu$ (mismo criterio que el puente, decisión interna D-TR12).
\item \textbf{I-T2}: el modelo no tiene la resistencia a la traslación del carro. Se suma $\mu_t\sum P$ (ISO §3.2.5 b) en cada combinación de traslación.
\item \textbf{I-T3}: traslación = combinaciones de RISA con la inercia de arranque del carro (BLC~15): I-2 (LC~14--15) y II-2 (LC~42--45). Excavación con el carro quieto = I-1 (LC~8--13) y II-1 (LC~18--41), sin resistencia a la traslación.
\item \textbf{I-T4}: motores iguales con un variador y frenos iguales: cada rueda motriz o frenada toma $F/n$; manda la menos cargada de la misma combinación. El $\mu$ de ISO §3.3.4 se usa como límite de adherencia en servicio (decisión interna D-TR11).
\item \textbf{I-T5}: lo que cada riel pide en X y no le dan sus motores o frenos gira el carro; lo toman las pestañas de los dos ejes como un par.
\item \textbf{I-T6}: con freno en las 4 ruedas, al excavar se cuentan solo los 2 frenos del lado $z=+750$, cada uno dimensionado para $F_E/2$. Los del lado $z=-750$ suman, pero esas ruedas quedan casi descargadas y pueden patinar.
\end{itemize}
""")

tx.append(r"""
\section{Datos de entrada}
\begin{center}""" + picto(None, 1.6) + r"""\end{center}
{\footnotesize Carro en planta. Rectángulos: ruedas en los nudos de los vínculos de RISA (trocha 1500, entre ejes 2500; supuesto S-C04). Rellenas: ruedas motrices con freno, las 4, dos por testera (decisión interna D-TR20).}

\medskip\noindent
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Carro y rueda}
$v$ & """ + fm(V * 60, 0) + r""" & m/min\\
$D$ & """ + fm(D_R, 0) + r""" & mm\\
$t$ (trocha) & """ + fm(T * 1000, 0) + r""" & mm\\
$b$ (entre ejes) & """ + fm(BB * 1000, 0) + r""" & mm\\
$n$ (motrices) & """ + str(N_D) + r""" & --\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Coeficientes}
$\mu_t$ & 0,03 & --\\
$\mu$ (ISO) & 0,25 & --\\
$\mu$ (FEM, control) & 0,20 & --\\
$\eta$ & """ + fm(ETA, 1) + r""" & --\\
$n_m$ & """ + fm(N_M, 0) + r""" & rpm\\
\end{tabular}\end{minipage}

\subsection*{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule
Símbolo & Qué es & Unidad & Origen\\\midrule
$v$ & Velocidad de traslación del carro & m/min & Requisito R-07 (D-43, D-TR9)\\
$D$, $r$ & Diámetro y radio de la rueda & mm, m & Fabricante: Demag DRS 200\\
$t$, $b$ & Trocha (entre rieles) y distancia entre ejes de rueda & mm & Modelo estructural; supuesto S-C04\\
$\nu$ & Factor de amplificación del caso de carga (I: 1,5; II: 1,33) & -- & ISO 5049-1 §5.3\\
$V_X$ & Corte en X (dirección de traslación) de un vínculo de rueda; el modelo lo da $\times\nu$ y aquí se divide por $\nu$ & kN & Modelo estructural\\
$P$, $P_m$ & Carga vertical de una rueda; de la rueda que manda & kN & Modelo estructural, dividida por $\nu$\\
$\mu_t$ & Coeficiente de resistencia a la traslación & -- & ISO 5049-1 §3.2.5 b)\\
$\mu$ & Coeficiente de adherencia rueda--riel & -- & ISO 5049-1 §3.3.4 (D-TR11)\\
$F$ & Fuerza de traslación del carro, sin $\nu$ & kN & Paso 5.2\\
$F_E$ & Fuerza en X durante la excavación, carro quieto, sin $\nu$ & kN & Paso 5.3\\
$n$ & Cantidad de ruedas motrices (con freno) & -- & Decisión interna D-TR20\\
$n_f$ & Frenos que se cuentan al excavar & -- & Interpretación I-T6\\
$\eta$ & Rendimiento mínimo admitido del motorreductor & -- & Supuesto S-C01\\
$H$ & Fuerza lateral sobre las pestañas por el par de giro & kN & Interpretación I-T5\\
DCR & Relación demanda/capacidad; verifica si es $\le 1$ & -- & --\\\bottomrule
\end{tabularx}}
""")

tx.append(r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Estado que gobierna & Demanda & Capacidad & DCR & \\\midrule
""" + f"""{'\\textbf{Adherencia, traslación}' if gob == 0 else 'Adherencia, traslación'} & \\textit{{\\footnotesize {lcn(AT[REC])}}} & $\\mu$ {fm(AT[REC]['mu'], 3)} & {fm(MU_A, 2)} & {fm(U_T, 2)} & \\okbox\\\\
{'\\textbf{Adherencia, frenado al excavar}' if gob == 1 else 'Adherencia, frenado al excavar'} & \\textit{{\\footnotesize {lcn(AE[FRENO])}}} & $\\mu$ {fm(AE[FRENO]['mu'], 3)} & {fm(MU_A, 2)} & {fm(U_E, 2)} & \\okbox\\\\
{'\\textbf{Potencia de cada motor}' if gob == 2 else 'Potencia de cada motor'} & \\textit{{\\footnotesize {lcn(GT)}}} & {fm(P_MOT, 2)}\\,kW & {fm(P_SEL, 1)}\\,kW & {fm(P_MOT / P_SEL, 2)} & \\okbox\\\\""" + r"""
\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR: relación demanda/capacidad. En negrita, la que gobierna. Fuerzas de RISA divididas por $\nu$: la adherencia y la potencia son condiciones de servicio, no de resistencia.}

\subsection*{Resultado}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Cuatro ruedas motrices con freno, dos por testera (decisión interna D-TR20), con cuatro motorreductores iguales de """ + fm(P_SEL, 1) + r"""\,kW en un variador.
\item Par en cada rueda motriz: """ + fm(M_R, 0) + r"""\,N·m a """ + fm(N_R, 1) + r"""\,rpm; relación $i\approx""" + fm(I_REF, 0) + r"""$ con un motor de 4 polos.
\item Par de freno mínimo en cada una de las 4 ruedas (interpretación I-T6): """ + fm(M_FR, 0) + r"""\,N·m.
\item Fuerza lateral sobre las pestañas por el giro: """ + fm(max(GIT['H'], GIE['H']), 2) + r"""\,kN por eje, estimada con las fuerzas del modelo (interpretación I-T5); se confirma con la corrida del carro solo y va a la memoria rueda--riel del carro.
\end{itemize}
""")

tx.append(r"""
\section{Demanda}
\subsection{Combinaciones de RISA que se usan}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}p{2.4cm} p{3.3cm} X p{2.1cm}@{}}\toprule
Situación & Combinaciones & Cargas básicas & Uso\\\midrule
Traslación, caso I & I-2 (LC 14--15) & Pesos L1 + L4 e inercia de arranque del carro (BLC 15, $\pm$) & Potencia y adherencia\\
Traslación, caso II & II-2 (LC 42--45) & Pesos L1 + L5, inercia del carro (BLC 15) y esviaje (BLC 21) & Potencia y adherencia\\
Excavación, caso I & I-1 (LC 8--13) & Pesos, excavación (BLC 6--8) e inercia Z & Frenos\\
Excavación, caso II & II-1 (LC 18--41; con rozamiento cinta--puente, LC 97--120) & Pesos, excavación anormal (BLC 9--14), traslación del puente & Frenos\\
Control & II-2 con rozamiento cinta--puente (LC 121--124, corrida \_Roz) & Igual que II-2 más BLC 41 & Control\\\bottomrule
\end{tabularx}\end{center}
{\footnotesize Fuente: tabla de combinaciones de los reportes RISA V19\_V2. Las combinaciones del caso III (choques, LC 54--68) no son demanda del motor (FEM T.2-5.1.3).}

\subsection{Fuerza de traslación}
""" + paso('Suma de cortes en X', al(r"\Sigma V_X=\frac{\left|\sum V_{X,i}\right|}{\nu}", r"\Sigma V_X=" + r"\boxed{" + fm(GT['SX'], 2) + r"\kN}"),
           'Modelo estructural; interpretación I-T1', 'Lo que la estructura le pide a la vía en la dirección de traslación: inercia de arranque y esviaje.', picto('F'))
   + paso('Resistencia a la traslación', al(r"R_t=\mu_t\,\sum P", r"R_t=0{,}03\cdot" + fm(GT['SP'], 1) + r"\kN", r"R_t=\boxed{" + fm(MU_T * GT['SP'], 2) + r"\kN}"),
          'ISO 5049-1 §3.2.5 b); interpretación I-T2', 'Roce de rodadura y de los rodamientos que el modelo no tiene; $\\sum P$ es la carga vertical de las 4 ruedas.')
   + paso('Fuerza de traslación', al(r"F=\Sigma V_X+R_t", r"F=" + fm(GT['SX'], 2) + "+" + fm(MU_T * GT['SP'], 2), r"F=\boxed{" + fm(F_T, 2) + r"\kN}"),
          lcn(GT), 'La mayor de los casos I y II. Control con el rozamiento cinta--puente: ' + fm(F_ROZ, 2) + r'\,kN, no gobierna.')
   + r"""
\subsection{Fuerza en X al excavar, carro quieto}
""" + paso('Fuerza a sostener con los frenos', al(r"F_E=\frac{\left|\sum V_{X,i}\right|}{\nu}", r"F_E=\boxed{" + fm(F_E, 2) + r"\kN}"),
           lcn(GE) + '; decisión interna D-TR17', 'Sin resistencia a la traslación: el carro no se mueve. La mayor de I-1 y II-1.', picto('F'))
   + r"""
\subsection{Lo que el modelo no tiene}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Efecto & Cómo entra & Origen\\\midrule
Masas rotantes del motor & Se suma con la inercia del rotor del motorreductor elegido & Supuesto S-C01\\
Inclinación de la vía & """ + fm(F_INC1, 3) + r"""\,kN por cada 1\,‰ de pendiente ($1{,}2\sum P\cdot10^{-3}$) & ISO 5049-1 §3.1.7; supuesto S-C02\\
Viento & No hay: todo va bajo la carpa & Proyecto\\\bottomrule
\end{tabularx}\end{center}

\subsection{Par de giro}
""" + paso('Fuerza lateral sobre las pestañas', al(r"H=\frac{\left|\,|\Sigma V_X^{-}|+\mu_t\,\Sigma P^{-}-F/2\,\right|\,t}{b}",
                                                  r"H=\frac{|" + fm(abs(GIT['vx']), 2) + "+" + fm(GIT['pr'], 2) + "-" + fm(fuerza(GIT, MU_T) / 2, 2) + r"|\cdot" + fm(T, 1) + "}{" + fm(BB, 1) + "}",
                                                  r"H=\boxed{" + fm(GIT['H'], 2) + r"\kN}\ \text{por eje}"),
           lcn(GIT) + '; interpretación I-T5', 'Lo que RISA pide en X al riel $z=-750$ (superíndice $-$) menos lo que dan sus 2 motores ($F/2$) gira el carro; lo toman las pestañas de los dos ejes.', picto('H'))
   + r"""{\small Al excavar, contando solo los frenos del lado $z=+750$ (I-T6): $H=""" + fm(GIE['H'], 2) + r"""$\,kN por eje (""" + lcn(GIE) + r""").}
""")

taba = "".join(f"{c} & {', '.join(CONF[c])} & {fm(AT[c]['mu'], 3)} & {fm(AE[c]['mu'], 3)} & {'\\okbox' if max(AT[c]['mu'], AE[c]['mu']) <= MU_A else '\\nobox'}\\\\\n" for c in CONF)
tx.append(r"""
\section{Verificaciones}
\subsection*{Arreglo de ruedas motrices}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r c@{}}\toprule
Ruedas que toman la fuerza & Vínculos de RISA & $\mu$ traslación & $\mu$ excavación & $\le0{,}25$\\\midrule
""" + taba + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize En traslación, con los 4 motores (decisión interna D-TR20), verifica. Al excavar, una rueda del lado $z=-750$ queda con """ + fm(AE['4 ruedas']['Pm'], 1) + r"""\,kN y no sostiene $F_E/4$: por eso se cuentan solo los frenos del lado $z=+750$ (I-T6). Control: con los 4 frenos de $F_E/2$ cada uno, la suma de $\min(\mu P_i,\,F_E/2)$ supera a $F_E$ en """ + fm(CAP4, 2) + r"""\,kN como mínimo.}

\subsection*{Carro frenado en las demás situaciones (control)}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r c@{}}\toprule
Situación (frenos contados: lado $z=+750$) & Estado que gobierna & $\mu_{nec}$ & $\le0{,}25$\\\midrule
""" + "".join(f"{t} & \\textit{{\\footnotesize {lcn(AQ[k])}}} & {fm(AQ[k]['mu'], 3)} & {'\\okbox' if AQ[k]['mu'] <= MU_A else '\\nobox'}\\\\\n" for k, t in (('I-3', 'Traslación del puente, caso I (I-3, LC 16--17)'), ('II-3', 'Traslación del puente, caso II (II-3, LC 46--53 y 125--132)'), ('III-3', 'Limitador fallado, caso III (III-3, LC 56--61)'))) + r"""\bottomrule\end{tabularx}\end{center}
""")
tx.append(chequeo('Adherencia de las ruedas motrices en la traslación', lcn(AT[REC]), f"$\\mu={fm(AT[REC]['mu'], 3)}$", f"$\\mu={fm(MU_A, 2)}$", U_T))
tx.append(paso('Fuerza por rueda motriz', al(r"F_m=\frac{F}{n}", r"F_m=\frac{" + fm(AT[REC]['F'], 2) + "}{" + str(N_D) + "}", r"F_m=\boxed{" + fm(AT[REC]['f'], 2) + r"\kN}"),
               'Interpretación I-T4; decisión interna D-TR20', 'Los cuatro motores, iguales y en un variador, se reparten la fuerza.', picto('mu'))
          + paso('Adherencia necesaria', al(r"\mu_{nec}=\frac{F_m}{P_m}", r"\mu_{nec}=\frac{" + fm(AT[REC]['f'], 2) + "}{" + fm(AT[REC]['Pm'], 1) + "}",
                                            r"\mu_{nec}=\boxed{" + fm(AT[REC]['mu'], 3) + r"}\le0{,}25"),
                 'ISO 5049-1 §3.3.4', f"$P_m$: rueda {AT[REC]['m']}, la menos cargada de las motrices. Control FEM ($\\mu=0{{,}}20$): DCR {fm(AT[REC]['mu'] / MU_A_FEM, 2)}.", picto('P')))
tx.append(chequeo('Adherencia de las ruedas frenadas al excavar', lcn(AE[FRENO]), f"$\\mu={fm(AE[FRENO]['mu'], 3)}$", f"$\\mu={fm(MU_A, 2)}$", U_E))
tx.append(paso('Fuerza por rueda frenada', al(r"F_f=\frac{F_E}{n_f}", r"F_f=\frac{" + fm(AE[FRENO]['F'], 2) + "}{" + str(N_F) + "}", r"F_f=\boxed{" + fm(AE[FRENO]['f'], 2) + r"\kN}"),
               'Interpretación I-T6; decisión interna D-TR17', 'Se cuentan los 2 frenos del lado cargado; los otros 2 suman sin contarse.', picto('mu'))
          + paso('Adherencia necesaria', al(r"\mu_{nec}=\frac{F_f}{P_m}", r"\mu_{nec}=\frac{" + fm(AE[FRENO]['f'], 2) + "}{" + fm(AE[FRENO]['Pm'], 1) + "}",
                                            r"\mu_{nec}=\boxed{" + fm(AE[FRENO]['mu'], 3) + r"}\le0{,}25"),
                 'ISO 5049-1 §3.3.4', f"Control FEM ($\\mu=0{{,}}20$): DCR {fm(AE[FRENO]['mu'] / MU_A_FEM, 2)}.", picto('P'))
          + paso('Par de freno mínimo por rueda', al(r"M_f=F_f\,r", r"M_f=" + fm(F_E / N_F * 1e3, 0) + r"\,\mathrm{N}\cdot" + fm(r, 2) + r"\,\mathrm{m}",
                                                    r"M_f=\boxed{" + fm(M_FR, 0) + r"\,\mathrm{N\,m}}\quad(" + fm(M_FR_MOT, 2) + r"\,\mathrm{N\,m}\ \text{en el eje del motor con}\ i=" + fm(I_REF, 0) + ")"),
                 'Paso 5.3', 'Lo que tiene que sostener el freno de cada uno de los 4 motores con el carro quieto, sin factor de seguridad del freno.'))
tx.append(chequeo('Potencia de cada motor', lcn(GT), f"{fm(P_MOT, 2)}\\,kW", f"{fm(P_SEL, 1)}\\,kW", P_MOT / P_SEL))
tx.append(paso('Potencia en las llantas', al(r"P_{ll}=F\,v", r"P_{ll}=" + fm(F_T, 2) + r"\kN\cdot" + fm(V, 3) + r"\,\mathrm{m/s}", r"P_{ll}=\boxed{" + fm(P_LL, 2) + r"\kW}"),
               'Paso 5.2; requisito R-07', 'Potencia mecánica que llega a la vía.')
          + paso('Potencia de cada motor', al(r"P_m=\frac{P_{ll}}{n\,\eta}", r"P_m=\frac{" + fm(P_LL, 2) + "}{" + str(N_D) + r"\cdot" + fm(ETA, 1) + "}", r"P_m=\boxed{" + fm(P_MOT, 2) + r"\kW}\le" + fm(P_SEL, 1) + r"\kW"),
                 'Supuesto S-C01', f'Se adopta el tamaño IEC siguiente, {fm(P_SEL, 1)}\\,kW; verifica con cualquier motorreductor de rendimiento mayor que {fm(ETA_MIN, 2)}.')
          + paso('Par y velocidad de la rueda', al(r"M_r=\frac{F}{n}\,r=" + fm(M_R, 0) + r"\,\mathrm{N\,m}", r"n_r=\frac{v}{\pi D}=" + fm(N_R, 1) + r"\,\mathrm{rpm}", r"i=\frac{n_m}{n_r}\approx\boxed{" + fm(I_REF, 0) + "}"),
                 'Fabricante: motor de 4 polos a 50 Hz', 'Relación del motorreductor; el variador ajusta la velocidad fina.'))

tx.append(r"""
\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X l@{}}\toprule
ID & Dato & Valor adoptado & Estado\\\midrule
S-C01 & Rendimiento e inercia del motorreductor & $\eta\ge""" + fm(ETA_MIN, 2) + r"""$; inercia a sumar con la hoja del motor & a definir\\
S-C02 & Pendiente de la vía del carro & sin fijar; """ + fm(F_INC1, 3) + r"""\,kN por cada 1\,‰ & a definir\\
S-C04 & Trocha y entre ejes del carro & 1500 y 2500\,mm, nudos del modelo estructural & a verificar\\\bottomrule
\end{tabularx}\end{center}
\textbf{Pendientes:}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Aprobación de la interpretación I-T6.
\item Hoja del motorreductor y del freno elegidos: rendimiento, inercia del rotor y par de freno.
\item Fuerza lateral de giro en la verificación de pestañas (rueda--riel del carro).
\item Corrida del modelo del carro solo con X restringido en M508 y M511, para confirmar el giro (I-T5).
\end{itemize}
""")

porta = portada([(c[0], c[1]) for c in chk], gob,
                [('Cargas', 'RISA-3D V19\\_V2 (contrapeso 35\\,kN), dividido por $\\nu$'), ('Norma', 'ISO 5049-1:1994 (rige); FEM 2.131/2.132 (control)')],
                'memorias/potencia-traslacion-carro/rev-0/calc.py', SUPS)
vals = dict(titulo='Potencia de traslación del carro del redler', subtitulo='Scrapper · ruedas motrices, frenos y motor',
            titulo_corto='Potencia de traslación del carro', rev='0', fecha='14 de diciembre de 2026', clave='')
rc, err, ovf = documento(HERE, 'memoria-potencia-traslacion-carro', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
