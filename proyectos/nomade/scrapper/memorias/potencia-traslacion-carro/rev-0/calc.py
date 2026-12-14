"""Memoria potencia de traslación del carro del redler, Rev. 0 (cargas RISA V19_V2, contrapeso 35 kN).
Fuerza de traslación: suma de los cortes en X (dirección de traslación del carro, eje local y) de los 4 vínculos de rueda M508–M511, divididos por ν, tal como salen de RISA (cargas_carro_v19v2.py),
más la resistencia a la traslación de ISO 5049-1 §3.2.5 b) (0,03·ΣP), que el modelo no tiene para el carro.
ISO 5049-1:1994 §3.1.6.2, §3.1.7, §3.2.5, §3.3.4 y §5.3, y FEM 2.131/2.132 (1997) §2-2.1.6, §2-2.2.5, §2-2.3.4, §2-4.2.1 y T.2-5.1.3, leídas el 14 dic 2026.
Uso: python3 cargas_carro_v19v2.py (una vez) ; python3 calc.py"""
import sys, json, math, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build

C = json.load(open(HERE / 'cargas_carro_v19v2.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.0
CASO = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69), 'S': range(94, 97)}
B = ('M508', 'M509', 'M510', 'M511')
POS = {'M508': (-1250, 750), 'M509': (-1250, -750), 'M510': (1250, -750), 'M511': (1250, 750)}   # nudos de RISA (x, z) [mm]
CONF = {'4 ruedas': B, '2 del lado z = +750': ('M508', 'M511'), '2 del lado z = −750': ('M509', 'M510'), '2 en diagonal': ('M508', 'M510')}
REC = '2 del lado z = +750'

# ---------------- datos
V_MAX = 20.0                 # m/min, R-07 (D-43, D-TR9)
A_R08 = V_MAX / 60 / 10      # m/s², rampa de 10 s (R-08)
D_R = 200.0                  # mm, rueda Demag DRS 200 (rueda–riel del carro Rev. 4; catálogo Demag)
r = D_R / 2000               # m
MU_T, MU_T_FEM = 0.03, 0.01  # ISO 5049-1 §3.2.5 b) (rige); FEM 2-4.2.1 ruedas con rodamientos, máximo (control)
MU_ISO, MU_FEM = 0.25, 0.20  # adherencia: ISO §3.3.4 (rige, D-TR11); FEM 2-2.3.4 (control)
N_M = 1440.0                 # rpm de un motor de 4 polos a 50 Hz (referencia para la relación; el motor se elige acá)
IEC = (0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3.0, 4.0)
G = 9.81
TROCHA = 1.5                 # m, entre los dos rieles del carro (z = ±750 en RISA)
BASE = 2.5                   # m, entre ejes de rueda (x = ±1250 en RISA)

def X(e): return sum(e[m]['I'][1] for m in B)      # local y = X global (verificado con BLC 15 «inercia carro X»)
def Pv(e): return {m: e[m]['I'][0] for m in B}     # local x = vertical (axial del vínculo)
def ee(p, lc): return {m: C[p]['E'][m][str(lc)] for m in B}

# ---------------- desglose por carga básica (pares de combinaciones que solo cambian un signo; RISA lineal: se reconstruye la LC 8)
PD = 'IZQUIERDA_35'
Xs = lambda lc: X(ee(PD, lc))
DES = dict(BASE=(Xs(16) + Xs(17)) / 3, I15=(Xs(14) - Xs(15)) / 3, L7=(Xs(16) - Xs(17)) / 3, B7=(Xs(10) - Xs(9)) / 3,
           B21=(Xs(42) - Xs(44)) / 2.66, B6=(Xs(12) - Xs(16)) / 1.5)
REC8 = 1.5 * (DES['BASE'] + DES['B6'] + DES['B7'] + DES['L7'])
assert abs(REC8 - Xs(8)) < 0.1, (REC8, Xs(8))
P16 = sum(Pv(ee(PD, 16)).values()) / 1.5
A_RISA = abs(DES['I15']) / P16 * G

# ---------------- fuerza de traslación por caso: RISA / ν + 0,03·ΣP (interpretación 2)
def env(lcs, roz=MU_T):
    best = None
    for p in C:
        for lc in lcs:
            e = ee(p, lc); k = NU(lc); P = sum(Pv(e).values()) / k
            Fx = abs(X(e)) / k; F = Fx + roz * P
            if best is None or F > best['F']:
                best = dict(F=F, Fx=Fx, P=P, p=p, lc=lc)
    return best
E = {k: env(v) for k, v in CASO.items()}
E_FEM = env(range(42, 54))       # control: caso II sin II-1 (excavación anormal, FEM 2-2.2.4 no figura en T.2-5.1.3 para el accionamiento)
F_DIS = max(E['I']['F'], E['II']['F'])

# ---------------- adherencia por configuración de ruedas motrices: motores iguales con un variador, cada motriz transmite F/n (D-TR11)
def adher(dr, lcs):
    w = None
    for p in C:
        for lc in lcs:
            e = ee(p, lc); k = NU(lc); P = {m: v / k for m, v in Pv(e).items()}
            F = abs(X(e)) / k + MU_T * sum(P.values())
            for m in dr:
                mu = F / len(dr) / P[m] if P[m] > 0 else float('inf')
                if w is None or mu > w['mu']:
                    w = dict(mu=mu, f=F / len(dr), P=P[m], m=m, p=p, lc=lc)
    return w
AD = {c: {k: adher(dr, CASO[k]) for k in ('I', 'II')} for c, dr in CONF.items()}
ADG = {c: max(v.values(), key=lambda w: w['mu']) for c, v in AD.items()}
U_ADH = ADG[REC]['mu'] / MU_ISO; U_ADH_FEM = ADG[REC]['mu'] / MU_FEM
N_D = len(CONF[REC])
# giro por traccionar un solo riel (interpretación 6): RISA restringe X en las 4 ruedas; con motrices solo en z = +750, las fuerzas X que RISA da en las ruedas
# del lado z = −750 (más su roce 0,03·P) no las puede tomar ese lado: su momento respecto del riel motriz lo toman las pestañas de los dos ejes, H = M/b
def giro():
    w = None
    for p in C:
        for lc in range(8, 54):
            e = ee(p, lc); k = NU(lc)
            vx = (e['M509']['I'][1] + e['M510']['I'][1]) / k; pr = MU_T * (e['M509']['I'][0] + e['M510']['I'][0]) / k
            M = (abs(vx) + abs(pr)) * TROCHA
            if w is None or M > w['M']:
                w = dict(M=M, H=M / BASE, vx=vx, pr=pr, p=p, lc=lc)
    return w
GI = giro(); H_GIRO = GI['H']
H_COTA = F_DIS * TROCHA / BASE   # solo tracción, toda la resistencia en el riel no motriz (comparación)
ROZ = 'DERECHA-CENTRO_Roz_35'
F_ROZ = max(abs(X(ee(ROZ, lc))) / 1.33 + MU_T * sum(Pv(ee(ROZ, lc)).values()) / 1.33 for lc in range(97, 133))

# ---------------- potencia y motor
P_LL = F_DIS * V_MAX / 60                       # kW en las llantas
P_EJE = {eta: P_LL / eta for eta in (0.9, 0.7)} # kW en los ejes de los motores (total)
P_MOT = {eta: P_EJE[eta] / N_D for eta in P_EJE}
M_RUEDA = F_DIS / N_D * r * 1e3                  # N·m en el eje de cada rueda motriz
N_R = V_MAX / (math.pi * D_R / 1000)             # rpm de la rueda
I_REF = N_M / N_R
P_SEL = min(p for p in IEC if p >= P_MOT[0.7])
ETA_SEL = P_LL / N_D / P_SEL                     # rendimiento mínimo con el motor elegido
F_J01 = N_D * 0.01 * A_R08 * I_REF**2 / r**2 / 1e3   # kN por cada 0,01 kg·m² de rotor
F_INC1 = E['II']['P'] * 1e-3 * 1.2               # kN por cada 1 ‰ de pendiente (ISO §3.1.7, +20 %)
assert 3 < F_DIS < 12 and 0.1 < A_RISA < 0.25 and ADG['4 ruedas']['mu'] > MU_ISO and U_ADH < 1 and ETA_SEL < 0.7
print('RES', GI, H_COTA, F_ROZ, DES, A_RISA, {k: (round(v['F'], 2), round(v['Fx'], 2), v['p'], v['lc']) for k, v in E.items()}, E_FEM['F'],
      {c: round(w['mu'], 3) for c, w in ADG.items()}, P_LL, P_EJE, P_MOT, P_SEL, ETA_SEL, M_RUEDA, I_REF, F_J01, F_INC1, H_GIRO)

def lcn(w): return f"{w['p'].replace('_', ' / ')}, LC {w['lc']}"
P = dict(titulo='Potencia de traslación del carro del redler', subtitulo='Carro sobre la barra □2¼″: fuerzas de RISA V19\\_V2, ruedas motrices y motor',
         titulo_corto='Potencia de traslación del carro', rev='0', fecha='14 de diciembre de 2026',
         norma_base='ISO 5049-1 §3.2.5 y §3.3.4 (rige); FEM 2.131 §2-4 y §2-5',
         normas_compl='ISO 5049-1 §3.1.6.2, §3.1.7 y §5.3; FEM §2-2.3.4 y §2-4.2.1 (control)',
         origen_cargas='RISA V19\\_V2 (contrapeso 35\\,kN): 4 vínculos de rueda M508--M511, / $\\nu$',
         origen_geometria='Nudos de RISA (trocha 1500, entre ejes 2500; S3); rueda DRS 200', scripts='\\texttt{cargas\\_carro\\_v19v2.py}, \\texttt{calc.py}',
         objeto=('Calcular la potencia que pide la traslación del carro del redler, elegir cuántas ruedas son motrices y dar la potencia, el par y la relación del motorreductor, '
                 'con las fuerzas de RISA V19\\_V2 y la resistencia a la traslación de ISO 5049-1.'),
         fuera_alcance='caja reductora, rodamientos y eje (comerciales); freno; variador; rueda--riel y pestañas (memoria propia); topes del carro.',
         recomendacion=(f"Depende de las interpretaciones 1, 2, 3 y 6 (a aprobar). Dos ruedas motrices, las del lado más cargado (z = +750 en RISA), con dos motorreductores iguales de {fm(P_SEL,1)}\\,kW en un variador. "
                        f"La traslación pide {fm(F_DIS,2)}\\,kN y {fm(P_LL,2)}\\,kW en las llantas; con $\\eta=0{{,}}7$, {fm(P_MOT[0.7],2)}\\,kW por motor. "
                        f"La adherencia pide $\\mu={fm(ADG[REC]['mu'],3)}$ contra 0,25 de ISO ({pct(U_ADH)}). Con las 4 ruedas motrices no alcanza: "
                        f"en el caso I la rueda del lado opuesto queda con {fm(AD['4 ruedas']['I']['P'],1)}\\,kN y pediría $\\mu={fm(AD['4 ruedas']['I']['mu'],2)}$. "
                        f"Par en cada rueda motriz {fm(M_RUEDA,0)}\\,N·m a {fm(N_R,1)}\\,rpm (relación $\\approx{fm(I_REF,0)}$ con un motor de 4 polos)."))
BL = {}
BL['CASOS'] = [fila('(1) Fuerza', '$F=|\\sum V_X|/\\nu+0{,}03\\sum P$'), fila('(2) Adherencia', '$(F/n)/P_{rueda}\\le\\mu$'), fila('(3) Potencia', '$P=F\\,v/\\eta$')]
BL['RESUMEN_PORTADA'] = [fila('(1) Fuerza de traslación', f'{fm(F_DIS,2)} kN', '—'), fila('(2) Adherencia, 2 motrices', pct(U_ADH), estado(U_ADH)),
                         fila('(3) Potencia por motor, $\\eta=0{,}7$', f'{fm(P_MOT[0.7],2)} de {fm(P_SEL,1)} kW', estado(P_MOT[0.7] / P_SEL))]
BL['REVISIONES'] = [fila('0', P['fecha'], 'Primera emisión, a pedido del responsable (14/12).')]
BL['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.1.6.2 (inercia); §3.1.7 (inclinación, +20\\,\\%); §3.2.5 b) (traslación, $\\mu=0{,}03$, rige); §3.3.4 ($\\mu=0{,}25$, rige); §5.3 ($\\nu$)', 'Leída el 14/12'),
                      fila('FEM 2.131/2.132 (1997)', 'T.2-5.1.3 (casos del mecanismo de traslación); §2-2.1.6 (inercia); §2-2.3.4 ($\\mu=0{,}20$, control); §2-4.2.1 (roces del mecanismo, control)', 'Leída el 14/12 (.md Docling)')]
BL['INTERPRETACIONES'] = [
    '\\item La fuerza de los motores es la suma de los cortes en X de los 4 vínculos de rueda de RISA (M508--M511), dividida por su $\\nu$: es la fuerza que el carro le pasa a la vía en la dirección de traslación. Es el mismo criterio que el del puente (D-TR12). — Estado: \\textbf{a aprobar}.',
    '\\item El modelo no tiene resistencia a la traslación del carro (el puente sí: BLC 35). Se suma $0{,}03\\sum P$ (ISO §3.2.5 b) en cada combinación, sin $\\nu$; FEM T.2-5.1.3 pone el roce en los casos I y II del mecanismo. — Estado: \\textbf{a aprobar}.',
    '\\item Casos: I y II de RISA (LC 8--53), como en el puente (D-TR12). El II-1 (LC 18--41) trae la excavación anormal; FEM T.2-5.1.3 no la pone entre las cargas del accionamiento. Se deja dentro, del lado seguro; sin ella el caso II da ' + fm(E_FEM['F'], 2) + '\\,kN. El caso III (choques) no es demanda del motor. El bloqueo de una rueda (2-2.3.4, $\\mu=0{,}20$) FEM lo pone en el caso II del accionamiento: con él se dimensiona la transmisión (pendiente). Las LC 97--132 (corrida DERECHA-CENTRO\\_Roz, casos II con el rozamiento cinta--puente invertido) se controlaron: ' + fm(F_ROZ, 2) + '\\,kN, no gobiernan. — Estado: \\textbf{a aprobar}.',
    '\\item Adherencia: motores iguales con un variador, cada rueda motriz transmite $F/n$ y manda la menos cargada de la misma combinación (D-TR11). — Estado: criterio aprobado para el puente (D-TR11).',
    '\\item Límite del motor: potencia nominal en servicio continuo, sin el extra de arranque del variador. — Estado: lado seguro.',
    '\\item Giro con 2 motrices de un solo riel: RISA restringe X en las 4 ruedas; con motrices solo en $z=+750$, las fuerzas X que RISA da en las ruedas del otro riel, más su roce, las toman las pestañas de los dos ejes como un par: $H=M/b$. Es una lectura de las fuerzas de RISA con otra condición de borde, no un modelo propio; se confirma con una corrida del modelo del carro solo con X restringido en M508 y M511 (CLAUDE.md la admite). — Estado: \\textbf{a aprobar}.']
BL['TABLA_DATOS'] = [fila('Velocidad de trabajo', f'{fm(V_MAX,0)}\\,m/min', 'R-07 (D-43, D-TR9)'), fila('Rampa', f'10\\,s; $a={fm(A_R08,4)}$\\,m/s²', 'R-08'),
                     fila('Rueda', f'Demag DRS 200, Ø{fm(D_R,0)}', 'Rueda--riel del carro Rev. 4'), fila('Geometría', 'trocha 1500; entre ejes 2500', 'Nudos de RISA'),
                     fila('Resistencia a la traslación', '$\\mu=0{,}03$ (ISO); 0,01 (FEM, control)', 'ISO §3.2.5 b); FEM 2-4.2.1'),
                     fila('Adherencia', '$\\mu=0{,}25$ (ISO); 0,20 (FEM, control)', 'ISO §3.3.4; FEM 2-2.3.4 (D-TR11)'),
                     fila('Fuerzas', 'cortes X y axiles de M508--M511 / $\\nu$', 'RISA V19\\_V2, 7 corridas')]
tabc = [fila(k if k != 'S' else 'Servicio (94--96)', lcn(E[k]), fm(E[k]['Fx'], 2), fm(E[k]['P'], 1), fm(MU_T * E[k]['P'], 2), fm(E[k]['F'], 2)) for k in ('I', 'II', 'III', 'S')]
taba = [fila(c, ', '.join(CONF[c]), fm(ADG[c]['mu'], 3), f"{ADG[c]['m']} ({fm(ADG[c]['P'],1)} kN)", lcn(ADG[c]), estado(ADG[c]['mu'] / MU_ISO)) for c in CONF]
body = r"""
% =====================================================================
\section{Factores en juego}
% =====================================================================
\begin{table}[H]\centering\small\caption{Factores de la potencia del carro.}
\begin{tabular}{@{}p{2.6cm}p{2.3cm}p{5.4cm}p{2.4cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra acá?\\\midrule
$\nu$ de ISO 5049-1 & I 1,5; II 1,33; III 1,2 & §5.3: seguridad de la estructura; RISA la lleva en las cargas & No: se quita (/ $\nu$)\\
$\eta$ de la transmisión & a elegir & Pérdidas del motorreductor & Sí: 0,9 y 0,7\\
$\mu$ de traslación & 0,03 & ISO §3.2.5 b) & Sí (se suma)\\
$\mu$ rueda--riel & 0,25 (ISO); 0,20 (FEM) & ISO §3.3.4 rige (D-TR11) & Sí\\\bottomrule
\end{tabular}\end{table}

% =====================================================================
\section{Fuerza de traslación}
% =====================================================================
\subsection{Qué carga trae cada combinación}
RISA es lineal: dos combinaciones que solo cambian el signo de una carga básica dan, restadas, su efecto. Fuerza X de los 4 vínculos (corrida IZQUIERDA, sin $\nu$). Control: se reconstruye la LC 8 (""" + fm(REC8, 2) + r"""\,kN contra """ + fm(Xs(8), 2) + r"""\,kN del reporte).
\begin{table}[H]\centering\small\caption{Fuerza X por carga básica de RISA [kN], sin $\nu$.}
\begin{tabular}{@{}p{5.6cm}p{3.2cm}rp{3.2cm}@{}}\toprule
Carga básica & Combinaciones & $F_X$ & Comentario\\\midrule
Pesos (L1, L4) & (LC 16 + LC 17)/3 & """ + fm(abs(DES['BASE']), 2) + r""" & —\\
Inercia de arranque X del carro (BLC 15) & (LC 14 − LC 15)/3 & """ + fm(abs(DES['I15']), 2) + r""" & $a=""" + fm(A_RISA, 3) + r"""$\,m/s²\\
Excavación lateral X normal (BLC 7) & (LC 10 − LC 9)/3 & """ + fm(abs(DES['B7']), 2) + r""" & ISO §3.1.4\\
Excavación normal y avance Z (BLC 6 + 8) & (LC 12 − LC 16)/1,5 & """ + fm(abs(DES['B6']), 2) + r""" & —\\
Esviaje del carro (BLC 21) & (LC 42 − LC 44)/2,66 & """ + fm(abs(DES['B21']), 2) + r""" & Transversal\\
Inercia Z, puente y carro (L7) & (LC 16 − LC 17)/3 & """ + fm(abs(DES['L7']), 2) + r""" & Transversal\\\bottomrule
\end{tabular}\end{table}
La inercia de RISA usa $a=""" + fm(A_RISA, 3) + r"""$\,m/s²; la rampa real (R-08) da """ + fm(A_R08, 4) + r"""\,m/s², """ + fm(A_RISA / A_R08, 1) + r""" veces menos: queda del lado seguro.

\subsection{Fuerza por caso}
\[ F=\frac{\left|\sum V_X\right|}{\nu}+0{,}03\,\frac{\sum P}{\nu} \]
\begin{table}[H]\centering\small\caption{Fuerza de traslación del carro por caso [kN], sin $\nu$ (interpretaciones 1 a 3).}
\begin{tabular}{@{}llrrrr@{}}\toprule
Caso & Corrida y combinación & $|\sum V_X|$ & $\sum P$ & $0{,}03\sum P$ & $F$\\\midrule
""" + "\n".join(tabc) + r"""
\bottomrule\end{tabular}\end{table}
Fuerza de diseño: $F=\max(F_I,F_{II})=\resultado{""" + fm(F_DIS, 2) + r"""\,\text{kN}}$ (""" + lcn(E['II'] if E['II']['F'] >= E['I']['F'] else E['I']) + r"""). Sin la excavación anormal (control FEM): """ + fm(E_FEM['F'], 2) + r"""\,kN. Orden de magnitud: la carga vertical total sobre las ruedas en servicio es $\sum P=""" + fm(E['S']['P'], 1) + r"""$\,kN (carro, redler, contrapeso y material); con el roce de FEM para ruedas con rodamientos (0,01; si las ruedas los tienen) moverla pide """ + fm(MU_T_FEM * E['S']['P'], 2) + r"""\,kN; el resto es excavación lateral, inercia y el 0,03 de ISO.

\subsection{Lo que RISA no tiene}
\begin{description}
\item[Masas rotantes.] $F_J=n\,J\,a\,i^2/r^2$: por cada 0,01\,kg·m² de rotor, """ + fm(F_J01, 3) + r"""\,kN con 2 motores y $i\approx""" + fm(I_REF, 0) + r"""$. Se cierra con la hoja del motor elegido.
\item[Inclinación.] ISO §3.1.7: por cada 1\,‰ de pendiente, $""" + fm(E['II']['P'], 1) + r"""\cdot0{,}001\cdot1{,}2=""" + fm(F_INC1, 3) + r"""$\,kN. La vía del carro sigue la flecha del puente; falta fijar la pendiente admisible (S2).
\item[Viento.] Bajo la carpa: no hay.
\end{description}

% =====================================================================
\section{Ruedas motrices y adherencia}
% =====================================================================
Motores iguales con un variador: cada rueda motriz transmite $F/n$; manda la menos cargada de la misma combinación (D-TR11). Se prueban cuatro arreglos:
\begin{table}[H]\centering\small\caption{Adherencia necesaria por arreglo de ruedas motrices (casos I y II, sin $\nu$).}
\begin{tabular}{@{}p{2.6cm}p{2.3cm}rp{2.3cm}p{3.6cm}l@{}}\toprule
Motrices & Vínculos & $\mu_{nec}$ & Rueda que manda & Corrida y LC & ISO 0,25\\\midrule
""" + "\n".join(taba) + r"""
\bottomrule\end{tabular}\end{table}
Con 4 motrices no alcanza: cuando el redler excava, el carro se apoya sobre el lado z = +750 y las ruedas del otro lado quedan casi descargadas. Las dos ruedas del lado cargado sí alcanzan:
\[ \mu_{nec}=\frac{F/2}{P_{rueda}}=\frac{""" + fm(ADG[REC]['f'], 2) + r"""}{""" + fm(ADG[REC]['P'], 1) + r"""}=""" + fm(ADG[REC]['mu'], 3) + r"""\ \le\ 0{,}25\quad(\resultado{""" + pct(U_ADH) + r"""})\quad""" + estado(U_ADH) + r""" \]
Control FEM 2-2.3.4 ($\mu=0{,}20$): """ + pct(U_ADH_FEM) + r""". Unidades: kN/kN = 1.

Traccionar un solo riel genera un par de giro que toman las pestañas de los dos ejes (interpretación 6). RISA restringe X en las 4 ruedas; las fuerzas X que da en las ruedas del riel $z=-750$ (M509 y M510), más su roce, son las que ese riel ya no puede tomar. Máximo: """ + lcn(GI) + r""", $\sum V_X=""" + fm(GI['vx'], 2) + r"""$\,kN y roce """ + fm(GI['pr'], 2) + r"""\,kN:
\[ H=\frac{M}{b}=\frac{(""" + fm(abs(GI['vx']), 2) + r"""+""" + fm(abs(GI['pr']), 2) + r""")\cdot1{,}5}{2{,}5}=\resultado{""" + fm(H_GIRO, 2) + r"""\,\text{kN por eje}} \]
Unidades: kN·m/m = kN. Incluye el par del esviaje y de la inercia que RISA reparte con fuerzas X opuestas en los dos rieles. Solo por la tracción, con toda la resistencia en el riel no motriz, sería $F\,t/b=""" + fm(H_COTA, 2) + r"""$\,kN. Esta fuerza lateral entra en la verificación de pestañas de la rueda--riel del carro y se confirma con la corrida del carro solo con X restringido en las ruedas motrices.

% =====================================================================
\section{Potencia, par y motor}
% =====================================================================
\begin{gather*}
P_{llanta}=F\,v=""" + fm(F_DIS, 2) + r"""\,\text{kN}\cdot""" + fm(V_MAX / 60, 3) + r"""\,\text{m/s}=\resultado{""" + fm(P_LL, 2) + r"""\,\text{kW}}\\
P_{motor}=\frac{P_{llanta}}{n\,\eta}=""" + fm(P_MOT[0.9], 2) + r"""\,\text{kW}\ (\eta=0{,}9)\qquad""" + fm(P_MOT[0.7], 2) + r"""\,\text{kW}\ (\eta=0{,}7)\\
M_{rueda}=\frac{F}{n}\,r=\frac{""" + fm(F_DIS * 1e3, 0) + r"""}{2}\cdot""" + fm(r, 3) + r"""=""" + fm(M_RUEDA, 0) + r"""\,\text{N·m}\qquad n_{rueda}=\frac{v}{\pi D}=""" + fm(N_R, 1) + r"""\,\text{rpm}
\end{gather*}
Unidades: kN·m/s = kW; N·m. Motor recomendado: """ + fm(P_SEL, 1) + r"""\,kW (tamaño IEC siguiente a """ + fm(P_MOT[0.7], 2) + r"""\,kW); verifica con cualquier motorreductor de rendimiento mayor que """ + fm(ETA_SEL, 2) + r""". Con un motor de 4 polos (1440\,rpm a 50\,Hz) la relación es $i\approx""" + fm(I_REF, 0) + r"""$; el variador ajusta la velocidad. Si se usa el cabezal FORVIS, el par se recalcula con su diámetro.
"""
BL['TABLA_RESUMEN'] = [fila('(1) Fuerza de traslación', f'{fm(F_DIS,2)} kN', '—'),
                       fila('(2) Adh., 4 motrices', f"$\\mu={fm(ADG['4 ruedas']['mu'],2)}$", estado(ADG['4 ruedas']['mu'] / MU_ISO)),
                       fila('(2) Adherencia, 2 motrices', f'{pct(U_ADH)} ({pct(U_ADH_FEM)})', estado(U_ADH)),
                       fila('(3) Potencia en llanta', f'{fm(P_LL,2)} kW', '—'),
                       fila('(3) Motor, $\\eta=0{,}7$', f'{fm(P_MOT[0.7],2)} de {fm(P_SEL,1)} kW', estado(P_MOT[0.7] / P_SEL))]
BL['PENDIENTES'] = ['\\item Aprobación de las interpretaciones 1 a 3 y del arreglo de ruedas motrices.',
                    '\\item Hoja del motorreductor elegido: rendimiento e inercia del rotor (S1).', '\\item Pendiente admisible de la vía del carro (S2).',
                    f'\\item Fuerza lateral de giro ({fm(H_GIRO,2)}\\,kN por eje) en la verificación de pestañas (rueda--riel del carro).',
                    '\\item Si se elige el cabezal FORVIS: diámetro de su rueda para el par y la relación.', '\\item Transmisión al par de deslizamiento de la rueda, $0{,}20\\,P$ (FEM T.2-5.1.3 caso II, 2-2.3.4).', '\\item Corrida del modelo del carro solo con X restringido en M508 y M511, para confirmar el giro (interpretación 6).', '\\item Revisión independiente y revisión del responsable.']
BL['SCRIPTS'] = ['\\item \\texttt{cargas\\_carro\\_v19v2.py}: esfuerzos de los 4 vínculos de rueda en las 7 corridas V19\\_V2.', '\\item \\texttt{calc.py}: cálculo y memoria, con autocontrol (\\texttt{assert}).']
BL['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2 y requisitos R-07, R-08'), fila('Cláusulas', 'ISO y FEM leídas en la sesión'), fila('Unidades', 'Hecho'),
                   fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho (roce de rodadura y reconstrucción de la LC 8)'), fila('Revisión independiente', 'Pendiente'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1 (S-C01)', dato='Rendimiento e inercia del motorreductor del carro', valor=f'a elegir; verifica con η ≥ {fm(ETA_SEL,2)}', fuente='Motor no elegido', impacto='Potencia y arranque', estado='a definir'),
       dict(id='S2 (S-C02)', dato='Pendiente de la vía del carro', valor=f'sin fijar; {fm(F_INC1,3)} kN por cada 1 ‰', fuente='Falta el requisito', impacto='Fuerza de traslación', estado='a definir'),
       dict(id='S3 (S-C04)', dato='Trocha y entre ejes del carro', valor='1500 y 2500 mm', fuente='Nudos de RISA; sin STEP del carro (10.04) cotejado', impacto='Giro y reparto', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato; eje local y = X verificado con la BLC 15', fuente='supuestos.csv', impacto='Lectura de las fuerzas', estado='a verificar')]
(HERE / 'marca').mkdir(exist_ok=True); shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
build(str(HERE), 'memoria-potencia-traslacion-carro-rev0', P, BL, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
