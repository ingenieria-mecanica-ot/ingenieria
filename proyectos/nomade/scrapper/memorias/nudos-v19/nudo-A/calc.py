"""calc.py — Memoria del nudo inferior tipo A (V19), Rev. 0.

Lee resultados.json (verif_A.py) y arma memoria.tex con el preámbulo y la
portada de plantillas/plantilla_memoria.tex (Rev. 1). Toda la aritmética que
aparece en la memoria se hace acá o en verif_A.py.

Uso:  python3 verif_A.py && python3 calc.py   (después pdflatex memoria.tex ×2)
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
    ('G8L_cara', 'Cara superior del cordón bajo G8 (reparto del grupo en L, I-B6)', 'CIRSOC 302 8.2.2'),
    ('G8L_cara_mitad', 'Ídem, mitad más cargada de G8', 'CIRSOC 302 8.2.2'),
    ('G8_cara', 'Ídem, toda la componente de la Pratt por la cara (cota)', 'CIRSOC 302 8.2.2'),
    ('G8_conj', 'Cara superior bajo G8 + columna + G8 (fuerza neta)', 'CIRSOC 302 8.2.2'),
    ('W_G8L_iso', 'Cordón de G8 en L (cara + columna), filete $h=6$\\supu{S-B1}', 'ISO 5049-1 §6.1, tabla 10'),
    ('W_G8L_cir', 'Ídem, LRFD', 'CIRSOC 301 J.2.4'),
    ('G8L_metal', 'Cartela G8, metal base en los cordones', 'CIRSOC 301 J.4.1, J.4.2'),
    ('G8L_col', 'Pared de la columna 50×50 bajo G8', 'CIRSOC 302 8.2.2'),
    ('G8_whit_C', 'Cartela G8, Whitmore a compresión', 'CIRSOC 301 J.4.4, E.3'),
    ('G8_whit_T', 'Cartela G8, Whitmore a tracción', 'CIRSOC 301 J.4.1'),
    ('G8_bloque', 'Cartela G8, bloque de corte', 'CIRSOC 301 J.4.3'),
    ('T_col', 'Columna 50×50 sobre la cara superior (nudo T)', 'CIRSOC 302 exp. 9.4.23'),
    ('T_TI', 'Transversal TI 80×80 sobre la cara lateral (nudo T)', 'CIRSOC 302 exp. 9.4.23'),
    ('G5_cara', 'Cara lateral del cordón bajo G5 (cruces de piso)', 'CIRSOC 302 8.2.2'),
    ('G5_whit', 'Cartela G5, Whitmore', 'CIRSOC 301 J.4.1, J.4.4'),
    ('G3_cara', 'Cara superior de la TI bajo G3 (cruz vertical)', 'CIRSOC 302 8.2.2'),
    ('G3_whit', 'Cartela G3, Whitmore', 'CIRSOC 301 J.4.1, J.4.4'),
]
umax = max(R[k]['u'] for k, _, _ in V)
nofail = [k for k, _, _ in V if R[k]['u'] > 1]

g8 = R['G8_cara']; gL = R['G8L_cara']; gh = R['G8L_cara_mitad']; gc = R['G8_conj']
tc = R['T_col']; tt = R['T_TI']; g5 = R['G5_cara']; g3 = R['G3_cara']
lam = 1.2 * 77 / (6.35 / math.sqrt(12) * math.pi) * math.sqrt(235 / 200000); Fcr = 0.658**(lam**2) * 235
# valores de la Rev. 6 (CIDECT, con ν aplicado dos veces) y el mismo estado con ν una vez
rev6 = [('Cartela G8 sobre la cara superior', 94.2, 150), ('Transversal TI sobre la cara lateral (ejemplo 1)', 69.15, 79)]
import sys; sys.path.insert(0, '..')
from texG8 import seccion

SUP = [
    ('S-B1', 'Filetes de la cartela G8 (contra la cara y la columna)', '$h=6\\mm$ de cateto',
     'El responsable (9 dic): a priori era de 6 mm. No está en el STEP ni en el plano', 'Con 4,5 mm el uso sería 42\\,\\%: no gobierna', 'a verificar'),
    ('S-B2', 'Resistencia a tracción de las chapas F-24', '$F_u=370\\MPa$',
     'Valor de la plantilla del departamento; la tabla de IRAM-IAS U 500-503 no se leyó en esta sesión', 'Solo el bloque de corte de G8', 'a verificar'),
    ('S-B3', 'Solapes de los tubos ranurados', 'Pratt 80; cruz de piso 54; cruz vertical 58 mm',
     'Nudos soldados Rev.~6 (STEP del 01/12); el STEP vigente es el del 7 dic', 'Whitmore de G8, G5 y G3', 'a verificar'),
    ('S-12', 'Electrodo E70', '$F_{EXX}=480\\MPa$', 'Nudos soldados Rev.~6', 'Todos los cordones', 'a verificar'),
]
INT = [
    ('I-A1', 'La expresión 9.4.23 del CIRSOC 302 da la resistencia de diseño $P_{dn}$ (como en I-B1), afectada por $C_{mp}=0{,}9$ de la tabla 9.4.12 porque el nudo tiene barras en dos planos (T–T a $90^\\circ$).'),
    ('I-A4', 'Los momentos de la columna y de la TI en el nudo son chicos (columna $\\le0{,}10$, TI $\\le0{,}35\\kNm$, en todos los estados); no se verifican con una tabla de momentos de CIRSOC 302 (no leída). Orden de magnitud: $0{,}35\\kNm/0{,}08\\m=4{,}4\\kN$ equivalentes, menos del 5\\,\\% de $P_{dn}$ de la TI.'),
    ('I-B2', 'Compresión de las cartelas por Whitmore: $K=1{,}2$ y largo libre sobre el eje del tubo (77 mm en G8; el solape en G5 y G3). Del lado seguro.'),
    ('I-B6', 'Cartela G8 soldada en dos bordes (cara y columna): el reparto entre los dos cordones se toma con el método elástico de grupo de soldaduras (chapa rígida). Lo que pasa por la cara se verifica con 8.2.2; lo que pasa a la columna, en la pared de la columna.'),
]

# ------------------------------------------------------------ cuerpo
def rowV(k, d, n):
    r = R[k]
    return f"{d} & {n} & {st(r)} & {pct(r['u'])} & {est(r['u'])}\\\\"


tabla_res = "\n".join(rowV(*v) for v in V)
sup_rows = "\n".join(f"{i} & {d} & {v} & {f} & {im} & {e}\\\\" for i, d, v, f, im, e in SUP)
int_rows = "\n".join(f"\\item \\textbf{{{i}.}} {t} Estado: \\conf." for i, t in INT)
lista_sup = "; ".join(f"{i} {d[0].lower() + d[1:]}" for i, d, *_ in SUP) + "."
rev6_rows = "\n".join(f"{a} & ${fm(b)}$ & ${fm(b/1.5)}$ & {c}\\,\\% & {pct(c/150)}\\\\" for a, b, c in rev6)

BODY = rf"""
\section{{Objeto, alcance y revisiones}}
Esta memoria verifica a resistencia el \textbf{{nudo inferior tipo (A)}} del puente recuperador con las cargas V19. Es el nudo donde la columna 50×50, las dos diagonales Pratt 80×80 (por las cartelas G8), la transversal inferior 80×80 (TI), las cruces de piso 50×50 (por G5) y la cruz vertical (por G3, sobre la TI) llegan al cordón inferior (larguero) 120×120×6,35, que es continuo. Hay 16 nudos A: líneas $\pm750$, a $\pm2113$, $\pm4163$, $\pm6213$ y $\pm8263\mm$ del centro (inventario de nudos, tipo A).

Se verifica la pared de los tubos que reciben fuerza (cara superior y lateral del cordón, cara superior de la TI), las cartelas y el cordón G8–cara. Los cordones de extremo de cada barra ya están verificados con V19 en la memoria de nudos soldados Rev.~6 (sección~\ref{{sec:rev6}}). \textbf{{Fuera del alcance:}} la fatiga (sección~\ref{{sec:fat}}).

\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}llX@{{}}}}\toprule Rev. & Fecha & Cambios\\\midrule
0 & 9 de diciembre de 2026 & Primera emisión. Reemplaza, para este nudo, la sección de pared y cartelas (CIDECT~3) de la memoria de nudos soldados Rev.~6, que aplicaba $\nu$ dos veces (sección~\ref{{sec:nu}}).\\\bottomrule\end{{tabularx}}\end{{table}}

\section{{Normas y documentos de referencia}}
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}lXl@{{}}}}\toprule Documento & Uso en esta memoria & Leído\\\midrule
ISO 5049-1:1994 & Rige. §6.1 y tablas 6 y 10: cordones & sí\\
CIRSOC 301-2018 & Lado a lado (LRFD): J.2.4 y tabla J.2.5 (filetes); J.4.1 a J.4.4 (chapas); E.3 (pandeo) & sí\\
CIRSOC 302-2005 & Pared de tubos (decisión del responsable, 9 dic 2026): 8.2.2 (chapa longitudinal sobre tubo rectangular); exp. 9.4.23 y tablas 9.4.6, 9.4.7 y 9.4.12 (barra de alma sobre cordón rectangular) & sí\\
Nudos soldados Rev.~6 & Cordones de extremo de barra con V19 (cita) & sí\\\bottomrule\end{{tabularx}}\end{{table}}
CIDECT 3 ya no se usa (D-29). Shigley cap.~9 no se leyó en esta sesión: no se aplica acá.

\subsection*{{Interpretaciones}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=2pt]
{int_rows}
\end{{itemize}}

\section{{Datos de entrada}}
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}lXl@{{}}}}\toprule Dato & Valor & Fuente\\\midrule
Cordón (larguero) & 120×120×6,35, $A_0={fm(120**2-107.3**2,0)}\mm^2$ (esquinas vivas) & STEP 10.03 (7 dic)\\
Columna; Pratt; TI; cruces & 50×50×4,8; 80×80×6,35; 80×80×6,35; 50×50×4,8 & STEP\\
Cartelas & ¼″ ($6{{,}}35\mm$); G8 $186{{,}}3\times144{{,}}5$ (cara superior, centrada, contra la columna); G5 $90\times150$ (cara lateral); G3 $90\times98$ (sobre la TI, 55 de apoyo) & STEP\\
Eje de la Pratt & $43{{,}}6^\circ$ con el cordón; corta la cara superior a $63\mm$ del nudo & STEP\\
Acero (F-24) & $F_y=235\MPa$, $F_u=370\MPa$\supu{{S-B2}}, $E=200\,000\MPa$ & IRAM-IAS U 500-503\\
Electrodo & E70, $F_{{EXX}}=480\MPa$\supu{{S-12}} & Rev.~6\\
Filetes de G8 & $h=6\mm$ de cateto, $a={fm(K['a_w'],2)}\mm$\supu{{S-B1}} & el responsable\\\bottomrule\end{{tabularx}}\end{{table}}

\section{{Geometría del nudo}}
Medida en el STEP (figura~\ref{{fig:geo}}). Es el nudo B dado vuelta: la Pratt va ranurada sobre la cartela G8, que está parada sobre la cara superior del cordón, en su eje, pegada a la columna. Las dos G8 y la columna ocupan $186+50+186=422\mm$ de la cara. Los ejes de las Pratt, la columna y el cordón se cortan en el nudo; el eje de la Pratt corta la cara superior a $63\mm$ del nudo. La TI llega de punta a la cara lateral; G5 sale de la cara lateral a media altura; G3 está sobre la TI.

\begin{{figure}}[H]\centering
\begin{{tikzpicture}}[x=0.016cm,y=0.017cm,font=\scriptsize]
\fill[acero!25] (-420,-60) rectangle (420,60); \draw[acero,thick] (-420,-60) -- (420,-60) (-420,60) -- (420,60);
\draw[acero] (-420,-53.65) -- (420,-53.65) (-420,53.65) -- (420,53.65); \node at (330,0) {{cordón 120×120×6,35}};
\fill[acero!30] (-25,60) rectangle (25,400); \draw[acero,thick] (-25,60) -- (-25,400) (25,60) -- (25,400);
\node[rotate=90] at (0,330) {{columna 50×50}};
\filldraw[fill=nueva!25,draw=nueva,thick] (25,60) rectangle (211.3,204.5);
\filldraw[fill=nueva!25,draw=nueva,thick] (-25,60) rectangle (-211.3,204.5);
\node[nueva] at (150,110) {{G8}}; \node[nueva] at (-150,110) {{G8}};
\draw[dash dot,thin] (0,0) -- (-500,476); \draw[dash dot,thin] (0,0) -- (500,476);
\foreach \s in {{1,-1}} {{
  \draw[acero,thick] ({{\s*(118.7+27.6)}},{{113-29.0}}) -- ++({{\s*0.724*330}},{{0.690*330}});
  \draw[acero,thick] ({{\s*(118.7-27.6)}},{{113+29.0}}) -- ++({{\s*0.724*330}},{{0.690*330}});
  \draw[acero,thick] ({{\s*(118.7+27.6)}},{{113-29.0}}) -- ({{\s*(118.7-27.6)}},{{113+29.0}});
}}
\node[acero] at (-400,300) {{Pratt 80×80}}; \node[acero] at (400,300) {{Pratt 80×80}};
\fill (63,60) circle (5); \fill (-63,60) circle (5);
\draw[dim] (25,235) -- (211.3,235) node[midway,above] {{186}};
\draw[dim] (-25,235) -- (25,235) node[midway,above] {{50}};
\draw[dim] (240,60) -- (240,204.5) node[midway,right] {{144}};
\draw[thin,densely dotted] (0,-60) -- (0,-95) (63,60) -- (63,-95); \draw[dim] (0,-85) -- (63,-85) node[midway,below] {{63}};

\end{{tikzpicture}}\\[6pt]
\begin{{tikzpicture}}[x=0.03cm,y=0.03cm,font=\scriptsize]
\fill[acero!25] (-60,-60) rectangle (60,60); \fill[white] (-53.65,-53.65) rectangle (53.65,53.65);
\draw[acero,thick] (-60,-60) rectangle (60,60) (-53.65,-53.65) rectangle (53.65,53.65);
\node at (0,0) {{cordón}};
\fill[acero!30] (-25,60) rectangle (25,150); \draw[acero,thick] (-25,60) -- (-25,150) (25,60) -- (25,150); \node[rotate=90] at (0,110) {{columna}};
\draw[acero,thick] (60,-40) rectangle (190,40); \draw[acero] (60,-33.65) -- (190,-33.65) (60,33.65) -- (190,33.65); \node at (150,0) {{TI 80×80}};
\filldraw[fill=nueva!25,draw=nueva] (65,40) rectangle (155,138); \node[nueva] at (110,95) {{G3}};
\draw[nueva,very thick] (60,-3.2) -- (150,-3.2); \node[nueva,anchor=north] at (105,-45) {{G5 (detrás de la TI)}};
\draw[dim] (-60,-72) -- (60,-72) node[midway,below] {{120}};
\draw[dim] (200,-40) -- (200,40) node[midway,right] {{80}};
\draw[dim] (60,150) -- (155,150) node[midway,above] {{90 (G3)}};
\end{{tikzpicture}}
\caption{{Nudo A. Arriba: alzado en el plano vertical del cordón (escala 1:59 aprox.), con los ejes de las Pratt, que convergen en el nudo, y el punto donde cortan la cara superior. Abajo: corte por el eje de la TI (1:33 aprox., esquemático en la posición de G5 y G3). Geometría del STEP 10.03 del 7 dic 2026.}}\label{{fig:geo}}
\end{{figure}}

\section{{Cargas}}
\subsection{{Origen y cadena de factores (se aplica $\nu$ una sola vez)}}\label{{sec:nu}}
Fuerzas de extremo de las barras de RISA V19 que llegan a cada nudo A, 14 corridas (7 posiciones del carro × contrapeso 27,5 y 40~kN), combinaciones LC~8 a 68: caso~I ($\nu=1{{,}}5$), II (1,33) y III (1,2). Leído en las combinaciones de la corrida CENTRADO\_40: las auxiliares AUX-L1 a L7 llevan factor 1 y las de diseño aplican $\nu$ una vez (I-1a, LC~8 $=1{{,}}5\,(L_1+L_4+6+7+L_7)$).
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}lXX@{{}}}}\toprule Norma & Carga que se usa & Resistencia\\\midrule
ISO 5049-1 & combinación $\div\nu$ & admisible del caso (tablas 6 y 10)\\
CIRSOC 301 / 302 & combinación tal cual (I-1, aprobada el 07/12) & $\phi R_n$ o $P_{{dn}}$\\\bottomrule\end{{tabularx}}\end{{table}}

\textbf{{Error de la Rev.~6.}} La sección de pared de tubos (CIDECT) de la memoria de nudos soldados Rev.~6 dice que ``se comparan con los esfuerzos de RISA multiplicados por $\nu$'' (su §6, interpretaciones) y lo aplica en los ejemplos. Como las combinaciones ya traen $\nu$, ahí quedó aplicado dos veces. Con las barras y estados de sus propios ejemplos:
\begin{{table}}[H]\centering\small\begin{{tabularx}}{{\linewidth}}{{@{{}}Xrrrr@{{}}}}\toprule Ejemplo de la Rev.~6 & Fuerza Rev.~6 (kN) & Con $\nu$ una vez (kN) & $U$ Rev.~6 & $U$ corregido\\\midrule
{rev6_rows}
\bottomrule\end{{tabularx}}\caption{{El uso corregido es el de la Rev.~6 dividido por 1,5 (caso I), con la misma resistencia CIDECT. Solo para mostrar el efecto: esta memoria usa CIRSOC 302.}}\end{{table}}
La fuerza de esta memoria en el mismo estado (N18, M455, IZC27, LC~11) es ${fm(g8['P'])}\kN$, igual a $94{{,}}2/1{{,}}5$. Las demás memorias de uniones V19 (juntas, llaves, empalme, bridas, IDEA y fatiga) se revisaron: usan la combinación tal cual o dividida por $\nu$, sin repetir.

\subsection{{Fuerza de cada barra sobre el nudo}}
Acción de una barra sobre el nudo: $+\mathbf E_J$ en su extremo J y $-\mathbf E_I$ en el I, en ejes globales (compresión positiva). La componente que carga una cara es la normal a esa cara: vertical para G8 y la columna, transversal al puente para la TI y G5. El cordón está casi siempre traccionado en el nudo A: la compresión máxima, con axil y flexión, es de $5{{,}}9\MPa$ (IZQ27, LC~49, N15), así que $k_p$ y $Q_f$ valen 1 en todos los estados que gobiernan.

\section{{Verificaciones}}
{seccion(R, fm, pct, st, 'la cara superior del cordón')}

\subsection{{Pared del cordón bajo la cartela G8}}
Chapa longitudinal sobre la cara superior del tubo 120×120×6,35, CIRSOC 302 8.2.2 ($\phi=0{{,}}95$, $k_p=1$):
\begin{{gather*}}
\phi R_n=0{{,}}95\,\frac{{F_yt^2}}{{1-t_1/B}}\left[\frac{{2N}}{{B}}+4\sqrt{{1-t_1/B}}\right]k_p(10)^{{-1}}\\
N=186{{,}}3\mm:\ \phi R_n={fm(K['p822_G8'])}\kN;\qquad N=93{{,}}2\mm:\ {fm(K['p822_G8h'])}\kN;\qquad N=422{{,}}7\mm:\ {fm(K['p822_conj'])}\kN
\end{{gather*}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=2pt]
\item \textbf{{Con el reparto del grupo en L}} (I-B6): fuerza normal a la cara ${fm(gL['P'])}\kN$ ({st(gL)}) $\Rightarrow$ \resultado{{{pct(gL['u'])}}}. La mitad de G8 más cargada recibe ${fm(gh['P'])}\kN$ contra ${fm(K['p822_G8h'])}\kN$: \resultado{{{pct(gh['u'])}}}.
\item \textbf{{Cota sin la columna}}: toda la componente de la Pratt por la cara, ${fm(g8['P'])}\kN$ $\Rightarrow$ {pct(g8['u'])}, también verifica; estado ${st(g8)}$.
\item \textbf{{Las dos G8 y la columna como una placa de 422~mm:}} fuerza neta ${fm(gc['P'])}\kN$, {pct(gc['u'])}.
\end{{itemize}}

\subsection{{Cartela G8: Whitmore y bloque de corte}}
Mismo ancho y criterio que el nudo B: $b_W={fm(K['bW'])}\mm$, $\lambda_c={fm(lam,3)}$, $F_{{cr}}={fm(Fcr)}\MPa$.
\begin{{gather*}}
\phi R_n^{{tracc}}={fm(K['phiT_W'])}\kN\Rightarrow{pct(R['G8_whit_T']['u'])};\quad \phi_cP_n={fm(K['phiC_W'])}\kN\Rightarrow{pct(R['G8_whit_C']['u'])};\quad \phi R_{{bs}}={fm(K['phi_BS'])}\kN\Rightarrow{pct(R['G8_bloque']['u'])}
\end{{gather*}}

\subsection{{Columna y transversal TI sobre el cordón (CIRSOC 302, exp. 9.4.23)}}
Validez (tabla 9.4.6): columna $\beta=50/120=0{{,}}417\ge0{{,}}25$, TI $\beta=0{{,}}667$; $B/t=18{{,}}9\le35$; $B_b/t_b=10{{,}}4$ y $12{{,}}6\le1{{,}}25\sqrt{{E/F_y}}=36{{,}}5$; $\theta=90^\circ$; $F_y=235\le355$; $F_y/F_u=0{{,}}64\le0{{,}}8$. Válido.
\begin{{gather*}}
P_{{dn}}=\frac{{F_{{yo}}t^2(10)^{{-1}}}}{{(1-\beta)\sin\theta}}\left[\frac{{2H_b/B}}{{\sin\theta}}+4(1-\beta)^{{0,5}}\right]Q_f,\quad Q_f=1\ (\text{{cordón traccionado}})\\
\text{{columna: }}C_{{mp}}P_{{dn}}=0{{,}}9\cdot{fm(K['p9423_col'])}={fm(tc['Pdn'])}\kN;\ P_u={fm(tc['P'])}\kN\ ({st(tc)})\Rightarrow\resultado{{{pct(tc['u'])}}}\\
\text{{TI: }}C_{{mp}}P_{{dn}}=0{{,}}9\cdot{fm(K['p9423_TI'])}={fm(tt['Pdn'])}\kN;\ P_u={fm(tt['P'])}\kN\ ({st(tt)})\Rightarrow\resultado{{{pct(tt['u'])}}}
\end{{gather*}}
Momentos de las dos barras en el nudo: ver I-A4.

\subsection{{Cartelas G5 (cruces de piso) y G3 (cruz vertical)}}
\begin{{gather*}}
\text{{G5 sobre la cara lateral del cordón (}}N=150\text{{): }}\phi R_n={fm(K['p822_G5'])}\kN;\\ P_u={fm(g5['P'])}\kN\ ({st(g5)})\Rightarrow\resultado{{{pct(g5['u'])}}}\\
\text{{G3 sobre la cara superior de la TI (}}B=80,\ N=55\text{{): }}\phi R_n={fm(K['p822_G3'])}\kN\,k_p;\\ P_u={fm(g3['P'])}\kN\ ({st(g3)})\Rightarrow\resultado{{{pct(g3['u'])}}}
\end{{gather*}}
Whitmore de G5 y G3 con la cruz: {pct(R['G5_whit']['u'])} y {pct(R['G3_whit']['u'])}.

\subsection{{Cordones de extremo de barra (memoria de nudos soldados Rev.~6)}}\label{{sec:rev6}}
Esa parte de la Rev.~6 (cordones, no pared) usa la combinación $\div\nu$ para ISO y tal cual para CIRSOC: está bien. En el nudo inferior: Pratt 49\,\%, cruces 52\,\%, columnas 50×50 26\,\%, transversal 23\,\%. Todos \cumple.

\section{{Fatiga}}\label{{sec:fat}}
No se informa en esta revisión. La memoria de fatiga Rev.~7 no tiene scripts y su valor del detalle G8 del nudo B no se pudo reproducir; la fatiga de todos los detalles de los nudos se rehace con script, en clase C (caso de diseño), y entra en la Rev.~1 de esta memoria.

\section{{Resumen de resultados}}
\begin{{table}}[H]\centering\scriptsize\begin{{tabularx}}{{\linewidth}}{{@{{}}>{{\raggedright\arraybackslash}}X>{{\raggedright\arraybackslash}}p{{3.1cm}}p{{3.3cm}}rl@{{}}}}\toprule Verificación & Norma & Estado más exigente & Uso & \\\midrule
{tabla_res}
\bottomrule\end{{tabularx}}\caption{{Máximo de cada verificación en los 16 nudos A, 14 corridas y LC 8–68. Posición: CEN centrado, DER derecha, DEC derecha–centro, IZQ, IZC, RCI rueda der.–centro izq., RCD rueda izq.–centro der.; 27,5 o 40 = contrapeso.}}\end{{table}}
\textbf{{Recomendación.}} El nudo A verifica entero a resistencia con el filete de G8 de 6~mm de cateto; lo que más se usa es la pared del cordón bajo G8 ({pct(gL['u'])} con el reparto en L; {pct(g8['u'])} como cota). Queda confirmar ese filete en el plano (S-B1).

\section{{Registro de supuestos}}\label{{sec:sup}}
\begin{{table}}[H]\centering\scriptsize\begin{{tabularx}}{{\linewidth}}{{@{{}}l>{{\raggedright\arraybackslash}}p{{2.6cm}}>{{\raggedright\arraybackslash}}p{{2.2cm}}X>{{\raggedright\arraybackslash}}p{{2.6cm}}l@{{}}}}\toprule ID & Dato & Valor & Fuente o justificación & Impacto & Estado\\\midrule
{sup_rows}
\bottomrule\end{{tabularx}}\end{{table}}

\section{{Verificación antes de emitir}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item Datos cotejados con el STEP del 7 dic y con el modelo RISA V19.
\item Cláusulas leídas en esta sesión: ISO 5049-1 §6.1, tablas 6 y 10; CIRSOC 301 J.2.4, J.4.1 a J.4.4, E.3; CIRSOC 302 8.2.2, exp. 9.4.23, tablas 9.4.6, 9.4.7 y 9.4.12.
\item Aritmética por código (\texttt{{verif\_A.py}}, \texttt{{calc.py}}).
\item Orden de magnitud: la componente vertical de la Pratt (unos 60~kN) se reparte entre la cara (unos 40~kN) y la columna (unos 25~kN), contra 66~kN de la cara y 56~kN de la columna.
\item Revisión independiente: \conf.
\end{{itemize}}

\section{{Pendientes}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item Control con IDEA StatiCa (modelos del responsable) con las cargas V19.
\item Filete de G8 en el plano (S-B1). Interpretaciones I-A1, I-A4, I-B2 e I-B6.
\item Fatiga de los detalles del nudo A, por script, en clase C.
\end{{itemize}}

\section{{Scripts de cálculo}}
\begin{{itemize}}[leftmargin=1.3em,itemsep=1pt]
\item \texttt{{cargas\_nudo.py}}: acción de cada barra sobre el nudo y control de equilibrio.
\item \texttt{{verif\_A.py}}: verificaciones en los 16 nudos, 14 corridas y LC 8–68; escribe \texttt{{resultados.json}}.
\item \texttt{{calc.py}}: arma esta memoria.
\end{{itemize}}
\end{{document}}
"""

# ------------------------------------------------------------ preámbulo y portada de la plantilla
tex = PLANT.read_text(encoding='utf-8')
pre = tex.split('\\tableofcontents')[0]
pre = pre.replace('marca/laurus-logo-sin-bajada.pdf', str(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf'))
VARS = dict(titulo='Nudo inferior tipo (A) sobre el cordón',
            subtitulo='Puente recuperador Scrapper · cargas RISA V19 · resistencia',
            titulo_corto='Nudo inferior A (V19)', rev='0', fecha='9 de diciembre de 2026',
            norma_base='ISO 5049-1:1994', normas_compl='CIRSOC 301-2018, CIRSOC 302-2005',
            origen_cargas='RISA V19, 14 corridas, LC 8--68', origen_geometria='STEP 10.03 Scrapper (7 dic 2026)',
            scripts='\\texttt{verif\\_A.py}, \\texttt{calc.py}')
pre = re.sub(r'\\VAR\{(\w+)\}', lambda m: VARS.get(m.group(1), m.group(0)), pre)
def blk(k, rows):
    global pre
    pre = re.sub(rf"(%% BEGIN:{k}\n).*?(%% END:{k})", lambda m: m.group(1) + rows + "\n" + m.group(2), pre, flags=re.S)
blk('FLAG_SUPUESTOS', '\\supuestostrue')
blk('CASOS', 'Nudos & 16 (líneas $\\pm750$, a $\\pm2113$, $\\pm4163$, $\\pm6213$, $\\pm8263\\mm$)\\\\')
port = [('Pared del cordón bajo G8 (reparto en L)', 'G8L_cara'), ('Ídem, toda la Pratt por la cara (cota)', 'G8_cara'),
        ('Cordón G8 en L, ISO 5049-1 (rige)', 'W_G8L_iso'), ('Cordón G8 en L, CIRSOC 301', 'W_G8L_cir'), ('Resto de las verificaciones', None)]
rows = []
for d, k in port:
    if k: rows.append(f"{d} & {pct(R[k]['u'])} & {est(R[k]['u'])}\\\\")
    else:
        u = max(R[x]['u'] for x, _, _ in V if x not in [p[1] for p in port] )
        rows.append(f"{d} & {pct(u)} & {est(u)}\\\\")
blk('RESUMEN_PORTADA', "\n".join(rows))
blk('LISTA_SUPUESTOS', lista_sup)
assert '\\VAR{' not in pre.split('\\begin{document}')[1], 'quedan campos sin llenar'
(HERE / 'memoria.tex').write_text(pre + '\\tableofcontents\n\\newpage\n' + BODY, encoding='utf-8')
print('memoria.tex escrita; uso máximo', round(umax, 3), 'no verifican:', nofail)
