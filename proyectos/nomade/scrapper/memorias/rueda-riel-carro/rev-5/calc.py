"""Memoria rueda–riel del carro, formato C (D-89, D-95, D-96, D-TR16): RISA V22, clase T6 (7207 h, D-TR9), combinaciones que pide FEM sin ν (D-TR10),
dos ruedas posibles: Demag DRS 200 (GGG 70) y cabezal FORVIS (262 BHN), sobre la barra □2¼″ SAE 1045 apoyada en el HEB 120.
FEM 2.131/2.132 (1997) §4-2.4.1, T.4-2.4.1.3/.4/.5 y §2-1.3.2 (tablas en rueda-riel-puente/rev-7/fem_rueda.py, leídas el 9 y el 14 dic 2026).
Shigley (9.ª ed. en español) ec. (2-21) S_u = 3,4·HB MPa para aceros, leída el 14 dic 2026.
Uso: python3 _cargas-v22/extraer_v22.py (una vez) ; python3 calc.py"""
import sys, json, shutil
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19')); sys.path.insert(0, str(HERE.parents[1] / 'rueda-riel-puente/rev-7'))
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, pc, paso, chequeo, al, portada, documento
from fem_rueda import c1, c2, clase, T_LIM

d = json.load(open(HERE.parents[1] / '_cargas-v22/carro.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2 if lc < 69 else 1.0   # 97–132: caso II con −BLC 41 (V22)
CASO = {'I': range(8, 18), 'II': [*range(18, 54), *range(97, 133)], 'III': range(54, 69)}
RUEDA = {'M508': 'A (x−, z=+750)', 'M509': 'B (x−, z=−750)', 'M510': 'C (x+, z=−750)', 'M511': 'D (x+, z=+750)'}

# ---------------- datos
L_BARRA, R_CANTO = 57.15, 3.0 # □2¼″; radio de canto SUPUESTO S2 (el STEP no lo modela)
b = L_BARRA - 2 * R_CANTO     # FEM 4-2.4.1.2, cabeza plana: b = l − 2r
def pL(rm): return 8 if rm > 1000 else 7.2 if rm > 800 else 6.5 if rm > 700 else 5.6 if rm > 600 else 5.0 if rm > 500 else None   # T.4-2.4.1.3
HB_F = 262                    # dureza de la rueda FORVIS (catálogo, responsable 14/12)
RM = {'Demag DRS 200 (GGG 70)': 700, 'FORVIS (262 BHN)': 3.4 * HB_F}   # GGG 70: el número es la Rm mínima (SUPUESTO S3); FORVIS: Shigley ec. (2-21), aceros
RM_BARRA = 570                # SAE 1045 laminado, SUPUESTO S4 (sin certificado)
PL = {k: pL(v) for k, v in RM.items()}; PL_B = pL(RM_BARRA)
D = 200.0                     # Demag DRS 200 (catálogo 20872244); FORVIS: Ø a definir, se da el mínimo
V = 20.0                      # m/min, R-07
T_C = 7207                    # h, R-01 a R-13 con el simulador (operacion/REQUISITOS.md, D-TR9)
n_rpm, C1 = c1(V, int(D))
MU = 0.25                     # FEM 2-2.2.5 (I-3, pestaña contra el costado de la barra)
assert clase(T_C) == 'T6' and c2(T_C) == 1.0 and abs(b - 51.15) < 0.01 and PL['Demag DRS 200 (GGG 70)'] == 5.6 and PL['FORVIS (262 BHN)'] == 7.2 and PL_B == 5.0

# ---------------- giro de traslación (memoria de potencia del carro, criterio C-5 = I-T5): lo que el riel z = −750 pide en X
# menos lo que le dan sus 2 motores (F/2, 4 motrices, D-TR20) gira el carro y lo toman las pestañas, por eje; se suma al |V_Z| de RISA (lado seguro)
TRAS = (14, 15, 42, 43, 44, 45)                 # I-2 y II-2: carro en traslación
MU_T, T_V, B_E, MENOS = 0.03, 1.5, 2.5, ('M509', 'M510')   # ISO §3.2.5 b); trocha y entre ejes (m); ruedas del riel z = −750
HG = {}
for p in d:
    for lc in TRAS:
        if str(lc) not in d[p]['E']['M508']: continue
        e = {m: [x / NU(lc) for x in d[p]['E'][m][str(lc)]['I']] for m in RUEDA}
        sg = 1.0 if sum(v[1] for v in e.values()) >= 0 else -1.0
        F = abs(sum(v[1] for v in e.values())) + MU_T * sum(v[0] for v in e.values())
        HG[(p, lc)] = abs(sum(e[m][1] for m in MENOS) + sg * MU_T * sum(e[m][0] for m in MENOS) - sg * F / 2) * T_V / B_E
HGMAX = max(HG.values())

# ---------------- cargas por rueda (sin ν, D-TR10)
filas = []
for m in RUEDA:
    r = dict(m=m)
    for k, lcs in CASO.items():
        N = [d[p]['E'][m][str(lc)]['I'][0] / NU(lc) for p in d for lc in lcs]
        r[k] = (max(0, min(N)), max(N), (max(0, min(N)) + 2 * max(N)) / 3)   # I-4: rueda despegada -> Pmin = 0
    up = [(MU * (abs(e[2]) / NU(lc) + HG.get((p, lc), 0.0)) - e[0] / NU(lc), abs(e[2]) / NU(lc) + HG.get((p, lc), 0.0)) for p in d for lc in [*range(8, 69), *range(97, 133)]
          for e in [d[p]['E'][m][str(lc)]['I']] if e[0] >= 0]
    r['Hmax'] = max(h for _, h in up); r['up'] = max(u for u, _ in up)
    r['upmu'] = {mu: max(u + (mu - MU) * h for u, h in up) for mu in (0.3, 0.5)}
    lmin = lambda lcs: min(d[p]['E'][m][str(lc)]['I'][0] / NU(lc) for p in d for lc in lcs)
    r['lift_I'] = lmin(range(8, 18)); r['lift_II'] = lmin([*range(18, 54), *range(97, 133)]); r['lift_III'] = lmin(range(54, 69))
    filas.append(r)
def usos(r, pl, Dd=D, C=C1):
    return r['II'][2] * 1e3 / (b * Dd) / (1.38 * pl), r['I'][2] * 1e3 / (b * Dd) / (pl * C * c2(T_C))
U = {k: {r['m']: usos(r, pl) for r in filas} for k, pl in PL.items()}
G1 = max(filas, key=lambda r: r['II'][2]); G2 = max(filas, key=lambda r: r['I'][2])
DEM, FOR = 'Demag DRS 200 (GGG 70)', 'FORVIS (262 BHN)'
U1, U2 = U[DEM][G1['m']][0], U[DEM][G2['m']][1]
U1F, U2F = U[FOR][G1['m']][0], U[FOR][G2['m']][1]
U2_B = usos(G2, PL_B)[1]
# FORVIS: Ø mínimo tabulado (T.4-2.4.1.4.b) que verifica con pL 7,2
D_MIN_F = next(Dd for Dd in (160, 200, 250, 315) if max(usos(G2, PL[FOR], Dd, c1(V, Dd)[1])[1], usos(G1, PL[FOR], Dd)[0]) <= 1)
# con ν (no corresponde: control de factores) y servicio sin escalar
G_NU2 = G2['I'][2] * 1.5 * 1e3 / (b * D) / (PL[DEM] * C1 * c2(T_C))
def pmean_serv(m):
    v = [max(0, d[p]['E'][m][lc]['I'][0]) for p in d for lc in ('94', '95')]
    return (min(v) + 2 * max(v)) / 3
SERV = max((pmean_serv(m), m) for m in RUEDA)
U2_SERV = SERV[0] * 1e3 / (b * D) / (PL[DEM] * C1 * c2(T_C))
up = max(filas, key=lambda r: r['up']); lift = min(filas, key=lambda r: r['lift_II']); liftI = min(filas, key=lambda r: r['lift_I']); l3 = min(filas, key=lambda r: r['lift_III'])
W8 = [sum(d[p]['E'][m]['8']['I'][0] for m in RUEDA) / 1.5 for p in d]
assert U2 < 1 and U1 < 1 and U2F < U2 and U2_SERV <= U2 * 1.02 and G_NU2 > U2
print('RES', G1['m'], G2['m'], [round(x, 3) for x in (U1, U2, U1F, U2F, U2_B, G_NU2, U2_SERV)], 'Dmin F', D_MIN_F, 'up', round(up['up'], 2), up['m'],
      'lift', round(liftI['lift_I'], 2), round(lift['lift_II'], 2), lift['m'], round(l3['lift_III'], 2), l3['m'], 'W8', [round(w) for w in (min(W8), max(W8))], 'n', n_rpm, C1)

# ---------------- gráfico uso (2) vs horas
fig, ax = plt.subplots(figsize=(6.4, 2.9))
for pl, col, lab in ((PL[FOR], '#1565c0', 'p_L = 7,2 (FORVIS 262 BHN)'), (PL[DEM], '#00695c', 'p_L = 5,6 (Demag GGG 70)'), (PL_B, '#8a8a8a', 'p_L = 5,0 (barra 1045, control C-2)')):
    X, Y = [], []
    for k, lo, hi in T_LIM[1:]:
        hi = min(hi, 80000); u = G2['I'][2] * 1e3 / (b * D) / (pl * C1 * c2((lo + hi) / 2)) * 100
        X += [lo, hi]; Y += [u, u]
    ax.plot(X, Y, color=col, lw=2, label=lab)
ax.axhline(100, color='#b71c1c', ls='--', lw=1); ax.plot([T_C], [U2 * 100], 'o', color='#00695c')
ax.annotate(f'R-01 a R-13: {T_C:,.0f} h → {U2*100:.0f} %'.replace(',', '.'), (T_C, U2 * 100), textcoords='offset points', xytext=(-70, 10), fontsize=7)
ax.set_xscale('log'); ax.set_xlim(500, 80000); ax.set_xlabel('Horas de traslación del carro en la vida, T [h]'); ax.set_ylabel('Uso desgaste (2) [%]')
ax.grid(True, which='both', lw=0.3); ax.legend(fontsize=7, loc='upper left'); fig.tight_layout(); fig.savefig(HERE / 'uso_vs_horas.pdf'); plt.close(fig)

# =============================================================== texto (formato C)
def picto(rojo, esc=0.9):
    """Corte de la rueda sobre la barra: banda, pestañas, barra y ala del HEB. Solo la magnitud del paso en rojo."""
    g = [r"\draw[thick] (-0.57,0) rectangle (0.57,1.14);", r"\draw[thick] (-1.2,-0.22) rectangle (1.2,0);",
         r"\draw[thick] (-0.65,1.14) rectangle (0.65,2.2); \draw[thick] (-0.89,0.84) rectangle (-0.65,2.2) (0.65,0.84) rectangle (0.89,2.2);",
         r"\node[font=\tiny] at (0,0.57) {barra}; \node[font=\tiny] at (0,1.7) {rueda};"]
    if rojo == 'P': g.append(r"\draw[-latex,very thick,bad] (0,2.9) -- (0,2.25) node[pos=0,above,font=\scriptsize] {$P$};")
    if rojo == 'b': g.append(r"\draw[bad,very thick,|-|] (-0.51,1.3) -- (0.51,1.3) node[midway,above,font=\scriptsize] {$b$};")
    if rojo == 'H': g.append(r"\draw[-latex,very thick,bad] (-1.6,1.0) -- (-0.92,1.0) node[pos=0,left,font=\scriptsize] {$H$};")
    if rojo == 'up': g.append(r"\draw[-latex,very thick,bad] (1.2,0.9) -- (1.2,1.6) node[right,font=\scriptsize] {$\mu H-N$};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

q1 = G1['II'][2] * 1e3 / (b * D); q2 = G2['I'][2] * 1e3 / (b * D)
chk = [('Carga máxima, rueda Demag', U1), ('Desgaste, rueda Demag', U2), ('Carga máxima, rueda FORVIS', U1F), ('Desgaste, rueda FORVIS', U2F)]
gob = max(range(4), key=lambda i: chk[i][1])
tab = "".join(f"{RUEDA[r['m']]} & {fm(r['I'][0], 1)} & {fm(r['I'][1], 1)} & {fm(r['I'][2], 1)} & {fm(r['II'][2], 1)} & {fm(U[DEM][r['m']][0], 2)} & {fm(U[DEM][r['m']][1], 2)} & {fm(U[FOR][r['m']][1], 2)} & {fm(r['Hmax'], 1)} & {fm(r['up'], 2)}\\\\\n" for r in filas)
tx = [r"""
\section{Objeto, alcance y revisiones}
Se verifica el contacto entre la rueda del carro del redler y la barra de rodadura □2¼″ SAE 1045, para las dos ruedas posibles: Demag DRS 200 (GGG 70) y cabezal FORVIS (262 BHN). Se da además el empuje de la pestaña sobre la barra, dato de su sujeción.

\textbf{Fuera del alcance:} bloque de rueda (rodamientos, eje, motorreductor), garra antivuelco, sujeción de la barra, topes del carro y HEB 120 bajo la rueda.

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 22 dic 2026 & Emisión.\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
FEM 2.131/2.132 (1997) & §4-2.4.1 ec.~(1) y (2); T.4-2.4.1.3 ($p_L$); T.4-2.4.1.4.b ($C_1$); T.4-2.4.1.5 ($C_2$); T.2-1.3.2 (clases T); 2-2.2.5 ($\mu$) & Rige\\
ISO 5049-1:1994 & Casos I a III y factores $\nu$ de las combinaciones del modelo & Cargas\\
Shigley, 9.ª ed. & Ec.~(2-21): $S_u\approx3{,}4\,HB$ para aceros & Complemento\\
Catálogo Demag 20872244 & DRS 200: Ø200, GGG 70 & Fabricante\\
RISA-3D V22 & Fuerzas en los vínculos de rueda M508--M511, 14 corridas (7 posiciones, variantes Tensores y Pistón), contrapeso 35\,kN & Modelo estructural\\\bottomrule
\end{tabularx}\end{center}

\textbf{Criterios de cálculo (Decisión interna D-TR23):}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{C-1} (D-TR10): las cargas de FEM van sin mayorar: cada combinación del modelo se divide por su $\nu$.
\item \textbf{C-2}: $p_L$ se toma con la $R_m$ de la rueda (T.4-2.4.1.3, al pie de la letra); con la $R_m$ de la barra va de control.
\item \textbf{C-3}: roce de la pestaña contra el costado de la barra con $\mu=0{,}25$ (FEM 2-2.2.5).
\item \textbf{C-4}: una rueda despegada entra con $P_{min}=0$ en $P_{mean}$.
\item \textbf{C-5}: se usan todas las combinaciones de los casos I y II, también las de excavación con el carro quieto (decisión interna D-TR17): del lado seguro.
\item \textbf{C-6}: $R_m$ de la rueda FORVIS por su dureza con Shigley ec.~(2-21): $3{,}4\cdot262=""" + fm(RM[FOR], 0) + r"""$\,MPa.
\end{itemize}
""", r"""
\section{Datos de entrada}
\begin{center}""" + picto(None, 1.3) + r"""\end{center}
{\footnotesize Corte transversal de la rueda sobre la barra □2¼″, apoyada en el ala del HEB 120. Esquemático: la rueda del carro no está en el CAD.}

\medskip\noindent
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Barra}
$l^{B}$ & """ + fm(L_BARRA, 2) + r""" & mm\\
$r^{B}$ (canto) & """ + fm(R_CANTO, 0) + r""" & mm\\
$b$ & """ + fm(b, 2) + r""" & mm\\
$R_m^{B}$ & """ + fm(RM_BARRA, 0) + r""" & MPa\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Rueda y servicio}
$D^{R}$ & """ + fm(D, 0) + r""" & mm\\
$p_L$ Demag / FORVIS & """ + fm(PL[DEM], 1) + " / " + fm(PL[FOR], 1) + r""" & MPa\\
$v$ & """ + fm(V, 0) + r""" & m/min\\
$T$ & """ + fm(T_C, 0) + r""" & h\\
$C_1$ / $C_2$ & """ + fm(C1, 2) + " / " + fm(c2(T_C), 2) + r""" & --\\
\end{tabular}\end{minipage}

\smallskip{\footnotesize Superíndices: B = barra; R = rueda.}

\subsection*{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule
Símbolo & Qué es & Unidad & Origen\\\midrule
$l^B$, $r^B$ & Lado y radio de canto de la barra & mm & CAD; supuesto S2\\
$b$ & Ancho útil de contacto, $l-2r$ (cabeza plana) & mm & FEM 4-2.4.1.2\\
$D^R$ & Diámetro de la rueda & mm & Fabricante\\
$R_m$ & Resistencia a la tracción del material & MPa & Fabricante; supuestos S3, S4, S5\\
$p_L$ & Presión límite según la $R_m$ de la rueda & MPa & FEM T.4-2.4.1.3\\
$T$ & Horas de traslación del carro en la vida & h & Requisitos R-01 a R-13 (D-TR9)\\
$C_1$, $C_2$ & Coeficientes por velocidad y diámetro, y por clase de utilización & -- & FEM T.4-2.4.1.4.b y T.4-2.4.1.5\\
$\nu$ & Factor del caso de carga (I 1,5; II 1,33; III 1,2) & -- & ISO 5049-1 §5.3\\
$P_{min}$, $P_{max}$ & Carga vertical mínima y máxima de una rueda en un caso, sin $\nu$ & kN & Modelo estructural\\
$P_{mean}$ & Carga media, $(P_{min}+2P_{max})/3$ & kN & FEM 4-2.4.1.1\\
$H$, $N$ & Fuerza transversal sobre la pestaña y carga vertical de la rueda & kN & Modelo estructural\\
$\mu$ & Roce de la pestaña contra la barra & -- & FEM 2-2.2.5 (C-3)\\
DCR & Relación demanda/capacidad; verifica si es $\le 1$ & -- & --\\\bottomrule
\end{tabularx}}
""", r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Rueda que gobierna & Demanda & Capacidad & DCR & \\\midrule
""" + "".join(f"{('\\textbf{'+t+'}') if i == gob else t} & {RUEDA[gm['m']][0]} & {fm(q, 2)}\\,MPa & {fm(c, 2)}\\,MPa & {fm(u, 2)} & {'\\okbox' if u <= 1 else '\\nobox'}\\\\\n"
              for i, ((t, u), gm, q, c) in enumerate(zip(chk, (G1, G2, G1, G2), (q1, q2, q1, q2),
                                                         (1.38 * PL[DEM], PL[DEM] * C1 * c2(T_C), 1.38 * PL[FOR], PL[FOR] * C1 * c2(T_C))))) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR: relación demanda/capacidad. Cargas del modelo divididas por $\nu$ (C-1). Control con $p_L$ de la barra (5,0\,MPa): desgaste """ + fm(U2_B, 2) + r""". Control con las combinaciones de servicio S1 y S3 sin escalar: desgaste Demag """ + fm(U2_SERV, 2) + r""".}

\subsection*{Resultado}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Las dos ruedas verifican sobre la barra con Ø200. De la serie 160 a 315, el Ø mínimo de la FORVIS que verifica es """ + fm(D_MIN_F, 0) + r"""\,mm.
\item Ninguna rueda se despega en los casos I y II (mínimo """ + fm(lift['lift_II'], 1) + r"""\,kN). En el caso III la rueda """ + RUEDA[l3['m']][0] + r""" tira """ + fm(-l3['lift_III'], 1) + r"""\,kN hacia la garra antivuelco.
\item Empuje de la pestaña hacia arriba sobre la barra: """ + fm(max(up['up'], 0), 2) + r"""\,kN como máximo (dato de la sujeción).
\end{itemize}
""", r"""
\section{Demanda}
\subsection{Clase de utilización}
""" + paso('Horas de traslación y clase', al(r"T=" + fm(T_C, 0) + r"\,\mathrm{h}\ \Rightarrow\ \text{clase " + clase(T_C) + r"}\ (6300\ \text{a}\ 12\,500\,\mathrm{h})", r"C_2=\boxed{" + fm(c2(T_C), 2) + "}"),
           'Requisitos R-01 a R-13 (D-TR9); FEM T.2-1.3.2 y T.4-2.4.1.5', 'Horas del simulador de operación: 5 años, 13 locaciones por año, 210 etapas por locación.')
   + paso('Velocidad de la rueda', al(r"n=\frac{v}{\pi D}=" + fm(n_rpm, 1) + r"\,\mathrm{rpm}", r"C_1=\boxed{" + fm(C1, 2) + "}"), 'FEM T.4-2.4.1.4.b', 'Con Ø200 y 20\\,m/min.')
   + r"""
\subsection{Cargas por rueda}
""" + paso('Carga media de la rueda', al(r"P_{mean}=\frac{P_{min}+2\,P_{max}}{3}"), 'FEM 4-2.4.1.1; C-1, C-4',
           'Por rueda y por caso, con las 7 posiciones del carro y las 2 variantes del modelo. Caso I para el desgaste; caso II para la carga máxima.', picto('P'))
   + r"""
\begin{center}\footnotesize\begin{tabular}{@{}lrrrrrrrrr@{}}\toprule
Rueda & $P_{min,I}$ & $P_{max,I}$ & $P_{mean,I}$ & $P_{mean,II}$ & (1) D & (2) D & (2) F & $H_{max}$ & $\mu H-N$\\\midrule
""" + tab + r"""\bottomrule\end{tabular}\end{center}
{\footnotesize Cargas en kN, sin $\nu$. (1) y (2): DCR de carga máxima y desgaste; D = Demag, F = FORVIS Ø200. Último: empuje hacia arriba con la rueda apoyada (positivo levanta la barra).}
""", r"""
\section{Verificaciones}
""" + chequeo('Carga máxima, rueda Demag', RUEDA[G1['m']] + ', caso II', f"{fm(q1, 2)}\\,MPa", f"{fm(1.38 * PL[DEM], 2)}\\,MPa", U1)
   + paso('Presión media de contacto, caso II', al(r"q=\frac{P_{mean,II}}{b\,D}", r"q=\frac{" + fm(G1['II'][2] * 1e3, 0) + r"\,\mathrm{N}}{" + fm(b, 2) + r"\cdot" + fm(D, 0) + r"\,\mathrm{mm^2}}", r"q=\boxed{" + fm(q1, 2) + r"\MPa}"),
          'FEM 4-2.4.1, ec.~(1)', 'Lo que aprieta la rueda contra la barra con la carga más alta.', picto('b'))
   + paso('Límite', al(r"q_{lim}=1{,}38\,p_L=1{,}38\cdot" + fm(PL[DEM], 1), r"q_{lim}=\boxed{" + fm(1.38 * PL[DEM], 2) + r"\MPa}"), 'FEM 4-2.4.1, ec.~(1); T.4-2.4.1.3', '$p_L$ de la GGG 70 ($R_m$ 700\\,MPa, supuesto S3).')
   + chequeo('Desgaste, rueda Demag', RUEDA[G2['m']] + ', caso I', f"{fm(q2, 2)}\\,MPa", f"{fm(PL[DEM] * C1 * c2(T_C), 2)}\\,MPa", U2)
   + paso('Presión media de contacto, caso I', al(r"q=\frac{P_{mean,I}}{b\,D}", r"q=\frac{" + fm(G2['I'][2] * 1e3, 0) + "}{" + fm(b, 2) + r"\cdot" + fm(D, 0) + "}", r"q=\boxed{" + fm(q2, 2) + r"\MPa}"),
          'FEM 4-2.4.1, ec.~(2)', 'La carga de servicio que gasta la rueda.')
   + paso('Límite', al(r"q_{lim}=p_L\,C_1\,C_2=" + fm(PL[DEM], 1) + r"\cdot" + fm(C1, 2) + r"\cdot" + fm(c2(T_C), 2), r"q_{lim}=\boxed{" + fm(PL[DEM] * C1 * c2(T_C), 2) + r"\MPa}"),
          'FEM 4-2.4.1, ec.~(2)', 'Con la velocidad y las horas de la clase ' + clase(T_C) + '.')
   + chequeo('Carga máxima, rueda FORVIS', RUEDA[G1['m']] + ', caso II', f"{fm(q1, 2)}\\,MPa", f"{fm(1.38 * PL[FOR], 2)}\\,MPa", U1F)
   + paso('Límite', al(r"q_{lim}=1{,}38\cdot" + fm(PL[FOR], 1), r"q_{lim}=\boxed{" + fm(1.38 * PL[FOR], 2) + r"\MPa}"), 'FEM T.4-2.4.1.3; C-6', f"$p_L$ con $R_m\\approx{fm(RM[FOR], 0)}$\\,MPa (supuesto S5). Misma presión que la Demag (Ø200).")
   + chequeo('Desgaste, rueda FORVIS', RUEDA[G2['m']] + ', caso I', f"{fm(q2, 2)}\\,MPa", f"{fm(PL[FOR] * C1 * c2(T_C), 2)}\\,MPa", U2F)
   + paso('Límite', al(r"q_{lim}=" + fm(PL[FOR], 1) + r"\cdot" + fm(C1, 2) + r"\cdot" + fm(c2(T_C), 2), r"q_{lim}=\boxed{" + fm(PL[FOR] * C1 * c2(T_C), 2) + r"\MPa}"), 'FEM 4-2.4.1, ec.~(2); C-6', '')
   + r"""
\begin{center}\includegraphics[width=0.8\linewidth]{uso_vs_horas.pdf}\end{center}
{\footnotesize DCR a desgaste de la rueda que gobierna contra las horas del carro en la vida, para cada $p_L$. El punto marca las """ + fm(T_C, 0) + r"""\,h de los requisitos.}

\section{Empuje sobre la barra}
""" + paso('Despegue de la rueda', al(r"N_{min,I-II}=" + fm(lift['lift_II'], 1) + r"\kN>0", r"N_{min,III}=\boxed{" + fm(l3['lift_III'], 1) + r"\kN}"),
           'Modelo estructural, caso III (LC 54--68)', f"En los casos I y II ninguna rueda queda traccionada. En el caso III la rueda {RUEDA[l3['m']]} tira; lo toma la garra antivuelco bajo el ala del HEB, no la barra.", picto('P'))
   + paso('Roce de la pestaña', al(r"E=\mu\,H-N", r"E_{max}=\boxed{" + fm(up['up'], 2) + r"\kN}"), 'FEM 2-2.2.5; C-3',
          f"Empuje hacia arriba sobre la barra con la rueda apoyada, rueda {RUEDA[up['m']]}. Con $\\mu=0{{,}}3$: {fm(up['upmu'][0.3], 2)}\\,kN; con 0,5: {fm(up['upmu'][0.5], 2)}\\,kN.", picto('up'))
   + paso('Giro de traslación sobre las pestañas', al(r"H=|V_Z|+H_g", r"H_g=\boxed{" + fm(HGMAX, 2) + r"\kN}\ \text{por eje}"), 'Memoria de potencia del carro; criterio C-5',
          "Con 4 ruedas motrices (2 por testera), lo que el riel $z=-750$ pide en X y no le dan sus motores gira el carro; lo toman las pestañas. Se suma al $|V_Z|$ de RISA en las combinaciones de traslación (LC 14, 15 y 42 a 45), con el mismo signo (lado seguro). La rueda sigue apoyada: no cambia $E_{max}$.", picto('up'))
   + r"""

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X l@{}}\toprule
ID & Dato & Valor adoptado & Estado\\\midrule
S2 & Radio de canto de la barra & 3\,mm (el CAD no lo modela) & a verificar\\
S3 (S-039) & $R_m$ de la rueda Demag & 700\,MPa (GGG 70) & a verificar\\
S4 (S-040) & $R_m$ de la barra & 570\,MPa (SAE 1045, sin certificado) & a verificar\\
S5 (S-C03) & $R_m$ de la rueda FORVIS & """ + fm(RM[FOR], 0) + r"""\,MPa (262 BHN, C-6) & a verificar\\\bottomrule
\end{tabularx}\end{center}
\textbf{Pendientes:}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Diámetro y material de la rueda FORVIS en la cotización.
\item Corrida del carro solo: confirmaría el giro de traslación (criterio C-5); no la hay.
\end{itemize}
"""]
porta = portada(chk, gob, [('Cargas', 'RISA-3D V22, dividido por $\\nu$'), ('Norma', 'FEM 2.131/2.132 (1997) §4-2.4')],
                'memorias/rueda-riel-carro/rev-5/calc.py', 'S2 (canto de la barra), S3 y S5 (material de la rueda), S4 (material de la barra).')
vals = dict(titulo='Rueda del carro sobre la barra de rodadura', subtitulo='Scrapper · Demag DRS 200 o FORVIS sobre □2¼″ SAE 1045',
            titulo_corto='Rueda--riel del carro', rev='0', fecha='22 de diciembre de 2026', clave='')
rc, err, ovf = documento(HERE, 'memoria-rueda-riel-carro', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
