"""Memoria de la sujeción de la barra de rodadura del carro al HEB 120, VARIANTE 1B: topes laterales ⅝″ + grapa M12 8.8 sin pretensar (formato C).
Rige AISC 360-22 (resistencias) con cargas de ISO 5049-1 tal como salen de RISA V19_V2 (×ν), D-98.
Esfuerzos: vínculos de rueda M508–M511 de RISA (cargas_carro_v19v2.json de la memoria de potencia del carro).
Leído el 14 dic 2026: ISO 5049-1 §6.2.1, §6.2.2; AISC 360-22 J2.2b, Tabla J2.4, J2.4, Tabla J2.5, Tabla J3.2, Tabla J3.3M, Tabla J3.4M, J3.7, J3.11,
J4.2, F11; Shigley Tabla A-20 (SAE 1045 HR), Tabla 8-1 (M12) y §8 (grado de la tuerca).
Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
import fc
from fc import fm, pc, paso, chequeo, al, portada, documento

C = json.load(open(HERE.parents[1] / 'potencia-traslacion-carro/rev-0/cargas_carro_v19v2.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.33
LCS = tuple(range(8, 69)) + tuple(range(97, 133))            # casos I, II y III (y II con rozamiento, corrida _Roz)
RIEL = {'z = +750': ('M508', 'M511'), 'z = −750': ('M509', 'M510')}

# ---------------- geometría (mm) y materiales (MPa)
A_B = 57.15            # barra □2¼″ (designación comercial)
T_P, H_P, L_P = 12.7, 36.0, 200.0   # chapa ½″ × 36 × 200
D, D_H = 12.0, 14.0    # M12; agujero estándar AISC Tabla J3.3M
Y_B = 18.0             # eje del bulón sobre el ala del HEB
E_MIN = 18.0           # AISC Tabla J3.4M, M12
W = 6.0                # cateto del filete
L_SEG, N_SEG = 70.0, 2 # filete exterior interrumpido: 2 tramos de 70 por chapa
S = 2000.0             # paso entre sujeciones (6 por media barra de 10 m)
S_LAT = 500.0          # paso de los topes laterales ⅝″ que quedan (artefacto: pares cada 500)
H_PEST = 15.0          # altura de la pestaña de la rueda (S-031)
FY_P, FU_P = 235.0, 360.0           # F-24, IRAM-IAS U 500-42 t.1 (D-94)
FY_B, FU_B = 310.0, 570.0           # SAE 1045 HR, Shigley t.A-20 (FU_B = S-040)
FU_BU, FY_BU = 800.0, 640.0         # clase 8.8 (S-SB02); Rp0,2 no interviene
F_PRE, M_A_PRE = 53.3e3, 126.0      # M12 10.9, sigma_F = 0,7 Rp0,2: fuerza de apriete y par (ISO 5049-1 t.14)
AS12 = 84.3                         # sección resistente M12 (ISO 5049-1 t.14)
MU, N_PL = 0.3, 2                   # superficies simplemente preparadas (ISO t.12); 2 planos de rozamiento
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}            # ISO t.13
NU_A = {'I': 1.5, 'II': 1.33, 'III': 1.2}            # ISO §6.3.2
CASO = lambda lc: 'I' if lc < 18 else 'II' if lc < 54 else 'III' if lc < 69 else 'II'
FEXX = 480.0                        # E70 (D-94)
F_D42 = 1.01e3                      # N, D-42: 2 × peso de la barra en un paso (estudio/opciones.py)
NU_D42 = 1.5

AB = math.pi * D**2 / 4
FNT, FNV = 0.75 * FU_BU, 0.450 * FU_BU          # AISC Tabla J3.2, partes roscadas (criterio C-1)
PHI = 0.75
y_pest = A_B - H_PEST
y_cab = Y_B + 24.0 / 2                          # borde superior de la arandela Ø24
LG = 2 * T_P + A_B                              # largo de apriete (ISO §6.3.2)
_T15 = [(0.5, .43), (1, .42), (1.5, .40), (2, .38), (2.5, .36), (3, .33), (3.5, .32), (4, .30), (4.5, .29), (5, .27), (5.5, .26), (6, .25), (6.5, .24), (7, .22), (7.5, .21)]
def phi_e(x):
    for (a, fa), (b, fb) in zip(_T15, _T15[1:]):
        if a <= x <= b: return fa + (fb - fa) * (x - a) / (b - a)
PHI_E = phi_e(LG / D)
NA = {k: 0.12 * FY_BU * AS12 / (v * PHI_E) for k, v in NU_A.items()}
assert H_P - Y_B >= E_MIN and Y_B >= E_MIN and y_pest - H_P > 5

# ---------------- demanda por combinación y por riel (RISA ×ν, tal como sale)
def filas():
    for p in C:
        for lc in LCS:
            if str(lc) not in C[p]['E']['M508']:
                continue
            for r, ms in RIEL.items():
                e = [C[p]['E'][m][str(lc)]['I'] for m in ms]
                yield dict(p=p, lc=lc, nu=NU(lc), riel=r, H=max(abs(x[2]) for x in e) * 1e3,
                           Fz=abs(sum(x[1] for x in e)) * 1e3)

FV = NU_D42 * F_D42
YC = [0.5 * i for i in range(int(2 * H_P) + 1)]     # alturas de contacto barra–chapa A, 0 a 36 mm (C-3)
Z_n = (L_P - D_H) * T_P**2 / 4; Z_g = L_P * T_P**2 / 4
S_g = A_B**3 / 6; S_n = (A_B - D_H) * A_B**2 / 6
lc = E_MIN - D_H / 2
rn = lambda t, fu: min(1.2 * lc * t * fu, 2.4 * D * t * fu)
Lw = N_SEG * L_SEG
rw = PHI * 0.60 * FEXX * 0.707 * W
rbm = PHI * 0.60 * FU_P * W                      # metal base en la cara de fusión (J4.2, J4-4)

# ---------------- tope lateral ⅝″ (registro: ESTADO, topes Rev. 1): □⅝″ × 200, filete de garganta 7 por afuera y en las puntas
B_T, L_T, A_W = 15.875, 200.0, 7.0
E_T = B_T / 2                                    # empuje a media altura del tope (criterio C-5)
LW_T = L_T + 2 * B_T                             # filete exterior + 2 puntas
S_W = 2 * B_T**2 / 3                             # módulo de las 2 puntas (líneas) respecto del filete exterior
rw7 = PHI * 0.60 * FEXX * A_W                    # AISC J2.4, garganta 7
rbm7 = PHI * 0.60 * FU_P * A_W / 0.707           # metal base sobre el cateto

def dem(H, Fz):
    Vv = H * A_B / (A_B + T_P) + FV              # par de vuelco de la barra contra el tope, tomado por la grapa
    V = math.hypot(Vv, Fz)
    fw = math.hypot(Vv, Fz) / Lw                 # filete de una chapa de la grapa
    fv_t = H / LW_T; fm_t = H * E_T / S_W
    return dict(Vv=Vv, V=V, fw=fw, fv_t=fv_t, fm_t=fm_t, ft=math.hypot(fv_t, fm_t))

R = []
for f in filas():
    d = dem(f['H'], f['Fz'])
    M_c = f['H'] * S_LAT / 4; M_a = 4 * f['H'] * S_LAT / 27
    sig = max(M_c / S_g, M_a / S_n)
    R.append({**f, **d, 'M_c': M_c, 'M_a': M_a, 'sig': sig,
              'u_v': d['V'] / (PHI * FNV * AB),
              'u_cp': d['V'] / (PHI * rn(T_P, FU_P)), 'u_cb': d['V'] / (PHI * rn(A_B, FU_B)),
              'u_w': d['fw'] / rw, 'u_bm': d['fw'] / rbm,
              'u_tw': d['ft'] / rw7, 'u_tb': d['ft'] / rbm7,
              'u_bb': sig / (0.90 * FY_B)})
KS = ('u_v', 'u_cp', 'u_cb', 'u_w', 'u_bm', 'u_tw', 'u_tb', 'u_bb')
G = {k: max(R, key=lambda r: r[k]) for k in KS}
GH = max(R, key=lambda r: r['H']); GZ = max(R, key=lambda r: r['Fz'])
assert max(G[k][k] for k in G) < 1 and abs(GH['H'] - 11470) < 5
for k in G: print(k, round(G[k][k], 3), G[k]['p'], G[k]['lc'], G[k]['riel'])

# ---------------- texto (formato C)
def lcn(r): return f"{r['p'].replace('_35', '').replace('_', ' ').title()}, LC~{r['lc']} ($\\nu={fm(r['nu'], 2)}$), riel {r['riel']}"
kN = lambda x, d=2: fm(x / 1e3, d) + r"\,\mathrm{kN}"
g = lambda k: G[k]
VER = [('Corte del bulón M12 8.8 (AISC)', 'u_v'), ('Aplastamiento y desgarro en la chapa', 'u_cp'),
       ('Aplastamiento y desgarro en la barra', 'u_cb'), ('Filete grapa--ala: metal de aporte', 'u_w'),
       ('Filete grapa--ala: metal base', 'u_bm'), ('Filete del tope ⅝″: metal de aporte', 'u_tw'),
       ('Filete del tope ⅝″: metal base', 'u_tb'), ('Flexión lateral de la barra', 'u_bb')]
gob = max(range(len(VER)), key=lambda i: G[VER[i][1]][VER[i][1]])
porta = portada([(v, G[k][k]) for v, k in VER], gob,
                [('Rige', r'ISO 5049-1:1994 §6.2 (tipo de bulón) y cargas vía RISA V19\_V2 ($\times\nu$)'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/sujecion-barra-carro/variante-1b/calc.py',
                r'S-SB01 (agujeros en la barra), S-SB02 ($F_u$ del bulón 8.8), S-040 ($F_u$ de la barra), S-031 (pestaña).')
porta = porta.replace(r"\bottomrule", r"\textbf{Tipo de bulón: ISO 5049-1 §6.2.2 (rige)} & -- & \nocumple\\" + "\n" + r"\bottomrule", 1)

ESQ = r"""\begin{tikzpicture}[x=0.5mm,y=0.5mm]
\fill[fijo] (-60,-11) rectangle (60,-14);
\draw[perfil corte] (-60,-11) rectangle (60,0);
\draw[chapa corte inv] (-28.575,0) rectangle (28.575,57.15);
\draw[chapa corte] (-44.45,0) rectangle (-28.575,15.875);
\draw[chapa corte] (28.575,0) rectangle (44.45,15.875);
\sgfilete{-44.45,0}{180}{90}{2.6}\sgfilete{44.45,0}{0}{90}{2.6}
\draw[eje] (0,-16) -- (0,62);
\draw[fuerza] (-58,50) -- (-30,50) node[rotulo, above, pos=0.3] {$H$};
\draw[fuerza] (14,57.15) -- (14,72) node[rotulo, right] {$F_v$};
\sgcota{-28.575,57.15}{28.575,57.15}{1.75}{57,15}
\sgcota{44.45,15.875}{44.45,0}{1.2}{15,875}
\draw[ext] (-22,52) -- (-48,70) node[rotulo pieza, left] {barra SAE 1045};
\draw[ext] (-38,10) -- (-72,30) node[rotulo pieza, left] {tope □⅝″ × 200};
\draw[ext] (-50,-5) -- (-72,-5) node[rotulo pieza, left] {ala del HEB 120};
\end{tikzpicture}\qquad
\begin{tikzpicture}[x=0.5mm,y=0.5mm]
\fill[fijo] (-60,-11) rectangle (60,-14);
\draw[perfil corte] (-60,-11) rectangle (60,0);
\draw[chapa corte inv] (-28.575,0) rectangle (28.575,57.15);
\draw[chapa corte] (-41.275,0) rectangle (-28.575,36);
\draw[chapa corte] (28.575,0) rectangle (41.275,36);
\draw[bulon] (-55,15) rectangle (55,21);
\draw[hex] (-55,11) rectangle (-47,25); \draw[hex] (47,11) rectangle (55,25);
\sgfilete{-41.275,0}{180}{90}{2.2}\sgfilete{41.275,0}{0}{90}{2.2}
\draw[eje] (0,-16) -- (0,62);
\sgcota{55,18}{55,0}{1.0}{18}
\draw[ext] (51,25) -- (62,40) node[rotulo pieza, right] {M12 8.8};
\draw[ext] (35,30) -- (35,46) -- (48,46) node[rotulo pieza, right] {grapa ½″};
\end{tikzpicture}"""

tx = [r"""
\section{Objeto, alcance y revisiones}
Se verifica la variante 1B de la sujeción de la barra de rodadura del carro del redler (□2¼″ SAE 1045) sobre el ala superior del HEB 120.
Las funciones se separan: los \textbf{topes laterales ⅝″} (pares cada 500\,mm) toman el empuje lateral $H$ y la \textbf{grapa} (dos chapas ½″ × 36 × 200 soldadas al ala y un bulón M12 clase 8.8 sin pretensar a 18\,mm del ala), una cada 2\,m entre topes, toma el levantamiento, el vuelco de la barra y la fuerza longitudinal.

\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 14 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige: cargas y combinaciones (vía RISA V19\_V2, $\times\nu$; Decisión interna D-65) y tipo de unión abulonada (§6.2).\\
AISC 360-22 & Resistencias (LRFD): J2 soldaduras, J3 bulones, F11 flexión (Decisión interna D-98).\\
IRAM-IAS U 500-42 & Chapa F-24: $F_y=235$, $F_u=360$\,MPa (Decisión interna D-94).\\
Shigley (9.ª ed.) & Fuente secundaria: SAE 1045 laminado en caliente (Tabla A-20).\\\bottomrule
\end{tabularx}\end{center}

\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule ID & Criterio de cálculo (Decisiones internas D-TR19, D-TR23)\\\midrule
C-1 & El bulón ISO clase 8.8 se toma como parte roscada de AISC Tabla J3.2: $F_{nv}=0{,}450F_u$ (rosca en el plano de corte).\\
C-2 & Un solo tope toma todo el empuje lateral de una rueda, y una sola grapa toda la fuerza longitudinal de su riel en la misma combinación; todo el corte en un plano del bulón y todo el filete en una chapa.\\
C-3 & La flexión lateral de la barra entre topes (paso $s_l$) se acota con dos casos de viga de un tramo: apoyos simples (centro) y empotrada (apoyo, sección neta).\\
C-4 & Levantamiento de diseño: Decisión interna D-42 (2 veces el peso de la barra en un paso) con el $\nu$ del caso I, sumado a todas las combinaciones.\\
C-5 & El empuje lateral actúa a media altura del tope. El vuelco del tope lo toman los filetes de las puntas; el filete exterior toma el corte.\\\bottomrule
\end{tabularx}\end{center}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Arriba: corte por un tope lateral. Abajo: corte por la grapa (cotas en mm).}\end{center}

\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Significado & Valor & Origen\\\midrule
$a$ & Lado de la barra □2¼″ & """ + fm(A_B, 2) + r"""\,mm & CAD\\
$b^t$, $L^t$ & Lado y largo del tope □⅝″ & 15,875 / 200\,mm & Registro del riel del carro (planos Rev. 3)\\
$a_w^t$ & Garganta del filete del tope (afuera y en las puntas) & 7\,mm & Registro del riel del carro (planos Rev. 3)\\
$s_l$ & Paso de los pares de topes & 500\,mm & Registro del riel del carro (planos Rev. 3)\\
$t^p$, $h^p$, $L^p$ & Espesor, alto y largo de la chapa de la grapa & """ + f"{fm(T_P, 1)} / {fm(H_P, 0)} / {fm(L_P, 0)}" + r"""\,mm & Decisión interna D-TR19\\
$d$, $d_h$ & Diámetro del bulón y del agujero & 12 / 14\,mm & AISC Tabla J3.3M\\
$w$, $L_w$ & Cateto y largo del filete de la grapa por chapa & 6 / """ + fm(Lw, 0) + r"""\,mm & Decisión interna D-TR19\\
$F_y^p$, $F_u^p$ & Chapa F-24 & 235 / 360\,MPa & Norma (IRAM-IAS U 500-42)\\
$F_y^b$, $F_u^b$ & Barra SAE 1045 & 310 / 570\,MPa & Shigley Tabla A-20; Supuesto S-040\\
$F_u^{bu}$ & Rotura del bulón clase 8.8 & 800\,MPa & Supuesto S-SB02\\
$F_{EXX}$ & Electrodo E70 & 480\,MPa & Decisión interna D-94\\
$\phi$ & Factor de resistencia & 0,75 & AISC J3.7, J2.4\\
$H$, $F_z$, $F_v$ & Empuje lateral, fuerza longitudinal ($\times\nu$) y levantamiento & kN & Modelo estructural (RISA); D-42\\\bottomrule
\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l c c@{}}\toprule Verificación & Combinación & DCR & Estado\\\midrule
\textbf{Tipo de bulón: ISO 5049-1 §6.2.2 (rige)} & todas & -- & \nocumple\\
""" + "".join(v + " & " + G[k]['p'].replace('_35', '').replace('_', ' ').title()[:22] + f", LC {G[k]['lc']} & " + fm(G[k][k], 2) + r" & \cumple\\" + "\n" for v, k in VER) + r"""\bottomrule\end{tabularx}\end{center}
\textbf{La variante 1B no verifica.} Las resistencias AISC cumplen (máximo """ + fm(G[VER[gob][1]][VER[gob][1]], 2) + r""", """ + VER[gob][0][0].lower() + VER[gob][0][1:] + r"""), pero la norma que rige no admite un bulón sin pretensar y sin ajuste en una unión sometida a fatiga (sección~\ref{sec:iso}).

\section{Demanda}
Las fuerzas salen de los vínculos de rueda de RISA (M508 a M511), tal como las reporta el modelo, para cada combinación de los casos I, II y III y para cada riel.
""",
paso('Empuje lateral máximo', al(r"H=\max_i |V_{Z,i}|", r"H=\boxed{" + kN(GH['H']) + "}"), 'Modelo estructural: ' + lcn(GH)),
paso('Fuerza longitudinal máxima', al(r"F_z=\Big|\sum_{\text{riel}} V_{X,i}\Big|", r"F_z=\boxed{" + kN(GZ['Fz']) + "}"), 'Modelo estructural: ' + lcn(GZ)),
paso('Levantamiento de diseño', al(r"F_v=1{,}5\cdot " + fm(F_D42 / 1e3, 2) + r"\,\mathrm{kN}=\boxed{" + kN(FV) + "}"), 'Decisión interna D-42; criterio C-4'),
r"""
\section{Tipo de bulón (ISO 5049-1, rige)}\label{sec:iso}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l@{}}\toprule Requisito & Estado\\\midrule
§6.2.2: bulones sin ajuste solo en uniones secundarias poco cargadas, y no en uniones sometidas a fatiga. La grapa recibe una carga en cada pasada de la rueda. & \nocumple\\
§6.2.1: bulón ajustado, con agujero taladrado y escariado (H11/k6). El taller no hace mecanizado fino y la barra la agujerea un Tercero (S-SB01). & No aplicable\\
§6.3: bulón de alta resistencia pretensado (10.9). Es la variante 1A, con la grapa en el lugar de un par de topes. & Ver variante 1A\\\bottomrule
\end{tabularx}\end{center}
Con un bulón 10.9 pretensado, la grapa intercalada entre los topes verifica (corte 0,41), pero el apriete cierra la luz entre barra y tope: trabaja como la variante 1A, con más piezas.

\section{Verificaciones AISC 360-22}
""",
chequeo('Corte del bulón M12 8.8', lcn(g('u_v')), r"$V=" + kN(g('u_v')['V']) + "$", r"$\phi R_n=" + kN(PHI * FNV * AB) + "$", g('u_v')['u_v']),
paso('Tirón vertical por el vuelco de la barra', al(r"V_v=H\,\frac{a}{a+t^p}+F_v", r"V_v=" + fm(g('u_v')['H'] / 1e3, 2) + r"\cdot\frac{" + fm(A_B, 2) + "}{" + fm(A_B + T_P, 2) + "}+" + fm(FV / 1e3, 2),
     r"V_v=\boxed{" + kN(g('u_v')['Vv']) + "}"), 'Equilibrio de la barra; criterio C-2', 'La barra gira sobre el tope y la grapa la retiene.'),
paso('Corte resultante y resistencia', al(r"V=\sqrt{V_v^2+F_z^2}=" + kN(g('u_v')['V']), r"\phi R_n=0{,}75\cdot 0{,}450\cdot 800\cdot" + fm(AB, 1) + "=" + kN(PHI * FNV * AB),
     r"DCR=" + fm(g('u_v')['u_v'], 2)), 'AISC 360-22 J3.7, Tabla J3.2; criterio C-1'),
paso('Apriete sin pretensado', al(r"\text{AISC J3.1(a)(1): admitido en corte puro}"), 'AISC 360-22 J3.1', 'El bulón no recibe tracción: AISC lo admite; la ISO no (sección~\\ref{sec:iso}).'),
chequeo('Aplastamiento y desgarro en la chapa', lcn(g('u_cp')), r"$V=" + kN(g('u_cp')['V']) + "$", r"$\phi R_n=" + kN(PHI * rn(T_P, FU_P)) + "$", g('u_cp')['u_cp']),
paso('Resistencia de la chapa', al(r"\phi R_n=0{,}75\min(1{,}2\,l_c\,t^p F_u^p;\;2{,}4\,d\,t^p F_u^p)=" + kN(PHI * rn(T_P, FU_P)), r"DCR=" + fm(g('u_cp')['u_cp'], 2)), 'AISC 360-22 J3.11, ec. J3-6a y J3-6c ($l_c=11$\\,mm)'),
chequeo('Aplastamiento y desgarro en la barra', lcn(g('u_cb')), r"$V=" + kN(g('u_cb')['V']) + "$", r"$\phi R_n=" + kN(PHI * rn(A_B, FU_B)) + "$", g('u_cb')['u_cb']),
paso('Resistencia de la barra', al(r"\phi R_n=0{,}75\min(1{,}2\,l_c\,a\,F_u^b;\;2{,}4\,d\,a\,F_u^b)=" + kN(PHI * rn(A_B, FU_B)), r"DCR=" + fm(g('u_cb')['u_cb'], 2)), 'AISC 360-22 J3.11; Supuesto S-040'),
chequeo('Filete grapa--ala', lcn(g('u_w')), r"$f_w=" + fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}$", r"$\phi r_n=" + fm(rw, 0) + r"\,\mathrm{N/mm}$", g('u_w')['u_w']),
paso('Fuerza por unidad de largo', al(r"f_w=\frac{\sqrt{V_v^2+F_z^2}}{L_w}=\boxed{" + fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}}", r"\phi r_n=0{,}75\cdot 0{,}60\cdot 480\cdot 0{,}707\cdot 6=" + fm(rw, 0) + r"\,\mathrm{N/mm}",
     r"DCR=" + fm(g('u_w')['u_w'], 2) + r"\quad\text{metal base: }" + fm(g('u_bm')['u_bm'], 2)), 'AISC 360-22 J2.4, J4.2; criterio C-2'),
chequeo('Filete del tope ⅝″', lcn(g('u_tw')), r"$f=" + fm(g('u_tw')['ft'], 0) + r"\,\mathrm{N/mm}$", r"$\phi r_n=" + fm(rw7, 0) + r"\,\mathrm{N/mm}$", g('u_tw')['u_tw']),
paso('Corte en el cordón', al(r"f_v=\frac{H}{L^t+2b^t}=\frac{" + fm(g('u_tw')['H'], 0) + "}{" + fm(LW_T, 2) + r"}=" + fm(g('u_tw')['fv_t'], 0) + r"\,\mathrm{N/mm}"), 'Criterio C-5'),
paso('Vuelco del tope en las puntas', al(r"f_m=\frac{H\,b^t/2}{2\,(b^t)^2/3}=" + fm(g('u_tw')['fm_t'], 0) + r"\,\mathrm{N/mm}", r"f=\sqrt{f_v^2+f_m^2}=\boxed{" + fm(g('u_tw')['ft'], 0) + r"\,\mathrm{N/mm}}"),
     'Criterio C-5', 'Módulo de las dos puntas como líneas, respecto del filete exterior; sin el apoyo del tope sobre el ala (lado seguro).'),
paso('Resistencia', al(r"\phi r_n=0{,}75\cdot 0{,}60\cdot 480\cdot 7=" + fm(rw7, 0) + r"\,\mathrm{N/mm}", r"DCR=" + fm(g('u_tw')['u_tw'], 2) + r"\quad\text{metal base: }" + fm(g('u_tb')['u_tb'], 2)),
     'AISC 360-22 J2.4, ec. J2-4; J4.2'),
chequeo('Flexión lateral de la barra', lcn(g('u_bb')), r"$\sigma=" + fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}$", r"$\phi F_y=" + fm(0.9 * FY_B, 0) + r"\,\mathrm{MPa}$", g('u_bb')['u_bb']),
paso('Tensión máxima', al(r"M_c=\frac{H\,s_l}{4},\quad M_a=\frac{4\,H\,s_l}{27}", r"\sigma=\max\Big(\frac{M_c}{a^3/6};\ \frac{M_a}{(a-d_h)\,a^2/6}\Big)=\boxed{" + fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}}",
     r"DCR=" + fm(g('u_bb')['u_bb'], 2)), 'AISC 360-22 F11; criterio C-3'),
r"""
\section{Fatiga del ala del HEB}
Las grapas (chapa ½″) y los topes (□⅝″) son elementos soldados sobre el ala: detalle 344 de la ISO 5049-1, tabla 18, grupo K3, con $e_1\le 1{,}5\,e_2=16{,}5$\,mm (12,7 y 15,875\,mm). La fatiga de esa sección del ala se verifica en la memoria de fatiga de las barras del puente.

\section{Detalle constructivo y lista de piezas}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}c X c l@{}}\toprule Ítem & Pieza & Cant. por carro & Material\\\midrule
1 & Tope □⅝″ × 200, filete de garganta 7 afuera y en las puntas, pares cada 500 & existentes & F-24\\
2 & Chapa ½″ × 36 × 200 de grapa, agujero Ø14 a 18 del ala, 2 mm de luz a la barra, entre dos pares de topes & 48 & F-24\\
3 & Bulón M12 × 110 clase 8.8, tuerca clase 8, 2 arandelas & 24 & 8.8\\
4 & Agujero Ø14 pasante en la barra □2¼″ & 24 & SAE 1045 (S-SB01)\\
5 & Filete 6, 2 × 70 por chapa de grapa & 48 & E70\\\bottomrule
\end{tabularx}\end{center}
Frente a la variante 1A suma 24 grapas a los topes existentes, en lugar de reemplazar un par de topes cada 2\,m.

\section{Supuestos}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule ID & Dato & Valor & Estado\\\midrule
S-SB01 & Agujeros Ø14 en la barra SAE 1045, los hace un Tercero & 24 por carro & a verificar\\
S-SB02 & $F_u$ del bulón M12 clase 8.8 & 800\,MPa & a verificar\\
S-040 & $F_u$ de la barra SAE 1045, sin certificado & 570\,MPa & a verificar\\
S-031 & Altura de la pestaña de la rueda & 15\,mm & a verificar\\\bottomrule
\end{tabularx}\end{center}
"""]
fc.CAB = fc.CAB + "\\usepackage{shigley-tikz}\n"
vals = dict(titulo='Sujeción de la barra del carro al HEB', subtitulo='Scrapper · variante 1B: topes ⅝″ y grapa M12 8.8 sin pretensar',
            titulo_corto='Sujeción barra del carro, variante 1B', rev='0', fecha='14 de diciembre de 2026', clave='')
rc, err, ovf = documento(HERE, 'memoria-sujecion-variante-1b', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
