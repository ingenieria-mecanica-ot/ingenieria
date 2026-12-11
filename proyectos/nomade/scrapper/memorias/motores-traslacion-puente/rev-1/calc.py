"""Memoria motores de traslación del puente, Rev. 1 (cargas V19_V2, contrapeso 35 kN): 4 motorreductores de 7,5 HP con caja 1:30 y corona–piñón Z58/Z38 m5 (testera comercial de 80 t).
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
P_HP = 7.5; P_M = P_HP * 745.7            # W (1 HP = 745,7 W)
N_MOT = 4                                  # 4 ruedas, las 4 motrices (ESTADO §3; DESCARTES: 2 motrices no alcanzan)
I_RED, Z1, Z2 = 30.0, 38, 58               # caja 1:30 y piñón Z38 / corona Z58, m5 (responsable, 9/12)
I_TOT = I_RED * Z2 / Z1
D_B = 250.0                                # banda de rodadura (D-39)
N_M = 1450.0                               # rpm, motor de 4 polos a 50 Hz (SUPUESTO S1)
V_MAX = 25.0                               # m/min (registro; D-40)
MU_FEM, MU_ISO, MU_EST = 0.20, 0.25, 0.14  # FEM 2-2.3.4 (deslizamiento de ruedas motrices); ISO 5049-1 §3.3.4; FEM 3-7 (estático, ruedas motrices)
r = D_B / 2000                             # m
M_N = P_M / (N_M * 2 * math.pi / 60)       # N·m nominal del motor
V_NOM = math.pi * D_B / 1000 * N_M / I_TOT # m/min a velocidad nominal del motor
assert abs(I_TOT - 45.789) < 0.01 and abs(M_N - 36.83) < 0.05 and 24 < V_NOM < 26

# ---------------- fuerzas de traslación (sin ν) y adherencia por riel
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
    w = None
    for p, Rp in R.items():
        for lc in lcs:
            rr = Rp[str(lc)]; k = NU(lc)
            for riel, (a, b) in RIEL.items():
                fz = abs(rr[a][2] + rr[b][2]) / k; fy = (rr[a][1] + rr[b][1]) / k
                if w is None or fz / fy > w['mu']:
                    w = dict(mu=fz / fy, fz=fz, fy=fy, riel=riel, p=p, lc=lc)
    return w
E = {k: env(v) for k, v in CASO.items()}
E_NU = {k: env(v, False) for k, v in CASO.items()}
A = {k: adher(v) for k, v in CASO.items() if k in ('I', 'II', 'S')}
F_DIS = max(E['I']['F'], E['II']['F'])              # fuerza de traslación de diseño de los motores [kN]
M_REQ_ETA = F_DIS * 1e3 * r / (N_MOT * I_TOT)       # N·m en el eje del motor por η
ETA_MIN = M_REQ_ETA / M_N                           # rendimiento mínimo de la transmisión para no pasar el par nominal
U = {eta: M_REQ_ETA / eta / M_N for eta in (0.9, 0.7, 0.5)}
P_REQ = F_DIS * V_MAX / 60                          # kW en la llanta
U_ADH = A['II']['mu'] / MU_FEM; U_ADH_EST = A['II']['mu'] / MU_EST
assert 8 < F_DIS < 25 and ETA_MIN < 0.35
print(E, A, 'Mn', M_N, 'ETA_MIN', ETA_MIN, U, 'P', P_REQ, 'Uadh', U_ADH, U_ADH_EST, 'V_NOM', V_NOM)

def lcnom(k): return f"{E[k]['p'].replace('_', ' / ')}, LC {E[k]['lc']}"
P = dict(titulo='Motores de traslación del puente', subtitulo='Testera comercial de 80 t: 4 motorreductores de 7,5 HP, caja 1:30 y corona--piñón Z58/Z38 — fuerzas de RISA V19\\_V2',
         titulo_corto='Motores de traslación del puente', rev='1', fecha='11 de diciembre de 2026', norma_base='FEM 2.131/2.132 (1997) §2-5 y §2-2.3.4',
         normas_compl='ISO 5049-1:1994 §3.3.4 y §5.3', origen_cargas='RISA V19\\_V2 (contrapeso 35\\,kN): reacciones Z (traslación) e Y (verticales) de los 4 apoyos, 7 corridas, divididas por $\\nu$',
         origen_geometria='STEP 10.03 (7 dic 2026): rueda «TS80 - Rueda», banda Ø250', scripts='\\texttt{reacciones\\_xyz\\_v19.py}, \\texttt{calc.py}',
         objeto=('Verificar que los 4 motorreductores de la testera comercial de 80\\,t pueden mover el puente con las fuerzas de traslación de RISA V19\\_V2 (contrapeso de 35\\,kN) '
                 '(par del motor, potencia y velocidad) y que la adherencia rueda--riel alcanza para transmitir esa fuerza.'),
         fuera_alcance='dientes de la corona y el piñón, caja reductora, rodamientos y eje (componentes comerciales del proveedor); freno; variador; rueda--riel (memoria propia).',
         recomendacion=(f"Los motores alcanzan con mucho margen: la fuerza de traslación máxima sin $\\nu$ es {fm(F_DIS,1)}\\,kN y pide en cada motor "
                        f"{fm(M_REQ_ETA,1)}\\,N·m/$\\eta$ contra {fm(M_N,1)}\\,N·m nominales: verifica con cualquier rendimiento de transmisión mayor que {fm(ETA_MIN,2)} "
                        f"(con $\\eta=0{{,}}9$ el uso es {pct(U[0.9])}; con 0,5, {pct(U[0.5])}). La adherencia pide $\\mu={fm(A['II']['mu'],3)}$ en el riel más descargado, contra 0,20 de FEM ({pct(U_ADH)}). "
                        f"Falta el rendimiento real de la caja 1:30 y la velocidad nominal del motor (S1, S2) para cerrar."))
B = {}
B['CASOS'] = [fila('(1) Par en el motor', '$M=F\\,r/(n_m\\,i\\,\\eta)\\le M_N$'), fila('(2) Adherencia', '$F_{riel}/P_{riel}\\le\\mu$'), fila('(3) Velocidad', '$v=\\pi D\\,n/i$')]
B['RESUMEN_PORTADA'] = [fila('(1) Par del motor, $\\eta=0{,}9$\\supu{S2}', pct(U[0.9]), estado(U[0.9])), fila('(1) Rendimiento mínimo necesario', fm(ETA_MIN, 2), '—'),
                        fila('(2) Adherencia, FEM $\\mu=0{,}20$', pct(U_ADH), estado(U_ADH))]
B['REVISIONES'] = [fila('0', P['fecha'], 'Primera emisión, con RISA V19 y la relación de la testera dada por el responsable (9/12).'),
                   fila('1', P['fecha'], 'Cargas de RISA V19\\_V2 con contrapeso de 35\\,kN (datos finales, 9/12). DERECHA-CENTRO de la corrida V19\\_V2\\_Roz (con rozamiento cinta--puente en el caso II). Resultados prácticamente iguales a la Rev.~0.')]
B['TABLA_NORMAS'] = [fila('FEM 2.131/2.132 (1997)', '§2-5 y tabla T.2-5.1.3 (casos de carga del mecanismo de traslación); §2-2.3.4 ($\\mu=0{,}20$, deslizamiento); §2-4.2.1 (roces); §3-7 ($\\mu=0{,}14$ estático)', 'Leída el 9/12 (Drive, .md Docling)'),
                     fila('ISO 5049-1:1994', '§3.3.4 ($\\mu=0{,}25$, control); §5.3 ($\\nu$)', 'Leída el 9/12')]
B['INTERPRETACIONES'] = ['\\item La fuerza que tienen que hacer los motores es la suma de las reacciones Z de los apoyos de RISA en cada combinación, dividida por su $\\nu$: RISA restringe Z en un apoyo por riel (N1 y N2) y esa reacción es la que transmiten las ruedas. — Estado: \\conf.',
                         '\\item Los casos I y II de FEM para el mecanismo (T.2-5.1.3) se toman iguales a los casos estructurales I y II de RISA. El caso III (bloqueo de una rueda, LC 62--65) es una carga que se origina en el deslizamiento de las ruedas y no una fuerza que los motores tengan que vencer: se informa y no se verifica como demanda. — Estado: \\conf.',
                         '\\item Límite del motor: el par nominal $M_N$ (servicio continuo). El arranque con variador puede dar más; no se cuenta. — Estado: lado seguro, \\conf.']
B['TABLA_DATOS'] = [fila('Motores', f'{N_MOT} × {fm(P_HP,1)}\\,HP = {fm(P_M/1000,2)}\\,kW', 'ESTADO §3'),
                    fila('Velocidad del motor', f'{fm(N_M,0)}\\,rpm (4 polos, 50\\,Hz)\\supu{{S1}}', 'Coincide con 25\\,m/min (sección 2)'),
                    fila('Par nominal', f'$M_N=P/\\omega={fm(M_N,2)}$\\,N·m', 'Cálculo'),
                    fila('Reducción', f'$i=30\\cdot58/38={fm(I_TOT,3)}$', 'Responsable 9/12'),
                    fila('Rendimiento de la transmisión', '$\\eta$ desconocido\\supu{S2}', 'Se da el mínimo necesario'),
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
$\mu$ rueda--riel & 0,20 (FEM); 0,25 (ISO); 0,14 & FEM 2-2.3.4 rige; ISO §3.3.4 control; FEM 3-7 (estático) sensibilidad & Sí\\
Margen del motor & $M_N$ & Sin el extra de arranque del variador & Lado seguro\\\bottomrule
\end{tabular}\end{table}
Con las fuerzas tal como salen de RISA (con $\nu$) la fuerza máxima de caso II sería """ + fm(E_NU['II']['F'], 2) + r"""\,kN en lugar de """ + fm(E['II']['F'], 2) + r"""\,kN; el uso del motor subiría en la misma proporción (1,33). Los motores son un mecanismo: el $\nu$ de la estructura no les corresponde.

% =====================================================================
\section{Velocidad}
% =====================================================================
\[ v=\frac{\pi\,D\,n_m}{i}=\frac{\pi\cdot0{,}250\cdot""" + fm(N_M, 0) + r"""}{""" + fm(I_TOT, 3) + r"""}=\resultado{""" + fm(V_NOM, 1) + r"""\,\text{m/min}} \]
Coincide con la velocidad máxima de 25\,m/min del registro: confirma la banda de Ø250 (D-39), la relación total y un motor de 4 polos (S1). Con la banda de Ø300 daría """ + fm(V_NOM * 300 / 250, 1) + r"""\,m/min.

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
Las 4 ruedas son motrices. En cada riel la fuerza de traslación tiene que pasar por el roce de sus dos ruedas: $F_{riel}\le\mu\,P_{riel}$. Riel más exigido: """ + A['II']['riel'] + r""", """ + A['II']['p'].replace('_', ' / ') + r""", LC """ + str(A['II']['lc']) + r""": $F_{riel}=""" + fm(A['II']['fz'], 2) + r"""$\,kN con $P_{riel}=""" + fm(A['II']['fy'], 1) + r"""$\,kN (sin $\nu$).
\[ \mu_{nec}=\frac{""" + fm(A['II']['fz'], 2) + r"""}{""" + fm(A['II']['fy'], 1) + r"""}=""" + fm(A['II']['mu'], 3) + r"""\ \le\ 0{,}20\ (\text{FEM 2-2.3.4})\quad(\resultado{""" + pct(U_ADH) + r"""})\quad""" + estado(U_ADH) + r""" \]
Control ISO 5049-1 §3.3.4 ($\mu=0{,}25$): """ + pct(A['II']['mu'] / MU_ISO) + r""". Con el valor estático de FEM 3-7 para ruedas motrices ($\mu=0{,}14$): """ + pct(U_ADH_EST) + r""". En el caso I alcanza $\mu=""" + fm(A['I']['mu'], 3) + r"""$. La descarga de ese riel viene del contrapeso de 27,5\,kN con el carro en el extremo opuesto.
"""
B['TABLA_RESUMEN'] = [fila('Velocidad a 1450\\,rpm', f'{fm(V_NOM,1)} m/min', '\\cumple'),
                      fila('(1) Par del motor, $\\eta=0{,}9$ / 0,5', f'{pct(U[0.9])} / {pct(U[0.5])}', estado(U[0.5])), fila('Rendimiento mínimo', fm(ETA_MIN, 2), '—'),
                      fila('(2) Adherencia, FEM 0,20 (ISO 0,25; estático 0,14)', f"{pct(U_ADH)} ({pct(A['II']['mu']/MU_ISO)}; {pct(U_ADH_EST)})", estado(U_ADH)),
                      fila('Potencia en la llanta', f'{fm(P_REQ,2)} de {fm(4*P_M/1000,1)} kW', '\\cumple')]
B['PENDIENTES'] = ['\\item Hoja de datos del motorreductor (proveedor de la testera): velocidad nominal, rendimiento de la caja 1:30 y par de arranque (S1, S2).',
                   '\\item Dientes de la corona y el piñón Z58/Z38 m5: los garantiza el proveedor; no se verifican acá.',
                   '\\item Freno y rampa de frenado: fuera de esta memoria (topes de fin de vía).', '\\item Revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{reacciones\\_xyz\\_v19.py}: reacciones X, Y, Z de los 4 apoyos en las 7 corridas V19\\_V2 (bloque de reacciones).', '\\item \\texttt{calc.py}: cálculo y memoria, con autocontrol (\\texttt{assert}).']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2 y relación del responsable'), fila('Cláusulas', 'FEM e ISO leídas en la sesión'), fila('Unidades', 'Hecho'),
                  fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho (velocidad y roce de rodadura)'), fila('Revisión independiente', 'Pendiente'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Velocidad nominal del motor', valor='1450 rpm (4 polos)', fuente='Coincide con 25 m/min y la banda Ø250', impacto='Par nominal', estado='a verificar'),
       dict(id='S2', dato='Rendimiento de la transmisión', valor=f'desconocido; mínimo {fm(ETA_MIN,2)}', fuente='Sin hoja de datos', impacto='Par del motor', estado='a verificar'),
       dict(id='S-023', dato='Entre ejes de la testera', valor='3000 mm en RISA (real ≈ 2300)', fuente='supuestos.csv', impacto='Reparto entre ruedas (adherencia)', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv', impacto='Lectura de las reacciones', estado='a verificar')]
(HERE / 'marca').mkdir(exist_ok=True); shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
build(str(HERE), 'memoria-motores-traslacion-puente-rev1', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
