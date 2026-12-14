"""Memoria rueda–riel del carro, Rev. 5: RISA V19_V2 (contrapeso 35 kN), clase T6 (7207 h, D-TR9), combinaciones que pide FEM sin ν (D-TR10),
dos ruedas posibles: Demag DRS 200 (GGG 70) y cabezal FORVIS (262 BHN), sobre la barra □2¼″ SAE 1045 apoyada en el HEB 120.
FEM 2.131/2.132 (1997) §4-2.4.1, T.4-2.4.1.3/.4/.5 y §2-1.3.2 (tablas en rueda-riel-puente/rev-7/fem_rueda.py, leídas el 9 y el 14 dic 2026).
Shigley (9.ª ed. en español) ec. (2-21) S_u = 3,4·HB MPa para aceros, leída el 14 dic 2026.
Uso: python3 cargas_carro_v19v2.py (una vez) ; python3 calc.py"""
import sys, json, shutil
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19')); sys.path.insert(0, str(HERE.parents[1] / 'rueda-riel-puente/rev-7'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build
from fem_rueda import c1, c2, clase, T_LIM

d = json.load(open(HERE / 'cargas_carro_v19v2.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.0
CASO = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69)}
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

# ---------------- cargas por rueda (sin ν, D-TR10)
filas = []
for m in RUEDA:
    r = dict(m=m)
    for k, lcs in CASO.items():
        N = [d[p]['E'][m][str(lc)]['I'][0] / NU(lc) for p in d for lc in lcs]
        r[k] = (max(0, min(N)), max(N), (max(0, min(N)) + 2 * max(N)) / 3)   # I-4: rueda despegada -> Pmin = 0
    up = [(MU * abs(e[2]) / NU(lc) - e[0] / NU(lc), abs(e[2]) / NU(lc)) for p in d for lc in range(8, 69)
          for e in [d[p]['E'][m][str(lc)]['I']] if e[0] >= 0]
    r['Hmax'] = max(h for _, h in up); r['up'] = max(u for u, _ in up)
    r['upmu'] = {mu: max(u + (mu - MU) * h for u, h in up) for mu in (0.3, 0.5)}
    lmin = lambda lcs: min(d[p]['E'][m][str(lc)]['I'][0] / NU(lc) for p in d for lc in lcs)
    r['lift_I'] = lmin(range(8, 18)); r['lift_II'] = lmin(range(18, 54)); r['lift_III'] = lmin(range(54, 69))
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
for pl, col, lab in ((PL[FOR], '#1565c0', 'p_L = 7,2 (FORVIS 262 BHN)'), (PL[DEM], '#00695c', 'p_L = 5,6 (Demag GGG 70)'), (PL_B, '#8a8a8a', 'p_L = 5,0 (barra 1045, control I-2)')):
    X, Y = [], []
    for k, lo, hi in T_LIM[1:]:
        hi = min(hi, 80000); u = G2['I'][2] * 1e3 / (b * D) / (pl * C1 * c2((lo + hi) / 2)) * 100
        X += [lo, hi]; Y += [u, u]
    ax.plot(X, Y, color=col, lw=2, label=lab)
ax.axhline(100, color='#b71c1c', ls='--', lw=1); ax.plot([T_C], [U2 * 100], 'o', color='#00695c')
ax.annotate(f'R-01 a R-13: {T_C:,.0f} h → {U2*100:.0f} %'.replace(',', '.'), (T_C, U2 * 100), textcoords='offset points', xytext=(-70, 10), fontsize=7)
ax.set_xscale('log'); ax.set_xlim(500, 80000); ax.set_xlabel('Horas de traslación del carro en la vida, T [h]'); ax.set_ylabel('Uso desgaste (2) [%]')
ax.grid(True, which='both', lw=0.3); ax.legend(fontsize=7, loc='upper left'); fig.tight_layout(); fig.savefig(HERE / 'uso_vs_horas.pdf'); plt.close(fig)

# ---------------- memoria
(HERE / 'marca').mkdir(exist_ok=True); shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
P = dict(titulo='Rueda del carro sobre la barra de rodadura', subtitulo='Carro del redler: rueda Demag DRS 200 o FORVIS sobre □2¼″ SAE 1045 — FEM 2.131/2.132 §4-2.4, RISA V19\\_V2',
         titulo_corto='Rueda–riel del carro', rev='5', fecha='14 de diciembre de 2026', norma_base='FEM 2.131/2.132 (1997) §4-2.4',
         normas_compl='ISO 5049-1:1994 (cargas); Shigley ec. (2-21)', origen_cargas='RISA V19\\_V2 (CP 35\\,kN): vínculos M508--M511, / $\\nu$',
         origen_geometria='Barra □2¼″ (STEP 10.03); rueda DRS 200 (catálogo Demag)', scripts='\\texttt{cargas\\_carro\\_v19v2.py}, \\texttt{calc.py}',
         objeto=('Verificar el contacto entre la rueda del carro del redler y la barra de rodadura □2¼″ SAE 1045 por FEM 2.131/2.132 §4-2.4, con las fuerzas de RISA V19\\_V2 (contrapeso de 35\\,kN), '
                 'la clase T6 de los requisitos de servicio (D-TR9) y las dos ruedas posibles: Demag DRS 200 (GGG 70) y cabezal FORVIS (262 BHN). Se da además el empuje de la pestaña sobre la barra, dato de la sujeción.'),
         fuera_alcance='bloque de rueda (rodamientos, eje, motorreductor), garra antivuelco, sujeción de la barra y topes del carro (memorias propias), HEB 120 bajo la rueda.',
         recomendacion=(f"Las dos ruedas verifican sobre la barra. Demag DRS 200: desgaste {pct(U2)} (T6, $p_L$ 5,6) y carga máxima {pct(U1)}. "
                        f"FORVIS de 262 BHN con el mismo Ø200: {pct(U2F)} y {pct(U1F)} ($p_L$ 7,2); de la serie 160 a 315, el Ø mínimo que verifica es {fm(D_MIN_F,0)}\\,mm. "
                        f"Con $p_L$ de la barra 1045 (control I-2) da {pct(U2_B)}. Con contrapeso de 35\\,kN ninguna rueda se despega en los casos I y II "
                        f"(mínimo {fm(lift['lift_II'],1)}\\,kN, rueda {RUEDA[lift['m']][0]}); en el caso III la rueda {RUEDA[l3['m']][0]} tira {fm(-l3['lift_III'],1)}\\,kN hacia la garra. "
                        f"La pestaña empuja la barra hacia arriba como mucho {fm(max(up['up'],0),2)}\\,kN."))
B = {}
B['CASOS'] = [fila('(1) Carga máxima', '$P_{mean,II}/(b\\,D)\\le1{,}38\\,p_L$'), fila('(2) Desgaste', '$P_{mean,I}/(b\\,D)\\le p_L\\,C_1\\,C_2$'), fila('(3) Empuje de la pestaña', '$\\mu H-N$ con la rueda apoyada')]
B['RESUMEN_PORTADA'] = [fila('(1) Carga máxima, Demag', pct(U1), estado(U1)), fila('(2) Desgaste T6, Demag\\supu{S3}', pct(U2), estado(U2)),
                        fila('(2) Desgaste T6, FORVIS Ø200\\supu{S5}', pct(U2F), estado(U2F)), fila('(3) Empuje sobre la barra', f"{fm(max(up['up'],0),2)}\\,kN", '—')]
B['REVISIONES'] = [fila('0–2', '24 nov – 1 dic 2026', 'Cargas anteriores a V19 (chat «Diseño de testera y traslación»).'),
                   fila('3', '9 de diciembre de 2026', 'Rehecha con V19 y FEM leída en la sesión; horas con el ciclo de barridas; empuje de la pestaña.'),
                   fila('4', '9 de diciembre de 2026', 'Factores con y sin $\\nu$; servicio sin escalar; 20\\,m/min.'),
                   fila('5', P['fecha'], 'RISA V19\\_V2 con contrapeso de 35\\,kN (datos finales); horas de los requisitos R-01 a R-13 (7207\\,h, T6; D-TR9); $C_1$ de T.4-2.4.1.4.b; rueda FORVIS de 262 BHN como alternativa ($R_m$ por Shigley ec. 2-21).')]
B['TABLA_NORMAS'] = [fila('FEM 2.131/2.132 (1997)', '§2-1.3.2 (clases T); §2-2.2.5 ($\\mu$); §4-2.4.1 ec.~(1) y (2); T.4-2.4.1.3 $p_L$; T.4-2.4.1.4.b $C_1$; T.4-2.4.1.5 $C_2$', 'Leída el 9/12 y el 14/12'),
                     fila('ISO 5049-1:1994', 'Casos I a III y $\\nu$ de las combinaciones de RISA', 'En el proyecto'),
                     fila('Shigley (9.ª ed.)', 'Ec. (2-21): $S_u\\approx3{,}4\\,HB$\\,MPa, aceros (aproximación gruesa)', 'Leída el 14/12'),
                     fila('Catálogo Demag 20872244', 'DRS 200: Ø200, fundición nodular GGG 70', 'Leído el 9/12')]
B['INTERPRETACIONES'] = ['\\item Cargas de FEM sin mayorar: cada combinación de RISA dividida por su $\\nu$ (D-TR10). — Estado: aprobada.',
                         '\\item $p_L$ al pie de la letra con el $R_m$ de la rueda (T.4-2.4.1.3); control I-2 con la barra 1045 ($p_L$ 5,0). — Estado: rige la letra; I-2 como control.',
                         '\\item I-3: roce de la pestaña contra el costado de la barra, $\\mu=0{,}25$ (FEM 2-2.2.5). — Estado: \\conf.',
                         '\\item I-4: rueda despegada, $P_{min}=0$ en $P_{mean}$. — Estado: \\conf.',
                         '\\item I-6: $R_m$ de la rueda FORVIS por su dureza con Shigley ec. (2-21), que el libro da para aceros como aproximación gruesa ($3{,}4\\cdot262=' + fm(RM[FOR], 0) + '$\\,MPa; $p_L$ 7,2 con $R_m>800$). Lo pidió el responsable (14/12). — Estado: \\textbf{a aprobar}; la cotización de FORVIS debe dar el material.']
B['TABLA_DATOS'] = [fila('Rueda Demag', f'Ø{D:.0f}, GGG 70, $R_m\\ge700\\MPa$, $p_L$ 5,6\\supu{{S3}}', 'Catálogo Demag; responsable 14/12'),
                    fila('Rueda FORVIS', f'262 BHN, $R_m\\approx{fm(RM[FOR],0)}\\MPa$, $p_L$ 7,2\\supu{{S5}}', 'Catálogo FORVIS; Shigley (2-21)'),
                    fila('Barra', f'□{fm(L_BARRA,2)}, SAE 1045, $R_m=570\\MPa$\\supu{{S4}}', 'D-15; sin certificado'),
                    fila('Ancho útil', f'$b=l-2r={fm(L_BARRA,2)}-2\\cdot{fm(R_CANTO,0)}={fm(b,2)}\\mm$\\supu{{S2}}', 'FEM 4-2.4.1.2 (plana)'),
                    fila('Velocidad', f'{fm(V,0)}\\,m/min $\\Rightarrow n={fm(n_rpm,1)}$\\,rpm, $C_1={fm(C1,2)}$', 'R-07; T.4-2.4.1.4.b (Ø200, 20\\,m/min)'),
                    fila('Horas', f'{fm(T_C,0)}\\,h ({clase(T_C)}), $C_2={fm(c2(T_C),2)}$', 'R-01 a R-13 (D-TR9); T.2-1.3.2; T.4-2.4.1.5')]
tab = [fila(RUEDA[r['m']], fm(r['I'][0], 1), fm(r['I'][1], 1), fm(r['I'][2], 1), fm(r['II'][2], 1), pct(U[DEM][r['m']][0]), pct(U[DEM][r['m']][1]), pct(U[FOR][r['m']][1]), fm(r['Hmax'], 1), fm(r['up'], 2)) for r in filas]
body = r"""
% =====================================================================
\section{Clase de utilización del carro}
% =====================================================================
Requisitos de servicio R-01 a R-13 (D-TR9): 5 años, 13 locaciones por año, 210 etapas por locación, carro a 20\,m/min con rampa de 10\,s, pasadas de 0,74\,m. El simulador de operación (\texttt{operacion/simulador}) da $T=""" + fm(T_C, 0) + r"""$\,h en la vida: clase """ + clase(T_C) + r""" (FEM T.2-1.3.2, de 6300 a 12\,500\,h), $C_2=""" + fm(c2(T_C), 2) + r"""$. La Rev.~4 usaba 15\,088\,h (T7) con 10 años y otro ciclo.

% =====================================================================
\section{Factores en juego}
% =====================================================================
\begin{table}[H]\centering\small\caption{Factores de la verificación rueda--barra del carro.}
\begin{tabular}{@{}p{2.6cm}p{2.2cm}p{5.2cm}p{2.6cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra acá?\\\midrule
$\nu$ de ISO 5049-1 & I 1,5; II 1,33; III 1,2 & §5.3, seguridad de la estructura; RISA la lleva en las cargas & No: se quita (D-TR10)\\
$p_L$ & 5,6 / 7,2\,MPa & T.4-2.4.1.3, $R_m$ de la rueda & Sí\\
$C_1$ & """ + fm(C1, 2) + r""" & T.4-2.4.1.4.b, Ø y velocidad & Sí\\
$C_2$ & """ + fm(c2(T_C), 2) + r""" & T.4-2.4.1.5, clase """ + clase(T_C) + r""" & Sí\\
$C_{1max}\,C_{2max}$ & 1,38 & 4-2.4.1, ecuación (1) & Sí\\
$\mu$ de la pestaña & 0,25 & FEM 2-2.2.5 (I-3) & Solo en (3)\\\bottomrule
\end{tabular}\end{table}
Con las cargas de RISA con $\nu$ el desgaste (2) de la Demag daría """ + pct(G_NU2) + r""" (mezcla el coeficiente de la estructura con los de FEM; no se usa). Control sin escalar: con las combinaciones de servicio S1 y S3 (LC 94 y 95) la rueda """ + RUEDA[SERV[1]][0] + r""" da $P_{mean}=""" + fm(SERV[0], 1) + r"""$\,kN y """ + pct(U2_SERV) + r""". Reserva final a desgaste de la Demag: $1/""" + fm(U2, 3) + r"""=""" + fm(1 / U2, 2) + r"""$.

% =====================================================================
\section{Verificación de la rueda}
% =====================================================================
$P_{mean}=(P_{min}+2P_{max})/3$ de la misma rueda en las 7 posiciones del carro (FEM 4-2.4.1.1). Rueda Demag DRS 200 ($p_L=5{,}6$):
\begin{gather*}
(1)\quad\frac{""" + fm(G1['II'][2] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot200}=""" + fm(G1['II'][2] * 1e3 / (b * D), 3) + r"""\MPa\le1{,}38\cdot5{,}6=""" + fm(1.38 * 5.6, 2) + r"""\MPa\quad(\resultado{""" + pct(U1) + r"""})\quad""" + estado(U1) + r"""\\
(2)\quad\frac{""" + fm(G2['I'][2] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot200}=""" + fm(G2['I'][2] * 1e3 / (b * D), 3) + r"""\MPa\le5{,}6\cdot""" + fm(C1, 2) + r"""\cdot""" + fm(c2(T_C), 2) + r"""=""" + fm(5.6 * C1 * c2(T_C), 3) + r"""\MPa\quad(\resultado{""" + pct(U2) + r"""})\quad""" + estado(U2) + r"""
\end{gather*}
Unidades: N/(mm·mm) = MPa. Gobiernan las ruedas """ + RUEDA[G1['m']][0] + r""" (1) y """ + RUEDA[G2['m']][0] + r""" (2), del lado del redler ($z=+750$). Rueda FORVIS de 262 BHN con el mismo Ø200 ($p_L=7{,}2$, I-6): (1) """ + pct(U1F) + r""", (2) """ + pct(U2F) + r""". De la serie 160, 200, 250 y 315\,mm, el Ø mínimo que verifica es """ + fm(D_MIN_F, 0) + r"""\,mm. Control con $p_L=5{,}0$ de la barra (I-2): """ + pct(U2_B) + r""".
\begin{table}[H]\centering\footnotesize\caption{Por rueda [kN, sin $\nu$]. $H$: fuerza transversal en la pestaña; última columna: empuje hacia arriba $\mu H-N$ con la rueda apoyada (positivo = levanta la barra).}
\begin{tabular}{@{}lrrrrrrrrr@{}}\toprule
Rueda & $P_{min,I}$ & $P_{max,I}$ & $P_{mean,I}$ & $P_{mean,II}$ & (1) D & (2) D & (2) F & $H_{max}$ & $\mu H-N$\\\midrule
""" + "\n".join(tab) + r"""
\bottomrule\end{tabular}\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.82\linewidth]{uso_vs_horas.pdf}\caption{Uso a desgaste (2) de la rueda que gobierna contra las horas del carro, para cada $p_L$.}\end{figure}

% =====================================================================
\section{¿Puede el carro levantar la barra?}
% =====================================================================
Dato para la sujeción de la barra al HEB 120 (D-42).
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item \textbf{La rueda se despega.} Con contrapeso de 35\,kN ninguna rueda queda traccionada en los casos I y II: la mínima es """ + fm(lift['lift_II'], 1) + r"""\,kN (rueda """ + RUEDA[lift['m']] + r""") y en el caso I, """ + fm(liftI['lift_I'], 1) + r"""\,kN. En el caso III (LC 54--68: punta del redler apoyada, choques) la rueda """ + RUEDA[l3['m']] + r""" tira """ + fm(-l3['lift_III'], 1) + r"""\,kN sin $\nu$. Ese tiro lo toma la garra antivuelco bajo el ala del HEB~120; la barra no lo recibe.
\item \textbf{La pestaña roza contra el costado de la barra.} El empuje neto hacia arriba es $\mu H-N$ con la rueda apoyada. Máximo: """ + fm(up['up'], 2) + r"""\,kN (rueda """ + RUEDA[up['m']] + r"""). Con $\mu=0{,}3$: """ + fm(up['upmu'][0.3], 2) + r"""\,kN; con 0,5: """ + fm(up['upmu'][0.5], 2) + r"""\,kN. """ + ('Negativo: la barra no se levanta.' if up['up'] <= 0 else 'Es la carga hacia arriba de la sujeción.') + r"""
\end{enumerate}
Con 2 ruedas motrices de un solo riel (memoria de potencia del carro, Rev.~0) el giro suma una fuerza lateral de hasta 5,3\,kN por eje, del orden de $H_{max}$ de la tabla. Se suman en la misma combinación con la corrida del carro solo con X restringido en las ruedas motrices (pendiente); con eso se verifican las pestañas y los topes laterales ⅝″.
"""
B['TABLA_RESUMEN'] = [fila('(1) Carga máx., D / F', f'{pct(U1)} / {pct(U1F)}', estado(U1)), fila('(2) Desgaste T6, D / F', f'{pct(U2)} / {pct(U2F)}', estado(U2)),
                      fila('(2) control barra (I-2)', pct(U2_B), estado(U2_B)), fila('(2) servicio sin escalar', pct(U2_SERV), estado(U2_SERV)),
                      fila('Despegue caso III', f"{fm(-l3['lift_III'],1)} kN a la garra", '—'), fila('(3) Empuje de la pestaña', f"{fm(up['up'],2)} kN", '—')]
B['PENDIENTES'] = ['\\item Radio de canto de la barra (S2), certificado del 1045 (S4), material de la rueda (S3, S5).',
                   '\\item FORVIS: diámetro y material de la rueda del cabezal en la cotización.', '\\item Fuerza lateral con 2 motrices: corrida del carro solo; pestañas y topes laterales ⅝″.', '\\item Interpretación I-6.', '\\item Revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{cargas\\_carro\\_v19v2.py}: esfuerzos de los vínculos M508--M511 en las 7 corridas V19\\_V2.', '\\item \\texttt{calc.py}: verificación, empuje, gráfico y memoria. Tablas de FEM: \\texttt{fem\\_rueda.py} de la rueda del puente, Rev.~7.']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2, requisitos, catálogos'), fila('Cláusulas', 'FEM y Shigley leídos en la sesión'), fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'),
                  fila('Orden de magnitud', f"Suma de las 4 ruedas en LC 8/ν: {fm(min(W8),0)} a {fm(max(W8),0)} kN (carro + redler + contrapeso de 35)"), fila('Revisión independiente', 'Pendiente'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S2', dato='Radio de canto de la barra', valor='3 mm', fuente='Registro (el STEP no lo modela)', impacto='$b$', estado='a verificar'),
       dict(id='S3 (S-039)', dato='$R_m$ de la rueda Demag', valor='700 MPa (GGG 70)', fuente='Catálogo Demag; responsable 14/12', impacto='$p_L$ (umbral 600)', estado='a verificar'),
       dict(id='S4 (S-040)', dato='$R_m$ de la barra', valor='570 MPa (SAE 1045)', fuente='Sin certificado', impacto='Control I-2', estado='a verificar'),
       dict(id='S5 (S-C03)', dato='$R_m$ de la rueda FORVIS', valor=f'{fm(RM[FOR],0)} MPa (262 BHN)', fuente='Shigley (2-21), I-6', impacto='$p_L$ (umbral 800)', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv', impacto='Lectura de las cargas', estado='a verificar')]
build(str(HERE), 'memoria-rueda-riel-carro-rev5', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
