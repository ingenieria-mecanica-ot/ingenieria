"""Arma y compila la memoria de UA-2 (llave superior de columnas ES/HS) en formato C a partir de resultados.json.
Uso: python3 calc.py && python3 memoria.py"""
import json, math, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
sys.path.insert(0, str(AQUI))
from doc import Doc, fm, al, chequeo, tabla, estado  # noqa: E402
import doc as _doc  # noqa: E402


def paso(tit, exp, eq, ref):
    """Orden del formato C: título, qué se calcula, ecuación en bloque, referencia."""
    return _doc.paso(tit, eq, ref, exp)

import calc as K  # noqa: E402

R = json.load(open(AQUI / 'resultados.json'))
G, G35, F, F0, GEO = R['G'], R['G35'], R['fat'], R['fat_sinMy'], R['geo']
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
POSN = {'IZQUIERDA': 'Izquierda', 'IZQUIERDA-CENTRO': 'Izquierda-centro',
        'RUEDA DER - CENTRO IZQUIERDO': 'Rueda der.\\ -- centro izq.', 'CENTRADO': 'Centrado',
        'RUEDA IZQ - CENTRO DERECHO': 'Rueda izq.\\ -- centro der.', 'DERECHA-CENTRO': 'Derecha-centro', 'DERECHA': 'Derecha'}
RET = {'N531': '$z=+750$', 'N530': '$z=-750$'}


def k(x, d=1):          # N → kN
    return fm(x / 1e3, d)


def km(x, d=3):         # N·mm → kN·m
    return fm(x / 1e6, d)


def est(g):
    return (f"{POSN[g['pos']]}, LC~{g['lc']} (caso {g['caso']}, $\\nu={fm(NU[g['caso']], 2)}$), "
            f"reticulado {RET[g['nodo']]}, $s={'+1' if g['s'] > 0 else '-1'}$")


def est_corto(g):
    return f"{POSN[g['pos']]}, LC {g['lc']} ({g['caso']})"


def fs_aisc(g, phi):
    u = g['dcr'] * phi
    return NU[g['caso']] / u if u > 0 else float('inf')


# ======================================================================== resumen
FILAS_E = [  # (clave, título, phi, unidad de demanda/capacidad)
    ('desliz', 'Deslizamiento de los bulones', 1.0, 'kN'),
    ('corte', 'Corte del bulón (por plano)', 0.75, 'kN'),
    ('traccion', 'Tracción del bulón', 0.75, 'kN'),
    ('interaccion', 'Tracción y corte del bulón', 0.75, 'kN'),
    ('aplast', 'Aplastamiento y desgarro en los agujeros', 0.75, 'kN'),
    ('bloque', 'Bloque de corte', 0.75, 'kN'),
    ('flex_ES', 'Chapa ES: flexión frente al tubo', 0.90, '-'),
    ('flex_HS', 'Chapas HS: flexión frente al tubo', 0.90, '-'),
    ('cortey_HS', 'Chapas ES y HS: fluencia por corte', 1.0, 'kN'),
    ('corter_HS', 'Chapas ES y HS: rotura por corte (sección neta)', 0.75, 'kN'),
    ('neta_ES', 'Chapa ES: rotura de la sección neta', 0.75, 'MPa'),
    ('neta_HS', 'Chapas HS: rotura de la sección neta', 0.75, 'MPa'),
    ('filete_ES', 'Filetes de ES a la columna CUP-E', 0.75, 'N/mm'),
    ('filete_HS', 'Filetes de HS a la columna CUP-H', 0.75, 'N/mm'),
    ('base_ES', 'Chapa ES junto al filete (corte)', 0.75, 'N/mm'),
    ('base_HS', 'Chapa HS junto al filete (corte)', 0.75, 'N/mm'),
]
FILAS_ISO = [('iso_desliz', 'ISO: deslizamiento (§6.3.1, §6.3.2)'), ('iso_trac', 'ISO: tracción adicional del bulón (§6.3.2)'),
             ('iso_chapa_ES', 'ISO: chapa ES, tensión ×ν contra $F_y$'), ('iso_chapa_HS', 'ISO: chapas HS, tensión ×ν contra $F_y$')]
SEP = dict(s_min=8 / 3 * K.D, clear=K.D, e_min=26.0, e_max_HS=min(12 * K.HS['t'], 150), e_max_ES=min(12 * K.ES['t'], 150),
           s_max=min(24 * K.HS['t'], 300.0))
DCR_SEP = GEO['s_grupos'] / SEP['s_max']
FILAS_F = [('pie_HS', 'Chapas HS en el pie del filete (t.18 n.º 451, K4)'), ('pie_ES', 'Chapa ES en el pie del filete (t.18 n.º 451, K4)'),
           ('base_HS', 'Chapas HS perforadas, sección neta (t.18 W12)'), ('base_ES', 'Chapa ES perforada, sección neta (t.18 W12)'),
           ('sperp_ES', 'Filetes de ES, $\\sigma_\\perp$ (451, K4)'), ('sperp_HS', 'Filetes de HS, $\\sigma_\\perp$ (451, K4)'),
           ('tpar_ES', 'Filetes de ES, $\\tau_\\parallel$ (t.24)'), ('tpar_HS', 'Filetes de HS, $\\tau_\\parallel$ (t.24)')]

todas = [(t, G[c]['dcr']) for c, t, *_ in FILAS_E] + [('Separación longitudinal entre bulones (J3.6a)', DCR_SEP)] + \
        [(f'Fatiga: {t}', F[c]['dcr']) for c, t in FILAS_F]
gob = max(todas, key=lambda x: x[1])[0]

SUPS = ('S-UA2-1 (filetes), S-UA2-2 (contorno y agujeros sin plano de fabricación), S-PN2 (contrapeso 40 kN en una '
        'posición), S-U08 (Método de Análisis Directo en RISA), S-B01 (factor de par del lote: precarga real); '
        'Interpretaciones I-ESHS1 a I-ESHS4 pendientes de aprobación.')

d = Doc('Llave superior de las columnas (ES / HS)', 'Puente recuperador Scrapper (Nómade) · unión central · UA-2',
        'Llave superior ES/HS (UA-2)', rev='0', fecha='15 de diciembre de 2026')
d.pre = d.pre.replace(r'\begin{document}', '') + '\\usepackage{shigley-tikz}\n'
port = [(r'Separación longitudinal entre bulones (AISC J3.6a)', DCR_SEP, gob.startswith('Separación'))]
port += [(f'Fatiga ISO: {t}', F[c]['dcr'], f'Fatiga: {t}' == gob) for c, t in FILAS_F[:4]]
port += [(t, G[c]['dcr'], t == gob) for c, t, *_ in FILAS_E if c in ('neta_HS', 'flex_HS', 'filete_ES', 'desliz', 'aplast', 'corte')]
port += [(t, G[c]['dcr'], False) for c, t in FILAS_ISO[:1]]
d.portada(port, 'AISC 360-22 (rige resistencia) · ISO 5049-1:1994 (cargas, control y fatiga)',
          'RISA V19\\_Roz (estática) y V19\\_V2 (fatiga); demanda por I-ESHS1',
          'STEP 10.03 del 7 dic 2026', 'puente/uniones/UA2-llave-ESHS/calc.py', SUPS)

A = d.add

# ======================================================================== 1. objeto
A(r"""\section{Objeto, alcance y revisiones}
Se verifica la llave superior que une las columnas 80$\times$80$\times$6,35 de las dos mitades del puente en la unión central (UA-2). Hay dos llaves iguales, una por reticulado ($z=\pm750$ en el modelo estructural).

\begin{itemize}[nosep]
\item La llave es una horquilla: la chapa ES (½″) sale de la columna de la mitad E y entra entre las dos chapas HS (2 × ¼″) que salen de la columna de la mitad H.
\item Las tres chapas se aprietan con 20 bulones M20 10.9 pretensados (2 columnas × 10 filas), en doble corte.
\item Cada chapa atraviesa su columna por ranuras y se suelda con filetes a la cara de la columna que mira a la junta.
\end{itemize}

\textbf{Alcance.} Bulones (corte, tracción, interacción, deslizamiento), chapas (aplastamiento y desgarro, bloque de corte, flexión, corte, sección neta), filetes chapa--columna (método elástico), separaciones y distancias a borde, y fatiga (ISO 5049-1 §7).

\textbf{Fuera de alcance.} La pared de la columna bajo la chapa pasante (nudo NS-10, memoria propia) y el empalme del riel (UA-4). No hay piezas roscadas: no aplica el barrido de rosca.

\begin{table}[H]\centering\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 15 dic 2026 & Primera emisión.\\\bottomrule\end{tabular}\end{table}
""")

# ======================================================================== 2. normas
A(r"""\section{Normas y criterios de cálculo}
\begin{table}[H]\centering\small\caption{Normas y documentos.}
\begin{tabular}{@{}p{3.6cm}p{6.2cm}p{5.4cm}@{}}\toprule Norma & Cláusulas & Uso\\\midrule
AISC 360-22 & J2.4, J3.3--J3.11a, t.~J3.1M, J3.2, J3.3M, J3.4M; J4.1--J4.3; F11 & Rige la resistencia (LRFD)\\
ISO 5049-1:1994 & §6.3.1, §6.3.2, t.~12--15; §7.2.1, §7.3, t.~18 (W12, 451), t.~21, t.~24 & Cargas (×$\nu$), control lado a lado y fatiga (rige la fatiga)\\
IRAM-IAS U 500-42 / U 500-2592 & t.~1 / t.~2 & Chapas F-24; tubos TE-20\\
\bottomrule\end{tabular}\end{table}

\textbf{Interpretaciones (pendientes de aprobación)}
\begin{enumerate}[nosep,label=\textbf{I-ESHS\arabic*}]
\item \emph{Demanda de la llave.} El modelo estructural no une las columnas de las dos mitades: arriba, lo único que cruza la junta es el riel HEB 120 (barras M643/M644 y M641/M642). Se asigna a la llave todo lo que cruza arriba (esfuerzo de extremo del riel en $x=0$, tal como lo reporta el modelo), salvo la compresión del riel, que pasa por contacto a tope (Decisión interna D-14). Es una cota del lado seguro; queda pendiente la corrida con la llave modelada.
\item \emph{Bulón ISO 10.9 en AISC.} Se toma como Grupo 144 de la t.~J3.2 ($F_u$ nominal 993~MPa $\approx$ 1000~MPa del 10.9): $F_{nt}=750$~MPa y $F_{nv}=450$~MPa (rosca en el plano de corte). Precarga $T_b=155$~kN (ISO 5049-1 t.~14, Decisión interna del 9 dic) con $D_u=1{,}0$ (J3.9 admite otro valor de $D_u$ aprobado).
\item \emph{Fatiga de la chapa perforada.} La t.~18 clasifica la chapa perforada con bulones pretensados como W12 (caso W1). Se verifica con la curva W1. Las curvas W1 y W2 de la t.~21 (clase C, Fe 360) se leen del gráfico de la norma píxel a píxel (\texttt{lib/curvas\_w.py}).
\item \emph{Flexión de las chapas.} En la sección frente a la columna se suman linealmente la flexión en el plano ($M_z$, F11-3) y fuera del plano ($M_y$, F11-1), con $P_r/P_c$ según H1-1b; las dos chapas HS se toman independientes (sin acción compuesta, lado seguro). La sección neta se verifica con el momento de la cara de la columna.
\end{enumerate}

\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el $\nu$ de la ISO (I 1,5; II 1,33; III 1,2). AISC: esfuerzo ×$\nu$ contra $\phi R_n$; se informa el uso sin $\phi$. ISO: tensión ×$\nu$ contra la resistencia sin dividir; en el deslizamiento ISO, fuerza sin $\nu$ contra $T_a$ (que ya lleva $\nu_T$). Factor de seguridad global limpio $n=\nu/U$ (uso sin $\phi$). \hfill\textit{Decisión interna D-65, D-66}
\item Cada chequeo con los esfuerzos de una sola combinación y posición del carro (la de mayor DCR). \hfill\textit{Decisión interna D-68}
\item Estática con V19\_Roz (LC 8--68 y 97--132); fatiga con V19\_V2, caso I $\div\,1{,}5$. \hfill\textit{Decisión interna D-46, D-67}
\item El modelo no fija qué mitad es la E del CAD: se calculan las dos correspondencias ($s=\pm1$, $x_{\text{modelo}} = s\,z_{\text{CAD}}$) y se informa la peor.
\item La posición «Rueda izq.\ -- centro der.» está corrida con contrapeso de 40~kN: se informa el DCR sin ella (DCR$_{35}$). \hfill\textit{Supuesto S-PN2}
\item Superficies sin granallar, Clase A ($\mu=0{,}30$); ISO t.~12 superficie simplemente preparada ($\mu=0{,}3$). \hfill\textit{Decisión interna D-06}
\item Fatiga: clase C ($N=2{,}19\cdot10^6$ ciclos, §7.2.1). Los bulones pretensados según §6.3 no requieren verificación a fatiga (§7.3). Filetes: $\sigma_\perp$ con t.~21 y su caso de t.~18, $\tau_\parallel$ con t.~24; el ciclo se arma dentro de cada combinación del caso~I, recorriendo las 7 posiciones del carro (batch). \hfill\textit{Decisión interna D-105}
\end{enumerate}
""")

# ======================================================================== 3. datos de entrada
SC = 0.15  # mm de dibujo por mm


def vista():
    L = [r"\begin{tikzpicture}[x=0.17mm,y=0.17mm,font=\footnotesize]"]
    # riel (contexto) y columnas, cortadas abajo
    L.append(r"\draw[sg/fina,fill=sgAcero!20] (-200,915) rectangle (200,1035); \node at (0,975) {Riel HEB 120};")
    for z0 in (-159, 79):
        L.append(rf"\draw[perfil] ({z0},100) rectangle ({z0 + 80},914);")
        L.append(rf"\draw[sg/fina,decorate,decoration={{zigzag,segment length=6,amplitude=2}}] ({z0 - 6},100) -- ({z0 + 86},100);")
    # chapas: ES (atrás) y HS (adelante)
    es = ' -- '.join(f'({z},{y})' for y, z in K.ES['cont'])
    hs = ' -- '.join(f'({z},{y})' for y, z in K.HS['cont'])
    L.append(rf"\draw[sg/visible,fill=sgChapaOsc!70] {es} -- cycle;")
    L.append(rf"\draw[sg/visible,fill=sgChapa!80] {hs} -- cycle;")
    L.append(r"\draw[sg/oculta] (51,177.7) -- (51,892.3);")
    for y in K.FILAS:
        for z in K.COLS:
            L.append(rf"\draw[sg/visible,fill=white] ({z},{y}) circle (11);")
    L.append(r"\draw[eje] (-11.5,140) -- (-11.5,935);")
    L.append(r"\node[fill=sgChapa!80,inner sep=1pt] at (100,535) {HS};\node[fill=sgChapaOsc!70,inner sep=1pt] at (-112,535) {ES};")
    L.append(r"\node[rotate=90] at (-119,300) {CUP-E}; \node[rotate=90] at (119,300) {CUP-H};")
    # corte A-A
    L.append(r"\draw[corte] (-215,368) -- (-175,368); \draw[corte] (175,368) -- (215,368);")
    L.append(r"\node[above] at (-195,368) {A}; \node[above] at (195,368) {A};")
    # cotas verticales (derecha)
    L.append(r"\foreach \y in {165,200,424,646,870,905} {\draw[ext] (165,\y) -- (250,\y);}")
    L.append(r"\draw[cota] (240,165) -- node[txtcota,right=2pt] {35} (240,200);")
    L.append(r"\draw[cota] (240,200) -- node[txtcota,right=2pt] {$4\times56$} (240,424);")
    L.append(r"\draw[cota] (240,424) -- node[txtcota,right=2pt] {222} (240,646);")
    L.append(r"\draw[cota] (240,646) -- node[txtcota,right=2pt] {$4\times56$} (240,870);")
    L.append(r"\draw[cota] (240,870) -- node[txtcota,right=2pt] {35} (240,905);")
    L.append(r"\draw[ext] (-165,165) -- (-250,165); \draw[ext] (-165,905) -- (-250,905);")
    L.append(r"\draw[cota] (-240,165) -- node[txtcota,left=2pt] {740} (-240,905);")
    # cotas horizontales (abajo)
    L.append(r"\foreach \z in {-159,-79,79,159} {\draw[ext] (\z,95) -- (\z,-75);}")
    L.append(r"\foreach \z in {-71,-39,16,51} {\draw[ext] (\z,160) -- (\z,-15);}")
    L.append(r"\draw[cota] (-71,-5) -- node[txtcota,below=1pt] {32} (-39,-5);")
    L.append(r"\draw[cota] (-39,-5) -- node[txtcota,below=1pt] {55} (16,-5);")
    L.append(r"\draw[cota] (16,-5) -- node[txtcota,below=1pt] {35} (51,-5);")
    L.append(r"\draw[cota] (-159,30) -- node[txtcota] {80} (-79,30);")
    L.append(r"\draw[cota] (-79,30) -- node[txtcota] {158} (79,30);")
    L.append(r"\draw[cota] (79,30) -- node[txtcota] {80} (159,30);")
    L.append(r"\draw[ext] (51,-15) -- (51,-75); \draw[ext] (-71,-15) -- (-71,-115);")
    L.append(r"\draw[cota] (-159,-65) -- node[txtcota] {210 (ES)} (51,-65);")
    L.append(r"\draw[cota] (-71,-105) -- node[txtcota] {230 (HS)} (159,-105);")
    L.append(r"\draw[ext] (159,-75) -- (159,-115);")
    L.append(r"\end{tikzpicture}")
    return '\n'.join(L)


def corte():
    L = [r"\begin{tikzpicture}[x=0.38mm,y=0.38mm,font=\footnotesize]"]
    # columnas en corte (anillo)
    for z0 in (-159, 79):
        L.append(rf"\draw[perfil corte,even odd rule] ({z0},710) rectangle ({z0 + 80},790) ({z0 + 6.35},716.35) rectangle ({z0 + 80 - 6.35},783.65);")
    L.append(rf"\draw[chapa corte] (-159,{K.X_ES[0]}) rectangle (51,{K.X_ES[1]});")
    for a, b in K.X_HS:
        L.append(rf"\draw[chapa corte inv] (-71,{a}) rectangle (159,{b});")
    # bulones (eje, cabeza y tuerca)
    for z in K.COLS:
        L.append(rf"\draw[eje gris] ({z},700) -- ({z},800);")
        L.append(rf"\draw[sg/visible,fill=gray!35] ({z - 19.6},{K.X_ARAND[1]}) rectangle ({z + 19.6},780.2);")
        L.append(rf"\draw[sg/visible,fill=gray!35] ({z - 19.6},714.3) rectangle ({z + 19.6},{K.X_ARAND[0]});")
        L.append(rf"\draw[sg/visible,fill=gray!15] ({z - 10},{K.X_ARAND[0]}) rectangle ({z + 10},{K.X_ARAND[1]});")
    # filetes (cateto 6)
    for x0, sx in ((K.X_ES[0], -1), (K.X_ES[1], 1)):
        L.append(rf"\fill[soldadura] (-79,{x0}) -- (-73,{x0}) -- (-79,{x0 + sx * 6}) -- cycle;")
    for x0, sx in ((K.X_HS[0][0], -1), (K.X_HS[1][1], 1)):
        L.append(rf"\fill[soldadura] (79,{x0}) -- (73,{x0}) -- (79,{x0 + sx * 6}) -- cycle;")
    # símbolo ISO 2553 para ES (filete en las dos caras; cateto vertical del triángulo a la izquierda)
    L.append(r"\draw[sg/fina,-{Stealth[length=4pt]}] (-140,840) -- (-77,758);")
    L.append(r"\draw[sg/visible] (-205,840) -- (-140,840);")
    L.append(r"\draw[sg/visible] (-178,840) -- (-178,847) -- (-171,840); \draw[sg/visible] (-178,840) -- (-178,833) -- (-171,840);")
    L.append(r"\node[left] at (-178,840) {z6}; \node[right] at (-170,848) {740};")
    L.append(r"\node[anchor=west] at (-205,820) {ES: dos caras};")
    # símbolos para HS (lado de la flecha, uno por chapa)
    L.append(r"\draw[sg/fina,-{Stealth[length=4pt]}] (140,840) -- (80,768);")
    L.append(r"\draw[sg/visible] (140,840) -- (205,840);")
    L.append(r"\draw[sg/visible] (165,840) -- (165,833) -- (172,840);")
    L.append(r"\node[left] at (165,832) {z6}; \node[right] at (172,832) {740};")
    L.append(r"\node[anchor=east] at (205,852) {HS: cara exterior};")
    L.append(r"\draw[sg/fina,-{Stealth[length=4pt]}] (60,655) -- (76,728);")
    L.append(r"\draw[sg/visible] (-5,655) -- (60,655);")
    L.append(r"\draw[sg/visible] (20,655) -- (20,648) -- (27,655);")
    L.append(r"\node[left] at (20,647) {z6}; \node[right] at (27,647) {740};")
    # rótulos
    L.append(r"\node at (-119,695) {CUP-E}; \node at (125,695) {CUP-H};")
    L.append(r"\draw[ext] (-79,705) -- (-79,615); \draw[ext] (79,705) -- (79,615);")
    L.append(r"\draw[cota] (-79,622) -- node[txtcota] {158} (79,622);")
    L.append(r"\end{tikzpicture}")
    return '\n'.join(L)


lg, lgd, phi_iso = R['datos']['LG'], R['datos']['LGD'], R['datos']['PHI_ISO']
A(r"""\section{Datos de entrada}
La geometría se mide en el STEP del CAD (10.03, 7 dic 2026): contornos de ES y HS, centros y diámetros de los agujeros (caras cilíndricas), espesores y posición de las columnas y de las arandelas. Las dos llaves son iguales.

\begin{figure}[H]\centering
""" + vista() + r"""
\caption{Vista lateral de la llave desde afuera del puente (CAD, mm). HS adelante; ES atrás, entre las dos HS. Las columnas se dibujan detrás de las chapas para mostrar el tramo de chapa que entra en ellas. Cotas desde bordes de pieza.}\label{fig:vista}\end{figure}

\begin{figure}[H]\centering
""" + corte() + r"""
\caption{Corte A--A por una fila de bulones (CAD, mm): ES ($\tfrac12$″) entre las dos HS ($\tfrac14$″), bulón M20 con arandelas. Filetes con símbolo ISO 2553 (sistema A, cateto $z$); su medida es el Supuesto S-UA2-1.}\label{fig:corte}\end{figure}
""")

A(tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen',
        ['Chapas ES y HS & F-24 (IRAM-IAS U 500-42, $e\\le16$~mm) & 235 & 360 & Decisión interna D-94',
         'Columnas CUP-E, CUP-H & Tubo 80×80×6,35, U 500-2592 TE-20 & 220 & 310 & Decisión interna D-119',
         'Bulones & ISO 898-1 clase 10.9, M20 & 900 ($R_{p0,2}$) & 1000 & ISO 5049-1 §6.3.1.3',
         'Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'],
        '@{}p{3.0cm}p{4.9cm}ccp{2.9cm}@{}', 'Materiales.'))

A(tabla('Dato & ES & HS (cada una) & Origen',
        [f'Espesor $t$ [mm] & {fm(K.ES["t"], 2)} & {fm(K.HS["t"], 2)} (dos chapas) & CAD',
         f'Alto $h$ [mm] & {fm(K.H_CH, 0)} & {fm(K.H_CH, 0)} & CAD',
         'Ancho [mm] & 210 & 230 & CAD',
         'Cara de la columna a la que se suelda, $z_{\\text{CAD}}$ [mm] & $-79$ & $+79$ & CAD',
         'Distancia mínima centro de agujero--borde [mm] & ' + fm(GEO['edge_ES'], 1) + ' & ' + fm(GEO['edge_HS'], 1) + ' & CAD',
         f'Agujeros & \\multicolumn{{2}}{{c}}{{20 de Ø{fm(K.DH, 0)} (estándar M20, t.~J3.3M)}} & CAD',
         f'Filas / columnas [mm] & \\multicolumn{{2}}{{c}}{{$y$: 200--424 y 646--870 c/56; $z$: $-39$, $+16$}} & CAD',
         f'Largo de apriete $l_g$ [mm] & \\multicolumn{{2}}{{c}}{{{fm(lg, 1)} (chapas, holguras y 2 arandelas)}} & CAD',
         f'Filete $z$ [mm] & 6 (dos caras) & 6 (cara exterior) & Supuesto S-UA2-1'],
        '@{}p{5.0cm}ccp{2.4cm}@{}', 'Chapas, agujeros y filetes (CAD). $y$, $z$: ejes del CAD (vertical, a lo largo de la luz).'))

A(r"""\subsection*{Ejes y correspondencia con el modelo estructural}
\begin{itemize}[nosep]
\item CAD: $x$ lateral, $y$ vertical, $z$ a lo largo de la luz; origen en la junta. Modelo: $x$ luz, $y$ vertical, $z$ lateral.
\item $x_{\text{modelo}} = s\,z_{\text{CAD}}$ ($s=\pm1$); $y_{\text{modelo}} = y_{\text{CAD}} + 1225$~mm (eje del riel: 975 en el CAD y 2200 en el modelo).
\item Baricentro del grupo de bulones $C$: $y_{\text{CAD}}=535$ ($y_{\text{modelo}}=1760$), $z_{\text{CAD}}=-11{,}5$.
\end{itemize}
""")

NOM = [
    ('$d$, $d_h$', 'Diámetro del bulón y del agujero', 'mm', 'CAD; t.~J3.3M'),
    ('$t$, $h$', 'Espesor y alto de chapa', 'mm', 'CAD'),
    ('$A_b$', 'Área nominal del bulón, $\\pi d^2/4$', 'mm²', 'J3.7'),
    ('$A_s$', 'Área resistente de la rosca', 'mm²', 'ISO 5049-1 t.~14'),
    ('$F_{nt}$, $F_{nv}$', 'Tensión nominal de tracción y de corte del bulón', 'MPa', 't.~J3.2; I-ESHS2'),
    ('$T_b$, $F_p$', 'Precarga del bulón', 'kN', 'ISO 5049-1 t.~14; I-ESHS2'),
    ('$D_u$, $h_f$, $n_s$', 'Factores de pretensión y de rellenos; planos de deslizamiento', '--', 'J3.9; I-ESHS2'),
    ('$\\mu$', 'Coeficiente de rozamiento', '--', 'J3.9 Clase A; ISO t.~12'),
    ('$k_{sc}$', 'Reducción del deslizamiento por tracción', '--', 'J3-5a'),
    ('$l_c$', 'Distancia libre en la dirección de la fuerza', 'mm', 'J3.11; CAD'),
    ('$F_y$, $F_u$, $F_{EXX}$', 'Fluencia, rotura y metal de aporte', 'MPa', 'Decisión interna D-94'),
    ('$z$, $a$', 'Cateto y garganta del filete ($a=0{,}707z$)', 'mm', 'S-UA2-1'),
    ('$q$', 'Fuerza por unidad de largo del filete', 'N/mm', 'Método elástico'),
    ('$\\nu$', 'Coeficiente de caso de carga ISO (I 1,5; II 1,33; III 1,2)', '--', 'ISO 5049-1; modelo'),
    ('$\\nu_T$, $\\nu_a$', 'Seguridad al deslizamiento y a la tracción adicional', '--', 'ISO t.~13; §6.3.2'),
    ('$\\Phi$', 'Coeficiente de alargamiento', '--', 'ISO t.~15'),
    ('$T_a$, $N_a$', 'Fuerza transmisible por rozamiento y tracción adicional admisible', 'kN', 'ISO §6.3.1, §6.3.2'),
    ('$\\phi$', 'Factor de resistencia AISC', '--', 'AISC 360-22'),
    ('$V$, $T$', 'Corte y tracción de un bulón (×$\\nu$)', 'kN', 'Modelo; §5'),
    ('$M_z$, $M_y$', 'Momento en el plano y fuera del plano de la chapa', 'kN·m', 'Modelo; §5'),
    ('$\\sigma_D$, $\\tau_D$', 'Resistencia a fatiga admisible', 'MPa', 'ISO t.~21, t.~24'),
    ('$\\kappa$', 'Relación de tensiones $\\sigma_{\\min}/\\sigma_{\\max}$', '--', 'ISO §7.2.2'),
    ('$s$', 'Correspondencia mitad E del CAD -- modelo', '$\\pm1$', 'Criterio 4'),
    ('DCR', 'Relación demanda / capacidad', '--', '---'),
    ('$n$', 'Factor de seguridad global limpio', '--', 'Decisión interna D-66'),
]
A(r"\section{Nomenclatura}" + '\n' + tabla('Símbolo & Qué es & Unidad & Origen', [f'{a} & {b} & {c} & {e}' for a, b, c, e in NOM],
                                            '@{}p{2.6cm}p{7.6cm}p{1.2cm}p{3.4cm}@{}', size='footnotesize'))

# ======================================================================== 4. resumen
fil = []
for c, t, phi, u in FILAS_E:
    g = G[c]; g35 = G35[c]
    dem = g.get('dem'); cap = g.get('cap')
    if u == 'kN':
        ds, cs = k(dem, 2), k(cap, 1)
    elif u == 'MPa':
        ds, cs = fm(dem, 1) + ' MPa', fm(cap, 0) + ' MPa'
    elif u == 'N/mm':
        q = g.get('q', dem); ds = fm(q, 0) + ' N/mm'; cs = fm(g.get('phiRn', cap), 0) + ' N/mm'
    else:
        ds, cs = 'interacción', '1,00'
    nm = f'\\textbf{{{t}}}' if t == gob else t
    fil.append(f'{nm} & {est_corto(g)} & {ds} & {cs} & {fm(g["dcr"], 3)} & {fm(g35["dcr"], 3)} & {fm(g["dcr"] * phi, 3)} & {fm(fs_aisc(g, phi), 1)} & {estado(g["dcr"])}')
nm = 'Separación longitudinal entre bulones (J3.6a)'
fil.append(f'{chr(92) + "textbf{" + nm + "}" if nm == gob else nm} & geometría & {fm(GEO["s_grupos"], 0)} mm & {fm(SEP["s_max"], 1)} mm & {fm(DCR_SEP, 2)} & {fm(DCR_SEP, 2)} & --- & --- & {estado(DCR_SEP)}')
for c, t in FILAS_ISO:
    g = G[c]; g35 = G35[c]
    fil.append(f'{t} & {est_corto(g)} & {fm(g["dem"] / (1e3 if "desliz" in c or "trac" in c else 1), 2)} & {fm(g["cap"] / (1e3 if "desliz" in c or "trac" in c else 1), 1)} & {fm(g["dcr"], 3)} & {fm(g35["dcr"], 3)} & {fm(g["dcr"], 3)} & {fm(NU[g["caso"]] / g["dcr"], 1)} & {estado(g["dcr"])}')
A(r"""\section{Resumen de verificaciones}\label{sec:resumen}
\subsection{Resistencia estática}
""" + tabla('Verificación & Estado que gobierna & Demanda & Capacidad & DCR & DCR$_{35}$ & sin $\\phi$ & $n$ & Estado', fil,
            '@{}p{3.4cm}p{2.1cm}rrccccl@{}',
            'Resumen estático (las dos llaves y las dos correspondencias $s$, la peor). Demanda ×$\\nu$ contra $\\phi R_n$; las filas ISO con fuerza sin $\\nu$ (deslizamiento y tracción) o tensión ×$\\nu$ contra $F_y$. DCR$_{35}$: sin la posición corrida con 40~kN (S-PN2). $n=\\nu/U_{\\text{sin }\\phi}$.',
            size='scriptsize'))
fil = []
for c, t in FILAS_F:
    g = F[c]; nm = f'Fatiga: {t}'
    fil.append(f'{chr(92) + "textbf{" + t + "}" if nm == gob else t} & {fm(g["smax"], 1)} & {fm(g["smin"], 1)} & {fm(g["kappa"], 2)} & {fm(g["sD"], 1)} & {fm(g["dcr"], 2)} & {fm(F0[c]["dcr"], 2)} & {estado(g["dcr"])}')
fil.append('Bulones pretensados (§6.3) & \\multicolumn{6}{l}{No requieren verificación a fatiga (ISO 5049-1 §7.3)} & ---')
A(r"\subsection{Fatiga}" + '\n' + tabla('Detalle & $\\sigma_{\\max}$ & $\\sigma_{\\text{otro}}$ & $\\kappa$ & $\\sigma_D$ & DCR & DCR sin $M_y$ & Estado', fil,
                                       '@{}p{6.0cm}rrrrccl@{}',
                                       'Fatiga ISO 5049-1 §7, clase C, tensiones sin $\\nu$ (V19\\_V2, caso I $\\div1{,}5$) [MPa]. «DCR sin $M_y$»: el mismo cálculo sin el momento del riel alrededor de la vertical (contribución de esa componente; no es una verificación).',
                                       size='scriptsize'))
A(r"""\textbf{Lectura.} La resistencia estática verifica en todos los modos con la demanda de la I-ESHS1. No verifican: la separación de 222~mm entre los dos grupos de bulones (J3.6a, límite $24t$ de la chapa HS) y la fatiga de las chapas (pie de los filetes y sección neta), gobernada por la flexión fuera del plano que la I-ESHS1 carga sobre la llave (momento del riel alrededor de la vertical y fuerza lateral). Ese resultado depende de cómo se repartan en la junta las acciones fuera del plano: queda pendiente la corrida del modelo con la llave modelada (§\ref{sec:sup}).
""")

# ======================================================================== 5. demanda
gD = G['neta_HS']
A(r"""\section{Demanda}
\textbf{Origen.} Modelo estructural RISA-3D V19 (corridas V19\_Roz y V19\_V2). En el modelo las columnas de las dos mitades no están unidas: lo que cruza la junta es el cordón inferior (M639/M640 y M637/M638, $y=250$) y el riel HEB 120 (M643/M644 y M641/M642, $y=2200$), con nudos en $x=0$ (N531 y N530).

\textbf{Asignación (I-ESHS1).} A la llave se le asigna la fuerza y el momento que el riel transmite en $x=0$ (extremo J de M643 o M641 sobre el nudo), salvo la compresión del riel, que pasa por contacto a tope (Decisión interna D-14). En todas las combinaciones el riel llega comprimido a la junta (103 a 314~kN ×$\nu$), de modo que la llave recibe solo el corte vertical, la fuerza lateral y los momentos.

\paso{Traslado al baricentro del grupo}{La fuerza del riel actúa en el nudo $P$ (eje del riel); en el baricentro $C$ de los bulones agrega el momento de traslado.}{""" + al(
    r"\mathbf{M}_C &= \mathbf{M}_P + \mathbf{r}\times\mathbf{F},\qquad \mathbf{r} = P - C = (11{,}5\,s;\ 440;\ 0)\mm") + r"""}{Equilibrio}

\paso{Fuerzas en los bulones}{Método elástico del grupo: en el plano de las chapas, corte por traslación y giro; fuera del plano, tracción por la fuerza lateral y los momentos $M_x$, $M_y$ (lado seguro: se toma el valor absoluto).}{""" + al(
    r"V_{x,i} &= \frac{F_x}{n} - \frac{M_z\,\Delta y_i}{\sum(\Delta x^2+\Delta y^2)},\qquad V_{y,i} = \frac{F_y}{n} + \frac{M_z\,\Delta x_i}{\sum(\Delta x^2+\Delta y^2)}",
    r"T_i &= \left|\frac{F_z}{n} + \frac{M_x\,\Delta y_i}{\sum\Delta y^2} - \frac{M_y\,\Delta x_i}{\sum\Delta x^2}\right|,\qquad n=20,\ \sum\Delta x^2 = " + fm(R['datos']['SDX2'], 0) + r"\mmc,\ \sum\Delta y^2 = " + fm(R['datos']['SDY2'], 0) + r"\mmc") + r"""}{AISC Manual, parte 7 (método elástico)}

\paso{Control de equilibrio}{En el nudo de la junta solo llegan las dos barras del riel; la suma de sus fuerzas de extremo es nula.}{""" + al(
    r"\max\left|\textstyle\sum \mathbf{F}\right| &= " + fm(R['ctrl']['eq'], 3) + r"\kN\quad\text{en " + str(R['ctrl']['n']) + r" estados}") + r"""}{Modelo estructural}
""")
fl = []
for c in ('desliz', 'traccion', 'flex_HS', 'filete_ES'):
    g = G[c]
    Fv = g['F']; M = g['M']; Mc = g['Mc']
    fl.append(f'{est_corto(g)}, {RET[g["nodo"]]} & {fm(g["Nriel"], 1)} & {k(Fv[1], 2)} & {k(Fv[2], 2)} & {km(M[0])} & {km(M[1])} & {km(M[2])} & {km(Mc[0])} & {km(Mc[1])} & {km(Mc[2])}')
A(tabla('Estado & $N$ riel & $F_y$ & $F_z$ & $M_x$ & $M_y$ & $M_z$ & $M_{C,x}$ & $M_{C,y}$ & $M_{C,z}$', fl,
        '@{}p{4.2cm}rrrrrrrrr@{}', 'Estados que gobiernan (×$\\nu$): esfuerzo del riel en $x=0$ [kN, kN·m] ($N>0$ compresión, va por contacto) y momentos en $C$.', size='scriptsize'))

# ======================================================================== 6. verificaciones
A(r"\section{Verificaciones de resistencia}")
# 6.1 separaciones
A(chequeo('Separación y distancias a borde', 'Geometría del CAD', f'{fm(GEO["s_grupos"], 0)} mm', f'{fm(SEP["s_max"], 1)} mm', DCR_SEP))
A(paso('Separación mínima', '', al(
    rf"s_{{\min}} &= \tfrac{{8}}{{3}}d = {fm(SEP['s_min'], 1)}\mm\ \le\ \min(55;\ 56) = 55\mm",
    rf"s_{{\text{{libre}}}} &= 55-22 = 33\mm \ge d = 20\mm\quad\cumple"),
    'AISC 360-22 J3.4'))
A(paso('Distancia mínima a borde', 'Del centro del agujero al borde más cercano, incluidos los chaflanes de las esquinas.', al(
    rf"e_{{\min}} &= 26\mm\ \le\ \min({fm(GEO['edge_ES'], 1)};\ {fm(GEO['edge_HS'], 1)}) = {fm(min(GEO['edge_ES'], GEO['edge_HS']), 1)}\mm\quad\cumple"),
    'AISC 360-22 J3.5, t.~J3.4M'))
A(paso('Distancia máxima a borde', '', al(
    rf"e_{{\max}} &= \min(12t;\ 150) = {fm(SEP['e_max_HS'], 1)}\mm\ \text{{(HS)}}\ \ge\ 35\mm\quad\cumple"), 'AISC 360-22 J3.6'))
A(paso('Separación longitudinal máxima entre chapas en contacto', 'Chapas no expuestas a corrosión atmosférica (bajo carpa): caso (a), con el espesor de la chapa más delgada (HS).', al(
    rf"s_{{\max}} &= \min(24t;\ 300) = \min(24\cdot{fm(K.HS['t'], 2)};\ 300) = {fm(SEP['s_max'], 1)}\mm",
    rf"s &= {fm(GEO['s_grupos'], 0)}\mm\ \text{{(entre los dos grupos de 5 filas)}}\qquad \text{{DCR}} = \frac{{{fm(GEO['s_grupos'], 0)}}}{{{fm(SEP['s_max'], 1)}}} = \boxed{{{fm(DCR_SEP, 2)}}}\quad\nocumple"),
    'AISC 360-22 J3.6(a)'))

# 6.2 bulón a corte
g = G['corte']
A(chequeo('Corte del bulón', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Resistencia por plano', 'Rosca en el plano de corte (lado seguro).', al(
    rf"\phi R_n &= \phi F_{{nv}} A_b = 0{{,}}75\cdot{fm(K.FNV, 0)}\cdot{fm(K.AB, 1)} = \boxed{{{k(g['cap'], 1)}\kN}}"), 'AISC 360-22 J3-1, t.~J3.2; I-ESHS2'))
A(paso('Demanda y uso', 'Bulón más cargado, dividido en sus dos planos de corte.', al(
    rf"V &= {k(2 * g['dem'], 2)}/2 = {k(g['dem'], 2)}\kN\qquad \text{{DCR}} = \boxed{{{fm(g['dcr'], 3)}}}\ (\text{{sin }}\phi:\ {fm(g['dcr'] * 0.75, 3)};\ n = {fm(fs_aisc(g, 0.75), 0)})"), 'AISC 360-22 J3.7'))
# 6.3 tracción
g = G['traccion']
A(chequeo('Tracción del bulón', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Resistencia', '', al(rf"\phi R_n &= \phi F_{{nt}} A_b = 0{{,}}75\cdot{fm(K.FNT, 0)}\cdot{fm(K.AB, 1)} = \boxed{{{k(g['cap'], 1)}\kN}}"), 'AISC 360-22 J3-1, t.~J3.2'))
A(paso('Demanda y uso', 'Bulón más traccionado por la fuerza lateral y los momentos fuera del plano.', al(
    rf"T &= {k(g['dem'], 2)}\kN\qquad \text{{DCR}} = \boxed{{{fm(g['dcr'], 3)}}}\ (\text{{sin }}\phi:\ {fm(g['dcr'] * 0.75, 3)};\ n = {fm(fs_aisc(g, 0.75), 0)})"), 'AISC 360-22 J3.7'))
# 6.4 interacción
g = G['interaccion']
A(chequeo('Tracción y corte del bulón', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Tensión de tracción modificada', 'El corte del mismo bulón reduce la tracción disponible.', al(
    rf"f_{{rv}} &= {fm(g['frv'], 2)}\MPa\qquad F'_{{nt}} = 1{{,}}3F_{{nt}} - \frac{{F_{{nt}}}}{{\phi F_{{nv}}}}f_{{rv}} \le F_{{nt}} \Rightarrow F'_{{nt}} = \boxed{{{fm(g['fnt_'], 0)}\MPa}}",
    rf"\phi R_n &= 0{{,}}75\cdot{fm(g['fnt_'], 0)}\cdot{fm(K.AB, 1)} = {k(g['cap'], 1)}\kN\qquad \text{{DCR}} = \frac{{{k(g['dem'], 2)}}}{{{k(g['cap'], 1)}}} = \boxed{{{fm(g['dcr'], 3)}}}"),
    'AISC 360-22 J3-2, J3-3a'))
# 6.5 deslizamiento
g = G['desliz']
A(chequeo('Deslizamiento de los bulones', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Resistencia al deslizamiento por bulón', 'Dos planos de deslizamiento (ES entre las dos HS); se reduce por la tracción del mismo bulón.', al(
    rf"k_{{sc}} &= 1 - \frac{{T_u}}{{D_u T_b n_b}} = 1 - \frac{{{k(g['Tu'], 3)}}}{{1{{,}}0\cdot155\cdot1}} = {fm(g['ksc'], 4)}",
    rf"\phi R_n &= \phi\,\mu D_u h_f T_b n_s k_{{sc}} = 1{{,}}0\cdot0{{,}}30\cdot1{{,}}0\cdot1{{,}}0\cdot155\cdot2\cdot{fm(g['ksc'], 4)} = \boxed{{{k(g['cap'], 1)}\kN}}"),
    'AISC 360-22 J3-4, J3-5a; Decisión interna D-06; I-ESHS2'))
A(paso('Demanda y uso', 'Corte total del bulón más cargado (suma de los dos planos).', al(
    rf"V &= {k(g['dem'], 2)}\kN\qquad \text{{DCR}} = \boxed{{{fm(g['dcr'], 3)}}}\ (n = {fm(fs_aisc(g, 1.0), 0)})"), 'AISC 360-22 J3.9'))
c = R['cota']
A(paso('Cota de control: todo el corte vertical de la junta por esta llave', 'Suma del corte vertical del riel y del cordón inferior en $x=0$, en la misma combinación.', al(
    rf"F_y &= {k(c['Vtot'], 1)}\kN\ (\text{{{POSN[c['pos']]}, LC {c['lc']}}})\qquad V = {k(c['dem'], 2)}\kN\qquad \text{{DCR}} = \frac{{{k(c['dem'], 2)}}}{{{k(c['cap'], 1)}}} = \boxed{{{fm(c['dcr'], 3)}}}"),
    'Control; AISC 360-22 J3.9'))
# 6.6 ISO
g = G['iso_desliz']; nu = NU[g['caso']]
A(chequeo('Deslizamiento según ISO (control)', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Coeficiente de alargamiento y tracción adicional admisible', f'Largo de apriete {fm(lg, 1)} mm: $l_g/d = {fm(lgd, 2)}$, interpolado en t.~15.', al(
    rf"\Phi &= {fm(phi_iso, 3)}\qquad N_a = \frac{{0{{,}}12\,R_{{p0,2}}A_s}}{{\nu_a\,\Phi}} = \frac{{0{{,}}12\cdot900\cdot245}}{{{fm(nu, 2)}\cdot{fm(phi_iso, 3)}}} = \boxed{{{k(g['Na'], 1)}\kN}}"),
    'ISO 5049-1 §6.3.2, t.~15'))
A(paso('Fuerza transmisible por bulón', 'Con la reducción por la tracción adicional admisible (lado seguro: cubre cualquier tracción menor).', al(
    rf"T_a &= \frac{{(F_p - N_a)\,\mu\,n}}{{\nu_T}} = \frac{{(155 - {k(g['Na'], 1)})\cdot0{{,}}3\cdot2}}{{{fm(K.NU_T[g['caso']], 2)}}} = \boxed{{{k(g['cap'], 1)}\kN}}",
    rf"T &= \frac{{V}}{{\nu}} = {k(g['dem'], 2)}\kN\qquad U = \boxed{{{fm(g['dcr'], 3)}}}\qquad n = \frac{{\nu}}{{U}} = {fm(nu / g['dcr'], 0)}"),
    'ISO 5049-1 §6.3.1, §6.3.2, t.~12--14'))
g = G['iso_trac']
A(paso('Tracción adicional', '', al(rf"N &= \frac{{T}}{{\nu}} = {k(g['dem'], 2)}\kN\ \le\ N_a = {k(g['cap'], 1)}\kN\qquad U = \boxed{{{fm(g['dcr'], 3)}}}\ ({est_corto(g)})"),
       'ISO 5049-1 §6.3.2'))
# 6.7 aplastamiento
g = G['aplast']
A(chequeo('Aplastamiento y desgarro en los agujeros', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Distancia libre', 'En la dirección de la fuerza del bulón, en los dos sentidos (ES y HS la reciben opuestas), hasta el borde de la chapa o del agujero siguiente.', al(
    rf"l_c &= \boxed{{{fm(g['lcl'], 1)}\mm}}\quad \text{{(chapa {g['chapa']}, }} t = {fm(g['t'], 2)}\mm)"), 'AISC 360-22 J3.11; CAD'))
A(paso('Resistencia', 'Deformación del agujero en servicio considerada.', al(
    rf"R_n &= \min(2{{,}}4\,d\,t\,F_u;\ 1{{,}}2\,l_c\,t\,F_u) = \min({k(g['Rb'], 1)};\ {k(g['Rt'], 1)}) \kN\qquad \phi R_n = \boxed{{{k(g['cap'], 1)}\kN}}",
    rf"\text{{DCR}} &= \frac{{{k(g['dem'], 2)}}}{{{k(g['cap'], 1)}}} = \boxed{{{fm(g['dcr'], 3)}}}\ (n = {fm(fs_aisc(g, 0.75), 0)})"),
    'AISC 360-22 J3-6a, J3-6c'))
# 6.8 bloque
g = G['bloque']
A(chequeo('Bloque de corte', est(g), k(g['dem'], 2) + ' kN', k(g['cap'], 1) + ' kN', g['dcr']))
A(paso('Bloque que gobierna', f'Chapa {g["chapa"]}, arranque {"vertical de un grupo de 5 filas (corte por las dos columnas)" if g["dir"] == "vertical" else "a lo largo de la luz (corte por las filas extremas)"}; demanda: suma de las componentes de los bulones del bloque (lado seguro).', al(
    rf"A_{{gv}} &= {fm(g['Agv'], 0)}\mmc,\ A_{{nv}} = {fm(g['Anv'], 0)}\mmc,\ A_{{nt}} = {fm(g['Ant'], 0)}\mmc,\ U_{{bs}} = 1",
    rf"R_n &= \min(0{{,}}6F_uA_{{nv}} + U_{{bs}}F_uA_{{nt}};\ 0{{,}}6F_yA_{{gv}} + U_{{bs}}F_uA_{{nt}}) = {k(g['Rn'], 1)}\kN\qquad \phi R_n = \boxed{{{k(g['cap'], 1)}\kN}}"),
    'AISC 360-22 J4-5'))
# 6.9 flexión de chapas
for n_ in ('ES', 'HS'):
    g = G[f'flex_{n_}']
    A(chequeo(f'Chapa{"s" if n_ == "HS" else ""} {n_}: flexión frente a la columna', est(g), 'interacción', '1,00', g['dcr']))
    A(paso('Esfuerzos en la sección frente a la columna', f'Sección vertical de {fm(K.H_CH, 0)} mm en la cara de la columna; momentos trasladados desde el nudo del riel.', al(
        rf"M_z &= {km(g['Mz'])}\kNm\ \text{{(en el plano)}},\qquad M_y = {km(g['My'])}\kNm\ \text{{(fuera del plano)}}"), 'Modelo; I-ESHS1'))
    A(paso('Resistencia a flexión en el plano', f'Barra rectangular; $L_b$ de la cara de la columna al primer agujero = {fm(g["Lb"], 0)} mm.', al(
        rf"\frac{{L_b d}}{{t^2}} &= {fm(g['lam'], 0)}\ \Rightarrow\ \text{{{g['rama']}}}:\quad \phi M_n = \boxed{{{km(g['phiMn'], 1)}\kNm}}"), 'AISC 360-22 F11'))
    A(paso('Resistencia a flexión fuera del plano', 'Eje débil, sin pandeo lateral; cada chapa por separado (I-ESHS4).', al(
        rf"\phi M_{{n,y}} &= 0{{,}}9\,F_y Z_y = \boxed{{{km(g['phiMnw'], 3)}\kNm}}"), 'AISC 360-22 F11-1'))
    A(paso('Interacción', '', al(
        rf"U &= \frac{{|M_z|}}{{\phi M_n}} + \frac{{|M_y|}}{{\phi M_{{n,y}}}} = \frac{{{km(g['Mz'])}}}{{{km(g['phiMn'], 1)}}} + \frac{{{km(g['My'])}}}{{{km(g['phiMnw'], 3)}}} = \boxed{{{fm(g['dcr'], 3)}}}\ (n = {fm(fs_aisc(g, 0.9), 1)})"),
        'AISC 360-22 H1-1b ($P_r=0$); I-ESHS4'))
    gi = G[f'iso_chapa_{n_}']
    A(paso('Control ISO', 'Tensión ×$\\nu$ en la sección bruta contra $F_y$.', al(
        rf"\sigma &= {fm(gi['dem'], 1)}\MPa\qquad U_{{ISO}} = \frac{{{fm(gi['dem'], 1)}}}{{235}} = \boxed{{{fm(gi['dcr'], 3)}}}\ ({est_corto(gi)};\ n = {fm(NU[gi['caso']] / gi['dcr'], 2)})"),
        'ISO 5049-1 §5.3'))
# 6.10 corte de chapas
g, g2 = G['cortey_HS'], G['corter_HS']
A(chequeo('Chapas ES y HS: corte', est(g2), k(g2['dem'], 2) + ' kN', k(g2['cap'], 1) + ' kN', g2['dcr']))
A(paso('Fluencia y rotura por corte', 'Corte resultante (vertical y lateral) sobre la sección de 740 mm; ES y el par HS tienen el mismo espesor total.', al(
    rf"\phi R_n &= 1{{,}}0\cdot0{{,}}6F_yA_{{gv}} = {k(g['cap'], 1)}\kN\qquad \text{{DCR}} = {fm(g['dcr'], 3)}",
    rf"\phi R_n &= 0{{,}}75\cdot0{{,}}6F_uA_{{nv}} = 0{{,}}75\cdot0{{,}}6\cdot360\cdot{fm(g2['Anv'], 0)} = {k(g2['cap'], 1)}\kN\qquad \text{{DCR}} = \boxed{{{fm(g2['dcr'], 3)}}}"),
    'AISC 360-22 J4-3, J4-4'))
# 6.11 sección neta
for n_ in ('ES', 'HS'):
    g = G[f'neta_{n_}']
    A(chequeo(f'Chapa{"s" if n_ == "HS" else ""} {n_}: rotura de la sección neta', est(g), fm(g['dem'], 1) + ' MPa', fm(g['cap'], 0) + ' MPa', g['dcr']))
    A(paso('Tensión en la sección neta', 'Sección por la columna de agujeros, con el momento de la cara de la columna (lado seguro).', al(
        rf"\sigma &= \frac{{|N|}}{{A_n}} + \frac{{|M_z|}}{{S_n}} + \frac{{|M_y|}}{{S_{{n,y}}}} = \boxed{{{fm(g['dem'], 1)}\MPa}},\qquad A_n = {fm(g['An'], 0)}\mmc,\ S_n = {fm(g['Sn'] / 1e3, 1)}\cmc",
        rf"\phi F_u &= 0{{,}}75\cdot360 = 270\MPa\qquad \text{{DCR}} = \boxed{{{fm(g['dcr'], 3)}}}\ (n = {fm(fs_aisc(g, 0.75), 2)})"),
        'AISC 360-22 J4-2'))
# 6.12 filetes
for n_ in ('ES', 'HS'):
    g = G[f'filete_{n_}']; gb = G[f'base_{n_}']
    A(chequeo(f'Filetes de {n_} a la columna', est(g), fm(g['q'], 0) + ' N/mm', fm(g['phiRn'], 0) + ' N/mm', g['dcr']))
    A(paso('Fuerza por unidad de largo', f'Método elástico del grupo de filetes ({"dos líneas de 740 mm, una por cara de ES" if n_ == "ES" else "dos líneas de 740 mm, cara exterior de cada HS"}; largo total {fm(g["Lw"], 0)} mm) con la fuerza y el momento trasladados a su baricentro.', al(
        rf"q(\mathbf{{r}}) &= \frac{{\mathbf{{F}}}}{{L}} + \boldsymbol{{\omega}}\times\mathbf{{r}},\qquad \textstyle\sum q\,ds = \mathbf{{F}},\ \sum \mathbf{{r}}\times q\,ds = \mathbf{{M}}_G\qquad q_{{\max}} = \boxed{{{fm(g['q'], 0)}\,\mathrm{{N/mm}}}}"),
        'AISC Manual, parte 8 (método elástico)'))
    A(paso('Resistencia del filete', '', al(
        rf"a &= 0{{,}}707\,z = {fm(g['a'], 2)}\mm\qquad \phi R_n = 0{{,}}75\cdot0{{,}}60\,F_{{EXX}}\,a = \boxed{{{fm(g['phiRn'], 0)}\,\mathrm{{N/mm}}}}",
        rf"\text{{DCR}} &= \boxed{{{fm(g['dcr'], 3)}}}\ (\text{{sin }}\phi:\ {fm(g['dcr'] * 0.75, 3)};\ n = {fm(fs_aisc(g, 0.75), 1)})"),
        'AISC 360-22 J2-4, t.~J2.5 ($k_{ds}=1$); Supuesto S-UA2-1'))
    A(paso('Control ISO', 'Tensión en la garganta ×$\\nu$ contra la admisible ×$\\nu$ de t.~10, reducida por $F_y/235$ del tubo (205 MPa).', al(
        rf"\tau_w &= {fm(g['tw'], 1)}\MPa\qquad \tau_{{w,adm}}\,\nu = {fm(g['iso'], 1)}\MPa\qquad U_{{ISO}} = \boxed{{{fm(g['Uiso'], 3)}}}\ (n = {fm(g['n'], 1)})"),
        'ISO 5049-1 §6.1, t.~10'))
    A(paso('Chapa junto al filete', 'Rotura por corte de la chapa a lo largo de la línea del filete.', al(
        rf"\phi R_n &= 0{{,}}75\cdot0{{,}}6\,F_u\,t_{{\text{{línea}}}} = {fm(gb['cap'], 0)}\,\mathrm{{N/mm}}\qquad \text{{DCR}} = \frac{{{fm(gb['dem'], 0)}}}{{{fm(gb['cap'], 0)}}} = \boxed{{{fm(gb['dcr'], 3)}}}"),
        'AISC 360-22 J4-4'))

# ======================================================================== 7. fatiga
C = F['ciclos']
A(r"""\section{Verificación a fatiga}
\paso{Clase de solicitación}{Ciclos de la vida: pasadas y arranques del puente.}{""" + al(
    rf"N &= {fm(C['pasadas'] / 1e5, 2)}\cdot10^5 + {fm(C['arranques'] / 1e6, 2)}\cdot10^6 = {fm(C['N'] / 1e6, 2)}\cdot10^6 > 6\cdot10^5\ \Rightarrow\ \text{{clase C}}") + r"""}{ISO 5049-1 §7.2.1; Decisión interna D-TR9}
\paso{Bulones}{Los bulones de alta resistencia pretensados con apriete controlado según §6.3 no requieren verificación a fatiga.}{}{ISO 5049-1 §7.3}
\paso{Tensiones}{Las mismas secciones y el mismo método de la estática, con las cargas del caso I sin $\nu$; los rangos se arman por llave y por correspondencia $s$, en cada esquina de la sección o punto del filete.}{""" + al(
    r"\kappa &= \frac{\sigma_{\text{otro}}}{\sigma_{\max}},\qquad \text{DCR} = \frac{|\sigma_{\max}|}{\sigma_D(\kappa)},\qquad \sigma_D \le F_y/\nu_I") + r"""}{ISO 5049-1 §7.2.2, §7.3; Decisión interna D-101}
""")
for c, t in FILAS_F:
    g = F[c]; grupo = 't.~24' if c.startswith('tpar') else ('t.~21, W1' if c.startswith('base') else 't.~21, K4')
    A(chequeo(f'Fatiga: {t}', f'llave {RET[g["inst"][0]]}, $s={"+1" if g["inst"][1] > 0 else "-1"}$; V19\\_V2 caso I', fm(g['smax'], 1) + ' MPa', fm(g['sD'], 1) + ' MPa', g['dcr']))
    A(paso('Ciclo y resistencia', '', al(
        rf"\sigma_{{\max}} &= {fm(g['smax'], 1)}\MPa,\ \sigma_{{\text{{otro}}}} = {fm(g['smin'], 1)}\MPa,\ \kappa = {fm(g['kappa'], 3)}\qquad {'\\tau' if c.startswith('tpar') else '\\sigma'}_D = \boxed{{{fm(g['sD'], 1)}\MPa}}",
        rf"\text{{DCR}} &= \boxed{{{fm(g['dcr'], 2)}}}\qquad \text{{sin }}M_y\text{{ del riel: }}{fm(F0[c]['dcr'], 2)}"),
        f'ISO 5049-1 {grupo}'))

# ======================================================================== 8. supuestos
A(r"""\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{table}[H]\centering\footnotesize\begin{tabular}{@{}lp{9.6cm}p{3.6cm}@{}}\toprule ID & Dato & Estado\\\midrule
S-UA2-1 & Filetes de 6~mm: ES en sus dos caras y HS en su cara exterior, contra la cara de la columna que mira a la junta, en todo el alto (740~mm). No se cuentan los filetes de la cara interior de HS ni los de la cara exterior de la columna (lado seguro). El CAD no tiene cordones modelados. & A verificar con el plano de soldadura\\
S-UA2-2 & Contorno y agujeros de ES y HS tal como están en el CAD (sin plano de fabricación). & A verificar con el plano\\
S-PN2 & Posición «Rueda izq.\ -- centro der.» corrida con contrapeso de 40~kN (se informa DCR$_{35}$). & A verificar\\
S-U08 & Esfuerzos del modelo con el Método de Análisis Directo de la AISC (0,8 EA, 0,8 $\tau_b$ EI). & A verificar\\
S-B01 & Precarga real del lote (factor de par $K$); la memoria usa $T_b = F_p = 155$~kN. & A verificar\\
I-ESHS1 & Demanda de la llave: todo lo que cruza la junta por el riel, salvo su compresión. & Pendiente de aprobación\\
I-ESHS2 & Bulón 10.9 como Grupo 144; $T_b=155$~kN con $D_u=1{,}0$. & Pendiente de aprobación\\
I-ESHS4 & Interacción lineal de flexión de chapas; HS sin acción compuesta. & Pendiente de aprobación\\
\bottomrule\end{tabular}\end{table}

\textbf{Pendientes}
\begin{enumerate}[nosep]
\item Corrida del modelo estructural con las llaves ES/HS, E/H y EI/HI y el empalme del riel modelados, para obtener la fuerza que pasa por esta llave (reemplaza a la I-ESHS1). Los resultados de fatiga de las chapas dependen de ella.
\item Separación de 222~mm entre los dos grupos de bulones mayor que $24t$ de HS (J3.6a).
\item Pared de la columna bajo la chapa pasante: memoria del nudo NS-10.
\end{enumerate}

\section*{Referencias}
\begin{enumerate}[nosep]
\item AISC 360-22, \emph{Specification for Structural Steel Buildings}, 1 ago 2022.
\item ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials — Part 1: Rules for the design of steel structures}.
\item IRAM-IAS U 500-42:2000 y U 500-2592:2005.
\item RISA-3D, modelo Scrapper V19 (corridas V19\_Roz y V19\_V2).
\item CAD 10.03 Scrapper, STEP del 7 dic 2026.
\end{enumerate}
""")

rc, err = d.compilar(AQUI / 'salida', 'memoria-UA2-llave-ESHS')
print('rc', rc, err[:5])
