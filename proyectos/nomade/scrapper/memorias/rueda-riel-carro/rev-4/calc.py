"""Memoria rueda–riel del carro, Rev. 4 (factores explícitos; 20 m/min confirmada): bloque Demag DRS 200 sobre la barra □2¼″ SAE 1045 apoyada en el HEB 120.
FEM 2.131/2.132 (1997) §4-2.4 (leída el 9 dic 2026). Cargas: fuerza axil y cortes de los vínculos de rueda M508–M511 en las 14 corridas V19
(cargas_carro_v19.py -> cargas_carro_v19.json), divididas por ν. Rehecha desde cero (la Rev. 2 quedó en un chat; responsable, 9/12).
Incluye la fuerza vertical hacia arriba que la pestaña puede hacer sobre la barra (dato para la sujeción vertical del riel)."""
import sys, json, shutil, math
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19')); sys.path.insert(0, str(HERE.parents[1] / 'rueda-riel-puente/rev-5'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build
from fem_rueda import c1, c2, clase, T_LIM

d = json.load(open(HERE / 'cargas_carro_v19.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2
CASO = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69)}
RUEDA = {'M508': 'A (x−, z=+750)', 'M509': 'B (x−, z=−750)', 'M510': 'C (x+, z=−750)', 'M511': 'D (x+, z=+750)'}

# ---------------- datos
D = 200.0                     # Ø de la rueda DRS 200 (catálogo Demag 20872244, tabla de dimensiones)
L_BARRA, R_CANTO = 57.15, 3.0 # □2¼″; radio de canto SUPUESTO S2 (el STEP no lo modela)
b = L_BARRA - 2 * R_CANTO     # FEM 4-2.4.1.2, cabeza plana: b = l − 2r
RM_RUEDA, RM_BARRA = 700, 570 # GGG 70 (catálogo Demag; EN-GJS-700-2: Rm mín. 700 MPa, SUPUESTO S3); SAE 1045 laminado, SUPUESTO S4 (sin certificado)
def pL(rm): return 8 if rm > 1000 else 7.2 if rm > 800 else 6.5 if rm > 700 else 5.6 if rm > 600 else 5.0 if rm > 500 else None   # T.4-2.4.1.3
PL = pL(RM_RUEDA)             # T.4-2.4.1.3 al pie de la letra: material de la rueda (GGG 70 -> 5,6)
PL_B = pL(RM_BARRA)           # control I-2: con el material de la barra 1045 (5,0)
V = 20.0                      # m/min, velocidad del carro, alrededor de 20 (responsable, 9/12; confirmada como de trabajo en el hilo Traslación). C1 con la máxima (C1 menor) y horas con la máxima: ver V_T8
RAMPA = 4.0                   # s por arranque, igual que el puente (registro, variador)
n_rpm, C1 = c1(V, D)
# horas del carro (SUPUESTO S1): por barrida va y vuelve a lo largo del puente; recorrido medido en RISA V19 entre IZQUIERDA y DERECHA
xs = [d[p]['coord']['N475'][0] for p in d]; RECORRIDO = (max(xs) - min(xs)) / 1000
N_B = 5.2e5                   # S-026
T_C = N_B * 2 * (RECORRIDO / V * 60 + RAMPA) / 3600
V_T8 = RECORRIDO * 60 / (25000 * 3600 / (2 * N_B) - RAMPA)   # por debajo de esta velocidad media pasa a T8
MU = 0.25                     # FEM 2-2.2.5: "structural parts with sliding friction" (interpretación I-3, pestaña contra el costado de la barra)
assert abs(RECORRIDO - 16.076) < 0.01 and abs(b - 51.15) < 0.01 and C1 == 0.99 and PL == 5.6 and PL_B == 5.0

# ---------------- cargas por rueda
def armar(NU):
  filas = []
  for cp in ('27.5', '40'):
      for m in RUEDA:
          r = dict(m=m, cp=float(cp))
          for k, lcs in CASO.items():
              N = [d[p]['E'][m][str(lc)]['I'][0] / NU(lc) for p in d if p.endswith('_' + cp) for lc in lcs]
              r[k] = (max(0, min(N)), max(N), (max(0, min(N)) + 2 * max(N)) / 3)   # I-4: rueda despegada -> Pmin = 0 (FEM no prevé carga negativa)
          # pestaña: fuerza transversal (corte local z del vínculo vertical) y empuje hacia arriba μ·H − N con la rueda apoyada (N ≥ 0)
          up = [(MU * abs(e[2]) / NU(lc) - e[0] / NU(lc), abs(e[2]) / NU(lc)) for p in d if p.endswith('_' + cp) for lc in range(8, 69)
                for e in [d[p]['E'][m][str(lc)]['I']] if e[0] >= 0]
          r['Hmax'] = max(h for _, h in up); r['up'] = max(u for u, _ in up)
          lmin = lambda lcs: min(d[p]['E'][m][str(lc)]['I'][0] / NU(lc) for p in d if p.endswith('_' + cp) for lc in lcs)
          r['lift_I_II'] = lmin(range(8, 54)); r['lift_I'] = lmin(range(8, 18)); r['lift_III'] = lmin(range(54, 69))
          r['upmu'] = {mu: max(u + (mu - MU) * h for u, h in up) for mu in (0.3, 0.5)}   # sensibilidad a μ: μ'H − N = (μH − N) + (μ' − μ)H
          filas.append(r)
  return filas
filas = armar(NU)
def usos(r, T):
    return r['II'][2] * 1e3 / (b * D) / (1.38 * PL), r['I'][2] * 1e3 / (b * D) / (PL * C1 * c2(T))
for r in filas: r['u1'], r['u2'] = usos(r, T_C)
g = max(filas, key=lambda r: r['u2']); g1 = max(filas, key=lambda r: r['u1'])
# factores (regla del responsable, 9/12): con ν tal como sale de RISA y control con servicio sin escalar
FNU = armar(lambda lc: 1.0)
for r in FNU: r['u1'], r['u2'] = usos(r, T_C)
G_NU = dict(u1=max(r['u1'] for r in FNU), u2=max(r['u2'] for r in FNU))
def pmean_serv(m, cp):
    v = [max(0, d[p]['E'][m][lc]['I'][0]) for p in d if p.endswith('_' + cp) for lc in ('94', '95')]
    return (min(v) + 2 * max(v)) / 3
SERV = max((pmean_serv(m, cp), m, cp) for m in RUEDA for cp in ('27.5', '40'))
U2_SERV = SERV[0] * 1e3 / (b * D) / (PL * C1 * c2(T_C))
T_5A = T_C * 5 / 10   # vida de 5 años (responsable, 9/12); S-026 es con 10 años
assert G_NU['u2'] > g['u2'] and U2_SERV <= g['u2'] * 1.02
up = max(filas, key=lambda r: r['up']); lift = min(filas, key=lambda r: r['lift_I_II'])
liftI = min(filas, key=lambda r: r['lift_I']); l3 = {cp: min(r['lift_III'] for r in filas if r['cp'] == cp) for cp in (27.5, 40.0)}
U_B = g['I'][2] * 1e3 / (b * D) / (PL_B * C1 * c2(T_C)); U_T8 = g['I'][2] * 1e3 / (b * D) / (PL * C1 * 0.8); U_T8_B = g['I'][2] * 1e3 / (b * D) / (PL_B * C1 * 0.8)
W_TOT = {cp: [f(sum(d[p]['E'][m]['8']['I'][0] for m in RUEDA) / 1.5 for p in d if p.endswith('_' + cp)) for f in (min, max)] for cp in ('27.5', '40')}   # LC 8 (caso I) / ν
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in g.items() if k in ('m', 'cp', 'u1', 'u2')}, 'T', round(T_C), clase(T_C), 'up', round(up['up'], 2), up['m'], up['cp'], 'lift', round(lift['lift_I_II'], 2), lift['m'], lift['cp'], 'liftI', round(liftI['lift_I'],2), 'III', l3, 'UB', round(U_B,3), 'T8', round(U_T8,3), round(U_T8_B,3), 'vT8', round(V_T8,2), 'W', W_TOT, 'upmu', up['upmu'])

# ---------------- gráfico uso (2) vs horas
fig, ax = plt.subplots(figsize=(6.4, 2.9))
for pl, col, lab in ((5.6, '#00695c', 'p_L = 5,6 (rueda GGG 70, FEM)'), (5.0, '#8a8a8a', 'p_L = 5,0 (barra 1045, control I-2)')):
    X, Y = [], []
    for k, lo, hi in T_LIM[1:]:
        hi = min(hi, 80000); u = g['I'][2] * 1e3 / (b * D) / (pl * C1 * c2((lo + hi) / 2)) * 100
        X += [lo, hi]; Y += [u, u]
    ax.plot(X, Y, color=col, lw=2, label=lab)
ax.axhline(100, color='#b71c1c', ls='--', lw=1); ax.plot([T_C], [g['u2'] * 100], 'o', color='#00695c')
ax.annotate(f'S1: {T_C:,.0f} h → {g["u2"]*100:.0f} %'.replace(',', '.'), (T_C, g['u2'] * 100), textcoords='offset points', xytext=(-60, 10), fontsize=7)
ax.set_xscale('log'); ax.set_xlim(500, 80000); ax.set_xlabel('Horas de traslación del carro en la vida, T [h]'); ax.set_ylabel('Uso desgaste (2) [%]')
ax.grid(True, which='both', lw=0.3); ax.legend(fontsize=7, loc='upper left'); fig.tight_layout(); fig.savefig(HERE / 'uso_vs_horas.pdf'); plt.close(fig)

# ---------------- memoria
(HERE / 'marca').mkdir(exist_ok=True); shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
P = dict(titulo='Rueda del carro sobre la barra de rodadura', subtitulo='Carro del redler: Demag DRS 200 sobre □2¼″ SAE 1045 — FEM 2.131/2.132 §4-2.4 con las cargas RISA V19',
         titulo_corto='Rueda–riel del carro (V19)', rev='4', fecha='9 de diciembre de 2026', norma_base='FEM 2.131/2.132 (1997) §4-2.4',
         normas_compl='ISO 5049-1:1994 (cargas); catálogo Demag 20872244 (rueda)', origen_cargas='RISA V19: vínculos de rueda M508–M511, 14 corridas, divididos por $\\nu$',
         origen_geometria='Barra □2¼″ (STEP 10.03); rueda DRS 200 (catálogo Demag)', scripts='\\texttt{cargas\\_carro\\_v19.py}, \\texttt{calc.py}',
         objeto=('Verificar el contacto entre la rueda Demag DRS 200 del carro del redler y la barra de rodadura □2¼″ SAE 1045 por FEM 2.131/2.132 §4-2.4, con las fuerzas de RISA V19. '
                 'Se rehace desde cero: la Rev.~2 (1 dic) quedó en un chat. Se agrega la fuerza vertical que la pestaña puede hacer hacia arriba sobre la barra, que es el dato de carga de la sujeción vertical del riel.'),
         fuera_alcance='bloque de rueda (rodamientos, eje, motorreductor), garra antivuelco del carro, topes laterales (memoria propia), HEB 120 bajo la rueda.',
         recomendacion=(f"La rueda verifica: desgaste {pct(g['u2'])} con {clase(T_C)} ({fm(T_C,0)}\\,h a {fm(V,0)}\\,m/min) y $p_L$ de la rueda, como lo pide T.4-2.4.1.3; carga máxima {pct(g1['u1'])}. "
                        f"Con $p_L$ de la barra (control I-2) da {pct(U_B)}. Si la velocidad media baja de {fm(V_T8,1)}\\,m/min pasa a T8: {pct(U_T8)} ({pct(U_T8_B)} con la barra). "
                        f"Con contrapeso de 27,5\\,kN las ruedas del lado $z=-750$ se despegan en operación: {fm(liftI['lift_I'],1)}\\,kN en el caso I y {fm(lift['lift_I_II'],1)}\\,kN en el caso II (rueda {RUEDA[lift['m']][0]}). En el caso III las ruedas A y D tiran {fm(l3[27.5],1)} y {fm(l3[40.0],1)}\\,kN (contrapeso 27,5 y 40). "
                        f"La pestaña puede empujar la barra hacia arriba hasta {fm(up['up'],2)}\\,kN en una rueda (contrapeso {fm(up['cp'],1)}\\,kN); con 40\\,kN, nunca."))
B = {}
B['CASOS'] = [fila('(1) Carga máxima', '$P_{mean,II}/(b\\,D)\\le1{,}38\\,p_L$'), fila('(2) Desgaste', '$P_{mean,I}/(b\\,D)\\le p_L\\,C_1\\,C_2$'), fila('(3) Empuje de la pestaña', '$\\mu H-N$ con la rueda apoyada')]
B['RESUMEN_PORTADA'] = [fila('(1) Carga máxima', pct(g1['u1']), estado(g1['u1'])), fila(f"(2) Desgaste, {clase(T_C)}\\supu{{S1}}", pct(g['u2']), estado(g['u2'])),
                        fila('(3) Empuje hacia arriba sobre la barra', f"{fm(max(up['up'],0),2)}\\,kN", '—')]
B['REVISIONES'] = [fila('0–2', '24 nov – 1 dic 2026', 'Cargas anteriores a V19 (chat «Diseño de testera y traslación»): rueda al 75\\,\\%, margen hasta 62,3\\,kN por rueda, clase T3.'),
                   fila('3', P['fecha'], 'Rehecha desde cero con V19 y FEM leída en la sesión; horas del carro con el ciclo de barridas; empuje de la pestaña sobre la barra.'),
                   fila('4', P['fecha'], 'Sección de factores: uso con y sin $\\nu$ y control con las combinaciones de servicio de RISA sin escalar. Velocidad de 20\\,m/min confirmada. Vida de 5 años como sensibilidad.')]
B['TABLA_NORMAS'] = [fila('FEM 2.131/2.132 (1997)', '§2-1.3.2 (clases T); §2-2.2.5 ($\\mu$); §4-2.4.1 ec.~(1) y (2); T.4-2.4.1.3 $p_L$; T.4-2.4.1.4.a $C_1$; T.4-2.4.1.5 $C_2$', 'Leída el 9/12'),
                     fila('ISO 5049-1:1994', 'Casos I a III y $\\nu$ de las combinaciones de RISA', 'En el proyecto'),
                     fila('Catálogo Demag 20872244', 'DRS 200: Ø200, rueda de fundición nodular GGG 70, $b_1=65$ (fuente de fabricante)', 'Leído el 9/12 (texto; las figuras no)')]
B['INTERPRETACIONES'] = ['\\item Cargas de FEM sin mayorar: cada combinación de RISA dividida por su $\\nu$, que es el coeficiente de la estructura de ISO 5049-1 §5.3 y no de FEM. Se muestra el uso con $\\nu$ y el control con servicio sin escalar (sección de factores). — Estado: \\conf.',
                         '\\item $p_L$ al pie de la letra: T.4-2.4.1.3 lo da en función del $R_m$ del material de la rueda. La única mención al riel es para ruedas endurecidas superficialmente: $p_L$ se limita al del acero base de la rueda «ya que un valor mayor arriesgaría un desgaste prematuro del riel». La norma no pide tomar el material del riel. Control I-2, lado a lado: $p_L$ con la barra 1045 (5,0). — Estado: rige la letra; I-2 solo como control.',
                         '\\item I-3: el roce de la pestaña contra el costado de la barra se toma con $\\mu=0{,}25$ (FEM 2-2.2.5, ``partes estructurales con roce deslizante''). — Estado: \\conf.',
                         '\\item I-4: rueda despegada, $P_{min}=0$ en $P_{mean}$. — Estado: \\conf.',
                         '\\item I-5: los casos I y II de FEM se toman iguales a los casos estructurales I y II de RISA. FEM tiene casos propios para mecanismos (§2-5): el caso II de mecanismo incluye cargas especiales (caso III estructural). En el carro (2) no cambia. — Estado: \\conf.']
B['TABLA_DATOS'] = [fila('Rueda', f'Ø{D:.0f}, GGG 70, $R_m\\ge700\\MPa$\\supu{{S3}}', 'Catálogo Demag; EN 1563'),
                    fila('Barra', f'□{fm(L_BARRA,2)}, SAE 1045, $R_m=570\\MPa$\\supu{{S4}}', 'STEP 10.03; sin certificado'),
                    fila('Ancho útil', f'$b=l-2r={fm(L_BARRA,2)}-2\\cdot{fm(R_CANTO,0)}={fm(b,2)}\\mm$\\supu{{S2}}', 'FEM 4-2.4.1.2 (plana)'),
                    fila('$p_L$', f'{fm(PL,1)}\\,MPa (rueda; control {fm(PL_B,1)} con la barra)', 'T.4-2.4.1.3'),
                    fila('Velocidad', f'{fm(V,0)}\\,m/min $\\Rightarrow n={fm(n_rpm,1)}$\\,rpm, $C_1={fm(C1,2)}$', 'Responsable 9/12; T.4-2.4.1.4.a (fila 35,5\\,rpm)'),
                    fila('Recorrido del carro', f'{fm(RECORRIDO,2)}\\,m', 'RISA V19: IZQUIERDA a DERECHA'),
                    fila('Horas', f'$T=2N_b(s/v+t_r)={fm(T_C,0)}$\\,h ({clase(T_C)}), $C_2={fm(c2(T_C),2)}$\\supu{{S1}}', 'S-026; T.2-1.3.2; T.4-2.4.1.5')]
tab = [fila(RUEDA[r['m']], fm(r['cp'], 1), fm(r['I'][0], 1), fm(r['I'][1], 1), fm(r['I'][2], 1), fm(r['II'][2], 1), pct(r['u1']), pct(r['u2']), fm(r['Hmax'], 1), fm(r['up'], 2)) for r in filas]
body = r"""
% =====================================================================
\section{Clase de utilización del carro}
% =====================================================================
FEM §2-1.3.2: horas en movimiento en la vida. Por cada barrida el carro recorre el puente de punta a punta y vuelve (movimiento en U; responsable, 9/12). El recorrido sale de las posiciones extremas del carro en RISA V19: """ + fm(RECORRIDO, 2) + r"""\,m.
\[ T=\frac{2\,N_b\,(s/v+t_r)}{3600}=\frac{2\cdot5{,}2\times10^5\cdot(""" + fm(RECORRIDO, 2) + r"""\cdot60/""" + fm(V, 0) + r"""+""" + fm(RAMPA, 0) + r""")\,\text{s}}{3600\,\text{s/h}}=\resultado{""" + fm(T_C, 0) + r"""\,\text{h}}\ \Rightarrow\ """ + clase(T_C) + r"""\quad(C_2=""" + fm(c2(T_C), 2) + r""") \]
con $t_r=""" + fm(RAMPA, 0) + r"""$\,s de rampa por arranque, como el puente. La velocidad máxima del carro es 20\,m/min (responsable, 9/12). Con la máxima las horas son las mínimas; si la velocidad media baja de $v=""" + fm(V_T8, 1) + r"""$\,m/min la clase pasa a T8 ($C_2=0{,}8$). $C_1$ se toma con la máxima, que da el $C_1$ menor. El recorrido sale de las posiciones de carga de RISA, no de los topes reales (parte de S1). La Rev.~2 había calculado 1550\,h (T3) con otra operación. $N_b$ es el S-026 (10 años, frente de pila de 1\,m). Con la vida de 5 años (responsable, 9/12) las horas bajan a """ + fm(T_5A, 0) + r"""\,h (""" + clase(T_5A) + r""", $C_2=""" + fm(c2(T_5A), 2) + r"""$) y el uso baja; se deja la cuenta con 10 años, del lado seguro.

% =====================================================================
\section{Factores en juego}
% =====================================================================
Regla del responsable (9/12): se identifica cada factor, por qué entra y si corresponde.
\begin{table}[H]\centering\small\caption{Factores de la verificación rueda--barra del carro.}
\begin{tabular}{@{}p{2.6cm}p{2.2cm}p{5.2cm}p{2.6cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra acá?\\\midrule
$\nu$ de ISO 5049-1 & I 1,5; II 1,33; III 1,2 & §5.3: $\sigma_a=R_{p0,2}/\nu$, seguridad de la estructura; RISA la lleva multiplicando las cargas & No: se quita (cargas / $\nu$)\\
$p_L$ & """ + fm(PL, 1) + r"""\,MPa & T.4-2.4.1.3, $R_m$ de la rueda & Sí\\
$C_1$ & """ + fm(C1, 2) + r""" & T.4-2.4.1.4.a, velocidad de giro & Sí\\
$C_2$ & """ + fm(c2(T_C), 2) + r""" & T.4-2.4.1.5, clase """ + clase(T_C) + r""" & Sí\\
$C_{1max}\,C_{2max}$ & 1,38 & 4-2.4.1, ecuación (1) & Sí\\
$\mu$ de la pestaña & 0,25 & FEM 2-2.2.5 (I-3) & Solo en (3)\\\bottomrule
\end{tabular}\end{table}
Con las cargas tal como salen de RISA (con $\nu$) el desgaste (2) daría \resultado{""" + pct(G_NU['u2']) + r"""} y la carga máxima (1) """ + pct(G_NU['u1']) + r""": mezcla el coeficiente de la estructura con los de FEM y no se usa para el veredicto. Sin $\nu$, como pide FEM, quedan los usos de la sección siguiente. Reserva final a desgaste sobre el límite de FEM: $1/""" + fm(g['u2'], 3) + r"""=""" + fm(1 / g['u2'], 2) + r"""$.

\textbf{Control sin escalar.} Con las combinaciones de servicio de RISA con factor 1, S1 (LC 94) y S3 (LC 95), la rueda """ + RUEDA[SERV[1]][0] + r""" con contrapeso """ + SERV[2] + r"""\,kN da $P_{mean}=""" + fm(SERV[0], 1) + r"""$\,kN y el desgaste (2) """ + pct(U2_SERV) + r""", contra """ + pct(g['u2']) + r""" con cargas / $\nu$.

% =====================================================================
\section{Verificación de la rueda}
% =====================================================================
Mismas ecuaciones que la rueda del puente (FEM §4-2.4.1); $P_{min}$ y $P_{max}$ de la misma rueda en las 7 posiciones con el mismo contrapeso. Cuando una rueda se despega ($N<0$, la toma la garra) se toma $P_{min}=0$: FEM no prevé cargas negativas y un $P_{min}$ negativo bajaría $P_{mean}$ (interpretación I-4, del lado seguro).
\begin{gather*}
(1)\quad\frac{""" + fm(g1['II'][2] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot200}=""" + fm(g1['II'][2] * 1e3 / (b * D), 3) + r"""\MPa\le1{,}38\cdot""" + fm(PL, 1) + r"""=""" + fm(1.38 * PL, 2) + r"""\MPa\quad(\resultado{""" + pct(g1['u1']) + r"""})\quad""" + estado(g1['u1']) + r"""\\
(2)\quad\frac{""" + fm(g['I'][2] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot200}=""" + fm(g['I'][2] * 1e3 / (b * D), 3) + r"""\MPa\le""" + fm(PL, 1) + r"""\cdot""" + fm(C1, 2) + r"""\cdot""" + fm(c2(T_C), 2) + r"""=""" + fm(PL * C1 * c2(T_C), 3) + r"""\MPa\quad(\resultado{""" + pct(g['u2']) + r"""})\quad""" + estado(g['u2']) + r"""
\end{gather*}
Gobierna la rueda """ + RUEDA[g['m']] + r""" con contrapeso de """ + fm(g['cp'], 1) + r"""\,kN. Control con $p_L=5{,}0$ de la barra (I-2): """ + pct(U_B) + r""".
\begin{table}[H]\centering\footnotesize\caption{Por rueda y contrapeso [kN, sin $\nu$]. $H$: fuerza transversal en la pestaña; última columna: empuje hacia arriba $\mu H-N$ con la rueda apoyada (positivo = levanta la barra).}
\begin{tabular}{@{}lrrrrrrrrr@{}}\toprule
Rueda & CP & $P_{min,I}$ & $P_{max,I}$ & $P_{mean,I}$ & $P_{mean,II}$ & (1) & (2) & $H_{max}$ & $\mu H-N$\\\midrule
""" + "\n".join(tab) + r"""
\bottomrule\end{tabular}\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.82\linewidth]{uso_vs_horas.pdf}\caption{Uso a desgaste (2) de la rueda que gobierna contra las horas del carro.}\end{figure}

% =====================================================================
\section{¿Puede el carro levantar la barra?}
% =====================================================================
Dato para la sujeción vertical del riel (pregunta del responsable, 9/12). Hay dos caminos:
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item \textbf{La rueda se despega.} Cuando el vínculo de rueda queda traccionado ($N<0$), el tiro lo toma la garra antivuelco, que engancha bajo el ala del HEB~120 y no toca la barra. La barra no recibe ese tiro. Con contrapeso de 27,5\,kN pasa en operación normal: la rueda """ + RUEDA[lift['m']] + r""" llega a """ + fm(lift['lift_I_II'], 1) + r"""\,kN en el caso II (excavación anormal con el redler vacío) y """ + fm(liftI['lift_I'], 1) + r"""\,kN en el caso I. Con los dos contrapesos pasa en el caso III (LC 55, punta del redler apoyada): las ruedas A y D tiran """ + fm(l3[27.5], 1) + r""" (27,5) y """ + fm(l3[40.0], 1) + r"""\,kN (40), sin $\nu$; ese tiro va a la garra y al ala del HEB~120. El modelo supone el vínculo rígido a tracción (D-32), o sea una garra sin juego en la posición de la rueda; con juego, la carga se reparte distinto entre las otras ruedas y eso no está evaluado.
\item \textbf{La pestaña roza contra el costado de la barra.} Si la pestaña toca la barra justo bajo el eje, desliza a lo largo y no empuja hacia arriba. Si el contacto queda detrás del eje, el punto de la pestaña sube al girar y el roce puede tirar la barra hacia arriba; $\mu H$ es la cota superior. Mientras la rueda apoya, la misma rueda la aprieta hacia abajo con $N$. El empuje neto es $\mu H-N$. Máximo: """ + fm(up['up'], 2) + r"""\,kN (rueda """ + RUEDA[up['m']] + r""", contrapeso """ + fm(up['cp'], 1) + r"""\,kN). Con 40\,kN es negativo en todas las ruedas: la barra nunca se levanta. $\mu=0{,}25$ es el valor de FEM 2-2.2.5 a falta de dato del proveedor (I-3); con $\mu=0{,}3$ el empuje da """ + fm(up['upmu'][0.3], 2) + r"""\,kN y con 0,5, """ + fm(up['upmu'][0.5], 2) + r"""\,kN.
\end{enumerate}
"""
B['TABLA_RESUMEN'] = [fila('(1) Carga máxima', pct(g1['u1']), estado(g1['u1'])), fila(f'(2) Desgaste, {clase(T_C)}', f"{pct(g['u2'])} (rueda {RUEDA[g['m']][0]}, CP {fm(g['cp'],1)} kN)", estado(g['u2'])),
                      fila('(3) Empuje de la pestaña sobre la barra', f"{fm(up['up'],2)} kN con CP 27,5; negativo con CP 40", '—'),
                      fila('Rueda despegada', f"caso I {fm(liftI['lift_I'],1)}, caso II {fm(lift['lift_I_II'],1)} kN (CP 27,5); caso III {fm(l3[40.0],1)} kN (CP 40)", 'Carro y Antivuelco'),
                      fila('Control con $p_L$ de la barra (I-2)', pct(U_B), estado(U_B)), fila('(2) con cargas de RISA con $\\nu$ (no corresponde)', pct(G_NU['u2']), '—'), fila('(2) control con servicio S1/S3 sin escalar', pct(U2_SERV), estado(U2_SERV)), fila(f'T8 (velocidad media < {fm(V_T8,1)} m/min)', f"{pct(U_T8)}; con la barra {pct(U_T8_B)}", estado(U_T8_B))]
B['PENDIENTES'] = ['\\item Contrapeso mínimo de operación: con 27,5\\,kN el carro trabaja colgado de la garra en operación normal (hilos Carro y Antivuelco).',
                   '\\item Horas (S1): barridas (S-026, a recalcular con 5 años por el hilo de fatiga) y recorrido entre topes.', '\\item Radio de canto de la barra (S2), certificado del 1045 (S4) y de la rueda (S3).',
                   '\\item Interpretaciones I-3 e I-4, y correspondencia de casos FEM–RISA (I-5).', '\\item Revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{cargas\\_carro\\_v19.py}: esfuerzos de los vínculos de rueda M508–M511 (bloque de extremos de barra).', '\\item \\texttt{calc.py}: horas, verificación, empuje de la pestaña, gráfico y memoria. Usa las tablas de FEM de \\texttt{rueda-riel-puente/rev-5/fem\\_rueda.py}.']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19, STEP y catálogo Demag'), fila('Cláusulas', 'FEM leída en la sesión'), fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'),
                  fila('Orden de magnitud', f"Hecho: suma de las 4 ruedas en LC 8/ν = {fm(W_TOT['27.5'][0],0)} kN (CP 27,5) y {fm(W_TOT['40'][0],0)} kN (CP 40); la diferencia es el contrapeso. Ruedas A y D ≈ 45 kN; B y C de −3 a 16 kN"), fila('Revisión independiente', 'Rev.~3 hecha el 9/12; Rev.~4 a revisar'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Horas del carro', valor=f'{fm(T_C,0)} h ({clase(T_C)})', fuente='S-026 (5,2e5 barridas); recorrido de las posiciones RISA (no topes); 20 m/min máx. (responsable); rampa 4 s', impacto='$C_2$', estado='a verificar'),
       dict(id='S2', dato='Radio de canto de la barra', valor='3 mm', fuente='Registro (el STEP no lo modela)', impacto='$b$', estado='a verificar'),
       dict(id='S3', dato='$R_m$ de la rueda', valor='700 MPa (GGG 70)', fuente='Catálogo Demag; EN-GJS-700-2', impacto='$p_L$ (umbral 600 MPa)', estado='a verificar'),
       dict(id='S4', dato='$R_m$ de la barra', valor='570 MPa (SAE 1045)', fuente='Sin certificado', impacto='Control I-2', estado='a verificar'),
       dict(id='S-024', dato='Espesor de los 80×80 del carro en RISA', valor='del modelo', fuente='supuestos.csv', impacto='Peso del carro', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv', impacto='Lectura de las cargas', estado='a verificar')]
build(str(HERE), 'memoria-rueda-riel-carro-rev4', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)

print('G_NU', G_NU, 'SERV', SERV, 'u2serv', round(U2_SERV,3), 'T5a', round(T_5A), clase(T_5A))
