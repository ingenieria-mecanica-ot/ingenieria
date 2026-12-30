"""Memoria rueda–riel del carro: rueda propia Ø200 de 262 BHN (D-CR34) sobre la barra □2¼″ SAE 1045. RISA V28 Pistón (D-CR46), sin ν.
Rige CMAA 70-2015 §4.13.3 (D-CR24), clase F (D-CR38); control FEM 2.131 §4-2.4.1; Hertz informado (Shigley 9.ª ed., §3-19 y §6-16).
Leídos el 30 dic 2026: CMAA 4.13, FEM 4-2.4.1.1 a .3, Shigley ec. 2-21, 3-73 a 3-77, 5-21 y 6-68. Empuje lateral: D-CR58.
Uso: python3 calc.py (escribe el .tex, compila y corre el control de forma)."""
import json, re, subprocess, sys
from math import hypot, inf, pi, sqrt
from pathlib import Path
HERE = Path(__file__).resolve().parent; MEM = HERE.parents[1]; REPO = HERE.parents[5]; SK = REPO / 'plugin/skills/memoria-calculo'
for q in (MEM / '_formatoC', MEM / 'rueda-riel-puente/rev-7', SK): sys.path.insert(0, str(q))
import fc, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento
from fem_rueda import c1, c2, clase

# ---------------- cargas del modelo, sin ν
d = json.load(open(MEM / '_cargas-v28/carro.json')); assert len(d) == 7
WH = {'M508': 'A (x−, z=+750)', 'M509': 'B (x−, z=−750)', 'M510': 'C (x+, z=−750)', 'M511': 'D (x+, z=+750)'}
OTRA = {'M508': 'M509', 'M509': 'M508', 'M510': 'M511', 'M511': 'M510'}
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2
CASO = {'I': [*range(8, 18)], 'II': [*range(18, 54), *range(97, 133)], 'III': [*range(54, 69)]}
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)
INV = {42: 44, 44: 42, 43: 45, 45: 43, 121: 123, 123: 121, 122: 124, 124: 122}      # misma combinación con la oblicuidad invertida
TV, BE, MU_R, MU = 1.5, 2.5, .03, .25                                              # trocha y entre ejes (m); rodadura ISO 3.2.5; pestaña FEM 2-2.2.5
F = []
for p in d:
    E = d[p]['E']
    for k, lcs in CASO.items():
        for lc in lcs:
            e = {m: E[m][str(lc)]['I'] for m in WH}; n = NU(lc)
            ob = (e['M509'][1] - E['M509'][str(INV[lc])]['I'][1]) / 2 if lc in INV else 0.
            fx = abs(e['M509'][1] + e['M510'][1] - ob); rod = MU_R * (e['M509'][0] + e['M510'][0]) if lc in TRAS else 0.
            hg = (fx + rod) * TV / BE
            for m in WH:
                vz = max(abs(e[m][2]), abs(e[m][2] + e[OTRA[m]][2]))
                F.append(dict(p=p, lc=lc, m=m, k=k, N=e[m][0] / n, V=vz / n, hg=hg / n, H=(vz + hg) / n, nu=n))
F12 = [f for f in F if f['k'] != 'III']
G = max(F12, key=lambda f: f['N']); GH = max(F12, key=lambda f: f['H']); G3 = min(F, key=lambda f: f['N']); GN = min(F12, key=lambda f: f['N'])
UP12 = max((MU * f['H'] - f['N'], f['lc'], f['m']) for f in F12); GU = max((f for f in F if f['N'] >= 0), key=lambda f: MU * f['H'] - f['N']); UP = MU * GU['H'] - GU['N']
P = G['N']
pos = lambda f: f['p'].split(' · ')[0].capitalize().replace('Rueda der - centro izquierdo', 'Rueda der.–centro izq.')
wl = lambda m: WH[m].replace('−', '$-$').replace('+', '$+$')

# ---------------- datos
L_B, C_B = 57.15, 3.0; W = L_B - 2 * C_B; D, GAR, PES, DP, BT = 200., 65., 20., 228., 105.; HB = 262
V = 20.; T = 2856; RPM = V * 1e3 / (pi * D)
# ---------------- CMAA 70 4.13.3
K = 1300 * (HB / 260)**.33; PSI = 6.894757e-3; P_ADM = D * W * K * PSI / 1e3
CS = 1 + (RPM - 31.5) / 328.5 if RPM > 31.5 else (1 + (RPM - 31.5) / 360)**2
KT, SM, KMIN = 1.0, 1.45, .95; KWL = max(KT * CS * SM, KMIN); PE = P * KWL; U_C = PE / P_ADM
# ---------------- FEM 2.131 4-2.4.1 (control)
RM = 3.4 * HB; PLR, PLB = 7.2, 5.0; assert 800 < RM < 1000                          # t. T.4-2.4.1.3; barra Rm 570 MPa (S-040)
C1 = c1(V, int(D))[1]; C2 = c2(T); assert clase(T) == 'T4'
def pm(m, k):
    v = [f['N'] for f in F if f['m'] == m and f['k'] == k]; return max(min(v), 0), max(v), (max(min(v), 0) + 2 * max(v)) / 3
TAB = {m: {k: pm(m, k) for k in ('I', 'II')} for m in WH}
M1, M2 = max(WH, key=lambda m: TAB[m]['II'][2]), max(WH, key=lambda m: TAB[m]['I'][2])
q1, q2 = TAB[M1]['II'][2] * 1e3 / (W * D), TAB[M2]['I'][2] * 1e3 / (W * D)
A1, A2, A3 = 1.38 * PLR, PLR * C1 * C2, PLB * C1 * C2; U1, U2, U3 = q1 / A1, q2 / A2, q2 / A3
# ---------------- Hertz (informado)
b, p0 = es.hertz(P * 1e3, W, D); s = [x * p0 for x in es.hertz_z(.786)]; TAU = s[3]; NC = T * 60 * RPM
SY_B, RM_B = 310., 570.; SSY = .577 * SY_B; SC = lambda h: 2.76 * h - 70; HB_B = RM_B / 3.4; HB_N = (p0 + 70) / 2.76
assert abs(TAU - .3 * p0) < 1 and abs(P_ADM - 91.93) < .05 and U_C < 1
print(f"P {P:.2f} LC {G['lc']} {G['m']} {G['p']} H {G['H']:.2f} | CMAA {PE:.2f}/{P_ADM:.2f}={U_C:.3f} Cs {CS:.4f} | FEM {U1:.3f} {U2:.3f} barra {U3:.3f} | Hertz b {b:.3f} p {p0:.0f} tau {TAU:.0f}/{SSY:.0f} Sc {SC(HB):.0f}/{SC(HB_B):.0f} HBn {HB_N:.0f} N {NC:.2e}")
print(f"H {GH['H']:.2f} LC {GH['lc']} hg {max(f['hg'] for f in F12):.2f} | sube I-II {UP12} III {UP:.2f} LC {GU['lc']} {GU['m']} | min {GN['N']:.2f} {GN['lc']} {GN['m']}; {G3['N']:.2f} {G3['lc']} {G3['m']}")

# ---------------- dibujos
h = L_B / 2; g = GAR / 2; w2 = BT / 2
def rueda(e, corte=True, y1=70):
    """Mitad de abajo de la rueda, cortada por el eje de giro. y = 0: arriba de la barra."""
    fl = (DP - D) / 2; P_ = [(-w2, -fl), (-g, -fl), (-g, 0), (g, 0), (g, -fl), (w2, -fl), (w2, y1), (-w2, y1)]
    e.ray(P_, e='') if corte else None; return e.linea(P_[7], P_[0], P_[1], P_[2], P_[3], P_[4], P_[5], P_[6]).zig((-w2, y1), (w2, y1))
def barra(e):
    c = C_B; return e.ray([(-h, -c), (-h + c, 0), (h - c, 0), (h, -c), (h, -L_B + c), (h - c, -L_B), (-h + c, -L_B), (-h, -L_B + c)], -45)
def f_datos():
    e = es.E(8.6, -130, 130, 'datos'); rueda(e); barra(e); e.rec(-60, -L_B - 11, 60, -L_B, f='fill=black!8').eje((0, 82), (0, -66))
    e.cota((-h, -L_B), (h, -L_B), '57.15', -.95).cota((-g, 0), (g, 0), 'garganta 65', 2.75).cota((-w2, 0), (w2, 0), '105', 3.2)
    e.cota((h, -L_B), (h, 0), '57.15', -1.35).cota((-w2, -14), (-w2, 0), '14', .5, lado='b')
    e.ref((42, 40), (72, 48), r'rueda Ø200, 262 BHN').ref((-20, -45), (-72, -40), r'barra SAE 1045').ref((-50, -L_B - 5), (-72, -76), 'ala del HEB 120'); return e.out()
def f_dcl():
    e = es.E(7.4, -120, 120, 'dcl'); rueda(e, False, 78)
    e.fle((0, 122), (0, 80), rf'$P={P:.1f}$ kN').fle((0, -44), (0, -2), rf'$N={P:.1f}$ kN', c=es.Z)
    e.fle((-98, 58), (-56, 58), rf"$H={G['H']:.1f}$ kN").fle((78, -8), (g + 1, -8), rf"$H={G['H']:.1f}$ kN", c=es.Z)
    e.mom(0, 58, 24, 215, 325, '', c=es.R).tex(0, 28, rf"$M={G['H'] * D / 2e3:.2f}$ kN\,m", 'north', es.R); return '% esq:dcl\n' + e.out()
def f_ancho():
    e = es.E(4.6, -72, 72, 'ancho'); barra(e); rueda(e, False, 26); e.cota((-W / 2, 0), (W / 2, 0), rf'$W={W:.2f}$', 1.0, c=es.R); return e.out()
def f_lado(t='P', y=78):
    e = es.E(4.2, -72, 72, 'carga'); rueda(e, False, 48); barra(e); e.fle((0, y), (0, 50), t); return e.out()
def f_presion(t):
    e = es.E(4.4, -72, 72, 'presion'); rueda(e, False, 40); barra(e); e.macizo([(-W / 2, 0), (W / 2, 0), (W / 2, 12), (-W / 2, 12)]); e.tex(0, 13, t, 'south', es.R); return e.out()
def f_trepa():
    e = es.E(4.6, -78, 78, 'pestana'); rueda(e, False, 40); barra(e); e.fle((68, -6), (g + 1, -6), '$H$').fle((h + 1.2, -34), (h + 1.2, -12), r'$\mu H$', a_='north west').fle((0, 66), (0, 42), '$N$'); return e.out()
def f_giro():
    e = es.E(5.2, -1.9, 1.9, 'giro'); X, Y = BE / 2, TV / 2
    for y in (Y, -Y): e.linea((-1.75, y), (1.75, y), e='very thin')
    for x in (-X, X):
        for y in (Y, -Y): e.rec(x - .16, y - .06, x + .16, y + .06, f='fill=white')
    e.fle((.55, -Y - .16), (-.35, -Y - .16), '$F_x$').fle((-.35, Y + .16), (.55, Y + .16), 'motores', a_='east')
    e.fle((-X, -.1), (-X, .45), '$H_g$', c=es.Z).fle((X, .1), (X, -.45), '$H_g$', c=es.Z); e.cota((-X, -Y), (X, -Y), '2.5 m', -.75).cota((X, -Y), (X, Y), '1.5 m', -.75); return e.out()
f_elem = lambda: es.elemento(s[1], 0, s[2]); f_mohr = lambda: re.sub(r'\n[^\n]*\(-?\d+, 0\)[^\n]*', '', es.mohr(s[1], 0, s[2]))      # sin corte el punto cae sobre la principal: un solo rótulo

# ---------------- texto
R = r'\ \Rightarrow\ '; box = lambda x: r'\boxed{' + x + '}'; kn = r'\kN'; mpa = r'\MPa'
filas = [('Vida de la rueda, clase F (CMAA 70)', U_C), ('Control: carga máxima (FEM 2.131)', U1), ('Control: desgaste, material de la rueda (FEM 2.131)', U2), ('Control: desgaste, material de la barra (FEM 2.131)', U3)]
dem = [(PE, P_ADM, 'kN'), (q1, A1, 'MPa'), (q2, A2, 'MPa'), (q2, A3, 'MPa')]; res = [wl(G['m']), wl(M1), wl(M2), wl(M2)]
tab = ''.join(f"{wl(m)} & " + ' & '.join(fm(x, 1) for k in ('I', 'II') for x in TAB[m][k]) + f" & {fm(max(f['H'] for f in F12 if f['m'] == m), 1)}\\\\\n" for m in WH)
tx = r"""%% contenido: contacto
\section{Objeto y alcance}
Se verifica el contacto entre la rueda del carro del redler y la barra de rodadura. La rueda lleva el peso del carro a la barra, y la pestaña lo guía de costado. La memoria responde tres preguntas: si la rueda dura lo pedido, con qué presión se tocan las dos piezas y qué empuje recibe la barra.

\textbf{Fuera del alcance:} cubo, pestaña, eje y rodamientos (memoria de la testera del carro), y sujeción de la barra al HEB (memoria propia).
\begin{center}\small\begin{tabular}{@{}l l l@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 22 dic 2026 & Emisión\\ 1 & 28 dic 2026 & Emisión con cargas RISA V26\\ 2 & 30 dic 2026 & Rueda propia de 262 BHN, CMAA 70, tensiones de contacto y cargas RISA V28\\\bottomrule\end{tabular}\end{center}
\section{Normas y documentos}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Documento & Uso & Papel\\\midrule
CMAA 70-2015 & 4.13.3: carga admisible y vida de la rueda; 4.13.4: juego & Rige\\
FEM 2.131 (1997) & 4-2.4.1: presión media; 2-2.2.5: rozamiento de la pestaña & Control\\
ISO 5049-1:1994 & Casos de carga y factores $\nu$ del modelo; 3.2.5: resistencia a rodar & Cargas\\
Shigley, 9.ª ed. & 3-19: contacto de Hertz; 5-21 y 6-68: resistencias de comparación & Informativo\\
RISA-3D V28 Pistón & Vínculos de rueda M508 a M511, 7 posiciones del carro & Modelo estructural\\\bottomrule\end{tabularx}\end{center}
\section{Datos de entrada}
\begin{center}""" + f_datos() + r"""\end{center}
{\footnotesize Corte por el eje de la rueda. Medidas en mm. Diámetro de pestañas: 228\,mm.}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r l X@{}}\toprule Dato & Valor & Unidad & Origen\\\midrule
Diámetro de rodadura $D$, banda plana & 200 & mm & CAD (testera propia)\\
Garganta entre pestañas & 65 & mm & CAD\\
Dureza de la rueda $HB$ & 262 & BHN & Decisión interna D-CR34\\
Lado de la barra & 57.15 & mm & CAD\\
Chaflán de la barra $c$ & 3 & mm & Supuesto S-041\\
Resistencia y fluencia de la barra & 570 / 310 & MPa & Supuesto S-040, aceptado (D-TR55)\\
Velocidad $v$ & 20 & m/min & Decisión interna D-43\\
Clase de servicio & F & -- & Decisión interna D-CR38\\
Horas de traslación $T$ & """ + fm(T, 0) + r""" & h & Decisión interna D-TR70\\\bottomrule\end{tabularx}\end{center}
\subsection{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Qué es & Unidad & Origen\\\midrule
$P$ & Carga vertical máxima de una rueda, sin mayorar & kN & Modelo estructural\\
$W$ & Ancho útil de la barra, sin chaflanes & mm & CMAA 4.13.3\\
$K$ & Presión admisible sobre el área $D\,W$ & MPa & CMAA 4.13.3\\
$K_{wt}$, $C_s$, $S_m$ & Factores de carga, velocidad y servicio & -- & CMAA 4.13.3.1 a .3\\
$K_{wl}$ & Producto de los tres factores & -- & CMAA 4.13.3.4\\
$P_e$, $P_{adm}$ & Carga equivalente y carga admisible & kN & CMAA 4.13.3.5\\
$P_{min}$, $P_{max}$, $P_m$ & Carga mínima, máxima y media de una rueda en un caso & kN & FEM 2.131, 4-2.4.1.1\\
$q$, $p_L$ & Presión media y presión límite del material & MPa & FEM 2.131, 4-2.4.1\\
$C_1$, $C_2$ & Factores de velocidad y de horas de uso & -- & FEM 2.131, 4-2.4.1\\
$a$, $p_{max}$ & Medio ancho de la franja de contacto y presión máxima & mm, MPa & Shigley 3-73 y 3-74\\
$\sigma_x$, $\sigma_y$, $\sigma_z$ & Tensiones a lo largo de la rueda, de la vía y hacia adentro & MPa & Shigley 3-75 a 3-77\\
$H$, $H_g$ & Empuje lateral sobre la pestaña y su parte por giro del carro & kN & Modelo estructural; D-CR58\\
$\nu$ & Factor del caso de carga: I 1.5; II 1.33; III 1.2 & -- & ISO 5049-1\\
DCR & Relación entre demanda y capacidad & -- & --\\\bottomrule\end{tabularx}}
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule Verificación & Rueda & Demanda & Capacidad & DCR & \\\midrule
""" + ''.join(f"{('\\textbf{' + n_ + '}') if i == 0 else n_} & {res[i]} & {fm(a_, 2)}\\,{u_} & {fm(c_, 2)}\\,{u_} & {fm(u, 2)} & \\okbox\\\\\n" for i, ((n_, u), (a_, c_, u_)) in enumerate(zip(filas, dem))) + r"""\bottomrule\end{tabularx}\end{center}
La rueda verifica por la norma que rige, y también por la de control.
\section{Demanda}
\subsection{Carga vertical}
Se toman las reacciones que reporta el modelo en las cuatro ruedas, para las 7 posiciones del carro. Cada combinación se divide por su factor $\nu$ (Decisión interna D-TR10): las normas de ruedas trabajan con cargas de servicio.
\begin{center}\small\begin{tabular}{@{}l rrr rrr r@{}}\toprule & \multicolumn{3}{c}{Caso I} & \multicolumn{3}{c}{Caso II} & \\ Rueda & $P_{min}$ & $P_{max}$ & $P_m$ & $P_{min}$ & $P_{max}$ & $P_m$ & $H$\\\midrule
""" + tab + r"""\bottomrule\end{tabular}\end{center}
{\footnotesize En kN, sin $\nu$. $H$: mayor empuje lateral de los casos I y II.}

""" + paso('Rueda más cargada', al(r"P=\frac{P_{RISA}}{\nu}=\frac{" + fm(P * G['nu'], 2) + r"}{" + fm(G['nu'], 2) + "}=" + box(fm(P, 2) + kn)), f"RISA-3D V28, combinación {G['lc']}, {G['m']}, posición «{pos(G)}»",
    f"Mayor carga de los casos I y II. Es la rueda {wl(G['m'])}.", f_lado(f'$P={P:.1f}$ kN'))
tx += r"""\subsection{Cuerpo libre de la rueda}
\begin{center}
""" + f_dcl() + r"""\end{center}
{\footnotesize Rojo: lo que entrega el eje. Azul: lo que devuelve la barra. Combinación """ + str(G['lc']) + r""", sin $\nu$.}

""" + paso('Equilibrio', al(r"\sum F_{vertical}=P-N=" + f"{P:.2f}-{P:.2f}=0", r"\sum F_{lateral}=H-H=" + f"{G['H']:.2f}-{G['H']:.2f}=0",
    r"\sum M_{eje}=M-H\,\frac{D}{2}=" + f"{G['H'] * D / 2e3:.3f}-{G['H']:.2f}" + r"\cdot0.100=0\ \mathrm{kN\,m}"), 'Estática',
    'La barra empuja la pestaña a la altura de la banda, a medio diámetro del eje. El momento $M$ que resulta lo toma el eje.')
tx += r"\subsection{Empuje lateral}" + '\n' + paso('Giro del carro', al(r"H_g=\left(|F_x-F_{ob}|+0.03\,N_2\right)\frac{1.5}{2.5}", r"H_{g,max}=" + box(fm(max(f['hg'] for f in F12), 2) + kn)), 'Decisión interna D-CR58; ISO 5049-1, 3.2.5',
    'Los dos motores están en un solo riel. Lo que el otro riel frena ($F_x$) hace girar el carro, y lo paran las pestañas. $F_{ob}$ es la parte de la oblicuidad, que el modelo ya aplica como empuje lateral. $N_2$ es la carga vertical de las dos ruedas sin motor, y entra solo con el carro en marcha.', f_giro()) \
  + paso('Empuje total', al(r"H=V_z+H_g=" + f"{GH['V']:.2f}+{GH['hg']:.2f}=" + box(fm(GH['H'], 2) + kn)), f"RISA-3D V28, combinación {GH['lc']}, {GH['m']}, posición «{pos(GH)}»",
    '$V_z$ es el empuje de la rueda o la suma de las dos del mismo eje, lo que sea mayor. Es dato para la sujeción de la barra.')
tx += r"\section{Verificaciones}" + '\n' + chequeo('Vida de la rueda, clase F', f"CMAA 70, combinación {G['lc']}", fm(PE, 2) + r'\,kN', fm(P_ADM, 2) + r'\,kN', U_C)
tx += paso('Ancho útil de la barra', al(r"W=57.15-2\,c=57.15-2\cdot3=" + box(fm(W, 2) + r"\,\mathrm{mm}")), 'CMAA 70, 4.13.3', 'La rueda apoya solo en la parte plana de la barra.', f_ancho()) \
  + paso('Presión admisible', al(r"K=1300\left(\frac{HB}{260}\right)^{0.33}=1300\left(\frac{262}{260}\right)^{0.33}=" + fm(K, 1) + r"\ \mathrm{psi}", r"K=" + fm(K, 1) + r"\cdot0.0068948=" + box(fm(K * PSI, 3) + mpa)), 'CMAA 70, 4.13.3 (dureza mayor que 260 BHN)', 'Depende de la dureza de la rueda. La norma la da en psi.') \
  + paso('Carga admisible', al(r"P_{adm}=D\,W\,K=200\cdot" + f"{W:.2f}" + r"\cdot" + fm(K * PSI, 3), "P_{adm}=" + box(fm(P_ADM, 2) + kn)), 'CMAA 70, 4.13.3', 'La presión admisible por el área proyectada de la rueda.', f_presion('$K$')) \
  + paso('Factor de velocidad', al(r"n=\frac{v}{\pi D}=\frac{20}{\pi\cdot0.200}=" + fm(RPM, 2) + r"\,\mathrm{rpm}", r"C_s=1+\frac{n-31.5}{328.5}=" + box(fm(CS, 3))), 'CMAA 70, 4.13.3.2 (más de 31.5 rpm)', 'Más vueltas por minuto gastan más la rueda.') \
  + paso('Factor de vida', al(r"K_{wl}=K_{wt}\,C_s\,S_m=1.00\cdot" + fm(CS, 3) + r"\cdot1.45=" + box(fm(KWL, 3)), r"K_{wl}\ge0.95\ \text{(mínimo de la clase F)}"), 'CMAA 70, 4.13.3.3, 4.13.3.4 y tabla 4.13.3-3', '$K_{wt}$ reduce la carga cuando la rueda no siempre va cargada. Se adopta 1.00, su valor máximo: el redler va siempre colgado del carro.') \
  + paso('Carga equivalente', al(r"P_e=P\,K_{wl}=" + fm(P, 2) + r"\cdot" + fm(KWL, 3) + "=" + box(fm(PE, 2) + kn), r"\mathrm{DCR}=\frac{P_e}{P_{adm}}=\frac{" + fm(PE, 2) + "}{" + fm(P_ADM, 2) + "}=" + box(fm(U_C, 2))), 'CMAA 70, 4.13.3.5', 'La carga máxima, llevada a la vida que pide la clase.', f_lado(f'$P_e={PE:.1f}$ kN'))
tx += chequeo('Control: carga máxima', f'FEM 2.131, caso II, rueda {wl(M1)}', fm(q1, 2) + r'\,MPa', fm(A1, 2) + r'\,MPa', U1)
tx += paso('Carga media', al(r"P_m=\frac{P_{min}+2\,P_{max}}{3}=\frac{" + fm(TAB[M1]['II'][0], 2) + r"+2\cdot" + fm(TAB[M1]['II'][1], 2) + "}{3}=" + box(fm(TAB[M1]['II'][2], 2) + kn)), 'FEM 2.131, 4-2.4.1.1', 'Con la mínima y la máxima de la misma rueda en el caso II.') \
  + paso('Presión media', al(r"q=\frac{P_m}{W\,D}=\frac{" + fm(TAB[M1]['II'][2] * 1e3, 0) + "}{" + f"{W:.2f}" + r"\cdot200}=" + box(fm(q1, 2) + mpa)), 'FEM 2.131, 4-2.4.1, ec. (1)', 'Repartida en el área proyectada. El ancho útil es el mismo $W$ (4-2.4.1.2, cabeza plana).', f_presion(f'$q={q1:.2f}$ MPa')) \
  + paso('Límite', al(r"R_m=3.4\,HB=3.4\cdot262=" + fm(RM, 0) + mpa + R + r"p_L=7.2\MPa", r"q_{lim}=1.38\,p_L=1.38\cdot7.2=" + box(fm(A1, 2) + mpa), r"\mathrm{DCR}=\frac{" + fm(q1, 2) + "}{" + fm(A1, 2) + "}=" + box(fm(U1, 2))), 'FEM 2.131, tabla T.4-2.4.1.3; Shigley, ec. (2-21)', 'La presión límite sale de la resistencia de la rueda, que se obtiene de su dureza.')
tx += chequeo('Control: desgaste', f'FEM 2.131, caso I, rueda {wl(M2)}', fm(q2, 2) + r'\,MPa', fm(A2, 2) + r' / ' + fm(A3, 2) + r'\,MPa', max(U2, U3))
tx += paso('Carga y presión medias', al(r"P_m=\frac{" + fm(TAB[M2]['I'][0], 2) + r"+2\cdot" + fm(TAB[M2]['I'][1], 2) + "}{3}=" + fm(TAB[M2]['I'][2], 2) + kn, r"q=\frac{" + fm(TAB[M2]['I'][2] * 1e3, 0) + "}{" + f"{W:.2f}" + r"\cdot200}=" + box(fm(q2, 2) + mpa)), 'FEM 2.131, 4-2.4.1, ec. (2)', 'Con las cargas del caso I, las del trabajo de todos los días.', f_presion(f'$q={q2:.2f}$ MPa')) \
  + paso('Límite con el material de la rueda', al(r"q_{lim}=p_L\,C_1\,C_2=7.2\cdot" + fm(C1, 2) + r"\cdot" + fm(C2, 2) + "=" + box(fm(A2, 2) + mpa), r"\mathrm{DCR}=" + fm(U2, 2)), 'FEM 2.131, tablas T.4-2.4.1.4 y T.4-2.4.1.5', f'$C_1$ sale de Ø200 a 20\\,m/min. $C_2$ sale de {fm(T, 0)}\\,h, clase T4.') \
  + paso('Límite con el material de la barra', al(r"q_{lim}=5.0\cdot" + fm(C1, 2) + r"\cdot" + fm(C2, 2) + "=" + box(fm(A3, 2) + mpa), r"\mathrm{DCR}=\frac{" + fm(q2, 2) + "}{" + fm(A3, 2) + "}=" + box(fm(U3, 2))), 'FEM 2.131, tabla T.4-2.4.1.3 ($R_m$ mayor que 500\\,MPa)', 'La norma mira solo la rueda. Se repite con la barra, que es el material más blando de los dos.')
tx += r"""\section{Tensiones de contacto (informativo)}
Las normas anteriores usan una presión media sobre el área proyectada. La presión real es mucho mayor, porque una rueda cilíndrica y una barra plana se tocan en una franja muy angosta. Esta sección la calcula. No decide: la aceptación es la de la CMAA 70.
\begin{center}
""" + es.contacto(b, p0, ancho=11.) + r"""\end{center}
{\footnotesize Izquierda: presión en la franja de contacto. Derecha: tensiones hacia adentro del material, sobre el eje de la franja; $b$ en el dibujo es el medio ancho $a$.}

""" + paso('Medio ancho de la franja', al(r"a=\sqrt{\frac{2P}{\pi W}\cdot\frac{2\,(1-\nu_p^2)/E}{1/D+0}}", r"a=\sqrt{\frac{2\cdot" + fm(P * 1e3, 0) + r"}{\pi\cdot" + f"{W:.2f}" + r"}\cdot\frac{2\,(1-0.3^2)/207\,000}{1/200}}=" + box(fm(b, 2) + r"\,\mathrm{mm}")), 'Shigley, ec. (3-73), con la barra como superficie plana', 'Las dos piezas son de acero: $E=207\\,000$\\,MPa y Poisson $\\nu_p=0.3$.') \
  + paso('Presión máxima', al(r"p_{max}=\frac{2P}{\pi\,a\,W}=\frac{2\cdot" + fm(P * 1e3, 0) + r"}{\pi\cdot" + f"{b:.3f}" + r"\cdot" + f"{W:.2f}" + "}=" + box(fm(p0, 0) + mpa)), 'Shigley, ec. (3-74)', 'En el centro de la franja, con la carga máxima de servicio.') \
  + paso('Tensiones en el punto crítico', al(r"z=0.786\,a=" + fm(.786 * b, 2) + r"\,\mathrm{mm}", r"\sigma_x=-2\nu_p\,p_{max}\left(\sqrt{1+u^2}-u\right)=" + fm(s[0], 0) + mpa, r"\sigma_y=-p_{max}\left(\frac{1+2u^2}{\sqrt{1+u^2}}-2u\right)=" + fm(s[1], 0) + mpa, r"\sigma_z=\frac{-p_{max}}{\sqrt{1+u^2}}=" + fm(s[2], 0) + mpa, r"u=z/a=0.786"), 'Shigley, ec. (3-75) a (3-77)', 'El corte mayor no está en la superficie: está apenas adentro, a menos de un milímetro. Ahí empiezan las picaduras.', f_elem()) \
  + paso('Corte máximo', al(r"\tau_{max}=\frac{\sigma_y-\sigma_z}{2}=\frac{" + f"{s[1]:.0f}-({s[2]:.0f})" + "}{2}=" + box(fm(TAU, 0) + mpa)), 'Shigley, §3-19: máximo de 0.300 $p_{max}$', 'Las tres tensiones son principales. El círculo de Mohr de $\\sigma_y$ y $\\sigma_z$ es el mayor.', f_mohr())
tx += r"""\subsection{Comparación con la resistencia de cada pieza}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r X@{}}\toprule Comparación & Tensión & Referencia & Relación & Fuente de la referencia\\\midrule
Fatiga superficial de la rueda, 262 BHN & """ + f"{fm(p0, 0)} & {fm(SC(HB), 0)} & {fm(p0 / SC(HB), 2)}" + r""" & Shigley (6-68), a $10^8$ ciclos\\
Fatiga superficial de la barra, """ + fm(HB_B, 0) + r""" BHN & """ + f"{fm(p0, 0)} & {fm(SC(HB_B), 0)} & {fm(p0 / SC(HB_B), 2)}" + r""" & Shigley (6-68), a $10^8$ ciclos\\
Fluencia por corte de la barra & """ + f"{fm(TAU, 0)} & {fm(SSY, 0)} & {fm(TAU / SSY, 2)}" + r""" & Shigley (5-21): $0.577\cdot310$\\\bottomrule\end{tabularx}\end{center}
{\footnotesize En MPa. Dureza de la barra deducida de su resistencia: $570/3.4$. Shigley (6-68): $S_C=2.76\,HB-70$.}

La rueda gira """ + fm(NC / 1e6, 1) + r""" millones de vueltas en la vida pedida, menos que los $10^8$ ciclos de la referencia. La barra queda por encima de su referencia: lo esperable es que se marque y se gaste antes que la rueda. La norma que rige no pide verificar la barra, y el control con su material da """ + fm(U3, 2) + r""". Con una dureza de """ + fm(HB_N, 0) + r""" BHN o más, la barra también quedaría por debajo de su referencia.
\section{Empuje de la pestaña sobre la barra}
""" + paso('Rozamiento hacia arriba', al(r"E=\mu\,H-N", r"E_{I,II}=" + fm(UP12[0], 2) + kn + r"\le0", r"E_{III}=0.25\cdot" + f"{GU['H']:.2f}-{GU['N']:.2f}=" + box(fm(UP, 2) + kn)), f"FEM 2.131, 2-2.2.5; RISA-3D V28, combinación {GU['lc']}, {GU['m']}", 'Una pestaña que empuja de costado puede levantar la barra por rozamiento si la rueda casi no pesa. En los casos I y II no pasa. En el caso III aparece este tiro, que es dato para la sujeción de la barra.', f_trepa()) \
  + paso('Rueda menos cargada', al(r"N_{min,I,II}=" + fm(GN['N'], 2) + kn + r"\ge0", r"N_{min,III}=" + box(fm(G3['N'], 2) + kn)), f"RISA-3D V28, combinaciones {GN['lc']} ({GN['m']}) y {G3['lc']} ({G3['m']})", 'Si es negativo, la rueda tira hacia arriba. Ese tiro lo toma la garra antivuelco, no la barra.')
tx += r"""\section{Supuestos y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X l@{}}\toprule ID & Dato & Valor adoptado & Estado\\\midrule
S-041 & Chaflán de la barra & 3\,mm; se mide al recibirla & a verificar\\
S-TR01 & Resistencia del acero de la rueda propia & $R_m=3.4\,HB=3.4\cdot262=891$\,MPa, con el grado del acero sin fijar; entra solo en el control por FEM 2.131 & a verificar\\
S-CR30 & Juego total entre pestañas y barra & 7.85\,mm. La CMAA 70, 4.13.4, da 19 a 25\,mm, para ruedas de puente & a verificar\\\bottomrule\end{tabularx}\end{center}
\textbf{Pendientes:}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Grado del acero de la rueda: está fijada la dureza, 262 BHN, y falta el grado. Se cierra con la compra.
\item Certificado de la barra, con su dureza.
\end{itemize}
"""
if __name__ == '__main__':
    porta = portada(filas, 0, [('Cargas', 'RISA-3D V28 Pistón, sin $\\nu$'), ('Norma', 'CMAA 70-2015, 4.13; control FEM 2.131')], 'memorias/rueda-riel-carro/rev-6/calc.py', 'S-041 (chaflán de la barra), S-TR01 (acero de la rueda) y S-CR30 (juego de las pestañas).')
    vals = dict(titulo='Rueda del carro sobre la barra de rodadura', subtitulo='Scrapper · rueda propia Ø200 sobre barra □2¼″ SAE 1045', titulo_corto='Rueda--riel del carro', rev='2', fecha='30 de diciembre de 2026', clave='')
    fc.CAB += es.MACRO
    print('pdflatex', *documento(HERE, 'memoria-rueda-riel-carro', vals, porta, tx)); print('AVISOS', es.AVISOS)
    sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-rueda-riel-carro.tex')]).returncode)
