"""Memoria rueda–riel del puente, Rev. 7 (cargas V19_V2, contrapeso 35 kN): rueda de la testera comercial de 80 t sobre riel A75.
FEM 2.131/2.132 (1997) §4-2.4, leída el 9 dic 2026 (pág. 4-20 a 4-25; clases T: §2-1.3.2, tabla T.2-1.3.2).
Cargas: reacciones de las 7 corridas RISA V19_V2 (reacciones_v19.py -> reacciones_v19.json), divididas por ν.
Uso: python3 reacciones_v19.py (una vez) ; python3 calc.py"""
import sys, shutil
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build
from fem_rueda import b, pL, c1, c2, clase, cargas, verificar, T_LIM, R as RX, NU

# ---------------- datos
D_BANDA, D_PEST = 250.0, 300.0       # STEP 10.03 (7 dic), pieza «TS80 - Rueda»: banda Ø250 × 100 mm, pestañas Ø300 (SUPUESTO S2)
V_MAX = 20.0                         # m/min, velocidad máxima del puente: requisito R-06 (Fede 13/12)
# horas de traslación: simulador de FLB corrido con los requisitos R-01 a R-16 (operacion/horas_traslacion.py, D-TR9)
import json
_r = json.loads((HERE.parents[2] / 'operacion/simulador/resultado_requisitos_3000t.json').read_text().strip().splitlines()[-1])['r']
M_LOC, N_LOC = 48731.15, 13 * 5                     # R-03 (t por locación); R-02 × R-01
T_EST = _r['tZ_h'] / _r['rec_t'] * M_LOC * N_LOC    # h de movimiento del puente en la vida
T_OLD = 3322.0                                      # Rev. 6 (S-036, reemplazado)
assert 9000 < T_EST < 11000 and clase(T_EST) == 'T6'

R = {D: verificar(D, V_MAX, T_EST) for D in (D_BANDA, D_PEST)}
g = R[D_BANDA]
gov2 = max(g['filas'], key=lambda r: r['u2']); gov1 = max(g['filas'], key=lambda r: r['u1'])
# horas máximas que admite cada diámetro
def t_max(D):
    ok = [hi for k, lo, hi in T_LIM if verificar(D, V_MAX, (lo + min(hi, 1e6)) / 2)['u2'] <= 1]
    return max(ok) if ok else 0
TM = {D: t_max(D) for D in (D_BANDA, D_PEST)}
c2_req = gov2['I'][2] * 1e3 / (b * D_BANDA) / (pL * g['C1'])
# ---------------- factores (regla del responsable, 9/12): con ν tal como sale de RISA y sin ν como pide FEM
import fem_rueda as F
F.NU = lambda lc: 1.0; G_NU = verificar(D_BANDA, V_MAX, T_EST); F.NU = NU
# control sin escalar: combinaciones de servicio de RISA (94 S1, 95 S3: cargas de caso I con factor 1)
def pmean_serv(n, cp):
    v = [RX[p]['R'][n][lc] for p in RX if p.endswith('_' + cp) for lc in ('94', '95')]
    return (min(v) + 2 * max(v)) / 3
SERV = max((pmean_serv(n, cp), n, cp) for n in ('N1', 'N2', 'N392', 'N393') for cp in ('35',))
U2_SERV = SERV[0] * 1e3 / (b * D_BANDA) / (pL * g['C1'] * g['C2'])
assert G_NU['u2'] > g['u2'] and U2_SERV <= g['u2'] * 1.02
# sensibilidad I-5: casos de mecanismo FEM §2-5 en vez de los casos estructurales de RISA
def pmean(n, cp, lcs):
    v = [RX[p]['R'][n][str(lc)] / NU(lc) for p in RX if p.endswith('_' + cp) for lc in lcs]
    return (max(0, min(v)) + 2 * max(v)) / 3
S_U1 = max(pmean(n, cp, list(range(18, 54)) + list(range(54, 69))) for n in ('N1', 'N2', 'N392', 'N393') for cp in ('35',)) * 1e3 / (b * D_BANDA) / (1.38 * pL)
S_U2 = max(pmean(n, cp, list(range(8, 18)) + list(range(42, 54))) for n in ('N1', 'N2', 'N392', 'N393') for cp in ('35',)) * 1e3 / (b * D_BANDA) / (pL * g['C1'] * g['C2'])
assert 60 < gov2['I'][2] < 95 and abs(b - 64.33) < 0.01
# sensibilidad al material de la rueda (T.4-2.4.1.3): u2 escala con 1/pL
PL_SENS = [(500, 5.0), (600, 5.6), (700, 6.5)]
U2_PL = {rm: g['u2'] * 5.0 / p for rm, p in PL_SENS}

# ---------------- gráfico: uso (2) contra horas de traslación, con los puntos verificados
fig, ax = plt.subplots(figsize=(6.4, 3.1))
Ts = [lo * 1.0001 + 1 for k, lo, hi in T_LIM if lo < 1e5][1:] + [60000]
for D, col in ((D_BANDA, '#00695c'), (D_PEST, '#8a8a8a')):
    xs, ys = [], []
    for k, lo, hi in T_LIM[1:]:
        hi = min(hi, 80000); u = verificar(D, V_MAX, (lo + hi) / 2)['u2']
        xs += [lo, hi]; ys += [u * 100, u * 100]
    ax.plot(xs, ys, color=col, lw=2, label=f'banda Ø{D:.0f}')
ax.axhline(100, color='#b71c1c', lw=1, ls='--')
for T, lab, off in ((T_EST, 'Requisitos 13/12 (D-TR9)', (-150, 8)), (T_OLD, 'Rev. 6 (S-036)', (6, -30))):
    u = verificar(D_BANDA, V_MAX, T)['u2'] * 100
    ax.plot([T], [u], 'o', color='#00695c' if u <= 100 else '#b71c1c'); ax.annotate(f'{lab}\n{T:,.0f} h → {u:.0f} %'.replace(',', '.'), (T, u), textcoords='offset points', xytext=off, fontsize=7)
for k, lo, hi in T_LIM[3:9]:
    ax.text((lo * hi) ** .5, 63, k, ha='center', fontsize=7, color='#555')
ax.set_xscale('log'); ax.set_xlim(500, 80000); ax.set_ylim(60, 145)
ax.set_xlabel('Horas de traslación en la vida, T [h] (FEM T.2-1.3.2)'); ax.set_ylabel('Uso desgaste (2) [%]')
ax.grid(True, which='both', lw=0.3); ax.legend(fontsize=7, loc='upper left'); fig.tight_layout()
fig.savefig(HERE / 'uso_vs_horas.pdf'); plt.close(fig)

# ---------------- memoria
(HERE / 'marca').mkdir(exist_ok=True)
shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
P = dict(titulo='Rueda de la testera sobre el riel A75', subtitulo='Puente de la cinta de arena — FEM 2.131/2.132 §4-2.4 con las cargas RISA V19\\_V2',
         titulo_corto='Rueda–riel del puente (V19\\_V2)', rev='7', fecha='14 de diciembre de 2026', norma_base='FEM 2.131/2.132 (1997) §4-2.4',
         normas_compl='ISO 5049-1:1994 (cargas); DIN 536-1 (riel A75)', origen_cargas='RISA V19\\_V2 (contrapeso 35\\,kN): ruedas / $\\nu$',
         origen_geometria='STEP 10.03 (7 dic 2026): rueda «TS80 - Rueda» del proveedor; riel A75', scripts='\\texttt{reacciones\\_v19.py}, \\texttt{fem\\_rueda.py}, \\texttt{calc.py}',
         objeto=('Verificar el contacto entre la rueda de la testera comercial de 80\\,t y el riel A75 por FEM 2.131/2.132 §4-2.4, con las reacciones de RISA V19\\_V2 (contrapeso de 35\\,kN, datos finales del responsable, 9/12). '
                 'Las horas de traslación salen de los requisitos de servicio fijados por el responsable el 13/12 (D-TR9).'),
         fuera_alcance='rueda del carro (DRS 200 sobre □2¼″), eje, rodamientos y motores de la testera, vía (memoria propia).',
         recomendacion=(f"La carga máxima (1) verifica ({pct(g['u1'])}). El desgaste (2) da {pct(g['u2'])} con {fm(T_EST,0)}\\,h ({g['clase']}) y la rueda supuesta de SAE 1045 ($R_m$ 570\\,MPa, $p_L=5{{,}}0$), con $C_1$ de la tabla T.4-2.4.1.4.b: verifica sin margen. "
                        f"Recomendación: pedir al proveedor de la testera el material de la rueda; con $R_m>600$\\,MPa ($p_L=5{{,}}6$) el desgaste da {pct(U2_PL[600])}. "
                        "Los usos son con las cargas de los casos I y II sin el $\\nu$ de ISO, como pide FEM (D-TR10). Las interpretaciones I-2, I-5 e I-6 esperan la aprobación del responsable."))
B = {}
B['CASOS'] = [fila('(1) Carga máxima', '$P_{mean,II}/(b\\,D)\\le1{,}38\\,p_L$'), fila('(2) Desgaste', '$P_{mean,I}/(b\\,D)\\le p_L\\,C_1\\,C_2$')]
B['RESUMEN_PORTADA'] = [fila(f"(1) Carga máxima, Ø{D_BANDA:.0f}", pct(g['u1']), estado(g['u1'])),
                        fila(f"(2) Desgaste, Ø{D_BANDA:.0f}, {g['clase']} ({fm(T_EST,0)}\\,h)", pct(g['u2']), estado(g['u2']))]
B['REVISIONES'] = [fila('2', '3 de diciembre de 2026', 'FEM 2.131 §4-2.4: puente 96\\,\\% (desgaste) y 65\\,\\% (carga máxima), cargas anteriores.'),
                   fila('3', '8 de diciembre de 2026', 'Cargas RISA V19. Desgaste 112\\,\\% con T8, sin leer la tabla de $C_2$.'),
                   fila('4', '9 de diciembre de 2026', 'FEM leída en la sesión. Ecuación (1) con $P_{mean,II}$ como la escribe la norma (la Rev.~3 usaba $P_{max}$ de los casos I a III). '
                        '$C_1$ por tabla T.4-2.4.1.4.a a 25\\,m/min. Banda Ø250 medida en el STEP (antes Ø300, que es la pestaña). Clase T calculada con las horas de traslación (S1).'),
                   fila('5', '9 de diciembre de 2026', 'Sección de factores: qué coeficiente entra, por qué, y el uso con y sin $\\nu$. Control con las combinaciones de servicio de RISA sin escalar. Carrera de 1\\,m confirmada (S1 cerrado). Vida de 5 años: misma $C_2$.'),
                   fila('6', '11 de diciembre de 2026', 'Cargas de RISA V19\\_V2 con contrapeso de 35\\,kN (datos finales, 9/12), en lugar de V19 con 27,5 y 40\\,kN. La posición DERECHA-CENTRO sale de la corrida V19\\_V2\\_Roz (I-6).'),
                   fila('7', P['fecha'], 'Horas de traslación de los requisitos de servicio (D-TR9): 10\\,035\\,h, clase T6 (antes 3322\\,h, T5). Velocidad 20\\,m/min (R-06); $C_1=1{,}03$ de la tabla T.4-2.4.1.4.b (Ø250, 20\\,m/min). Cargas sin $\\nu$ aprobadas (D-TR10). Sensibilidad al material de la rueda. Correcciones de la revisión independiente del 11/12.')]
B['TABLA_NORMAS'] = [fila('FEM 2.131/2.132 (1997)', '§2-1.3.2 y tabla T.2-1.3.2 (clases T); §4-2.4.1 ecuaciones (1) y (2); 4-2.4.1.1 $P_{mean}$; 4-2.4.1.2 $b$; T.4-2.4.1.3 $p_L$; T.4-2.4.1.4.a $C_1$; T.4-2.4.1.5 $C_2$', 'Leída el 9/12 (Drive, .md Docling, págs. PDF 173–178)'),
                     fila('ISO 5049-1:1994', 'Casos de carga I a III y $\\nu$ de las combinaciones de RISA', 'En el proyecto'),
                     fila('DIN 536-1:1991', 'Tabla 1, A75: $k=75\\mm$, radio de canto $r_1=8\\mm$, cabeza convexa $r_2=500\\mm$', 'Leída el 9/12 (Drive, .md Docling)')]
B['INTERPRETACIONES'] = ['\\item ISO 5049-1 da las cargas; el contacto rueda–riel se verifica por FEM 2.131/2.132 §4-2.4, con Shigley solo de control (D-20). — Estado: aprobada (01/12).',
                         '\\item Las cargas de FEM son sin mayorar: se divide cada combinación de RISA por su $\\nu$ (1,5; 1,33), que es el coeficiente de la estructura de ISO 5049-1 §5.3 y no de FEM. Se muestra también el uso con $\\nu$ y el control con las combinaciones de servicio sin escalar (sección de factores). — Estado: aprobada por el responsable (14/12, D-TR10: «las combinaciones que la norma pida»).',
                         '\\item $C_1$ sin interpolar: se toma la fila de la tabla T.4-2.4.1.4.a con velocidad de giro igual o mayor (lado seguro). — Estado: \\conf.',
                         '\\item I-2: $p_L$ con el material de la rueda; en el carro se toma el menor entre rueda y riel. El riel A75 comprado es grado 880 (responsable, 14/12; DIN 536-1 tabla 3), más resistente que la rueda: gobierna la rueda. — Estado: \\conf.',
                         '\\item I-6: la corrida DERECHA-CENTRO de V19\\_V2 no está en el Drive; se usa la de V19\\_V2\\_Roz, que tiene las mismas combinaciones de casos I y III y suma en las de caso II el rozamiento cinta--puente (BLC 41, $\\pm$). Para la reacción de rueda es una fuerza interna del puente; las combinaciones 97--132 ($-$BLC 41) no se usan: dan las mismas reacciones de rueda con diferencias menores que 0,1\\,kN (revisión independiente, 11/12). — Estado: \\conf.',
                         '\\item I-5: los casos I y II de FEM se toman iguales a los casos estructurales I y II de RISA. FEM tiene casos propios para mecanismos (§2-5). Sensibilidad en la verificación. — Estado: \\conf.']
n_b, _ = c1(V_MAX, D_BANDA)
B['TABLA_DATOS'] = [fila('Rueda: banda / pestañas', f'Ø{D_BANDA:.0f} × 100 / Ø{D_PEST:.0f}\\,mm\\supu{{S2}}', 'STEP 10.03, «TS80 - Rueda» (medido 9/12)'),
                    fila('Material de la rueda', 'SAE 1045, $R_m=570\\MPa$\\supu{S5}', 'Rev.~2; sin certificado'),
                    fila('Riel A75', '$l=k=75$, $r=r_1=8\\mm$, cabeza convexa ($r_2=500$)', 'DIN 536-1:1991, tabla 1'),
                    fila('Ancho útil', f"$b=l-\\tfrac43 r={fm(b,2)}\\mm$", 'FEM 4-2.4.1.2 (convexo)'),
                    fila('$p_L$', '5,0\\,MPa ($R_m>500$)', 'T.4-2.4.1.3'),
                    fila('Velocidad', f"{fm(V_MAX,0)}\\,m/min $\\Rightarrow n={fm(n_b,1)}$\\,rpm", 'Requisito R-06 (13/12)'),
                    fila('$C_1$', f"{fm(g['C1'],2)} (Ø250 y 20\\,m/min)", 'T.4-2.4.1.4.b'),
                    fila('Horas de traslación', f"$T={fm(T_EST,0)}$\\,h ({g['clase']})", 'Requisitos D-TR9; T.2-1.3.2'),
                    fila('$C_2$', f"{fm(g['C2'],2)} ({g['clase']})", 'T.4-2.4.1.5'),
                    fila('Cargas', 'reacción por rueda / $\\nu$', 'RISA V19\\_V2, LC 8–17 (I) y 18–53 (II)')]
filas = [fila(r['n'], fm(r['cp'], 1), fm(r['I'][0], 1), fm(r['I'][1], 1), fm(r['I'][2], 1), fm(r['II'][2], 1), pct(r['u1']), pct(r['u2'])) for r in g['filas']]
tabla_T = []
for k, lo, hi in T_LIM[2:10]:
    Tm = (lo + min(hi, 1e5)) / 2
    tabla_T.append(fila(k, f"{fm(lo,0)}–{fm(hi,0) if hi < 1e9 else '…'}", fm(c2(Tm), 2), pct(verificar(D_BANDA, V_MAX, Tm)['u2']), pct(verificar(D_PEST, V_MAX, Tm)['u2'])))
nI = verificar(D_PEST, V_MAX, T_EST)
body = r"""
% =====================================================================
\section{Geometría de contacto}
% =====================================================================
La rueda del proveedor, en el STEP del 7 dic (pieza «TS80 - Rueda»), tiene banda de rodadura cilíndrica de Ø250 y 100\,mm de ancho entre dos pestañas de Ø300 y 46,5\,mm. Las Rev.~2 y 3 usaban $D=300\mm$, que es el diámetro de las pestañas. FEM usa el diámetro de la banda (4-2.4.1: \emph{wheel diameter}).
\begin{figure}[H]\centering
\begin{tikzpicture}[scale=0.018]
% riel A75 (cabeza esquemática)
\fill[pattern=north east lines] (-37.5,-60) rectangle (37.5,0);
\draw[thick] (-37.5,-60) -- (-37.5,-8) arc (180:90:8) -- (29.5,0) arc (90:0:8) -- (37.5,-60);
% rueda: banda y pestañas (corte por el eje)
\draw[thick] (-50,0) rectangle (50,250);
\draw[thick] (-96.5,-25) rectangle (-50,250); \draw[thick] (50,-25) rectangle (96.5,250);
\draw[dashdotted] (-110,125) -- (110,125);
% cotas
\draw[<->] (-50,265) -- (50,265) node[midway,above]{\scriptsize 100 (banda)};
\draw[<->] (-37.5,-75) -- (37.5,-75) node[midway,below]{\scriptsize $l=75$ (A75)};
\draw[<->] (120,0) -- (120,250) node[midway,right]{\scriptsize Ø250 (banda)};
\draw[<->] (150,-25) -- (150,250) node[midway,right]{\scriptsize Ø300 (pestaña)};
\draw (96.5,-25) -- (155,-25); \draw (50,0) -- (125,0); \draw (50,250) -- (155,250);
\end{tikzpicture}
\caption{Corte de la rueda por el eje sobre la cabeza del riel A75 (esquemático para el riel, medidas de la rueda del STEP) [mm]. La banda de 100\,mm deja 12,5\,mm de juego por lado contra la cabeza de 75\,mm.}
\end{figure}

% =====================================================================
\section{Clase de utilización del mecanismo de traslación}
% =====================================================================
FEM §2-1.3.2: la clase T sale de la duración total de uso, «el tiempo durante el cual el mecanismo está efectivamente en movimiento durante la vida de la máquina», en horas (tabla T.2-1.3.2).

\textbf{Requisitos de servicio (responsable, 13/12, D-TR9; \texttt{operacion/REQUISITOS.md}).} Vida 5 años (R-01), 13 locaciones por año (R-02), 210 etapas de fractura por locación con 48\,731\,t de arena (R-03), operación de 24\,h (R-04). Por cada pasada el puente avanza 1\,m contra la pila y retrocede; después el carro se corre 0,74\,m (R-09). Velocidad máxima 20\,m/min con rampa de 10\,s (R-06, R-08).

\textbf{Horas.} El tiempo en movimiento del puente sale del simulador de operación de FLB (Rascador ST, datos finales), corrido con esos requisitos sobre 3000\,t recuperadas (\texttt{operacion/simulador}); se escala por tonelada:
\[
T=\frac{t_Z}{m_{sim}}\,M_{loc}\,N_{loc}=\frac{""" + fm(_r['tZ_h'], 2) + r"""\,\text{h}}{""" + fm(_r['rec_t'], 0) + r"""\,\text{t}}\cdot48\,731\,\text{t}\cdot65=\resultado{""" + fm(T_EST, 0) + r"""\,\text{h}}\quad\Rightarrow\quad """ + g['clase'] + r"""
\]
La Rev.~6 usaba """ + fm(T_OLD, 0) + r"""\,h (T5) con una estimación de barridas a 8\,m/min (S-036, reemplazado). El ciclo es el modelo de FLB, no uno propio; sus limitaciones están declaradas en \texttt{operacion/REQUISITOS.md}.

% =====================================================================
\section{Factores en juego}
% =====================================================================
Regla del responsable (9/12): se identifica cada factor, por qué entra y si corresponde en esta verificación.
\begin{table}[H]\centering\small\caption{Factores de la verificación rueda--riel.}
\begin{tabular}{@{}p{2.6cm}p{2.2cm}p{5.2cm}p{2.6cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra acá?\\\midrule
$\nu$ de ISO 5049-1 & I 1,5; II 1,33; III 1,2 & §5.3: $\sigma_a=R_{p0,2}/\nu$. Es la seguridad de la estructura; RISA la lleva multiplicando las cargas de cada combinación & No: se quita (cargas / $\nu$)\\
Casos I y II de mecanismo & --- & FEM §2-5, tabla T.2-5.1.3: combinaciones de cargas, sin coeficiente & Sí (I-5)\\
$p_L$ & 5,0\,MPa & T.4-2.4.1.3, por $R_m$ de la rueda & Sí\\
$C_1$ & """ + fm(g['C1'], 2) + r""" & T.4-2.4.1.4.b, diámetro y velocidad (con la tabla .a y la fila de 28\\,rpm daría 1,02) & Sí\\
$C_2$ & """ + fm(g['C2'], 2) + r""" & T.4-2.4.1.5, clase """ + g['clase'] + r""" & Sí\\
$C_{1max}\,C_{2max}$ & 1,38 & 4-2.4.1, ecuación (1) & Sí\\\bottomrule
\end{tabular}\end{table}
Con las cargas tal como salen de RISA (con $\nu$) el desgaste (2) daría \resultado{""" + pct(G_NU['u2']) + r"""} y la carga máxima (1) """ + pct(G_NU['u1']) + r""": ese número mezcla el coeficiente de la estructura con los de FEM y no se usa para el veredicto. Sin $\nu$, que es lo que pide FEM, quedan los usos de la sección siguiente. Reserva final a desgaste sobre el límite de FEM: $1/""" + fm(g['u2'], 3) + r"""=""" + fm(1 / g['u2'], 2) + r"""$.

\textbf{Control sin escalar.} Dividir por $\nu$ es exacto en análisis lineal; con P-Delta deja las cargas apenas mayores que las reales (lado seguro). RISA tiene combinaciones de servicio con factor 1: S1 (LC 94) y S3 (LC 95), con cargas de caso I. Con ellas, rueda """ + SERV[1] + r""", contrapeso """ + SERV[2] + r"""\,kN: $P_{mean}=""" + fm(SERV[0], 1) + r"""$\,kN y el desgaste (2) da """ + pct(U2_SERV) + r""", contra """ + pct(g['u2']) + r""" con cargas / $\nu$. Quitar $\nu$ dividiendo queda del lado seguro.

% =====================================================================
\section{Verificación}
% =====================================================================
FEM §4-2.4.1 pide dos ecuaciones, con $P_{mean}=(P_{min}+2P_{max})/3$ de la misma rueda en el caso de carga que corresponde (4-2.4.1.1). $P_{min}$ y $P_{max}$ se buscan en las 7 posiciones del carro con el mismo contrapeso (es fijo en operación).
\begin{gather*}
(1)\quad \frac{P_{mean,II}}{b\,D}\le p_L\,C_{1max}\,C_{2max}=1{,}38\,p_L\qquad(C_{1max}=1{,}2;\ C_{2max}=1{,}15)\\
(2)\quad \frac{P_{mean,I}}{b\,D}\le p_L\,C_1\,C_2
\end{gather*}
Rueda que gobierna: """ + gov2['n'] + r""" (riel de $x=-10\,313$, extremo $z=-1100$), contrapeso de """ + fm(gov2['cp'], 0) + r"""\,kN.
\begin{gather*}
(1)\quad \frac{""" + fm(gov1['II'][2] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot""" + fm(D_BANDA, 0) + r"""}=""" + fm(gov1['II'][2] * 1e3 / (b * D_BANDA), 3) + r"""\MPa\ \le\ 1{,}38\cdot5{,}0=6{,}90\MPa\quad(\resultado{""" + pct(g['u1']) + r"""})\quad""" + estado(g['u1']) + r"""\\
(2)\quad \frac{""" + fm(gov2['I'][2] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot""" + fm(D_BANDA, 0) + r"""}=""" + fm(gov2['I'][2] * 1e3 / (b * D_BANDA), 3) + r"""\MPa\ \le\ 5{,}0\cdot""" + fm(g['C1'], 2) + r"""\cdot""" + fm(g['C2'], 2) + r"""=""" + fm(pL * g['C1'] * g['C2'], 3) + r"""\MPa\quad(\resultado{""" + pct(g['u2']) + r"""})\quad""" + estado(g['u2']) + r"""
\end{gather*}
Unidades: N/(mm·mm) = MPa. Para que (2) verifique con Ø250 y $p_L=5{,}0$ hace falta $C_2\ge""" + fm(c2_req, 3) + r"""$, es decir clase T5 o menor ($T\le6300$\,h).

\textbf{Material de la rueda (T.4-2.4.1.3).} El uso (2) es inversamente proporcional a $p_L$: """ + '; '.join(f"$R_m>{rm}$\\,MPa ($p_L={fm(p,1)}$): {pct(U2_PL[rm])}" for rm, p in PL_SENS) + r""". Con una rueda de más de 600\,MPa la verificación cierra con la clase T6.
\begin{table}[H]\centering\small\caption{Por rueda y contrapeso, banda Ø""" + f"{D_BANDA:.0f}" + r""" [kN, sin $\nu$]. Uso (2) con """ + g['clase'] + r""".}
\begin{tabular}{@{}lrrrrrrr@{}}\toprule
Rueda & CP & $P_{min,I}$ & $P_{max,I}$ & $P_{mean,I}$ & $P_{mean,II}$ & (1) & (2)\\\midrule
""" + "\n".join(filas) + r"""
\bottomrule\end{tabular}\end{table}
\begin{table}[H]\centering\small\caption{Uso a desgaste (2) según la clase de utilización (FEM T.2-1.3.2 y T.4-2.4.1.5), rueda """ + gov2['n'] + r""", contrapeso de 35\,kN.}
\begin{tabular}{@{}lrrrr@{}}\toprule
Clase & $T$ [h] & $C_2$ & Ø250 & Ø300\\\midrule
""" + "\n".join(tabla_T) + r"""
\bottomrule\end{tabular}\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.85\linewidth]{uso_vs_horas.pdf}
\caption{Uso a desgaste (2) contra las horas de traslación en la vida, con las horas de los requisitos y las de la Rev.~6 marcadas.}\end{figure}

\textbf{Control de orden de magnitud.} Presión de Hertz de la nota 2 de FEM 4-2.4.2: $\sigma_{cg}=\sqrt{0{,}35\,E\,P/(b\,D)}=\sqrt{0{,}35\cdot210\,000\cdot""" + fm(gov2['I'][2] * 1e3 / (b * D_BANDA), 2) + r"""}=""" + fm((0.35 * 210000 * gov2['I'][2] * 1e3 / (b * D_BANDA)) ** .5, 0) + r"""\MPa$ con la carga media; razonable para SAE 1045 sobre riel de grúa.

\textbf{Sensibilidad a la correspondencia de casos (I-5).} FEM §2-5 define casos propios para los mecanismos: el caso II de mecanismo incluye las cargas especiales (caso III estructural, LC 54--68), y el caso I incluye las reacciones transversales por el movimiento del aparato y el roce. Con LC 54--68 sumadas al caso II, (1) da """ + pct(S_U1) + r""". Con LC 42--53 sumadas al caso I (combinaciones de caso II que, según la revisión independiente, llevan esviaje y resistencia a la traslación; no cotejado), (2) da """ + pct(S_U2) + r""" """ + estado(S_U2) + r""". Con el criterio adoptado (casos estructurales I y II = casos I y II del mecanismo) el desgaste no tiene margen: si el responsable decide sumar LC 42--53 al caso I, hace falta saber el material de la rueda (S-029).

\textbf{Qué cambió respecto de la Rev.~6.} (a) Horas: """ + fm(T_EST, 0) + r"""\,h (T6, $C_2=1{,}00$) en lugar de 3322\,h (T5, $C_2=1{,}12$). (b) Velocidad: 20\,m/min en lugar de 25 ($C_1$ 1,03 de la tabla .b en lugar de 0,99). Con Ø300 el desgaste daría """ + pct(nI['u2']) + r""".
"""
B['TABLA_RESUMEN'] = [fila(f"(1) Carga máxima, Ø{D_BANDA:.0f}", pct(g['u1']), estado(g['u1'])),
                      fila(f"(2) Desgaste, Ø{D_BANDA:.0f}, {g['clase']}", f"{pct(g['u2'])} (rueda {gov2['n']}, CP {fm(gov2['cp'],0)} kN)", estado(g['u2'])),
                      fila('(2) con $\\nu$ (no corresponde)', pct(G_NU['u2']), '—'), fila('(2) servicio S1/S3', pct(U2_SERV), estado(U2_SERV)),
                      fila('Horas límite de (2)', f"Ø250: {fm(TM[D_BANDA],0)} h; Ø300: {fm(TM[D_PEST],0)} h", '—'),
                      fila('(2) con rueda de $R_m>600$ MPa', pct(U2_PL[600]), estado(U2_PL[600]))]
B['PENDIENTES'] = ['\\item Material o dureza de la rueda (S5): lo pide el responsable al proveedor de la testera. Define el veredicto a desgaste.',
                   '\\item Control por Shigley §3-19 (contacto de cilindros), lado a lado (D-20): la ecuación (3-73) no se pudo leer en el .md; falta cotejarla con el PDF.',
                   '\\item Entre ejes de la testera: 2594\\,mm en el STEP (S-023, cerrado) contra 3000\\,mm en el modelo RISA: el reparto entre las dos ruedas de una testera lo da RISA; se declara.',
                   '\\item Interpretaciones I-2, I-5 e I-6.', '\\item Revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{reacciones\\_v19.py}: reacción vertical de cada rueda en las 7 corridas V19\\_V2 (bloque de reacciones).',
                '\\item \\texttt{fem\\_rueda.py}: tablas de FEM y ecuaciones (1) y (2), con autocontrol (\\texttt{assert}).', '\\item \\texttt{calc.py}: horas, gráfico y memoria.']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2 y STEP sí; riel A75 con DIN 536-1'), fila('Cláusulas', 'FEM y DIN 536-1 leídas en la sesión'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho (Hertz, nota 2)'),
                  fila('Revisión independiente', 'Rev.~6 revisada el 11/12 (correcciones en esta Rev.); Rev.~7 a revisar'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Horas de traslación en la vida', valor=f'{fm(T_EST,0)} h ({g["clase"]})', fuente='Requisitos D-TR9 y simulador de FLB (operacion/horas\\_traslacion.py)', impacto='Desgaste', estado='cerrado'),
       dict(id='S2', dato='Diámetro de la banda', valor='Ø250 (pestañas Ø300)', fuente='STEP 10.03; confirmado por el responsable (9/12)', impacto='Desgaste y carga máxima', estado='cerrado'),
       dict(id='S3', dato='Velocidad para $C_1$', valor='20 m/min', fuente='Requisito R-06 (13/12)', impacto='$C_1$', estado='cerrado'),
       dict(id='S4', dato='Riel A75', valor='$l=75$, $r=8$ mm; grado 880', fuente='DIN 536-1:1991 tabla 1 y tabla 3; grado: responsable 14/12', impacto='$b$', estado='cerrado'),
       dict(id='S5 (S-029)', dato='$R_m$ de la rueda', valor='570 MPa (SAE 1045)', fuente='Rev. 2, sin certificado', impacto='$p_L$: define el veredicto a desgaste', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv; la confirma el responsable en RISA', impacto='Lectura de las reacciones', estado='a verificar')]
build(str(HERE), 'memoria-rueda-riel-puente-rev7', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
print(f"G_NU u1={G_NU['u1']:.3f} u2={G_NU['u2']:.3f} serv={SERV} u2serv={U2_SERV:.3f} U2_PL={U2_PL}")
print(f"T_est={T_EST:.0f} h {g['clase']}  u1={g['u1']:.3f} u2={g['u2']:.3f} gov={gov2['n']} cp={gov2['cp']}  Tmax={TM}  c2_req={c2_req:.3f}")
