"""Memoria rueda–riel del puente (cargas RISA V28 Pistón): rueda de la testera comercial de 80 t sobre riel A75.
FEM 2.131/2.132 (1997) §4-2.4, leída el 9 dic 2026 (pág. 4-20 a 4-25; clases T: §2-1.3.2, tabla T.2-1.3.2).
Cargas: reacciones de las 7 corridas RISA V28 Pistón (_cargas-v28/puente.json), divididas por ν.
Uso: python3 ../../_cargas-v28/extraer_v28.py (una vez) ; python3 calc.py"""
import sys, shutil
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
SK = REPO / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
import fc, subprocess, esquemas as es
from fc import fm, pc, paso, chequeo, al, portada, documento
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
assert g['u2'] <= 1                                 # el texto del resultado dice que el desgaste verifica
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

# ---------------- Hertz (informativo), sobre el ancho útil b de la FEM
HF = gov2['I'][1] * 1e3; HA, HP = es.hertz(HF, b, D_BANDA, E1=210e3, E2=210e3); HS = [x * HP for x in es.hertz_z(.786)]
HHB = 570 / 3.4; HSC = 2.76 * HHB - 70; HN = 60 * c1(V_MAX, D_BANDA)[0] * T_EST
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
for T, lab, off in ((T_EST, 'Requisitos de servicio (D-TR9)', (-150, 8)),):
    u = verificar(D_BANDA, V_MAX, T)['u2'] * 100
    ax.plot([T], [u], 'o', color='#00695c' if u <= 100 else '#b71c1c'); ax.annotate(f'{lab}\n{T:,.0f} h → {u:.0f} %'.replace(',', ' '), (T, u), textcoords='offset points', xytext=off, fontsize=7)
for k, lo, hi in T_LIM[3:9]:
    ax.text((lo * hi) ** .5, 63, k, ha='center', fontsize=7, color='#555')
ax.set_xscale('log'); ax.set_xlim(500, 80000); ax.set_ylim(60, 145)
ax.set_xlabel('Horas de traslación en la vida, T [h] (FEM T.2-1.3.2)'); ax.set_ylabel('Uso desgaste (2) [%]')
ax.grid(True, which='both', lw=0.3); ax.legend(fontsize=7, loc='upper left'); fig.tight_layout()
fig.savefig(HERE / 'uso_vs_horas.pdf'); plt.close(fig)

# =============================================================== texto (formato C)
def picto(rojo, esc=0.9):
    """Corte de la rueda sobre la cabeza del A75; solo la magnitud del paso en rojo."""
    g = [r"\draw[thick] (-0.75,-0.6) -- (-0.75,-0.08) arc (180:90:0.08) -- (0.67,0) arc (90:0:0.08) -- (0.75,-0.6);",
         r"\draw[thick] (-1.0,0) rectangle (1.0,2.5); \draw[thick] (-1.47,-0.25) rectangle (-1.0,2.5) (1.0,-0.25) rectangle (1.47,2.5);",
         r"\node[font=\tiny] at (0,-0.35) {A75}; \node[font=\tiny] at (0,1.25) {rueda};"]
    if rojo == 'P': g.append(r"\draw[-latex,very thick,bad] (0,3.2) -- (0,2.55) node[pos=0,above,font=\scriptsize] {$P$};")
    if rojo == 'b': g.append(r"\draw[bad,very thick,|-|] (-0.64,0.2) -- (0.64,0.2) node[midway,above,font=\scriptsize] {$b$};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

n_b, _ = c1(V_MAX, D_BANDA)
q1 = gov1['II'][2] * 1e3 / (b * D_BANDA); q2 = gov2['I'][2] * 1e3 / (b * D_BANDA)
L1, L2 = 1.38 * pL, pL * g['C1'] * g['C2']
chk = [('Carga máxima, caso II', g['u1']), ('Desgaste, caso I', g['u2'])]
gob = max(range(2), key=lambda i: chk[i][1])
tab = "".join(f"{r['n']} & {fm(r['I'][0], 1)} & {fm(r['I'][1], 1)} & {fm(r['I'][2], 1)} & {fm(r['II'][2], 1)} & {fm(r['u1'], 2)} & {fm(r['u2'], 2)}\\\\\n" for r in g['filas'])
tabT = "".join(f"{k} & {fm(lo, 0)}--{fm(hi, 0) if hi < 1e9 else '…'} & {fm(c2((lo + min(hi, 1e5)) / 2), 2)} & {fm(verificar(D_BANDA, V_MAX, (lo + min(hi, 1e5)) / 2)['u2'], 2)} & {fm(verificar(D_PEST, V_MAX, (lo + min(hi, 1e5)) / 2)['u2'], 2)}\\\\\n" for k, lo, hi in T_LIM[2:10])
tx = [r"""%% contenido: contacto
\section{Objeto, alcance y revisiones}
Se verifica el contacto entre la rueda de la testera comercial de 80\,t del puente y el riel A75, por FEM 2.131/2.132 §4-2.4, con las fuerzas de rueda del modelo estructural.

\textbf{Fuera del alcance:} rueda del carro del redler (memoria propia), eje, rodamientos y motores de la testera, vía del puente.

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 22 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas RISA V26\\
2 & 30 dic 2026 & Cargas RISA V28 y tensiones de contacto\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
FEM 2.131/2.132 (1997) & §4-2.4.1 ec.~(1) y (2); 4-2.4.1.1 ($P_{mean}$); 4-2.4.1.2 ($b$); T.4-2.4.1.3 ($p_L$); T.4-2.4.1.4.b ($C_1$); T.4-2.4.1.5 ($C_2$); T.2-1.3.2 (clases T) & Rige\\
ISO 5049-1:1994 & Casos I a III y factores $\nu$ de las combinaciones del modelo & Cargas\\
DIN 536-1:1991 & Tabla 1: A75, $k=75$\,mm, $r_1=8$\,mm; tabla 3: grado 880 & Riel\\
Shigley, 9.ª ed. & Tabla A-20: SAE 1045 laminado en caliente, $S_{ut}=570$\,MPa; §3-19, ec.~(3-73) a (3-77): contacto de cilindros; ec.~(2-21) y (6-68): dureza y fatiga superficial & Complemento\\
RISA-3D V28 Pistón & Reacciones de rueda N1, N2, N392, N393; 7 corridas (7 posiciones del carro), contrapeso 35\,kN & Modelo estructural\\\bottomrule
\end{tabularx}\end{center}

\textbf{Criterios de cálculo (Decisión interna D-TR23):}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{C-1} (D-TR10): las cargas de FEM 2.131 van sin mayorar: cada combinación del modelo se divide por su $\nu$.
\item \textbf{C-2}: $p_L$ con la $R_m$ de la rueda; el riel A75 grado 880 es más resistente y no gobierna.
\item \textbf{C-3}: $C_1$ sin interpolar, con la fila de velocidad de giro igual o mayor (lado seguro).
\item \textbf{C-4}: las 7 corridas son las de RISA V28 Pistón (con el rozamiento cinta--puente, BLC 41); las combinaciones 97 a 132 son las del caso II con $-$BLC 41.
\item \textbf{C-5}: los casos I y II de FEM 2.131 son los casos estructurales I y II del modelo; la sensibilidad a los casos de mecanismo (FEM 2.131 §2-5) va como control.
\end{itemize}
""", r"""
\section{Datos de entrada}
\begin{center}""" + picto(None, 1.1) + r"""\end{center}
{\footnotesize Corte de la rueda por el eje sobre la cabeza del A75. Banda Ø250 × 100 y pestañas Ø300 medidas del STEP 10.03 (pieza «TS80 - Rueda»); riel según DIN 536-1.}

\medskip\noindent
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Riel A75}
$l^{A}=k$ & 75 & mm\\
$r^{A}=r_1$ & 8 & mm\\
$b$ & """ + fm(b, 2) + r""" & mm\\
\grupo{Rueda}
$D^{R}$ (banda) & """ + fm(D_BANDA, 0) + r""" & mm\\
$R_m^{R}$ & 570 & MPa\\
$p_L$ & """ + fm(pL, 1) + r""" & MPa\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Servicio}
$v$ & """ + fm(V_MAX, 0) + r""" & m/min\\
$n$ & """ + fm(n_b, 1) + r""" & rpm\\
$T$ & """ + fm(T_EST, 0) + r""" & h\\
$C_1$ / $C_2$ & """ + fm(g['C1'], 2) + " / " + fm(g['C2'], 2) + r""" & --\\
\end{tabular}\end{minipage}

\smallskip{\footnotesize Superíndices: A = riel A75; R = rueda.}

\subsection{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule
Símbolo & Qué es & Unidad & Origen\\\midrule
$l^A$, $r^A$ & Ancho de la cabeza y radio de canto del riel & mm & DIN 536-1 tabla 1\\
$b$ & Ancho útil de contacto, $l-\tfrac43 r$ (cabeza convexa) & mm & FEM 2.131 4-2.4.1.2\\
$D^R$ & Diámetro de la banda de la rueda & mm & CAD (STEP 10.03)\\
$R_m^R$ & Resistencia a la tracción de la rueda, SAE 1045 & MPa & Decisión interna (material); Shigley t.~A-20\\
$p_L$ & Presión límite según $R_m^R$ & MPa & FEM 2.131 T.4-2.4.1.3\\
$v$, $n$ & Velocidad del puente y de giro de la rueda & m/min, rpm & Requisito R-06 (D-TR9)\\
$T$ & Horas de traslación del puente en la vida & h & Requisitos R-01 a R-16 (D-TR9)\\
$C_1$, $C_2$ & Coeficientes por velocidad y diámetro, y por clase de utilización & -- & FEM 2.131 T.4-2.4.1.4.b y T.4-2.4.1.5\\
$\nu$ & Factor del caso de carga (I 1.5; II 1.33; III 1.2) & -- & ISO 5049-1 §5.3\\
$P_{min}$, $P_{max}$ & Reacción mínima y máxima de una rueda en un caso, sin $\nu$ & kN & Modelo estructural\\
$P_{mean}$ & Carga media, $(P_{min}+2P_{max})/3$ & kN & FEM 2.131 4-2.4.1.1\\
DCR & Relación demanda/capacidad; verifica si es $\le 1$ & -- & --\\\bottomrule
\end{tabularx}}
""", r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Rueda que gobierna & Demanda & Capacidad & DCR & \\\midrule
""" + "".join(f"{('\\textbf{'+t+'}') if i == gob else t} & {gm['n']} & {fm(q, 2)}\\,MPa & {fm(c, 2)}\\,MPa & {fm(u, 3)} & {'\\okbox' if u <= 1 else '\\nobox'}\\\\\n"
              for i, ((t, u), gm, q, c) in enumerate(zip(chk, (gov1, gov2), (q1, q2), (L1, L2)))) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR: relación demanda/capacidad, con las cargas del modelo divididas por $\nu$ (C-1). Con $\nu$ (no corresponde a FEM 2.131): desgaste """ + fm(G_NU['u2'], 2) + r""". Combinaciones de servicio S1 y S3 sin escalar: desgaste """ + fm(U2_SERV, 2) + r""".}

\subsection*{Resultado}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item La rueda de SAE 1045 con banda Ø250 y $R_m=570$\,MPa verifica la carga máxima y el desgaste con la clase """ + g['clase'] + r""": DCR """ + fm(g['u2'], 3) + r""".
\item Con una rueda de $R_m>600$\,MPa ($p_L=5.6$) el desgaste verifica: DCR """ + fm(U2_PL[600], 2) + r""".
\item El desgaste verifica hasta """ + fm(TM[D_BANDA], 0) + r"""\,h de traslación, el fin de la clase T6 (FEM 2.131 T.4-2.4.1.5); los 5 años de vida piden """ + fm(T_EST, 0) + r"""\,h.
\end{itemize}
""", r"""
\section{Demanda}
\subsection{Clase de utilización}
""" + paso('Horas de traslación', al(r"T=\frac{t_Z}{m_{sim}}\,M_{loc}\,N_{loc}", r"T=\frac{" + fm(_r['tZ_h'], 2) + r"\,\mathrm{h}}{" + fm(_r['rec_t'], 0) + r"\,\mathrm{t}}\cdot 48\,731\,\mathrm{t}\cdot 65", r"T=\boxed{" + fm(T_EST, 0) + r"\,\mathrm{h}}\ \Rightarrow\ \text{" + g['clase'] + "}"),
           'Requisitos R-01 a R-16 (D-TR9); FEM 2.131 T.2-1.3.2', 'Tiempo en movimiento del puente, del simulador de operación (Tercero: FLB, Rascador ST) corrido con los requisitos y escalado por tonelada: 5 años, 13 locaciones por año, 48\\,731\\,t por locación.')
   + paso('Coeficiente de clase', al(r"C_2=\boxed{" + fm(g['C2'], 2) + "}"), 'FEM 2.131 T.4-2.4.1.5', 'Clase ' + g['clase'] + '.')
   + paso('Velocidad de la rueda', al(r"n=\frac{v}{\pi D}=\frac{" + fm(V_MAX, 0) + r"}{\pi\cdot" + fm(D_BANDA / 1000, 2) + r"}=" + fm(n_b, 1) + r"\,\mathrm{rpm}", r"C_1=\boxed{" + fm(g['C1'], 2) + "}"), 'FEM 2.131 T.4-2.4.1.4.b; C-3', 'Con Ø250 y 20\\,m/min.')
   + r"""
\subsection{Cargas por rueda}
""" + paso('Carga media de la rueda', al(r"P_{mean}=\frac{P_{min}+2\,P_{max}}{3}"), 'FEM 2.131 4-2.4.1.1; C-1, C-5',
           'Por rueda y por caso, en las 7 posiciones del carro, con el contrapeso de 35\\,kN. Caso I para el desgaste; caso II para la carga máxima.', picto('P'))
   + r"""
\begin{center}\footnotesize\begin{tabular}{@{}lrrrrrr@{}}\toprule
Rueda & $P_{min,I}$ & $P_{max,I}$ & $P_{mean,I}$ & $P_{mean,II}$ & (1) & (2)\\\midrule
""" + tab + r"""\bottomrule\end{tabular}\end{center}
{\footnotesize Cargas en kN, sin $\nu$. (1) y (2): DCR de carga máxima y de desgaste.}
""", r"""
\section{Verificaciones}
""" + chequeo('Carga máxima', gov1['n'] + ', caso II', f"{fm(q1, 2)}\\,MPa", f"{fm(L1, 2)}\\,MPa", g['u1'])
   + r"\begin{center}" + picto('b' if 'gov1' in '''gov1''' else 'P') + r"\end{center}" + '\n'
   + paso('Presión media de contacto, caso II', al(r"q=\frac{P_{mean,II}}{b\,D}", r"q=\frac{" + fm(gov1['II'][2] * 1e3, 0) + r"\,\mathrm{N}}{" + fm(b, 2) + r"\cdot" + fm(D_BANDA, 0) + r"\,\mathrm{mm^2}}", r"q=\boxed{" + fm(q1, 2) + r"\MPa}"),
          'FEM 2.131 4-2.4.1, ec.~(1)', 'Lo que aprieta la rueda contra el riel con la carga más alta.', picto('b'))
   + paso('Límite', al(r"q_{lim}=p_L\,C_{1max}\,C_{2max}=" + fm(pL, 1) + r"\cdot1.2\cdot1.15", r"q_{lim}=\boxed{" + fm(L1, 2) + r"\MPa}"), 'FEM 2.131 4-2.4.1, ec.~(1); T.4-2.4.1.3', '$p_L$ de la rueda SAE 1045 ($R_m$ 570\\,MPa).')
   + chequeo('Desgaste', gov2['n'] + ', caso I', f"{fm(q2, 2)}\\,MPa", f"{fm(L2, 2)}\\,MPa", g['u2'])
   + r"\begin{center}" + picto('b' if 'gov1' in '''gov2''' else 'P') + r"\end{center}" + '\n'
   + paso('Presión media de contacto, caso I', al(r"q=\frac{P_{mean,I}}{b\,D}", r"q=\frac{" + fm(gov2['I'][2] * 1e3, 0) + "}{" + fm(b, 2) + r"\cdot" + fm(D_BANDA, 0) + "}", r"q=\boxed{" + fm(q2, 2) + r"\MPa}"),
          'FEM 2.131 4-2.4.1, ec.~(2)', 'La carga de servicio que gasta la rueda.')
   + paso('Límite', al(r"q_{lim}=p_L\,C_1\,C_2=" + fm(pL, 1) + r"\cdot" + fm(g['C1'], 2) + r"\cdot" + fm(g['C2'], 2), r"q_{lim}=\boxed{" + fm(L2, 3) + r"\MPa}"),
          'FEM 2.131 4-2.4.1, ec.~(2)', 'Con la velocidad y las horas de la clase ' + g['clase'] + '.')
   + r"""
\begin{center}\includegraphics[width=0.8\linewidth]{uso_vs_horas.pdf}\end{center}
{\footnotesize DCR a desgaste contra las horas de traslación en la vida, banda Ø250 y Ø300. El punto marca las """ + fm(T_EST, 0) + r"""\,h de los requisitos.}

\begin{center}\footnotesize\begin{tabular}{@{}lrrrr@{}}\toprule
Clase & $T$ [h] & $C_2$ & DCR Ø250 & DCR Ø300\\\midrule
""" + tabT + r"""\bottomrule\end{tabular}\end{center}

\section{Tensiones de contacto (informativo)}
La FEM 2.131 compara una presión media sobre el área proyectada $b\,D$. La presión real es mayor, porque la rueda toca el riel en una franja angosta. Esta sección la calcula sobre el mismo ancho útil $b$ de la norma. No decide: la aceptación es la de la FEM 2.131.
\begin{center}
""" + es.contacto(HA, HP, ancho=11.) + r"""\end{center}
{\footnotesize Izquierda: presión en la franja de contacto. Derecha: tensiones hacia adentro del material, sobre el eje de la franja; $b$ en el dibujo es el medio ancho $a$.}

""" + paso('Medio ancho de la franja', al(r"a=\sqrt{\frac{2P}{\pi b}\cdot\frac{2\,(1-\nu_p^2)/E}{1/D}}", r"a=\sqrt{\frac{2\cdot" + fm(HF, 0) + r"}{\pi\cdot" + fm(b, 2) + r"}\cdot\frac{2\,(1-0.3^2)/210\,000}{1/250}}=\boxed{" + fm(HA, 2) + r"\,\mathrm{mm}}"), 'Shigley, ec. (3-73), con el riel como superficie plana en el sentido de marcha', 'Rueda y riel de acero: $E=210\\,000$\\,MPa y Poisson $\\nu_p=0.3$. $P$ es la carga máxima del caso I de la rueda que gobierna el desgaste, sin $\\nu$.')
   + paso('Presión máxima', al(r"p_{max}=\frac{2P}{\pi\,a\,b}=\frac{2\cdot" + fm(HF, 0) + r"}{\pi\cdot" + f"{HA:.3f}" + r"\cdot" + fm(b, 2) + r"}=\boxed{" + fm(HP, 0) + r"\MPa}"), 'Shigley, ec. (3-74)', 'En el centro de la franja.')
   + paso('Corte máximo bajo la superficie', al(r"z=0.786\,a=" + fm(.786 * HA, 2) + r"\,\mathrm{mm}", r"\tau_{max}=\frac{\sigma_y-\sigma_z}{2}=\frac{" + f"{HS[1]:.0f}-({HS[2]:.0f})" + r"}{2}=\boxed{" + fm(HS[3], 0) + r"\MPa}"), 'Shigley, ec. (3-75) a (3-77)', 'El corte mayor no está en la superficie: está apenas adentro. Ahí empiezan las picaduras.')
   + paso('Mismo valor con la fórmula de la norma', al(r"\sigma_{cg}=\sqrt{0.35\,E\,\frac{P}{b\,D}}=\sqrt{0.35\cdot210\,000\cdot\frac{" + fm(HF, 0) + "}{" + fm(b, 2) + r"\cdot250}}=\boxed{" + fm((0.35 * 210000 * HF / (b * D_BANDA)) ** .5, 0) + r"\MPa}"), 'FEM 2.131 4-2.4.2, nota 2', 'La norma trae la misma presión de Hertz en forma abreviada; sirve de control de la cuenta anterior.')
   + paso('Comparación con la fatiga superficial de la rueda', al(r"HB=\frac{R_m^R}{3.4}=\frac{570}{3.4}=" + fm(HHB, 0), r"S_C=2.76\,HB-70=" + fm(HSC, 0) + r"\MPa", r"\frac{p_{max}}{S_C}=\boxed{" + fm(HP / HSC, 2) + r"}", r"N=60\,n\,T=" + fm(HN / 1e6, 1) + r"\cdot10^6\ \text{vueltas}"), 'Shigley, ec. (2-21) y (6-68)', 'La presión supera la referencia de Shigley, que vale para $10^8$ ciclos; la rueda da menos vueltas en su vida. Puede aparecer picado en la banda de rodadura: conviene inspeccionarla. Es solo informativo, porque la norma que rige no pide esta comparación.')
   + r"""
\section{Controles}
""" + paso('Sensibilidad a los casos de mecanismo', al(r"\text{(1) con LC 54--68}=" + fm(S_U1, 2), r"\text{(2) con LC 42--53}=\boxed{" + fm(S_U2, 2) + "}"),
          'FEM 2.131 §2-5; C-5', 'Si los casos de mecanismo de FEM 2.131 se arman con otras combinaciones del modelo: cargas especiales en el caso II, y esviaje y resistencia a la traslación en el caso I.')
   + r"""

\section{Supuestos y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X l@{}}\toprule
ID & Dato & Valor adoptado & Estado\\\midrule
\multicolumn{4}{@{}l}{Sin supuestos abiertos.}\\\bottomrule
\end{tabularx}\end{center}
\textbf{Pendientes:}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Certificado del material de la rueda (Proveedor): no es condición (Decisión interna D-TR65); con $R_m>600$\,MPa el desgaste verifica: DCR """ + fm(U2_PL[600], 2) + r""".
\end{itemize}
"""]
porta = portada(chk, gob, [('Cargas', 'RISA-3D V28 Pistón, dividido por $\\nu$'), ('Norma', 'FEM 2.131/2.132 (1997) §4-2.4')],
                'memorias/rueda-riel-puente/rev-8/calc.py', '')
vals = dict(titulo='Rueda de la testera sobre el riel A75', subtitulo='Scrapper · puente recuperador, testera de 80\\,t',
            titulo_corto='Rueda--riel del puente', rev='2', fecha='30 de diciembre de 2026', clave='')
fc.CAB += es.MACRO
rc, err, ovf = documento(HERE, 'memoria-rueda-riel-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
print(f"T_est={T_EST:.0f} h {g['clase']}  u1={g['u1']:.3f} u2={g['u2']:.3f} gov={gov2['n']}  S_U1={S_U1:.3f} S_U2={S_U2:.3f}")
print('AVISOS', es.AVISOS)
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-rueda-riel-puente.tex')]).returncode)
