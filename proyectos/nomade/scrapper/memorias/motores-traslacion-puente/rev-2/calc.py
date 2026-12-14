"""Memoria motores de traslación del puente, Rev. 2 (cargas V19_V2, contrapeso 35 kN): 4 motores TEM MS112M1-4 de 5,5 kW con caja 1:30 y corona–piñón Z58/Z38 m5 (testera comercial de 80 t).
Fuerza de traslación: suma de las reacciones Z (dirección de traslación) de los apoyos en RISA V19_V2, divididas por ν, tal como salen (reacciones_xyz_v19.py).
FEM 2.131/2.132 (1997) §2-5 tabla T.2-5.1.3, §2-2.3.4 y §2-4.2.1 leídas el 9 dic 2026; ISO 5049-1:1994 §3.3.4 y §5.3 leídas el 9 dic 2026.
Uso: python3 reacciones_xyz_v19.py (una vez) ; python3 calc.py"""
import sys, json, math, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build

R = json.load(open(HERE / 'reacciones_xyz_v19.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.0
CASO = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69), 'S': range(94, 97)}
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
def adher(lcs):
    # 4 motores iguales con el mismo par: cada rueda transmite F/4; manda la rueda menos cargada (D-TR11)
    w = None
    for p, Rp in R.items():
        for lc in lcs:
            rr = Rp[str(lc)]; k = NU(lc)
            f4 = abs(sum(rr[n][2] for n in rr)) / k / N_MOT
            for n in RUEDAS:
                fy = rr[n][1] / k
                if fy > 0 and (w is None or f4 / fy > w['mu']):
                    w = dict(mu=f4 / fy, fz=f4, fy=fy, rueda=n, p=p, lc=lc)
    return w
E = {k: env(v) for k, v in CASO.items()}
E_NU = {k: env(v, False) for k, v in CASO.items()}
A = {k: adher(v) for k, v in CASO.items() if k in ('I', 'II', 'S')}
F_DIS = max(E['I']['F'], E['II']['F'])              # fuerza de traslación de diseño de los motores [kN]
M_REQ_ETA = F_DIS * 1e3 * r / (N_MOT * I_TOT)       # N·m en el eje del motor por η
ETA_MIN = M_REQ_ETA / M_N                           # rendimiento mínimo de la transmisión para no pasar el par nominal
U = {eta: M_REQ_ETA / eta / M_N for eta in (0.9, 0.7, 0.5)}
P_REQ = F_DIS * V_MAX / 60                          # kW en la llanta
U_ADH = max(A['I']['mu'], A['II']['mu']) / MU_ISO; U_ADH_FEM = max(A['I']['mu'], A['II']['mu']) / MU_FEM
AG = A['I'] if A['I']['mu'] > A['II']['mu'] else A['II']
assert 8 < F_DIS < 25 and ETA_MIN < 0.35
print(E, A, 'Mn', M_N, 'ETA_MIN', ETA_MIN, U, 'P', P_REQ, 'Uadh', U_ADH, U_ADH_FEM, 'V_NOM', V_NOM)

def lcnom(k): return f"{E[k]['p'].replace('_', ' / ')}, LC {E[k]['lc']}"
P = dict(titulo='Motores de traslación del puente', subtitulo='Testera comercial de 80 t: 4 motores TEM MS112M1-4 de 5,5 kW, caja 1:30 y corona--piñón Z58/Z38 — fuerzas de RISA V19\\_V2',
         titulo_corto='Motores de traslación del puente', rev='2', fecha='14 de diciembre de 2026', norma_base='FEM 2.131/2.132 (1997) §2-5; ISO 5049-1 §3.3.4 rige la adherencia',
         normas_compl='ISO 5049-1 §5.3; FEM §2-2.3.4 (control de adherencia)', origen_cargas='RISA V19\\_V2 (contrapeso 35\\,kN): reacciones Z e Y, 4 apoyos, / $\\nu$',
         origen_geometria='STEP 10.03 (7 dic 2026): rueda «TS80 - Rueda», banda Ø250', scripts='\\texttt{reacciones\\_xyz\\_v19.py}, \\texttt{calc.py}',
         objeto=('Verificar que los 4 motorreductores de la testera comercial de 80\\,t pueden mover el puente con las fuerzas de traslación de RISA V19\\_V2 (contrapeso de 35\\,kN) '
                 '(par del motor, potencia y velocidad) y que la adherencia rueda--riel alcanza para transmitir esa fuerza.'),
         fuera_alcance='dientes de la corona y el piñón, caja reductora, rodamientos y eje (componentes comerciales del proveedor); freno; variador; rueda--riel (memoria propia).',
         recomendacion=(f"Los motores alcanzan con mucho margen: la fuerza de traslación máxima sin $\\nu$ es {fm(F_DIS,1)}\\,kN y pide en cada motor "
                        f"{fm(M_REQ_ETA,1)}\\,N·m/$\\eta$ contra {fm(M_N,1)}\\,N·m nominales: verifica con cualquier rendimiento de transmisión mayor que {fm(ETA_MIN,2)} "
                        f"(con $\\eta=0{{,}}9$ el uso es {pct(U[0.9])}; con 0,5, {pct(U[0.5])}). La adherencia pide $\\mu={fm(AG['mu'],3)}$ en la rueda más descargada, contra 0,25 de ISO 5049-1 §3.3.4 ({pct(U_ADH)}; control FEM 0,20: {pct(U_ADH_FEM)}). "
                        f"Falta el rendimiento real de la caja 1:30 (S2, S-M02) para cerrar; con cualquier caja de engranajes verifica. Las interpretaciones 1 a 3 esperan la aprobación del responsable."))
B = {}
B['CASOS'] = [fila('(1) Par en el motor', '$M=F\\,r/(n_m\\,i\\,\\eta)\\le M_N$'), fila('(2) Adherencia', '$(F/4)/P_{rueda}\\le\\mu$'), fila('(3) Velocidad', '$v=\\pi D\\,n/i$')]
B['RESUMEN_PORTADA'] = [fila('(1) Par del motor, $\\eta=0{,}9$\\supu{S2 (S-M02)}', pct(U[0.9]), estado(U[0.9])), fila('(1) Rendimiento mínimo necesario', fm(ETA_MIN, 2), '—'),
                        fila('(2) Adherencia, ISO $\\mu=0{,}25$', pct(U_ADH), estado(U_ADH))]
B['REVISIONES'] = [fila('0', '9 de diciembre de 2026', 'Primera emisión, con RISA V19 y la relación de la testera dada por el responsable (9/12).'),
                   fila('1', '11 de diciembre de 2026', 'Cargas de RISA V19\\_V2 con contrapeso de 35\\,kN (datos finales, 9/12). DERECHA-CENTRO de la corrida V19\\_V2\\_Roz (con rozamiento cinta--puente en el caso II). Resultados prácticamente iguales a la Rev.~0.'),
                   fila('2', P['fecha'], 'Revisión independiente (11/12) y datos del responsable (14/12): motor TEM MS112M1-4 de 5,5\\,kW a 1440\\,rpm (cierra S1); velocidad 20\\,m/min (R-06); adherencia rueda por rueda; rige ISO $\\mu=0{,}25$ con FEM 0,20 de control (D-TR11); se quita FEM 3-7 (es contra el arrastre por viento, no de tracción).')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.3.4 ($\\mu=0{,}25$, rige); §5.3 ($\\nu$)', 'Leída el 9/12'),
                     fila('FEM 2.131/2.132 (1997)', '§2-5 y tabla T.2-5.1.3 (casos de carga del mecanismo de traslación); §2-2.3.4 ($\\mu=0{,}20$, control); §2-4.2.1 (roces)', 'Leída el 9/12 y el 14/12 (.md Docling)')]
B['INTERPRETACIONES'] = ['\\item La fuerza que tienen que hacer los motores es la suma de las reacciones Z de los apoyos de RISA en cada combinación, dividida por su $\\nu$: RISA restringe Z en un apoyo por riel (N1 y N2) y esa reacción es la que transmiten las ruedas. — Estado: \\conf.',
                         '\\item Los casos I y II de FEM para el mecanismo (T.2-5.1.3) se toman iguales a los casos estructurales I y II de RISA. El caso III (bloqueo de una rueda, LC 62--65) es una carga que se origina en el deslizamiento de las ruedas y no una fuerza que los motores tengan que vencer: se informa y no se verifica como demanda. — Estado: \\conf.',
                         '\\item Límite del motor: el par nominal $M_N$ (servicio continuo). El arranque con variador puede dar más; no se cuenta. — Estado: lado seguro, \\conf.',
                         '\\item Adherencia: los 4 motores son iguales y el variador les da el mismo par, así que cada rueda transmite $F/4$; manda la rueda con menos carga vertical en esa misma combinación. El $\\mu$ que rige es el de ISO 5049-1 §3.3.4 (0,25); FEM 2-2.3.4 (0,20) va de control. El 0,14 de FEM 3-7 es la seguridad contra el arrastre por viento y no se aplica. — Estado: aprobada (D-TR11, 14/12). RISA restringe la traslación solo en N1 y N2 (N392 y N393 dan $Z=0$): con esa reacción tal cual, N1 llegaría a $Z/Y=0{,}31$. Ese reparto es una condición de borde del modelo, no del mecanismo: con 4 motores iguales cada rueda empuja $F/4$.',
                         '\\item Combinaciones: casos I y II de RISA (LC 8--53) y servicio 94--96. Las LC 97--132 no se usan: no son casos de la ISO para este mecanismo.']
B['TABLA_DATOS'] = [fila('Motores', f'{N_MOT} × TEM MS112M1-4, {fm(P_HP,1)}\\,HP = {fm(P_M/1000,1)}\\,kW, $\\eta_{{mot}}={fm(ETA_MOT*100,1)}$\\,\\%', 'Responsable 14/12'),
                    fila('Velocidad del motor', f'{fm(N_M,0)}\\,rpm (4 polos, 50\\,Hz)', 'Placa (responsable 14/12)'),
                    fila('Velocidad de trabajo', f'{fm(V_MAX,0)}\\,m/min', 'Requisito R-06 (D-TR9)'),
                    fila('Par nominal', f'$M_N=P/\\omega={fm(M_N,2)}$\\,N·m', 'Cálculo'),
                    fila('Reducción', f'$i=30\\cdot58/38={fm(I_TOT,3)}$', 'Responsable 9/12'),
                    fila('Rendimiento de la transmisión', '$\\eta$ desconocido\\supu{S2 (S-M02)}', 'Se da el mínimo necesario'),
                    fila('Rueda', f'banda Ø{fm(D_B,0)}, $r={fm(r*1000,0)}\\mm$', 'D-39; STEP'),
                    fila('Fuerzas', 'reacciones Z e Y de RISA / $\\nu$', 'RISA V19\\_V2, 7 corridas')]
tab = [fila(k if k != 'S' else 'Servicio (94--96)', lcnom(k), fm(E_NU[k]['F'], 2), fm(E[k]['F'], 2), fm(E[k]['Fy'], 1)) for k in ('I', 'II', 'III', 'S')]
body = r"""
% =====================================================================
\section{Factores en juego}
% =====================================================================
Regla del responsable (9/12): se identifica cada factor, por qué entra y si corresponde.
\begin{table}[H]\centering\small\caption{Factores de la verificación de los motores.}
\begin{tabular}{@{}p{2.6cm}p{2.3cm}p{5.4cm}p{2.4cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra acá?\\\midrule
$\nu$ de ISO 5049-1 & I 1,5; II 1,33; III 1,2 & §5.3: seguridad de la estructura; RISA la lleva multiplicando las cargas & No: se quita (/ $\nu$)\\
$\eta$ de la transmisión & desconocido & Pérdidas en la caja 1:30 y la corona--piñón & Sí: se da el mínimo\\
$\mu$ rueda--riel & 0,25 (ISO); 0,20 (FEM) & ISO 5049-1 §3.3.4 rige (D-TR11); FEM 2-2.3.4 control. FEM 3-7 (0,14) no aplica: es contra el arrastre por viento & Sí\\
Margen del motor & $M_N$ & Sin el extra de arranque del variador & Lado seguro\\\bottomrule
\end{tabular}\end{table}
Con las fuerzas tal como salen de RISA (con $\nu$) la fuerza máxima de caso II sería """ + fm(E_NU['II']['F'], 2) + r"""\,kN en lugar de """ + fm(E['II']['F'], 2) + r"""\,kN; el uso del motor subiría en la misma proporción (1,33). Los motores son un mecanismo: el $\nu$ de la estructura no les corresponde.

% =====================================================================
\section{Velocidad}
% =====================================================================
\[ v=\frac{\pi\,D\,n_m}{i}=\frac{\pi\cdot0{,}250\cdot""" + fm(N_M, 0) + r"""}{""" + fm(I_TOT, 3) + r"""}=\resultado{""" + fm(V_NOM, 1) + r"""\,\text{m/min}} \]
Es coherente con la banda de Ø250 (D-39) y la relación total. El requisito de trabajo es 20\,m/min (R-06): el variador baja la frecuencia a unos """ + fm(50 * V_MAX / V_NOM, 1) + r"""\,Hz. Con la banda de Ø300 daría """ + fm(V_NOM * 300 / 250, 1) + r"""\,m/min.

% =====================================================================
\section{Fuerza de traslación}
% =====================================================================
Es la suma de las reacciones Z (dirección de traslación) de los apoyos de la testera en cada combinación de RISA V19\_V2. Incluye lo que cada caso tiene: avance del redler contra la pila e inercia de arranque (caso I), más resistencia a la traslación y esviaje (caso II).
\begin{table}[H]\centering\small\caption{Fuerza de traslación máxima por caso [kN] y carga vertical total en esa combinación.}
\begin{tabular}{@{}llrrr@{}}\toprule
Caso & Corrida y combinación & $F$ con $\nu$ & $F$ sin $\nu$ & $\sum P$ sin $\nu$\\\midrule
""" + "\n".join(tab) + r"""
\bottomrule\end{tabular}\end{table}
Fuerza de diseño de los motores: $F=""" + fm(F_DIS, 2) + r"""$\,kN (caso II, sin $\nu$). El caso III (bloqueo de una rueda, """ + fm(E['III']['F'], 1) + r"""\,kN) sale del deslizamiento de las ruedas y no es demanda de los motores (interpretación 2).

% =====================================================================
\section{Par y potencia del motor}
% =====================================================================
\begin{gather*}
M_N=\frac{P}{\omega}=\frac{""" + fm(P_M, 0) + r"""\,\text{W}}{""" + fm(N_M, 0) + r"""\cdot2\pi/60\,\text{rad/s}}=""" + fm(M_N, 2) + r"""\,\text{N·m}\\
M=\frac{F\,r}{n_m\,i\,\eta}=\frac{""" + fm(F_DIS * 1e3, 0) + r"""\cdot""" + fm(r, 3) + r"""}{4\cdot""" + fm(I_TOT, 3) + r"""\,\eta}=\frac{""" + fm(M_REQ_ETA, 2) + r"""}{\eta}\,\text{N·m}\ \le\ M_N\quad\Rightarrow\quad\eta\ge\resultado{""" + fm(ETA_MIN, 2) + r"""}
\end{gather*}
Unidades: N·m/(1) = N·m. Uso con $\eta=0{,}9$ (reductor de engranajes helicoidales): """ + pct(U[0.9]) + r"""; con $\eta=0{,}7$: """ + pct(U[0.7]) + r"""; con $\eta=0{,}5$ (sinfín de baja eficiencia): """ + pct(U[0.5]) + r""". \cumple\ para cualquier transmisión razonable.

Potencia en la llanta: $F\,v=""" + fm(F_DIS, 2) + r"""\cdot""" + fm(V_MAX / 60, 3) + r"""=""" + fm(P_REQ, 2) + r"""$\,kW contra $4\cdot""" + fm(P_M / 1000, 2) + r"""=""" + fm(4 * P_M / 1000, 2) + r"""$\,kW instalados. Orden de magnitud: con roce de rodadura de ruedas con rodamientos ($\mu\le0{,}01$, FEM 2-4.2.1) mover las """ + fm(E['II']['Fy'] / 9.81, 0) + r"""\,t del puente pide unos """ + fm(0.01 * E['II']['Fy'], 1) + r"""\,kN; el resto de los """ + fm(F_DIS, 1) + r"""\,kN es avance contra la pila, inercia y esviaje.

% =====================================================================
\section{Adherencia rueda--riel}
% =====================================================================
Las 4 ruedas son motrices y los 4 motores, iguales y con el mismo variador, dan el mismo par: cada rueda transmite $F/4$. Manda la rueda con menos carga vertical en la misma combinación (interpretación 4). Rueda más exigida: """ + AG['rueda'] + r""", """ + AG['p'].replace('_', ' / ') + r""", LC """ + str(AG['lc']) + r""" (sin $\nu$):
\[ \mu_{nec}=\frac{F/4}{P_{rueda}}=\frac{""" + fm(AG['fz'], 2) + r"""}{""" + fm(AG['fy'], 1) + r"""}=""" + fm(AG['mu'], 3) + r"""\ \le\ 0{,}25\ (\text{ISO 5049-1 §3.3.4})\quad(\resultado{""" + pct(U_ADH) + r"""})\quad""" + estado(U_ADH) + r""" \]
Unidades: kN/kN = 1. Control FEM 2-2.3.4 ($\mu=0{,}20$): """ + pct(U_ADH_FEM) + r""" """ + estado(U_ADH_FEM) + r""". Caso I: $\mu=""" + fm(A['I']['mu'], 3) + r"""$ (rueda """ + A['I']['rueda'] + r"""); caso II: $\mu=""" + fm(A['II']['mu'], 3) + r"""$ (rueda """ + A['II']['rueda'] + r"""); servicio 94--96: $\mu=""" + fm(A['S']['mu'], 3) + r"""$. La rueda se descarga cuando el carro con el contrapeso de 35\,kN está en el extremo opuesto.
"""
B['TABLA_RESUMEN'] = [fila('Velocidad, 1440\\,rpm', f'{fm(V_NOM,1)} m/min (trabajo {fm(V_MAX,0)})', '\\cumple'),
                      fila('(1) Par, $\\eta=0{,}9$ / 0,5', f'{pct(U[0.9])} / {pct(U[0.5])}', estado(U[0.5])), fila('Rendimiento mínimo', fm(ETA_MIN, 2), '—'),
                      fila('(2) Adherencia, ISO (FEM)', f"{pct(U_ADH)} ({pct(U_ADH_FEM)})", estado(U_ADH)),
                      fila('Potencia en llanta', f'{fm(P_REQ,2)} de {fm(4*P_M/1000,1)} kW', '\\cumple')]
B['PENDIENTES'] = ['\\item Hoja de datos del motorreductor (proveedor de la testera): rendimiento de la caja 1:30 y par de arranque (S2).',
                   '\\item Dientes de la corona y el piñón Z58/Z38 m5: los garantiza el proveedor; no se verifican acá.',
                   '\\item Freno y rampa de frenado: fuera de esta memoria (topes de fin de vía).', '\\item Revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{reacciones\\_xyz\\_v19.py}: reacciones X, Y, Z de los 4 apoyos en las 7 corridas V19\\_V2 (bloque de reacciones).', '\\item \\texttt{calc.py}: cálculo y memoria, con autocontrol (\\texttt{assert}).']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2 y relación del responsable'), fila('Cláusulas', 'FEM e ISO leídas en la sesión'), fila('Unidades', 'Hecho'),
                  fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho (velocidad y roce de rodadura)'), fila('Revisión independiente', 'Pendiente'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1 (S-M01)', dato='Velocidad nominal del motor', valor='1440 rpm (TEM MS112M1-4)', fuente='Responsable 14/12', impacto='Par nominal', estado='cerrado'),
       dict(id='S2 (S-M02)', dato='Rendimiento de la transmisión', valor=f'desconocido; mínimo {fm(ETA_MIN,2)}', fuente='Sin hoja de datos', impacto='Par del motor', estado='a verificar'),
       dict(id='S-023', dato='Entre ejes de la testera', valor='3000 mm en RISA; 2594 mm en el STEP', fuente='STEP (13/12); se usan las reacciones de RISA tal cual (D-46)', impacto='Reparto entre ruedas (adherencia)', estado='cerrado'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv', impacto='Lectura de las reacciones', estado='a verificar')]
(HERE / 'marca').mkdir(exist_ok=True); shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
build(str(HERE), 'memoria-motores-traslacion-puente-rev2', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
