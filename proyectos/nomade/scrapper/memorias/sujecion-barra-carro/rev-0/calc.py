"""Memoria de la sujeción de la barra de rodadura del carro al HEB 120: tope-grapa (D-TR19), formato C (D-89, D-95, D-96).
Rige AISC 360-22 (resistencias) con cargas de ISO 5049-1 tal como salen de RISA V19_V2 (×ν), D-98.
Esfuerzos: vínculos de rueda M508–M511 de RISA (cargas_carro_v19v2.json de la memoria de potencia del carro).
Leído el 14 dic 2026: AISC 360-22 J2.2b, Tabla J2.4, J2.4, Tabla J2.5, Tabla J3.2, Tabla J3.3M, Tabla J3.4M, J3.7, J3.11,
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
FU_BU, FY_BU = 1000.0, 900.0        # clase 10.9: Rm 1000 a 1200, Rp0,2 900 (ISO 5049-1 §6.3.1.3)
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
assert abs(0.12 * 900 * 157 / (1.5 * phi_e(100 / 16)) / 1e3 - 46.5) < 0.6    # control contra ISO t.16 (M16, l_g 100)
assert abs(0.7 * FY_BU * AS12 - F_PRE) < 200                                   # t.14 = 0,7 Rp0,2 As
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

def dem(H, Fz, yc):
    Vb = H * (A_B - yc) / (A_B / 2)             # tirón vertical del bulón: la barra vuelca sobre su arista apoyada
    T = H * yc / Y_B                             # tracción del bulón: chapa A articulada en la base
    Vv = Vb + FV
    V = math.hypot(Vv, Fz)                       # corte del bulón, todo en un plano
    M_A = H * max(yc - Y_B, yc * (Y_B - yc) / Y_B)   # chapa A: máximo momento (sección neta, lado seguro)
    M_B = T * Y_B                                # chapa B: momento en la base
    fwA = math.sqrt(H**2 + Vv**2 + Fz**2) / Lw
    fwB = math.sqrt((T * Y_B / T_P + Vv)**2 + T**2 + Fz**2) / Lw
    return dict(yc=yc, Vb=Vb, T=T, Vv=Vv, V=V, M_A=M_A, M_B=M_B, fwA=fwA, fwB=fwB, fw=max(fwA, fwB),
                ch='B' if fwB > fwA else 'A')

R = []
for f in filas():
    H = f['H']
    for yc in YC:
        d = dem(H, f['Fz'], yc)
        frv = d['V'] / AB
        fnt_ = min(1.3 * FNT - FNT / (PHI * FNV) * frv, FNT)
        M_c = H * S_LAT / 4; M_a = 4 * H * S_LAT / 27
        sig = max(M_c / S_g, M_a / S_n)
        R.append({**f, **d, 'fnt': fnt_, 'M_c': M_c, 'M_a': M_a, 'sig': sig,
                  'u_v': d['V'] / (PHI * FNV * AB),
                  'u_t': d['T'] / (PHI * fnt_ * AB),
                  'u_cp': d['V'] / (PHI * rn(T_P, FU_P)),
                  'u_cb': d['V'] / (PHI * rn(A_B, FU_B)),
                  'u_fp': max(d['M_A'] / Z_n, d['M_B'] / Z_g) / (0.90 * FY_P),
                  'u_vp': max(H, d['T']) / (1.00 * 0.60 * FY_P * L_P * T_P),
                  'u_w': d['fw'] / rw, 'u_bm': d['fw'] / rbm,
                  'u_bb': sig / (0.90 * FY_B),
                  'M_p': max(d['M_A'], d['M_B']),
                  'Ta': (F_PRE - d['T'] / f['nu']) * MU * N_PL / NU_T[CASO(f['lc'])], 'caso': CASO(f['lc'])})
        R[-1]['Vs'] = math.hypot(d['Vv'], f['Fz']) / f['nu']; R[-1]['N0'] = d['T'] / f['nu']
        R[-1]['u_roz'] = R[-1]['Vs'] / R[-1]['Ta']; R[-1]['u_na'] = R[-1]['N0'] / NA[CASO(f['lc'])]

G = {k: max(R, key=lambda r: r[k]) for k in ('u_v', 'u_t', 'u_roz', 'u_na', 'u_cp', 'u_cb', 'u_fp', 'u_vp', 'u_w', 'u_bm', 'u_bb')}
GH = max(R, key=lambda r: r['H']); GZ = max(R, key=lambda r: r['Fz'])
L_bul = 2 * T_P + A_B + 2 * 2.5 + 12.0 + 2 * 1.75
assert 0.05 < G['u_t']['u_t'] < 1 and max(G[k][k] for k in G) < 1 and abs(GH['H'] - 11470) < 5
for k in G: print(k, round(G[k][k], 3), G[k]['p'], G[k]['lc'], G[k]['riel'], 'yc', G[k]['yc'], G[k]['ch'])
print('NA', {k: round(v) for k, v in NA.items()}, 'phi', round(PHI_E, 4), 'LG', LG)
print('H', GH['H'], 'Fz', GZ['Fz'], GZ['lc'], 'L_bul', L_bul, 'holgura', y_pest - H_P)

# ---------------- texto (formato C)
def lcn(r): return f"{r['p'].replace('_35', '').replace('_', ' ').title()}, LC~{r['lc']} ($\\nu={fm(r['nu'], 2)}$), riel {r['riel']}"
kN = lambda x, d=2: fm(x / 1e3, d) + r"\,\mathrm{kN}"

VER = [('Corte del bulón M12', 'u_v'), ('Tracción con corte del bulón', 'u_t'),
       ('Rozamiento con apriete (ISO, control)', 'u_roz'), ('Tracción adicional del bulón (ISO, control)', 'u_na'),
       ('Aplastamiento y desgarro en la chapa', 'u_cp'), ('Aplastamiento y desgarro en la barra', 'u_cb'),
       ('Flexión de la chapa', 'u_fp'), ('Corte de la chapa en la base', 'u_vp'),
       ('Filete chapa--ala: metal de aporte', 'u_w'), ('Filete chapa--ala: metal base', 'u_bm'),
       ('Flexión lateral de la barra', 'u_bb')]
gob = max(range(len(VER)), key=lambda i: G[VER[i][1]][VER[i][1]])

ESQ = r"""\begin{tikzpicture}[x=0.75mm,y=0.75mm]
\fill[fijo] (-60,-11) rectangle (60,-14);
\draw[perfil corte] (-60,-11) rectangle (60,0);
\draw[chapa corte inv] (-28.575,0) rectangle (28.575,57.15);
\draw[chapa corte] (-41.275,0) rectangle (-28.575,36);
\draw[chapa corte] (28.575,0) rectangle (41.275,36);
\draw[bulon] (-55,15) rectangle (55,21);
\draw[hex] (-55,11) rectangle (-47,25); \draw[hex] (47,11) rectangle (55,25);
\draw[arandela] (-47,6) rectangle (-41.275,30); \draw[arandela] (41.275,6) rectangle (47,30);
\sgfilete{-41.275,0}{180}{90}{2.2}\sgfilete{41.275,0}{0}{90}{2.2}
\draw[eje] (-60,18) -- (75,18); \draw[eje] (0,-16) -- (0,62);
\draw[fuerza] (-58,50) -- (-30,50) node[rotulo, above, pos=0.3] {$H$};
\draw[fuerza] (14,57.15) -- (14,72) node[rotulo, right] {$F_v$};
\sgcota{-28.575,57.15}{28.575,57.15}{1.75}{57,15}
\sgcota{-41.275,36}{-28.575,36}{0.6}{12,7}
\sgcota{41.275,36}{41.275,0}{3.4}{36}
\sgcota{55,18}{55,0}{1.0}{18}
\draw[ext] (-22,52) -- (-48,70) node[rotulo pieza, left] {barra SAE 1045};
\draw[ext] (-35,30) -- (-72,40) node[rotulo pieza, left] {chapa A};
\draw[ext] (35,30) -- (35,46) -- (48,46) node[rotulo pieza, right] {chapa B};
\draw[ext] (-50,-5) -- (-72,-5) node[rotulo pieza, left] {ala del HEB 120};
\draw[ext] (51,25) -- (62,40) node[rotulo pieza, right] {M12 10.9};
\end{tikzpicture}"""

def picto(txt):
    return (r"\begin{tikzpicture}[x=0.32mm,y=0.32mm]\draw[perfil corte](-45,-6) rectangle (45,0);"
            r"\draw[chapa corte inv](-28.6,0) rectangle (28.6,57);\draw[chapa corte](-41.3,0) rectangle (-28.6,36);"
            r"\draw[chapa corte](28.6,0) rectangle (41.3,36);\draw[bulon](-44,16) rectangle (44,20);"
            + txt + r"\end{tikzpicture}")

porta = portada([(v, G[k][k]) for v, k in VER], gob,
                [('Resistencias', 'AISC 360-22 (LRFD)'), ('Control', r'ISO 5049-1:1994 §6.3 (bulón pretensado)'), ('Cargas', r'ISO 5049-1:1994 vía RISA V19\_V2 ($\times\nu$)')],
                'memorias/sujecion-barra-carro/rev-0/calc.py',
                r'S-SB01 (agujeros en la barra), S-040 ($F_u$ de la barra), S-031 (pestaña).')

VISTA = r"""\begin{tikzpicture}[x=0.45mm,y=0.45mm]
\fill[fijo] (-130,-11) rectangle (130,-14);
\draw[perfil corte] (-130,-11) rectangle (130,0);
\draw[chapa vista] (-130,0) rectangle (130,57.15);
\draw[chapa corte] (-100,0) rectangle (100,36);
\draw[hex] (-7,11) rectangle (7,25); \draw[eje] (0,-16) -- (0,66); \draw[eje] (-110,18) -- (110,18);
\draw[soldadura] (-100,0) -- (-30,0); \draw[soldadura] (30,0) -- (100,0);
\sgcota{-100,36}{100,36}{1.6}{200}
\sgcota{-100,0}{-30,0}{-1.4}{70}\sgcota{-30,0}{30,0}{-1.4}{60}\sgcota{30,0}{100,0}{-1.4}{70}
\sgcota{100,36}{100,0}{1.0}{36}\sgcota{-130,57.15}{-130,0}{0.8}{57,15}\sgcota{7,18}{7,0}{0.5}{18}
\draw[ext] (-65,0) -- (-88,-44) -- (-40,-44); \fill (-62,-44) -- (-56,-38) -- (-50,-44) -- cycle;
\node[rotulo, above right] at (-48,-44) {z6 \ 2$\times$70 (60)};
\draw[ext] (-80,30) -- (-110,80) node[rotulo pieza, right] {1 chapa ½″ × 36 × 200};
\draw[ext] (60,50) -- (40,80) node[rotulo pieza, right] {5 barra □2¼″ SAE 1045};
\draw[ext] (5,22) -- (-20,66) node[rotulo pieza, left] {2-3-4 M12 × 110 10.9};
\draw[ext] (110,-6) -- (120,-34) node[rotulo pieza, left] {ala HEB 120};
\end{tikzpicture}"""

SEC = r"""\section{Fatiga del ala del HEB}\label{sec:fat}
Cada chapa es un elemento soldado con filete sobre el ala del HEB. Corresponde al detalle 344 de la ISO 5049-1, tabla 18: elemento continuo con una chapa soldada, $e_1\le 1{,}5\,e_2$, grupo de entalla K3.

\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Condición del detalle 344 & Valor & Estado\\\midrule
Espesor de la chapa $e_1$ & 12,7\,mm & --\\
Espesor del ala $e_2$ (HEB 120) & 11\,mm & --\\
$e_1\le 1{,}5\,e_2$ & $12{,}7\le 16{,}5$\,mm & \cumple\\\bottomrule\end{tabular}\end{center}

Es el mismo detalle y el mismo grupo K3 que los topes laterales ⅝″ soldados al ala. La fatiga de esa sección del ala se verifica en la memoria de fatiga de las barras del puente, con los esfuerzos de RISA en el ala; esta memoria fija el detalle.

\section{Detalle constructivo y lista de piezas}\label{sec:plano}
\begin{center}""" + VISTA + r"""\\[2pt]{\footnotesize Vista lateral de una sujeción, desde el lado exterior (cotas en mm). Filete ISO 2553: cateto $z$ 6, 2 tramos de 70 con 60 libres frente al bulón; igual del otro lado de la barra.}\end{center}

\begin{center}\small\begin{tabularx}{\linewidth}{@{}c X c l@{}}\toprule Ítem & Pieza & Cant. & Material\\\midrule
1 & Chapa ½″ × 36 × 200, agujero Ø14 centrado a 18 del ala & 2 & F-24 (IRAM-IAS U 500-42)\\
2 & Bulón hexagonal M12 × 110, rosca parcial & 1 & Clase 10.9\\
3 & Tuerca hexagonal M12 & 1 & Clase 10\\
4 & Arandela plana templada M12 & 2 & Templada (ISO 5049-1 §6.3.1.2)\\
5 & Agujero Ø14 pasante en la barra □2¼″, a 18 de su cara inferior & 1 & SAE 1045 (Supuesto S-SB01)\\
6 & Filete z6, 2 × 70 por chapa, lado exterior & 2 & E70\\\bottomrule
\end{tabularx}\end{center}
Cantidades por sujeción. Por carro: 24 sujeciones, 48 chapas (""" + fm(48 * T_P * H_P * L_P * 7.85e-6, 1) + r"""\,kg), 24 bulones, 24 tuercas y 48 arandelas.
Apriete: """ + fm(M_A_PRE, 0) + r"""\,N\,m con llave dinamométrica; bulón y tuerca nuevos en cada montaje (Decisión interna sobre antiaflojamiento).
Largo del bulón: $l_g$ (""" + fm(LG, 2) + r""") + 2 arandelas (2,5) + tuerca (12) + 2 hilos libres (1,75) = """ + fm(L_bul, 1) + r"""\,mm; se adopta 110\,mm.

"""

g = lambda k: G[k]
tx = [r"""
\section{Objeto, alcance y revisiones}
Se verifica la sujeción de la barra de rodadura del carro del redler (□2¼″ SAE 1045) sobre el ala superior del HEB 120 de la viga del carro.
La sujeción es un \textbf{tope-grapa}: dos chapas ½″ × 36 × 200 soldadas al ala, una a cada lado de la barra, y un bulón M12 clase 10.9 pretensado, pasante por las dos chapas y la barra, a 18\,mm del ala.
Va una sujeción cada """ + fm(S / 1e3, 1) + r"""\,m: 6 por media barra y 24 por carro.

Toma tres acciones: el empuje lateral de la rueda ($H$), la fuerza longitudinal de la barra ($F_z$) y el levantamiento ($F_v$).
El detalle constructivo y la lista de piezas están en la sección~\ref{sec:plano}; la fatiga del ala, en la sección~\ref{sec:fat}.

\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 14 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
AISC 360-22 & Rige las resistencias (LRFD): J2 soldaduras, J3 bulones, J4 elementos, F11 flexión de chapas y barras (Decisión interna D-98).\\
ISO 5049-1:1994 & Cargas y combinaciones; entran como las reporta RISA V19\_V2, ya multiplicadas por $\nu$ (Decisión interna D-65). Control del bulón pretensado (§6.3) y fatiga (§7, tabla 18).\\
IRAM-IAS U 500-42 & Chapa F-24: $F_y=235$, $F_u=360$\,MPa (Decisión interna D-94).\\
Shigley (9.ª ed.) & Fuente secundaria: SAE 1045 laminado en caliente (Tabla A-20) y grado de la tuerca (§8).\\\bottomrule
\end{tabularx}\end{center}

\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule ID & Criterio de cálculo (Decisiones internas D-TR19, D-TR23)\\\midrule
C-1 & El bulón ISO clase 10.9 se toma como parte roscada de AISC Tabla J3.2: $F_{nt}=0{,}75F_u$ y $F_{nv}=0{,}450F_u$ (rosca incluida en el plano de corte).\\
C-2 & Cada sujeción toma sola el empuje lateral de una rueda y toda la fuerza longitudinal de su riel en la misma combinación. Todo el corte va a un solo plano del bulón y toda la soldadura de una sola chapa trabaja.\\
C-3 & El filete exterior no toma momento. La chapa empujada gira en su base y la sostiene el bulón: el contacto con la barra se toma en el borde superior de la chapa (36\,mm), que da la mayor tracción.\\
C-4 & La barra no está en el modelo de RISA. Su flexión lateral entre apoyos laterales (topes ⅝″ y tope-grapa, paso $s_l$) se acota con dos casos de viga de un tramo: simplemente apoyada (centro, sección llena) y empotrada (apoyo, sección neta en el agujero).\\
C-5 & El levantamiento de diseño es el de la Decisión interna D-42 (2 veces el peso de la barra en un paso) con el $\nu$ del caso I, y se suma a todas las combinaciones.\\\bottomrule
\end{tabularx}\end{center}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Corte por el bulón (cotas en mm). $H$: empuje lateral de la rueda; $F_v$: levantamiento. El filete exterior se interrumpe 60\,mm frente al bulón.}\end{center}

\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Significado & Valor & Origen\\\midrule
$a$ & Lado de la barra □2¼″ & """ + fm(A_B, 2) + r"""\,mm & CAD\\
$t^p$, $h^p$, $L^p$ & Espesor, alto y largo de la chapa & """ + f"{fm(T_P, 1)} / {fm(H_P, 0)} / {fm(L_P, 0)}" + r"""\,mm & Decisión interna D-TR19\\
$d$, $d_h$ & Diámetro del bulón y del agujero & 12 / 14\,mm & AISC Tabla J3.3M\\
$y_b$ & Altura del eje del bulón sobre el ala & """ + fm(Y_B, 0) + r"""\,mm & Decisión interna D-TR19\\
$e_{min}$ & Distancia mínima del centro del agujero al borde & 18\,mm & AISC Tabla J3.4M\\
$w$ & Cateto del filete chapa--ala & """ + fm(W, 0) + r"""\,mm & Decisión interna D-TR19\\
$L_w$ & Largo de filete por chapa (2 tramos de 70) & """ + fm(N_SEG * L_SEG, 0) + r"""\,mm & Decisión interna D-TR19\\
$s_l$ & Paso de los topes laterales ⅝″ que guían la barra entre sujeciones & 500\,mm & CAD; Decisión interna D-TR19\\
$s$ & Paso entre sujeciones & """ + fm(S, 0) + r"""\,mm & Decisión interna D-TR19\\
$F_y^p$, $F_u^p$ & Fluencia y rotura de la chapa F-24 & 235 / 360\,MPa & Norma (IRAM-IAS U 500-42)\\
$F_y^b$, $F_u^b$ & Fluencia y rotura de la barra SAE 1045 & 310 / 570\,MPa & Shigley Tabla A-20; Supuesto S-040\\
$F_u^{bu}$, $R_{p0,2}$ & Rotura (mínimo) y límite elástico del bulón clase 10.9 & 1000 / 900\,MPa & Norma (ISO 5049-1 §6.3.1.3)\\
$A_s$ & Sección resistente de la rosca M12 & 84,3\,mm$^2$ & Norma (ISO 5049-1 tabla 14)\\
$F$, $M_a$ & Fuerza de apriete y par de apriete ($\sigma_F=0{,}7R_{p0,2}$) & 53,3\,kN / 126\,N\,m & Norma (ISO 5049-1 tabla 14)\\
$\mu$, $n$ & Coeficiente de rozamiento (superficies simplemente preparadas) y planos de rozamiento & 0,3 / 2 & Norma (ISO 5049-1 tabla 12); CAD\\
$\nu_T$ & Coeficiente de seguridad al deslizamiento (casos I / II / III) & 1,4 / 1,25 / 1,1 & Norma (ISO 5049-1 tabla 13)\\
$l_g$ & Largo apretado: barra + 2 chapas & """ + fm(LG, 2) + r"""\,mm & CAD\\
$\varphi$ & Coeficiente de rigidez del bulón para $l_g/d=""" + fm(LG / D, 2) + r"""$ & """ + fm(PHI_E, 3) + r""" & Norma (ISO 5049-1 tabla 15, interpolado)\\
$\nu_a$ & Coeficiente de la tracción adicional (casos I / II / III) & 1,5 / 1,33 / 1,2 & Norma (ISO 5049-1 §6.3.2)\\
$F_{EXX}$ & Resistencia del electrodo E70 & 480\,MPa & Decisión interna D-94\\
$A_b$ & Área nominal del bulón, $\pi d^2/4$ & """ + fm(AB, 1) + r"""\,mm$^2$ & AISC J3.7\\
$\phi$ & Factor de resistencia (bulones, soldadura, rotura) & 0,75 & AISC J3.7, J3.11, J2.4\\
$\nu$ & Factor de amplificación del caso (I 1,5; II 1,33; III 1,2) & -- & Norma (ISO 5049-1 §5.3); Modelo estructural\\
$H$ & Empuje lateral de una rueda sobre la barra, $\times\nu$ & kN & Modelo estructural (RISA)\\
$F_z$ & Fuerza longitudinal del riel, $|\sum V_X|$ de sus 2 ruedas, $\times\nu$ & kN & Modelo estructural (RISA)\\
$F_v$ & Levantamiento de diseño & kN & Decisión interna D-42\\
$V_b$ & Tirón vertical del bulón al volcar la barra & kN & Verificación del corte del bulón\\
$T$ & Tracción del bulón & kN & Verificación de tracción del bulón\\
$V$ & Corte del bulón (resultante) & kN & Verificación del corte del bulón\\\bottomrule
\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l c c@{}}\toprule Verificación & Combinación que gobierna & DCR & Estado\\\midrule
""" + "".join((r"\textbf{" + v + "}" if i == gob else v) + " & " + G[k]['p'].replace('_35', '').replace('_', ' ').title()[:22] + f", LC {G[k]['lc']} & " + fm(G[k][k], 2) + r" & \cumple\\" + "\n" for i, (v, k) in enumerate(VER)) + r"""\bottomrule\end{tabularx}\end{center}
Todas las verificaciones cumplen. Gobierna la """ + VER[gob][0].lower() + r""", con DCR """ + fm(G[VER[gob][1]][VER[gob][1]], 2) + r""".
Geometría: el borde superior de la chapa queda """ + fm(y_pest - H_P, 1) + r"""\,mm por debajo de la pestaña de la rueda, y la arandela, """ + fm(y_pest - y_cab, 1) + r"""\,mm.

\section{Demanda}
Las fuerzas salen de los vínculos de rueda de RISA (M508 a M511), tal como las reporta el modelo, para cada combinación de los casos I, II y III y para cada riel.
""",
paso('Empuje lateral máximo', al(r"H=\max_i |V_{Z,i}|", r"H=\boxed{" + kN(GH['H']) + "}"), 'Modelo estructural: ' + lcn(GH),
     'Mayor fuerza transversal de una rueda sobre su riel.'),
paso('Fuerza longitudinal máxima', al(r"F_z=\Big|\sum_{\text{riel}} V_{X,i}\Big|", r"F_z=\boxed{" + kN(GZ['Fz']) + "}"), 'Modelo estructural: ' + lcn(GZ),
     'Suma de las fuerzas en X de las 2 ruedas del mismo riel; la toma la barra.'),
paso('Levantamiento de diseño', al(r"F_v=\nu_I\,F_{D42}", r"F_v=1{,}5\cdot " + fm(F_D42 / 1e3, 2) + r"\,\mathrm{kN}", r"F_v=\boxed{" + kN(FV) + "}"),
     'Decisión interna D-42; criterio C-5', 'Dos veces el peso de la barra en un paso, con el $\\nu$ del caso I.'),
r"""
\section{Verificaciones}
Cada verificación se hace combinación por combinación con las fuerzas de esa combinación; se muestra la que gobierna.
""",
chequeo('Corte del bulón M12', lcn(g('u_v')), r"$V=" + kN(g('u_v')['V']) + "$", r"$\phi R_n=" + kN(PHI * FNV * AB) + "$", g('u_v')['u_v']),
paso('Pretensado del bulón', al(r"F=0{,}7\,R_{p0,2}\,A_s=0{,}7\cdot 900\cdot 84{,}3", r"F=\boxed{" + kN(F_PRE) + r"}\quad M_a=126\,\mathrm{N\,m}"),
     'ISO 5049-1 §6.3.1.3 y tabla 14; AISC 360-22 J3.1(a)(2)',
     'El bulón trabaja a tracción en cada pasada de la rueda: AISC solo admite apriete sin pretensado si la fatiga y el aflojamiento no son condición de diseño. Se aprieta con llave dinamométrica, tuerca clase 10 y arandelas templadas, sin arandela elástica (ISO 5049-1 §6.3.1.2).'),
paso('Resistencias nominales del bulón', al(r"F_{nt}=0{,}75\,F_u^{bu}=" + fm(FNT, 0) + r"\,\mathrm{MPa}", r"F_{nv}=0{,}450\,F_u^{bu}=" + fm(FNV, 0) + r"\,\mathrm{MPa}"),
     'AISC 360-22 Tabla J3.2; C-1', 'Parte roscada con la rosca en el plano de corte.'),
paso('Tirón vertical al volcar la barra', al(r"V_b=H\,\frac{a-h^p}{a/2}", r"V_b=" + fm(g('u_v')['H'] / 1e3, 2) + r"\cdot\frac{" + fm(A_B, 2) + "-" + fm(H_P, 0) + "}{" + fm(A_B / 2, 3) + "}",
     r"V_b=\boxed{" + kN(g('u_v')['Vb']) + "}"), 'Equilibrio de la barra; C-3',
     '$H$ actúa en la cara superior de la barra; la barra gira sobre su arista apoyada y el bulón la sostiene.',
     picto(r"\draw[fuerza fina](-50,57)--(-30,57);\draw[fuerza fina,draw=red](0,40)--(0,22);")),
paso('Corte resultante en un plano', al(r"V=\sqrt{(V_b+F_v)^2+F_z^2}", r"V=\sqrt{(" + fm(g('u_v')['Vb'] / 1e3, 2) + "+" + fm(FV / 1e3, 2) + ")^2+" + fm(g('u_v')['Fz'] / 1e3, 2) + r"^2}",
     r"V=\boxed{" + kN(g('u_v')['V']) + "}"), 'C-2', 'Todo en un solo plano de corte.'),
paso('Resistencia al corte', al(r"\phi R_n=\phi\,F_{nv}A_b", r"\phi R_n=0{,}75\cdot" + fm(FNV, 0) + r"\cdot" + fm(AB, 1), r"\phi R_n=\boxed{" + kN(PHI * FNV * AB) + "}",
     r"DCR=" + fm(g('u_v')['u_v'], 2)), 'AISC 360-22 J3.7, ec. J3-1'),
chequeo('Tracción con corte del bulón', lcn(g('u_t')), r"$T=" + kN(g('u_t')['T']) + "$", r"$\phi R_n=" + kN(PHI * g('u_t')['fnt'] * AB) + "$", g('u_t')['u_t']),
paso('Tracción del bulón', al(r"T=H\,\frac{h^p}{y_b}", r"T=" + fm(g('u_t')['H'] / 1e3, 2) + r"\cdot\frac{" + fm(H_P, 0) + "}{" + fm(Y_B, 0) + "}", r"T=\boxed{" + kN(g('u_t')['T']) + "}"),
     'Equilibrio de la chapa; C-3', 'La chapa empujada gira en su base; el bulón la retiene a $y_b$.',
     picto(r"\draw[fuerza fina](-60,36)--(-41.3,36);\draw[fuerza fina,draw=red](44,18)--(64,18);")),
paso('Tensión de tracción modificada por el corte', al(r"F'_{nt}=1{,}3F_{nt}-\frac{F_{nt}}{\phi F_{nv}}\,\frac{V}{A_b}\le F_{nt}",
     r"F'_{nt}=1{,}3\cdot" + fm(FNT, 0) + r"-\frac{" + fm(FNT, 0) + r"}{0{,}75\cdot" + fm(FNV, 0) + r"}\cdot\frac{" + fm(g('u_t')['V'], 0) + "}{" + fm(AB, 1) + "}",
     r"F'_{nt}=\boxed{" + fm(g('u_t')['fnt'], 0) + r"\,\mathrm{MPa}}"), 'AISC 360-22 J3.7, ec. J3-3a'),
paso('Resistencia a tracción', al(r"\phi R_n=\phi\,F'_{nt}A_b", r"\phi R_n=0{,}75\cdot" + fm(g('u_t')['fnt'], 0) + r"\cdot" + fm(AB, 1), r"\phi R_n=\boxed{" + kN(PHI * g('u_t')['fnt'] * AB) + "}",
     r"DCR=" + fm(g('u_t')['u_t'], 2)), 'AISC 360-22 J3.7, ec. J3-2'),
paso('Barrido de la rosca', al(r"\text{tuerca clase 10 con bulón 10.9}"), 'Shigley §8 (grado de la tuerca igual al del perno)',
     'Con la tuerca del mismo grado que el bulón, la rosca no se barre antes de que rompa el bulón; la tracción ya está verificada arriba.'),
chequeo('Rozamiento con apriete (ISO, control)', lcn(g('u_roz')) + ', caso ' + g('u_roz')['caso'], r"$V/\nu=" + kN(g('u_roz')['Vs']) + "$", r"$T_a=" + kN(g('u_roz')['Ta']) + "$", g('u_roz')['u_roz']),
paso('Fuerza a transmitir sin $\nu$', al(r"\frac{V}{\nu}=\frac{\sqrt{(V_b+F_v)^2+F_z^2}}{\nu}", r"\frac{V}{\nu}=\boxed{" + kN(g('u_roz')['Vs']) + "}"),
     'Decisión interna D-65', 'La ISO compara cargas sin $\nu$ contra $T_a$, que ya contiene $\nu_T$.'),
paso('Fuerza transmisible por rozamiento', al(r"T_a=\frac{(F-N_0)\,\mu\,n}{\nu_T}", r"N_0=\frac{T}{\nu}=" + kN(g('u_roz')['N0']),
     r"T_a=\frac{(" + fm(F_PRE / 1e3, 1) + "-" + fm(g('u_roz')['N0'] / 1e3, 2) + r")\cdot 0{,}3\cdot 2}{" + fm(NU_T[g('u_roz')['caso']], 2) + "}",
     r"T_a=\boxed{" + kN(g('u_roz')['Ta']) + "}", r"DCR=" + fm(g('u_roz')['u_roz'], 2)),
     'ISO 5049-1 §6.3.1 y §6.3.2, tablas 12 a 14', 'La tracción del bulón descuenta apriete.'),
chequeo('Tracción adicional del bulón (ISO, control)', lcn(g('u_na')) + ', caso ' + g('u_na')['caso'], r"$N_0=" + kN(g('u_na')['N0']) + "$", r"$N_a=" + kN(NA[g('u_na')['caso']]) + "$", g('u_na')['u_na']),
paso('Tracción adicional admisible', al(r"N_a=\frac{0{,}12\,R_{p0,2}\,A_s}{\nu_a\,\varphi}",
     r"N_a=\frac{0{,}12\cdot 900\cdot 84{,}3}{" + fm(NU_A[g('u_na')['caso']], 2) + r"\cdot" + fm(PHI_E, 3) + "}",
     r"N_a=\boxed{" + kN(NA[g('u_na')['caso']]) + "}", r"DCR=\frac{N_0}{N_a}=" + fm(g('u_na')['u_na'], 2)),
     'ISO 5049-1 §6.3.2 y tabla 15', 'Limita la parte de la carga exterior que llega al bulón pretensado. La fórmula reproduce la tabla 16 (M16, $l_g$ 100: 46,5\\,kN).'),
chequeo('Aplastamiento y desgarro en la chapa', lcn(g('u_cp')), r"$V=" + kN(g('u_cp')['V']) + "$", r"$\phi R_n=" + kN(g('u_cp')['V'] / g('u_cp')['u_cp']) + "$", g('u_cp')['u_cp']),
paso('Distancia libre al borde', al(r"l_c=e_{min}-\frac{d_h}{2}", r"l_c=18-\frac{14}{2}", r"l_c=\boxed{" + fm(lc, 1) + r"\,\mathrm{mm}}"),
     'AISC 360-22 J3.11', 'Borde superior de la chapa y borde inferior de la barra, los dos a 18\\,mm.'),
paso('Resistencia de la chapa', al(r"R_n=\min(1{,}2\,l_c\,t^p F_u^p;\;2{,}4\,d\,t^p F_u^p)",
     r"R_n=\min(1{,}2\cdot" + fm(lc, 1) + r"\cdot" + fm(T_P, 1) + r"\cdot 360;\;2{,}4\cdot 12\cdot" + fm(T_P, 1) + r"\cdot 360)",
     r"\phi R_n=0{,}75\,R_n=\boxed{" + kN(g('u_cp')['V'] / g('u_cp')['u_cp']) + "}", r"DCR=" + fm(g('u_cp')['u_cp'], 2)),
     'AISC 360-22 J3.11, ec. J3-6a y J3-6c', 'Se toma la distancia de 11\\,mm aunque la resultante no apunte al borde (lado seguro).'),
chequeo('Aplastamiento y desgarro en la barra', lcn(g('u_cb')), r"$V=" + kN(g('u_cb')['V']) + "$", r"$\phi R_n=" + kN(g('u_cb')['V'] / g('u_cb')['u_cb']) + "$", g('u_cb')['u_cb']),
paso('Resistencia de la barra', al(r"R_n=\min(1{,}2\,l_c\,a\,F_u^b;\;2{,}4\,d\,a\,F_u^b)",
     r"R_n=\min(1{,}2\cdot" + fm(lc, 1) + r"\cdot" + fm(A_B, 2) + r"\cdot 570;\;2{,}4\cdot 12\cdot" + fm(A_B, 2) + r"\cdot 570)",
     r"\phi R_n=\boxed{" + kN(g('u_cb')['V'] / g('u_cb')['u_cb']) + "}", r"DCR=" + fm(g('u_cb')['u_cb'], 2)), 'AISC 360-22 J3.11; Supuesto S-040'),
chequeo('Flexión de la chapa', lcn(g('u_fp')), r"$M=" + fm(g('u_fp')['M_p'] / 1e6, 3) + r"\,\mathrm{kN\,m}$", r"$\phi M_n=" + fm(0.9 * FY_P * Z_n / 1e6, 3) + r"\,\mathrm{kN\,m}$", g('u_fp')['u_fp']),
paso('Momento en la línea del bulón', al(r"M=H\,(h^p-y_b)", r"M=" + fm(g('u_fp')['H'] / 1e3, 2) + r"\cdot(36-18)", r"M=\boxed{" + fm(g('u_fp')['M_p'] / 1e6, 3) + r"\,\mathrm{kN\,m}}"),
     'C-3', 'Contacto en el borde superior; la sección del agujero es la más débil.'),
paso('Resistencia a flexión, sección neta', al(r"\phi M_n=0{,}90\,F_y^p\,\frac{(L^p-d_h)\,(t^p)^2}{4}", r"\phi M_n=0{,}90\cdot 235\cdot\frac{(200-14)\cdot " + fm(T_P, 1) + r"^2}{4}",
     r"\phi M_n=\boxed{" + fm(0.9 * FY_P * Z_n / 1e6, 3) + r"\,\mathrm{kN\,m}}", r"DCR=" + fm(g('u_fp')['u_fp'], 2)),
     'AISC 360-22 F11, ec. F11-1 ($Z=1{,}5\\,S$ en rectángulo)'),
chequeo('Corte de la chapa en la base', lcn(g('u_vp')), r"$H=" + kN(g('u_vp')['H']) + "$", r"$\phi R_n=" + kN(0.6 * FY_P * L_P * T_P) + "$", g('u_vp')['u_vp']),
paso('Fluencia por corte', al(r"\phi R_n=1{,}00\cdot 0{,}60\,F_y^p\,L^p t^p", r"\phi R_n=0{,}60\cdot 235\cdot 200\cdot " + fm(T_P, 1), r"\phi R_n=\boxed{" + kN(0.6 * FY_P * L_P * T_P) + "}",
     r"DCR=" + fm(g('u_vp')['u_vp'], 2)), 'AISC 360-22 J4.2, ec. J4-3'),
chequeo('Filete chapa--ala', lcn(g('u_w')), r"$f_w=" + fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}$", r"$\phi r_n=" + fm(rw, 0) + r"\,\mathrm{N/mm}$", g('u_w')['u_w']),
paso('Cateto y tramos', al(r"w=6\ge 5\,\mathrm{mm}\ \ (\text{espesor menor }11\,\mathrm{mm})", r"L_{tramo}=70\ge\max(4w;\,38)=38\,\mathrm{mm}"),
     'AISC 360-22 Tabla J2.4 y J2.2b(e)', 'Filete exterior en 2 tramos de 70, a cada lado del bulón.'),
paso('Fuerza por unidad de largo', al(r"f_w=\frac{\sqrt{H^2+(V_b+F_v)^2+F_z^2}}{L_w}",
     r"f_w=\frac{\sqrt{" + fm(g('u_w')['H'] / 1e3, 2) + "^2+" + fm(g('u_w')['Vv'] / 1e3, 2) + "^2+" + fm(g('u_w')['Fz'] / 1e3, 2) + r"^2}\cdot 10^3}{140}",
     r"f_w=\boxed{" + fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}}"), 'C-2', 'Toda la fuerza en el filete de una chapa.'),
paso('Resistencia del metal de aporte', al(r"\phi r_n=\phi\,0{,}60F_{EXX}\cdot 0{,}707\,w", r"\phi r_n=0{,}75\cdot 0{,}60\cdot 480\cdot 0{,}707\cdot 6",
     r"\phi r_n=\boxed{" + fm(rw, 0) + r"\,\mathrm{N/mm}}", r"DCR=" + fm(g('u_w')['u_w'], 2)), 'AISC 360-22 J2.4, ec. J2-4 ($k_{ds}=1{,}0$), Tabla J2.5'),
paso('Resistencia del metal base', al(r"\phi r_n=0{,}75\cdot 0{,}60\,F_u^p\,w", r"\phi r_n=0{,}75\cdot 0{,}60\cdot 360\cdot 6",
     r"\phi r_n=\boxed{" + fm(PHI * 0.6 * FU_P * W, 0) + r"\,\mathrm{N/mm}}", r"DCR=" + fm(g('u_bm')['u_bm'], 2)), 'AISC 360-22 J4.2, ec. J4-4; Tabla J2.5'),
chequeo('Flexión lateral de la barra', lcn(g('u_bb')), r"$\sigma=" + fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}$", r"$\phi F_y=" + fm(0.9 * FY_B, 0) + r"\,\mathrm{MPa}$", g('u_bb')['u_bb']),
paso('Momentos acotados', al(r"M_c=\frac{H\,s_l}{4}=" + fm(g('u_bb')['M_c'] / 1e6, 2) + r"\,\mathrm{kN\,m}", r"M_a=\frac{4\,H\,s_l}{27}=" + fm(g('u_bb')['M_a'] / 1e6, 2) + r"\,\mathrm{kN\,m}"),
     'C-4', '$M_c$: rueda en el centro del tramo, apoyos simples. $M_a$: rueda a $s_l/3$, extremos empotrados (mayor momento de apoyo, en el agujero).'),
paso('Tensión máxima', al(r"\sigma=\max\Big(\frac{M_c}{a^3/6};\ \frac{M_a}{(a-d_h)\,a^2/6}\Big)",
     r"\sigma=\max\Big(\frac{" + fm(g('u_bb')['M_c'], 0) + "}{" + fm(S_g, 0) + r"};\ \frac{" + fm(g('u_bb')['M_a'], 0) + "}{" + fm(S_n, 0) + r"}\Big)",
     r"\sigma=\boxed{" + fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}}", r"DCR=\frac{\sigma}{0{,}90\,F_y^b}=" + fm(g('u_bb')['u_bb'], 2)),
     'AISC 360-22 F11 (límite elástico, lado seguro); Shigley Tabla A-20'),
r"""
""" + SEC + r"""\section{Supuestos}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule ID & Dato & Valor & Estado\\\midrule
S-SB01 & Agujeros Ø14 en la barra SAE 1045, los hace un Tercero & 24 por carro & a verificar\\
S-040 & $F_u$ de la barra SAE 1045, sin certificado & 570\,MPa & a verificar\\
S-031 & Altura de la pestaña de la rueda & 15\,mm & a verificar\\\bottomrule
\end{tabularx}\end{center}
"""]

fc.CAB = fc.CAB + "\\usepackage{shigley-tikz}\n"
vals = dict(titulo='Sujeción de la barra del carro al HEB', subtitulo='Scrapper · tope-grapa: chapas ½″ y bulón M12 10.9 pretensado (variante 1A)',
            titulo_corto='Sujeción barra del carro', rev='0', fecha='14 de diciembre de 2026',
            clave='')
rc, err, ovf = documento(HERE, 'memoria-sujecion-barra-carro', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
