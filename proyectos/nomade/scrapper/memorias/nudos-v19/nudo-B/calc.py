"""calc.py — Memoria del nudo superior tipo B (V19), Rev. 0.

Lee resultados.json (verif_B.py) y arma memoria.tex con el preámbulo y la
portada de plantillas/plantilla_memoria.tex (Rev. 1). Toda la aritmética que
aparece en la memoria se hace acá o en verif_B.py.

Uso:  python3 verif_B.py && python3 calc.py   (después pdflatex memoria.tex ×2)
"""
import json, math, re, subprocess
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[5]
PLANT = REPO / 'plantillas' / 'plantilla_memoria.tex'
D = json.load(open(HERE / 'resultados.json'))
R, K = D['results'], D['const']


def fm(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "\u2009").replace(".", "{,}")
    return s.replace("\u2009", "\\,")


def pct(u):
    v = fm(u * 100, 0)
    if u > 1: return f"\\usobad{{{v}}}"
    if u > 0.9: return f"\\usowarn{{{v}}}"
    return f"{v}\\,\\%"


def est(u): return "\\cumple" if u <= 1 else "\\nocumple"


POS = {'CENTRADO': 'CEN', 'DERECHA-CENTRO': 'DEC', 'DERECHA': 'DER', 'IZQUIERDA-CENTRO': 'IZC',
       'IZQUIERDA': 'IZQ', 'RUEDA DER - CENTRO IZQUIERDO': 'RCI', 'RUEDA IZQ - CENTRO DERECHO': 'RCD'}


def st(r):
    p, cp = r['pos'].rsplit('_', 1)
    return f"\\text{{{POS[p]}{cp.replace('.', ',')}, LC~{r['lc']}, {r['nudo']}}}"


NU = dict(I=1.5, II=1.33, III=1.2); SA = dict(I=160, II=180, III=200)
SWT = dict(I=113, II=127, III=141); SWC = dict(I=130, II=145, III=163)

# ------------------------------------------------------------ verificaciones (orden de la memoria)
V = [  # clave, descripción, norma
    ('W_G8_iso', 'Cordón cartela G8–ala del riel (filete $h=4{,}5$\\supu{S-B1})', 'ISO 5049-1 §6.1, tabla 10'),
    ('W_G8_cir', 'Ídem, LRFD', 'CIRSOC 301 J.2.4'),
    ('G8_metal', 'Cartela G8, sección contra el ala', 'CIRSOC 301 J.4.1, J.4.2'),
    ('G8_whit_C', 'Cartela G8, Whitmore a compresión', 'CIRSOC 301 J.4.4, E.3'),
    ('G8_whit_T', 'Cartela G8, Whitmore a tracción', 'CIRSOC 301 J.4.1'),
    ('G8_bloque', 'Cartela G8, bloque de corte', 'CIRSOC 301 J.4.3'),
    ('J102_G8', 'Alma del riel bajo G8, fluencia local', 'CIRSOC 301 J.10.2'),
    ('J103_G8', 'Alma del riel bajo G8, pandeo localizado', 'CIRSOC 301 J.10.3'),
    ('J102_conj', 'Alma del riel bajo G8 + columna + G8', 'CIRSOC 301 J.10.2'),
    ('T_col_949', 'Columna 50×50 sobre el ala: plastificación del alma', 'CIRSOC 302 exp. 9.4.49'),
    ('T_col_950', 'Columna 50×50 sobre el ala: desigual distribución', 'CIRSOC 302 exp. 9.4.50'),
    ('J101_col', 'Ala del riel bajo la columna (tracción)', 'CIRSOC 301 J.10.1'),
    ('J102_rueda', 'Alma del riel bajo la rueda del carro, fluencia', 'CIRSOC 301 J.10.2'),
    ('J103_rueda', 'Alma del riel bajo la rueda, pandeo localizado', 'CIRSOC 301 J.10.3'),
    ('J105_par', 'Alma: rueda arriba y columna abajo', 'CIRSOC 301 J.10.5'),
    ('L500_corte', 'Chapa R-ALA L500 en el contorno de la transversal', 'CIRSOC 301 J.4.2'),
    ('RAL', 'Rigidizador R-AL detrás de la transversal', 'CIRSOC 301 J.4.4'),
    ('W_RAL_iso', 'Cordón R-AL–alma (filete $h=4{,}5$\\supu{S-B1})', 'ISO 5049-1 §6.1, tabla 10'),
    ('W_RAL_cir', 'Ídem, LRFD', 'CIRSOC 301 J.2.4'),
    ('G5_822', 'Cara lateral de la transversal bajo G5', 'CIRSOC 302 8.2.2'),
    ('G5_whit', 'Cartela G5, Whitmore (cruz de techo)', 'CIRSOC 301 J.4.1, J.4.4'),
    ('G4_822', 'Cara inferior de la transversal bajo G4', 'CIRSOC 302 8.2.2'),
    ('G4_J101', 'Ala del riel bajo G4 (tracción)', 'CIRSOC 301 J.10.1'),
    ('G4_whit', 'Cartela G4, Whitmore (cruz vertical)', 'CIRSOC 301 J.4.1, J.4.4'),
]
umax = max(R[k]['u'] for k, _, _ in V)
nofail = [k for k, _, _ in V if R[k]['u'] > 1]

# ------------------------------------------------------------ ejemplo: cordón G8
w = R['W_G8_cir']; cs = w['caso']; nu = NU[cs]
a_w = K['a_w']; L8 = 186.33; A8 = 2 * a_w * L8; S8 = 2 * a_w * L8**2 / 6
sig_n = -w['Fv'] * 1000 / A8; sig_m = abs(w['Mw']) * 1e6 / S8; sig_u = abs(w['Mu']) * 1e6 / (6.35 * a_w * L8)
tau_u = abs(w['Fu']) * 1000 / A8
sigma = w['sig']; tau = w['tau']
sb = SA[cs] / (SWT[cs] if sigma >= 0 else SWC[cs]) * sigma / nu
wcp = math.sqrt(sb**2 + 2 * (tau / nu)**2)
h_req = 4.5 * R['W_G8_cir']['u']
u6_cir = R['W_G8_cir']['u'] * 4.5 / 6; u5_cir = R['W_G8_cir']['u'] * 4.5 / 5

# ------------------------------------------------------------ fatiga (Rev. 7, V19)
FAT = [  # detalle, caso ISO tabla 18, U_C (todo clase C), U adoptado Rev. 7 (barrida B / entrada C)
    ('Riel HEB en el extremo de G8 (recalculado, ver texto)', '442 K4', 0.79, 0.85),
    ('Riel HEB en el extremo de R-ALA L500', '441 K4', 0.99, 0.76),
    ('Cartela G8 en el extremo de la Pratt', '442 K4', 0.95, 0.63),
    ('Pratt 80×80 ranurada sobre G8', '443 K4', 0.85, 0.57),
    ('Riel HEB bajo la columna 50×50', '347 K3', 0.65, 0.51),
    ('Columna 50×50 contra el riel', '348 K3', 0.71, 0.51),
    ('Cartela G4 en el extremo de la cruz vertical', '442 K4', 0.65, 0.50),
    ('Cruz vertical ranurada sobre G4', '443 K4', 0.59, 0.45),
    ('Riel HEB en el rigidizador R-AL', '333 K3', 0.59, 0.44),
    ('Cartela G5 en el extremo de la cruz de techo', '442 K4', 0.52, 0.40),
    ('Transversal 80×80 en G5 y G4', '442 K4', 0.46, 0.34),
    ('Columna 50×50 en G8 y G4', '442 K4', 0.39, 0.26),
    ('Transversal 80×80 contra R-ALA L500', '348 K3', 0.31, 0.23),
]

# ------------------------------------------------------------ supuestos e interpretaciones
SUP = [
    ('S-B1', 'Filete de la cartela G8 contra el ala del riel y del rigidizador R-AL', '$h=4{,}5\\mm$',
     'No está en el STEP ni en el plano; la Rev.~7 lo deja ``a confirmar\'\'. Se toma el menor del criterio del 01/12/2026',
     'Con 4,5 mm el cordón G8 no verifica por CIRSOC (107\\,\\%); con 5 mm sí', 'a verificar'),
    ('S-B2', 'Resistencia a tracción de las chapas F-24', '$F_u=370\\MPa$',
     'Valor de la plantilla del departamento (\\texttt{calc.py}); la tabla de IRAM-IAS U 500-503 no se leyó en esta sesión',
     'Solo el bloque de corte de G8 (36\\,\\%)', 'a verificar'),
    ('S-B3', 'Solapes de los tubos ranurados y anchos de Whitmore de G5 y G4', 'Pratt 80; techo 64 (111); vertical 33 (88) mm',
     'Relevados en el STEP del 01/12 (fatiga Rev.~7, tabla de cartelas); el STEP vigente es el del 7 dic', 'Whitmore de G8, G5 y G4', 'a verificar'),
    ('S-12', 'Electrodo E70', '$F_{EXX}=480\\MPa$', 'Nudos soldados Rev.~6', 'Todos los cordones', 'a verificar'),
]
INT = [
    ('I-B1', 'Las expresiones de la tabla 9.4.14 del CIRSOC 302 dan directamente la resistencia de diseño $P_{dn}=\\phi P_{nn}$ (el encabezado de la tabla lo dice así y las fórmulas no traen otro $\\phi$).'),
    ('I-B2', 'Compresión de las cartelas por Whitmore: $K=1{,}2$ y largo libre medido sobre el eje del tubo (77 mm en G8; el solape en G5 y G4). Es del lado seguro; la norma no fija $K$ ni el largo para una cartela.'),
    ('I-B3', 'Toda la fuerza de la Pratt pasa por el cordón G8–ala; no se cuenta el cordón vertical de G8 contra la columna. Es del lado seguro.'),
    ('I-B4', 'Rueda del carro sobre el ala superior con largo de apoyo $N=0$ (no se reparte a través del riel de 2¼″). Es del lado seguro.'),
    ('I-B5', 'La tabla 9.4.14 solo da resistencia axil para cordón doble Te: los momentos de la columna 50×50 se verifican en su cordón (Rev.~6), no en el ala.'),
]

# ------------------------------------------------------------ cuerpo
def rowV(k, d, n):
    r = R[k]
    return f"{d} & {n} & {st(r)} & {pct(r['u'])} & {est(r['u'])}\\\\"


tabla_res = "\n".join(rowV(*v) for v in V)
fat_rows = "\n".join(f"{a} & {b} & {pct(c)} & {pct(e)}\\\\" for a, b, c, e in FAT)
sup_rows = "\n".join(f"{i} & {d} & {v} & {f} & {im} & {e}\\\\" for i, d, v, f, im, e in SUP)
int_rows = "\n".join(f"\\item \\textbf{{{i}.}} {t} Estado: \\conf." for i, t in INT)
lista_sup = "; ".join(f"{i} {d[0].lower() + d[1:]}" for i, d, *_ in SUP) + "."

g = R['G8_whit_C']; tw = R['G8_whit_T']; bs = R['G8_bloque']
tc = R['T_col_950']; jr = R['J102_rueda']; l5 = R['L500_corte']; g5 = R['G5_822']; ra = R['RAL']

BODY = rf"""
\section{{Objeto, alcance y revisiones}}
Esta memoria verifica a resistencia el \textbf{{nudo superior tipo (B)}} del puente recuperador con las cargas V19, y resume su fatiga. Es el nudo donde la columna 50×50, las dos diagonales Pratt 80×80, la transversal superior 80×80 (TS) y las cruces de techo y verticales 50×50 llegan al riel HEB~120, que es continuo. Hay 16 nudos B: líneas $\pm750$, a $\pm2113$, $\pm4163$, $\pm6213$ y $\pm8263\mm$ del centro (inventario de nudos, tipo B).

Se verifican el metal base de cada pieza que recibe fuerza (alma y ala del riel, pared de la transversal, cartelas, rigidizador y chapa de cierre) y los cordones que no cubren las memorias anteriores (cartela G8 contra el ala y rigidizador R-AL). Los cordones de extremo de cada barra ya están verificados con V19 en la memoria de nudos soldados Rev.~6 (sección~\ref{{sec:rev6}}).

\textbf{{Fuera del alcance:}} el saliente 50×50 del apoyo de la cinta, que no está en el STEP (hilo de la unión cinta–puente); la rueda del carro y el riel de 2¼″ (hilo de traslación); la fatiga completa, que se toma de la memoria de fatiga Rev.~7 salvo el riel en el extremo de G8, recalculado (sección~\ref{{sec:fat}}).

\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}llX@{{}}}}\toprule Rev. & Fecha & Cambios\\\midrule
0 & 9 de diciembre de 2026 & Primera emisión. Reemplaza, para este nudo, la sección de pared y cartelas (CIDECT~3) de la memoria de nudos soldados Rev.~6 y el modelo IDEA ``Nudo~2'' de la Rev.~3 (cargas anteriores).\\\bottomrule\end{{tabularx}}\end{{table}}

\section{{Normas y documentos de referencia}}
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}lXl@{{}}}}\toprule Documento & Uso en esta memoria & Leído\\\midrule
ISO 5049-1:1994 & Rige. §6.1 y tablas 6 y 10: cordones; §7: fatiga (vía Rev.~7) & sí\\
CIRSOC 301-2018 & Lado a lado (LRFD): J.2.4 y tabla J.2.5 (filetes); J.4.1 a J.4.4 (chapas); J.10.1 a J.10.3 y J.10.5 (ala y alma del riel); E.3 (pandeo) & sí\\
CIRSOC 302-2005 & Pared de tubos (decisión del responsable, 9 dic 2026): 8.2.2 (chapa longitudinal sobre tubo rectangular); 9.4.4, tablas 9.4.13 y 9.4.14 (barra de alma sobre cordón doble Te) & sí\\
Nudos soldados Rev.~6 & Cordones de extremo de barra con V19 (cita) & sí\\
Fatiga de uniones soldadas Rev.~7 & Fatiga de cada detalle con V19 (cita) & sí\\\bottomrule\end{{tabularx}}\end{{table}}
CIDECT 3 ya no se usa (D-29). Shigley cap.~9 (control de cordones) no se leyó en esta sesión: no se aplica acá; queda en la Rev.~6.

\subsection*{{Interpretaciones}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=2pt]
{int_rows}
\end{{itemize}}

\section{{Datos de entrada}}
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}lXl@{{}}}}\toprule Dato & Valor & Fuente\\\midrule
Riel HEB 120 & $h=b=120$, $t_w=6{{,}}5$, $t_f=11$, $r=12$, $d_w=74$, $k=t_f+r=23\mm$ & STEP 10.03 (7 dic)\\
Cartelas G8, G4, G5; R-AL; R-ALA L500 & ¼″ ($6{{,}}35\mm$); G8 $186{{,}}3\times144{{,}}5$; G4 $90{{,}}8\times98{{,}}9$; G5 $90\times150$; R-AL $54{{,}}8\times94$; L500 $94\times500\mm$ & STEP\\
Columna; Pratt; transversal; cruces & 50×50×4,8; 80×80×6,35; 80×80×6,35; 50×50×4,8 & STEP\\
Eje de la Pratt & $43{{,}}6^\circ$ con el riel; corta el plano inferior del ala a $63\mm$ del nudo y pasa por el eje del riel & STEP\\
Solapes y Whitmore & Pratt sobre G8: 80; cruz de techo sobre G5: 64 (111); cruz vertical sobre G4: 33 (88) mm\supu{{S-B3}} & Rev.~7\\
Acero de riel y chapas (F-24) & $F_y=235\MPa$, $F_u=370\MPa$\supu{{S-B2}}, $E=200\,000\MPa$ & IRAM-IAS U 500-503\\
Electrodo & E70, $F_{{EXX}}=480\MPa$\supu{{S-12}} & Rev.~6\\
Filetes G8–ala y R-AL & $h=4{{,}}5\mm$, $a=0{{,}}707h={fm(a_w,2)}\mm$\supu{{S-B1}} & a confirmar\\\bottomrule\end{{tabularx}}\end{{table}}

\section{{Geometría del nudo}}
Medida en el STEP (vistas de la figura~\ref{{fig:geo}}; cotas en mm desde bordes de pieza). La Pratt no toca el riel: va ranurada sobre la cartela G8, que cuelga del ala inferior \emph{{en el plano del alma}}, pegada a la columna. Las dos G8 y la columna forman bajo el ala una placa de $186+50+186=422\mm$. La transversal TS llega entre las alas, contra la chapa de cierre R-ALA L500 (de punta a punta de ala); detrás de su eje, el rigidizador R-AL une la chapa con el alma. G5 (horizontal, a media altura de la TS) recibe las cruces de techo; G4 (vertical, bajo la TS y el ala) recibe la cruz vertical.

\begin{{figure}}[H]\centering
\begin{{tikzpicture}}[x=0.017cm,y=0.017cm,font=\scriptsize]
% riel HEB (alzado, plano del alma) y riel 2¼"
\fill[acero!25] (-420,-60) rectangle (420,60); \draw[acero,thick] (-420,-60) -- (420,-60) (-420,60) -- (420,60);
\draw[acero] (-420,-49) -- (420,-49) (-420,49) -- (420,49);
\fill[acero!45] (-420,60) rectangle (420,117); \node at (330,88) {{riel 2¼″}};
\node at (330,0) {{HEB 120}};
% columna
\fill[acero!30] (-25,-60) rectangle (25,-400); \draw[acero,thick] (-25,-60) -- (-25,-400) (25,-60) -- (25,-400);
\node[rotate=90] at (0,-330) {{columna 50×50}};
% G8 (dos)
\filldraw[fill=nueva!25,draw=nueva,thick] (25,-60) rectangle (211.3,-204.5);
\filldraw[fill=nueva!25,draw=nueva,thick] (-25,-60) rectangle (-211.3,-204.5);
\node[nueva] at (150,-110) {{G8}}; \node[nueva] at (-150,-110) {{G8}};
% Pratt (eje y contorno) a 43,6°: extremo del tubo a 164 mm del nudo sobre el eje (STEP)
\draw[dash dot,thin] (0,0) -- (-500,-476); \draw[dash dot,thin] (0,0) -- (500,-476);
\foreach \s in {{1,-1}} {{
  \draw[acero,thick] ({{\s*(118.7+27.6)}},{{-113+29.0}}) -- ({{\s*(118.7+27.6)}},{{-113+29.0}}) -- ++({{\s*0.724*330}},{{-0.690*330}});
  \draw[acero,thick] ({{\s*(118.7-27.6)}},{{-113-29.0}}) -- ++({{\s*0.724*330}},{{-0.690*330}});
  \draw[acero,thick] ({{\s*(118.7+27.6)}},{{-113+29.0}}) -- ({{\s*(118.7-27.6)}},{{-113-29.0}});
}}
\node[acero] at (-400,-300) {{Pratt 80×80}}; \node[acero] at (400,-300) {{Pratt 80×80}};
% fuerza y cotas
\fill (63,-60) circle (5); \fill (-63,-60) circle (5);
\draw[dim] (25,-235) -- (211.3,-235) node[midway,below] {{186}};
\draw[dim] (-25,-235) -- (25,-235) node[midway,below] {{50}};
\draw[dim] (240,-60) -- (240,-204.5) node[midway,right] {{144}};
\draw[dim] (0,-20) -- (63,-20) node[midway,above] {{63}};
\draw[dim] (63,-140) -- (118.2,-140) node[midway,below] {{$e=55$}};
\draw[thin,densely dotted] (118.2,-60) -- (118.2,-150);
\node[align=left] at (330,-170) {{punto donde el eje\\ de la Pratt corta el ala}};
\draw[->,thin] (285,-150) -- (70,-66);
\end{{tikzpicture}}\\[6pt]
\begin{{tikzpicture}}[x=0.03cm,y=0.03cm,font=\scriptsize]
% corte transversal por el eje de la TS (x hacia adentro del puente)
\fill[acero!25] (-60,-60) rectangle (60,-49); \fill[acero!25] (-60,49) rectangle (60,60); \fill[acero!25] (-3.25,-49) rectangle (3.25,49);
\draw[acero,thick] (-60,-60) rectangle (60,-49) (-60,49) rectangle (60,60) (-3.25,-49) rectangle (3.25,49);
\fill[acero!45] (-28.5,60) rectangle (28.5,117);
\filldraw[fill=nueva!25,draw=nueva] (5,-47) rectangle (60,47); \node[nueva] at (32,30) {{R-AL}};
\filldraw[fill=nueva!40,draw=nueva] (60,-47) rectangle (66.35,47); \node[nueva,anchor=south] (l5) at (95,75) {{R-ALA L500}}; \draw[nueva,->,thin] (l5.south west) -- (64,44);
\draw[acero,thick] (67,-40) rectangle (180,40); \draw[acero] (67,-33.65) -- (180,-33.65) (67,33.65) -- (180,33.65); \node at (125,18) {{TS 80×80}};
\draw[nueva,thick] (66,-3.2) -- (156,-3.2); \node[nueva,anchor=west] at (182,-3) {{G5 (detrás de la TS)}};
\filldraw[fill=nueva!25,draw=nueva] (25,-60) -- (60,-60) -- (60,-40) -- (116,-40) -- (116,-139) -- (25,-139) -- cycle; \node[nueva] at (80,-110) {{G4}};
\fill[acero!30] (-25,-60) rectangle (25,-160); \draw[acero,thick] (-25,-60) -- (-25,-160) (25,-60) -- (25,-160); \node[rotate=90] at (0,-120) {{columna}};
\draw[dim] (-60,72) -- (60,72) node[midway,above] {{120}};
\draw[dim] (190,-40) -- (190,40) node[pos=0.8,right] {{80}};
\draw[dim] (66.35,-150) -- (116,-150) node[midway,below] {{56}};
\end{{tikzpicture}}
\caption{{Nudo B. Arriba: alzado en el plano del alma del riel (escala 1:59 aprox.), con el eje de las Pratt y la excentricidad $e$ entre el punto donde la fuerza llega al ala y el centro del cordón G8–ala. Abajo: corte transversal por el eje de la transversal TS (1:33 aprox.). Geometría del STEP 10.03 del 7 dic 2026.}}\label{{fig:geo}}
\end{{figure}}

\section{{Cargas}}
\subsection{{Origen y combinaciones}}
Fuerzas de extremo de las barras de RISA V19 que llegan a cada nudo B, 14 corridas (7 posiciones del carro × contrapeso 27,5 y 40~kN), combinaciones LC~8 a 68: caso~I ($\nu=1{{,}}5$), II (1,33) y III (1,2). Las combinaciones de RISA ya están multiplicadas por $\nu$ (criterios de uniones Rev.~0, I-1). Se usan así:
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{{CIRSOC 301 / 302}}: la combinación tal cual, como carga mayorada, contra $\phi R_n$.
\item \textbf{{ISO 5049-1}}: la combinación dividida por $\nu$ (carga del caso), contra el admisible del caso.
\end{{itemize}}
\subsection{{Cadena de factores (se aplica $\nu$ una sola vez)}}
Leído en las combinaciones de la corrida CENTRADO\_40: las auxiliares AUX-L1 a L7 suman los casos básicos con factor 1; las combinaciones de diseño aplican $\nu$ una vez, por ejemplo I-1a (LC~8) $=1{{,}}5\,(L_1+L_4+6+7+L_7)$, II-1a1 (LC~18) con 1,33 y III-2a (LC~54) con 1,2. LC~94 a 96 son de servicio, con factor 1.
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}lXX@{{}}}}\toprule Norma & Carga que se usa & Resistencia\\\midrule
ISO 5049-1 & combinación $\div\nu$ (carga del caso, sin factor) & admisible del caso: $\sigma_a=160/180/200\MPa$ (tabla 6, ya incluye la seguridad $\approx R_{{p0,2}}/\nu$); filetes, tabla 10\\
CIRSOC 301 / 302 & combinación tal cual ($\nu$ hace de factor de carga, I-1 aprobada el 07/12) & $\phi R_n$\\
Shigley & no se usa en esta memoria (no leído en la sesión) & --\\\bottomrule\end{{tabularx}}\end{{table}}
Ninguna verificación divide ni multiplica dos veces por $\nu$. La diferencia entre ISO y CIRSOC en un mismo cordón viene de dos cosas: CIRSOC suma $\phi$ al factor de carga $\nu$ (por eso es más exigente, criterios Rev.~0), y las dos normas combinan $\sigma$ y $\tau$ distinto (ISO: $\sqrt{{\bar\sigma^2+2\tau^2}}$ con $\sigma$ escalada por la tabla 10; CIRSOC: suma vectorial contra $0{{,}}6\cdot0{{,}}6F_{{EXX}}$).

\subsection{{Fuerza de cada barra sobre el nudo}}
La acción de una barra sobre el nudo es $+\mathbf E_J$ en su extremo J y $-\mathbf E_I$ en el I, pasada a ejes globales con los ejes locales de RISA (compresión positiva). Control: en los 16 nudos, las 14 corridas y LC 8, 30 y 60, la suma de fuerzas da cero salvo donde está la rueda del carro: ahí falta la carga de la rueda (hasta ${fm(jr['P'])}\kN$ en {st(jr)}), que se toma como carga sobre el ala superior. Las barras redondas de 40 (M508 a M511) son los vínculos de rueda del modelo y se cuentan como rueda.

\subsection{{Camino de cada fuerza}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item Pratt: por la cartela G8 al ala inferior y al alma del riel. La fuerza llega al cordón G8–ala con la excentricidad $e=55\mm$ de la figura~\ref{{fig:geo}} (el momento se calcula con la fuerza y el punto reales en cada estado, no con $e$ fijo).
\item Columna: directo al ala inferior, centrada con el alma.
\item Transversal TS: a la chapa R-ALA L500 y, por el rigidizador R-AL, al alma.
\item Cruces de techo: por G5 a la cara lateral de la TS. Cruz vertical: por G4 a la cara inferior de la TS y al ala.
\end{{itemize}}

\section{{Verificaciones}}
\subsection{{Cordón de la cartela G8 contra el ala del riel (gobierna)}}\label{{sec:g8}}
Dos filetes de $L={fm(L8,1)}\mm$, uno a cada lado de la chapa. Método de línea: área $A=2aL={fm(A8,0)}\mm^2$, módulo en el plano $S=2aL^2/6={fm(S8/1e3,1)}\cdot10^3\mm^3$. El momento sobre el centro del cordón es $\mathbf M_C=\mathbf M_O+(\mathbf O-\mathbf C)\times\mathbf F$, con O el nudo de RISA (eje del riel) y C el centro del cordón (${fm(K['x_G8'],0)}\mm$ a lo largo y $60\mm$ abajo).

Estado más exigente: {st(w)}, Pratt {w['barra']}, caso {cs} ($\nu={fm(nu,2)}$). Fuerzas sobre la cartela: $F_\parallel={fm(w['Fu'])}\kN$ (a lo largo del riel), $F_\perp={fm(w['Fv'])}\kN$ (empuja hacia el ala), $M_C={fm(w['Mw'],2)}\kNm$.
\begin{{gather*}}
\sigma=-\frac{{F_\perp}}{{A}}-\frac{{|M_C|}}{{S}}-\frac{{|M_u|}}{{t\,a\,L}}={fm(sig_n)}-{fm(sig_m)}-{fm(sig_u)}={fm(sigma)}\MPa\ \text{{(compresión)}},\qquad
\tau={fm(tau)}\MPa\\
\textbf{{ISO 5049-1, §6.1:}}\quad \bar\sigma=\frac{{\sigma_a}}{{\sigma_{{w,adm}}}}\,\frac{{\sigma}}{{\nu}}=\frac{{{SA[cs]}}}{{{SWC[cs]}}}\cdot\frac{{{fm(sigma)}}}{{{fm(nu,2)}}}={fm(sb)}\MPa\\
\sigma_{{wcp}}=\sqrt{{\bar\sigma^2+2(\tau/\nu)^2}}={fm(wcp)}\MPa\le\sigma_a={SA[cs]}\MPa\Rightarrow\resultado{{{fm(R['W_G8_iso']['u']*100,0)}\,\%}}\ \cumple\\
\textbf{{CIRSOC 301, J.2.4:}}\quad f=\sqrt{{\sigma^2+\tau^2}}={fm(math.hypot(sigma,tau))}\MPa\\ \phi F_{{nw}}=0{{,}}60\cdot0{{,}}6\cdot480={fm(K['phi_w'])}\MPa\ \Rightarrow\ \resultado{{{fm(R['W_G8_cir']['u']*100,0)}\,\%}}\ \nocumple
\end{{gather*}}
($\sigma_{{w,adm}}$: tabla 10, filete, compresión transversal, Fe 360 caso {cs}; $\sigma_a$: tabla 6.) El momento de la excentricidad duplica la tensión normal.

\textbf{{Lectura.}} Con el filete supuesto de 4,5~mm verifica por ISO 5049-1 (la norma que rige) y no por CIRSOC (107\,\%). El cordón necesario por CIRSOC es $h\ge{fm(h_req,2)}\mm$: con $h=5\mm$ el uso baja a {pct(u5_cir)} y con $h=6\mm$ a {pct(u6_cir)}. Además el cálculo es del lado seguro: no cuenta el cordón vertical de G8 contra la columna (I-B3). \textbf{{Hace falta saber el filete real de G8 contra el ala}} (S-B1).

\textbf{{Metal base de G8 contra el ala.}} La misma fuerza por unidad de largo, sobre la chapa de 6,35: $\sigma={fm(R['G8_metal']['sig'])}$, $\tau={fm(R['G8_metal']['tau'])}\MPa$; $\sqrt{{(\sigma/0{{,}}9F_y)^2+(\tau/0{{,}}9\cdot0{{,}}6F_y)^2}}=\resultado{{{fm(R['G8_metal']['u']*100,0)}\,\%}}$ \cumple. No depende del filete.

\subsection{{Cartela G8: Whitmore y bloque de corte}}
Ancho de Whitmore desde las líneas de soldadura del tubo ranurado ($w=80-6{{,}}35=73{{,}}65\mm$), con $30^\circ$ (criterio aprobado el 9 dic): $b_W=w+2L\tan30^\circ=73{{,}}65+2\cdot80\cdot0{{,}}577={fm(K['bW'])}\mm$.
\begin{{gather*}}
\text{{Tracción (J.4.1):}}\ \phi R_n=0{{,}}9F_yb_Wt={fm(K['phiT_W'])}\kN;\quad N={fm(tw['N'])}\kN\ ({st(tw)})\Rightarrow\resultado{{{pct(tw['u'])}}}\\
\text{{Compresión (J.4.4 y E.3):}}\ \lambda_c=\frac{{KL}}{{r\pi}}\sqrt{{F_y/E}}=\frac{{1{{,}}2\cdot77}}{{1{{,}}833\,\pi}}\sqrt{{235/200\,000}}={fm(K['lam'],3)},\ \\ F_{{cr}}=0{{,}}658^{{\lambda_c^2}}F_y={fm(K['Fcr'])}\MPa, \phi_cP_n=0{{,}}85F_{{cr}}b_Wt={fm(K['phiC_W'])}\kN;\quad N={fm(g['N'])}\kN\ ({st(g)})\Rightarrow\resultado{{{pct(g['u'])}}}\\
\text{{Bloque de corte (J.4.3):}}\ A_{{gv}}=2\cdot80\cdot6{{,}}35,\ A_{{nt}}=73{{,}}65\cdot6{{,}}35\\ \phi R_n=0{{,}}75\min(0{{,}}6F_uA_{{nv}},0{{,}}6F_yA_{{gv}})+F_uA_{{nt}}={fm(K['phi_BS'])}\kN\Rightarrow\resultado{{{pct(bs['u'])}}}
\end{{gather*}}

\subsection{{Ala y alma del riel bajo las cargas concentradas}}
Las cargas están a más de $d=120\mm$ del extremo del riel (es continuo). G8 tiene 6,35~mm de ancho sobre el ala, menos que $0{{,}}15b_f=18\mm$: no corresponde la flexión local del ala (J.10.1); sí bajo la columna y bajo G4.
\begin{{gather*}}
\text{{J.10.2:}}\ R_n=(5k+N)F_{{yw}}t_w:\ \ N=50\ (\text{{columna}})\to{fm(K['wy_col'])}\kN;\ \ N=186\ (\text{{G8}})\to{fm(K['wy_G8'])}\kN;\\ N=422\to{fm(K['wy_conj'])}\kN;\ \ N=0\ (\text{{rueda}})\to{fm(K['wy_0'])}\kN\\
\text{{J.10.3:}}\ \phi R_n=0{{,}}75\cdot0{{,}}08\,t_w^2\left[1+3\frac{{N}}{{d}}\left(\frac{{t_w}}{{t_f}}\right)^{{1,5}}\right]\sqrt{{\frac{{EF_{{yw}}t_f}}{{t_w}}}}:\\ {fm(K['wc_col'])}\ (N=50);\ {fm(K['wc_G8'])}\ (N=186);\ {fm(K['wc_0'])}\kN\ (N=0)\\
\text{{J.10.1:}}\ \phi R_n=0{{,}}9\cdot0{{,}}625\,t_f^2F_{{yf}}={fm(K['phi_flange'])}\kN\\
\text{{J.10.5:}}\ \phi R_n=0{{,}}9\cdot\frac{{2{{,}}4\,t_w^3\sqrt{{EF_{{yw}}}}}}{{h}}={fm(K['phi_webbuck'])}\kN\ (h=d_w=74\mm)
\end{{gather*}}
Máximo: rueda del carro sobre el nudo, ${fm(jr['P'])}\kN$ ({st(jr)}): {pct(jr['u'])} por fluencia del alma. El rigidizador R-AL, a un lado del alma en el eje del nudo, no se cuenta.

\subsection{{Columna 50×50 sobre el ala del riel (CIRSOC 302, tabla 9.4.14)}}
Campo de validez (tabla 9.4.13, nudo T): $H_b/B_b=1$; $d_w/t_w=11{{,}}4\le1{{,}}5\sqrt{{E/F_{{yo}}}}=43{{,}}8$; $d_w=74\le400\mm$; $B_o/t_f=10{{,}}9\le1{{,}}1\sqrt{{E/F_{{yi}}}}=32{{,}}1$; $B_b/t_b=10{{,}}4\le32{{,}}1$. Válido.
\begin{{gather*}}
b_w=\frac{{H_b}}{{\sin\theta}}+5(t_f+r)=5+5\cdot2{{,}}3=16{{,}}5\,\mathrm{{cm}}\le2t_b+10(t_f+r)=23{{,}}96\\
P_{{dn}}=\frac{{F_{{yo}}t_wb_w}}{{\sin\theta}}(10)^{{-1}}=235\cdot0{{,}}65\cdot16{{,}}5\cdot0{{,}}1={fm(K['Pdn_949'])}\kN\ \text{{(9.4.49)}}\\
b_{{eff}}=t_w+2r+7\frac{{F_{{yo}}}}{{F_{{yi}}}}t_f=0{{,}}65+2{{,}}4+7{{,}}7=10{{,}}75\to B_b=5\,\mathrm{{cm}}\\
P_{{dn}}=1{{,}}9F_{{y1}}t_{{b1}}b_{{eff}}(10)^{{-1}}={fm(K['Pdn_950'])}\kN\ \text{{(9.4.50)}}\\
|P_u|={fm(tc['P'])}\kN\ ({st(tc)})\Rightarrow\resultado{{{pct(tc['u'])}}}\ \cumple
\end{{gather*}}

\subsection{{Transversal TS contra la chapa R-ALA L500 y el rigidizador R-AL}}
La TS apoya de punta en la chapa L500, que está entre las puntas de las alas; detrás de su eje está R-AL. Se verifica la chapa al corte en el contorno del tubo con la fuerza por unidad de largo del contorno (axil y los dos momentos), y R-AL tomando todo el axil (del lado seguro).
\begin{{gather*}}
q=\frac{{N}}{{4b}}+\frac{{M_v+M_h}}{{S_w}},\ S_w=b^2+\frac{{b^2}}{{3}}={fm(K['Sw_TS'],0)}\mm^2\\
q={fm(l5['q'])}\,\mathrm{{N/mm}}\ ({st(l5)});\quad \frac{{q/t}}{{0{{,}}9\cdot0{{,}}6F_y}}=\resultado{{{pct(l5['u'])}}}\\
\text{{R-AL (J.4.4, }}K=0{{,}}65\text{{, }}L=54{{,}}8\mm\text{{): }}\phi_cP_n={fm(K['phiC_RAL'])}\kN;\ N={fm(ra['N'])}\kN\Rightarrow\resultado{{{pct(ra['u'])}}}\\
\text{{cordón R-AL–alma: ISO }}{pct(R['W_RAL_iso']['u'])},\ \text{{CIRSOC }}{pct(R['W_RAL_cir']['u'])}
\end{{gather*}}

\subsection{{Cartelas G5 y G4 sobre la transversal (CIRSOC 302, 8.2.2)}}
Chapa longitudinal sobre una cara del tubo 80×80×6,35: $R_n=\dfrac{{F_yt^2}}{{1-t_1/B}}\left[\dfrac{{2N}}{{B}}+4\sqrt{{1-t_1/B}}\right]k_p(10)^{{-1}}$, $\phi=0{{,}}95$; $k_p=1$ con la TS traccionada y $k_p=1-0{{,}}3f/F_y-0{{,}}3(f/F_y)^2$ con la TS comprimida ($f$ con axil y flexión de la TS en cada estado).
\begin{{gather*}}
\text{{G5 (}}N=90\text{{): }}\phi R_n={fm(K['p822_G5'])}\kN\,k_p;\quad P_u={fm(g5['P'])}\kN\ ({st(g5)})\Rightarrow\resultado{{{pct(g5['u'])}}}\\
\text{{G4 (}}N=56\text{{, solo bajo el tubo): }}\phi R_n={fm(K['p822_G4'])}\kN\,k_p;\ \ P_u={fm(R['G4_822']['P'])}\kN\Rightarrow\resultado{{{pct(R['G4_822']['u'])}}}
\end{{gather*}}
G5 también está soldada a la chapa L500 y G4 al ala: no se cuenta (del lado seguro). Whitmore de G5 y G4 con la cruz: {pct(R['G5_whit']['u'])} y {pct(R['G4_whit']['u'])}.

\subsection{{Cordones de extremo de barra (memoria de nudos soldados Rev.~6)}}\label{{sec:rev6}}
Verificados con V19 por ISO 5049-1 y CIRSOC 301 (máximo de las dos) en el nudo superior: saliente 50×50 de la cinta 68\,\%, cruces 50×50 52\,\%, Pratt 80×80 47\,\%, transversal 34\,\%, columna 50×50 25\,\%. Todos \cumple.

\section{{Fatiga}}\label{{sec:fat}}
Se toma de la memoria de fatiga Rev.~7 (ISO 5049-1 §7, V19, geometría del STEP, todos los detalles del nudo B). Se revisó que cada detalle de esa tabla corresponde a una pieza del nudo B en el STEP vigente. Dos criterios de clase:
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{{Todo en clase C (caso de diseño):}} el hilo de fatiga de barras concluyó, con ISO 5049-1 §7.2 leída, que en el puente rige la clase C para cualquier altura de frente hasta 8 m. Esta memoria lo toma como caso de diseño.
\item \textbf{{Rev.~7 (solo referencia):}} barrida del carro en clase B y entrada a la pila en clase C. Esa división no tiene respaldo en la norma.
\end{{itemize}}
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}Xlrr@{{}}}}\toprule Detalle del nudo B & ISO tabla 18 & Clase C (diseño) & Rev.~7 B/C (ref.)\\\midrule
{fat_rows}
\bottomrule\end{{tabularx}}\caption{{Fatiga del nudo B. Primera fila: recálculo propio (\texttt{{fatiga\_G8.py}}); las demás, de la Rev.~7 sin recalcular.}}\end{{table}}
\textbf{{Recálculo del riel en el extremo de G8.}} La Rev.~7 no tiene scripts y su valor (113\,\% en clase C, $\sigma=-78{{,}}3\MPa$, $\kappa=0{{,}}23$) no se pudo reproducir. Se recalculó con el script de fatiga del extremo de G8: sección del riel a $0{{,}}211\m$ del nudo (media columna más G8, STEP), $M=M_z\mp V_yx$ desde la fuerza de extremo de RISA, caso~I (LC~8 a 17) dividido una vez por $\nu_I=1{{,}}5$; ciclo por barra, extremo, nudo y contrapeso entre las 7 posiciones del carro; $\kappa=\sigma_{{min}}/\sigma_{{max}}$. Pie de G8 en el centro del ala: $\sigma_{{max}}=-65{{,}}8\MPa$, $\kappa=0{{,}}37$ (M429, extremo I, N41, contrapeso 40). Clase C, K4, compresión (curvas de la Rev.~7, tabla 21, interpoladas): $\sigma_D\approx83\MPa$, \resultado{{79\,\%}} \cumple. En las puntas del ala, con la flexión lateral: $-68{{,}}6\MPa$, $\kappa=0{{,}}36$, $\sigma_D=82{{,}}2\MPa$: 83\,\%, como cota (el pie de G8 está en el centro del ala).

\textbf{{Lectura.}} Con el recálculo, ningún detalle del nudo B supera el 100\,\% en clase C; la L500 queda en 99\,\% con el valor de la Rev.~7 sin recalcular. Las otras filas de la tabla se rehacen con script en la Rev.~1 de esta memoria, porque la Rev.~7 no tiene scripts.

\section{{Resumen de resultados}}
\begin{{table}}[H]\centering\scriptsize\begin{{tabularx}}{{\linewidth}}{{@{{}}>{{\raggedright\arraybackslash}}X>{{\raggedright\arraybackslash}}p{{3.1cm}}p{{3.3cm}}rl@{{}}}}\toprule Verificación & Norma & Estado más exigente & Uso & \\\midrule
{tabla_res}
\bottomrule\end{{tabularx}}\caption{{Máximo de cada verificación en los 16 nudos B, 14 corridas y LC 8–68. Posición: CEN centrado, DER derecha, DEC derecha–centro, IZQ, IZC, RCI rueda der.–centro izq., RCD rueda izq.–centro der.; 27,5 o 40 = contrapeso.}}\end{{table}}
\textbf{{Recomendación.}} Confirmar el filete de las cartelas G8 contra el ala del riel. Si es de 5~mm o más, el nudo B verifica entero a resistencia. Si es de 4,5~mm, verifica por ISO 5049-1 (97\,\%, la que rige) pero no por CIRSOC (107\,\%): conviene recargar el cordón a 6~mm en los 32 lados de G8 sobre el riel. En fatiga, el riel en el extremo de G8 recalculado da 79\,\% en clase C; el resto de los detalles se recalcula con script.

\section{{Registro de supuestos}}\label{{sec:sup}}
\begin{{table}}[H]\centering\scriptsize\begin{{tabularx}}{{\linewidth}}{{@{{}}l>{{\raggedright\arraybackslash}}p{{2.6cm}}>{{\raggedright\arraybackslash}}p{{2.2cm}}X>{{\raggedright\arraybackslash}}p{{2.6cm}}l@{{}}}}\toprule ID & Dato & Valor & Fuente o justificación & Impacto & Estado\\\midrule
{sup_rows}
\bottomrule\end{{tabularx}}\end{{table}}

\section{{Verificación antes de emitir}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item Datos cotejados con el STEP del 7 dic (riel, chapas, tubos, ángulo y eje de la Pratt) y con el modelo RISA V19.
\item Cláusulas leídas en esta sesión: ISO 5049-1 §6.1 y tablas 6 y 10; CIRSOC 301 J.2.4, tabla J.2.5, J.4.1 a J.4.4, J.10.1 a J.10.3, J.10.5, E.3; CIRSOC 302 8.2.2, 9.4.4, tablas 9.4.13 y 9.4.14 (cotejadas con la imagen de la página).
\item Aritmética por código (\texttt{{verif\_B.py}}, \texttt{{calc.py}}); equilibrio de fuerzas de cada nudo controlado.
\item Orden de magnitud: el cordón G8 lleva una Pratt de unos 100~kN con 55~mm de excentricidad, coherente con un uso cercano a 1 para 4,5~mm de filete.
\item Revisión independiente: \conf.
\end{{itemize}}

\section{{Pendientes}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item Filete real de G8 contra el ala del riel (S-B1).
\item Fatiga de todos los detalles por script, en clase C (la Rev.~7 no tiene scripts).
\item Interpretaciones I-B1 a I-B5.
\item Control con IDEA StatiCa del nudo B con cargas V19 (Excel de cargas de este hilo).
\end{{itemize}}

\section{{Scripts de cálculo}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item \texttt{{cargas\_nudo.py}}: acción de cada barra sobre el nudo y control de equilibrio.
\item \texttt{{verif\_B.py}}: todas las verificaciones en los 16 nudos, 14 corridas y LC 8–68; escribe \texttt{{resultados.json}}.
\item \texttt{{fatiga\_G8.py}}: ciclo de fatiga del riel en el extremo de G8.
\item \texttt{{calc.py}}: arma esta memoria.
\item Datos: \texttt{{../inventario/}} (STEP y modelo RISA) y \texttt{{datos-risa/V19/}}.
\end{{itemize}}
\end{{document}}
"""

# ------------------------------------------------------------ preámbulo y portada de la plantilla
tex = PLANT.read_text(encoding='utf-8')
pre = tex.split('\\tableofcontents')[0]
pre = pre.replace('marca/laurus-logo-sin-bajada.pdf', str(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf'))
VARS = dict(titulo='Nudo superior tipo (B) bajo el riel HEB',
            subtitulo='Puente recuperador Scrapper · cargas RISA V19 · resistencia y fatiga',
            titulo_corto='Nudo superior B (V19)', rev='0', fecha='9 de diciembre de 2026',
            norma_base='ISO 5049-1:1994', normas_compl='CIRSOC 301-2018, CIRSOC 302-2005',
            origen_cargas='RISA V19, 14 corridas, LC 8--68', origen_geometria='STEP 10.03 Scrapper (7 dic 2026)',
            scripts='\\texttt{verif\\_B.py}, \\texttt{calc.py}')
pre = re.sub(r'\\VAR\{(\w+)\}', lambda m: VARS.get(m.group(1), m.group(0)), pre)
def blk(k, rows):
    global pre
    pre = re.sub(rf"(%% BEGIN:{k}\n).*?(%% END:{k})", lambda m: m.group(1) + rows + "\n" + m.group(2), pre, flags=re.S)
blk('FLAG_SUPUESTOS', '\\supuestostrue')
blk('CASOS', 'Nudos & 16 (líneas $\\pm750$, a $\\pm2113$, $\\pm4163$, $\\pm6213$, $\\pm8263\\mm$)\\\\')
port = [('Cordón G8–ala, ISO 5049-1 (rige)', 'W_G8_iso'), ('Cordón G8–ala, CIRSOC 301', 'W_G8_cir'),
        ('Cartela G8 contra el ala (metal base)', 'G8_metal'), ('Pared de la transversal bajo G5', 'G5_822'),
        ('Alma del riel bajo la rueda', 'J102_rueda'), ('Resto de las verificaciones', None)]
rows = []
for d, k in port:
    if k: rows.append(f"{d} & {pct(R[k]['u'])} & {est(R[k]['u'])}\\\\")
    else:
        u = max(R[x]['u'] for x, _, _ in V if x not in [p[1] for p in port])
        rows.append(f"{d} & {pct(u)} & {est(u)}\\\\")
rows.append("Fatiga clase C: riel en el extremo de G8 (recalculado) & 79\\,\\% & \\cumple\\\\")
blk('RESUMEN_PORTADA', "\n".join(rows))
blk('LISTA_SUPUESTOS', lista_sup)
assert '\\VAR{' not in pre.split('\\begin{document}')[1], 'quedan campos sin llenar'
(HERE / 'memoria.tex').write_text(pre + '\\tableofcontents\n\\newpage\n' + BODY, encoding='utf-8')
print('memoria.tex escrita; uso máximo', round(umax, 3), 'no verifican:', nofail)
