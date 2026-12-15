"""Textos y nombres propios del nudo tipo A para lib/memnudo.py."""
TIPO = 'B'
TITULO = 'Nudo tipo B: resistencia y fatiga'
CORTO = 'Nudo B del riel HEB 120'
ARCHIVO = 'memoria-nudo-B'

PIEZA = {'G8': 'chapa G8 (diagonal Pratt)', 'G4': 'chapa G4 (cruz vertical)', 'G5': 'chapa G5 (cruz horizontal)'}
MODO = {'rotura': 'rotura de la barra en la ranura', 'corte_pared': 'corte de las paredes de la barra junto a la ranura', 'filete_tubo': 'filetes barra--chapa', 'whitmore': 'sección de Whitmore',
        'bloque': 'bloque de corte', 'filete_viga': 'filete con la cara de apoyo «viga»', 'filete_col': 'filete con la cara de apoyo «columna»',
        'borde_viga': 'borde junto a la «viga»', 'borde_col': 'borde junto a la «columna»'}
APOYO = {'G8': ('riel', 'columna'), 'G4': ('transversal', 'columna'), 'G5': ('riel', 'transversal')}
CARAS = {'alma_G8±': 'Alma del HEB sobre G8 (J10)', 'rala_G5±': 'Chapa de cierre R-ALA bajo G5', 'alma_COL': 'Alma del HEB sobre la columna (J10)',
         'COL.filete_perim': 'Filete columna--ala del HEB',
         'TI_lat_G5±': 'Pared lateral de la transversal bajo G5', 'col_G8±': 'Pared de la columna junto a G8',
         'TI_inf_G4': 'Pared inferior de la transversal bajo G4', 'col_G4': 'Pared de la columna junto a G4',
         'TI.filete': 'Filete transversal--R-ALA (K5)', 'TI.pared': 'Chapa R-ALA bajo la transversal',}


def nombre(gid):
    if gid in CARAS:
        return CARAS[gid]
    p, m = gid.split('.')
    base = p.rstrip('±')
    txt = MODO[m]
    if m.endswith('viga'):
        txt = txt.replace('«viga»', APOYO[base][0])
    if m.endswith('col'):
        txt = txt.replace('«columna»', APOYO[base][1])
    return f"{PIEZA[base][0].upper()}{PIEZA[base][1:]}: {txt}"


FAM = {'ft': 'Filetes barra--chapa', 'fv': 'Filete chapa--', 'fc': 'Filete chapa--', 'tr': 'Barra en el fin de la ranura (443, K4)'}


def familia_fat(k):
    p, q = k.split('@')
    if p == 'rcord':
        return 'Riel HEB en el extremo de G8 y G5, hoy (442, K4)'
    if p == 'pcord':
        return 'PROPUESTA: extremo redondeado y amolado (342, K3)'
    if p == 'fk5':
        return 'Filete transversal--R-ALA'
    if p == 'fcol':
        return 'Filete columna--ala del HEB'
    g = q.rstrip('+-')
    if p == 'ft':
        return f'Filetes barra--{g}'
    if p == 'fv':
        return f'Filete {g}--{APOYO[g][0]}'
    if p == 'fc':
        return f'Filete {g}--{APOYO[g][1]}'
    if p == 'tr':
        return f'Barra de {g} en el fin de la ranura (443, K4)'


def detalle(k):
    p = k.split('@')[0]
    if p in ('ft', 'fv', 'fc', 'fk5', 'fcol'):
        return 'ISO 5049-1 t.24 (corte en filetes, clase C)'
    if p == 'rcord':
        return 'ISO 5049-1 t.18 n.º 442 (K4), clase C; techo $F_y/1{,}5$'
    if p == 'pcord':
        return 'ISO 5049-1 t.18 n.º 342 (K3), clase C; techo $F_y/1{,}5$'
    return 'ISO 5049-1 t.18 n.º 443 (K4), clase C; techo $F_y/1{,}5$'


OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo tipo B del puente recuperador: nudo del riel HEB 120 (cordón superior) donde llegan la columna 50$\times$50, las dos diagonales Pratt 80$\times$80, la transversal 80$\times$80 y tres cruces 50$\times$50 (una vertical y dos horizontales). El HEB está cerrado del lado interior con la chapa R-ALA (6,35~mm) y lleva el diafragma R-AL en el nudo.

\begin{itemize}[nosep]
\item \textbf{Piezas:} dos chapas G8 bajo el ala inferior (una por diagonal), una chapa G4 (cruz vertical), dos chapas G5 sobre R-ALA (cruces horizontales), todas de 6,35~mm, y filetes de 6~mm.
\item \textbf{Modos de falla:} barra (rotura en la ranura), filetes barra--chapa, chapa (Whitmore, bloque de corte, bordes), filetes de interfaz, alma del HEB bajo cargas concentradas, chapa R-ALA y paredes de tubo cargadas, filete de la columna, y fatiga de filetes y metal base.
\item \textbf{Fuera del alcance:} las barras en su tramo libre y el riel entre nudos (memoria de barras del puente), las uniones abulonadas.
\end{itemize}
"""

DATOS = r"""La geometría sale del STEP del CAD (7 dic 2026): contornos de las chapas en su plano, solapes y ángulos medidos sobre el sólido, con origen en el punto de trabajo (intersección de ejes del modelo estructural). Los 16 nudos del tipo son iguales salvo simetría. La chapa R-ALA se verifica como la pared de un tubo de 120~mm de lado y 6,35~mm de espesor, sin contar el diafragma R-AL (del lado seguro).

"""

DEMANDA = r"""Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo I/J, ejes locales), tal cual. Para cada chequeo se recorren los 16 nudos, las 7 posiciones del carro y todas las combinaciones de la estática (casos I, II con $\pm$ rozamiento y III); se informa la combinación de mayor relación.

\begin{itemize}[nosep]
\item \textbf{Chapas:} el axil de la barra se reparte entre las dos caras de apoyo por el método de fuerza uniforme (UFM). El corte, la torsión y los momentos del extremo, trasladados al extremo del tubo, van a la interfaz más rígida («viga»).
\item \textbf{Barras sobre una cara:} axil y momentos del extremo, trasladados a la cara.
\item \textbf{Fatiga:} las mismas magnitudes con el caso~I del modelo V19\_V2 dividido por 1,5; el riel con sus tensiones de esquina en las estaciones del modelo vecinas al nudo.
\end{itemize}
"""

PROPUESTA_G8 = r"""
\subsection{Chapa G8: momento fuera de su plano}\label{sec:propg8}
La sección de Whitmore de G8 no verifica por el momento fuera del plano que la diagonal Pratt le transmite en su extremo (modelo estructural con nudos rígidos): la chapa de 6,35~mm resiste fuera de su plano solo $\phi M_{op} = 0{,}34$~kN·m. Dos alternativas, a decidir:
\begin{enumerate}[nosep]
\item \textbf{Nervio:} chapa de 6,35~mm soldada perpendicular a G8, a lo largo del eje de la diagonal, entre el extremo del tubo y el ala del HEB (una por cara). Sin rediseño del resto; se suelda sobre lo fabricado.
\item \textbf{Modelo:} liberar en el modelo estructural el giro fuera del plano en el extremo de las diagonales Pratt (la chapa no da empotramiento en esa dirección) y verificar las barras con esa corrida.
\end{enumerate}
\hfill\textit{Decisión pendiente}
"""

SUPUESTOS_PORTADA = ('S-046 (radios de los tubos), S-048 (corrimiento STEP--RISA), S-U08 (análisis directo), S-PN1 (estación del cordón), '
                     'S-PN2 (una posición corrida con 40~kN). La chapa G8 no verifica a resistencia (sección~\\ref{sec:propg8}) y el riel en el extremo de las chapas G8 y G5 no verifica a fatiga hoy: '
                     'la propuesta de la sección~\\ref{sec:prop} requiere la aprobación de la Decisión interna D-53.')

SUPUESTOS = [
    r'S-046 & Radios de los tubos & exterior $2t$, interior $t$ & Criterio de cálculo & a verificar',
    r'S-048 & Corrimiento STEP--modelo & 56~mm & Alineación de la columna extrema & a verificar',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN1 & Tensión del cordón en el extremo de una chapa & mayor de las dos estaciones vecinas & Sin interpolar (norma §6.8) & a definir',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Tercero: control de reacciones & a definir',
]

PROPUESTA = PROPUESTA_G8 + r"""
\subsection{Propuesta para el riel en el extremo de las chapas}\label{sec:prop}
Hoy los extremos de G8 (bajo el ala inferior) y de G5 (sobre R-ALA) terminan a escuadra sobre el riel: detalle 442 (K4) de la t.18. La propuesta, sin rediseño y aplicable a lo ya fabricado, es cortar la esquina de la chapa con radio $R \ge 50$~mm tangente al cordón y amolar el filete en la transición: detalle 342 (K3). \hfill\textit{Decisión interna D-53 (a aprobar)}

\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.03cm,y=0.03cm]
\begin{scope}
\fill[acero!20] (0,0) rectangle (160,-40); \draw (0,0) -- (160,0); \node[font=\scriptsize] at (80,-20) {riel HEB 120};
\fill[acero!45] (10,0) -- (100,0) -- (100,72) -- (10,72) -- cycle; \draw (10,0) -- (100,0) -- (100,72) -- (10,72);
\fill[red] (100,0) circle (3); \node[font=\scriptsize,red,right] at (102,8) {442 (K4)};
\node[font=\bfseries\small] at (80,95) {HOY};
\end{scope}
\begin{scope}[xshift=210]
\fill[acero!20] (0,0) rectangle (160,-40); \draw (0,0) -- (160,0); \node[font=\scriptsize] at (80,-20) {riel HEB 120};
\fill[acero!45] (10,0) -- (135,0) arc (-90:-180:60 and 60) -- (75,72) -- (10,72) -- cycle;
\draw (10,0) -- (135,0); \draw (135,0) arc (-90:-180:60); \draw (75,60) -- (75,72) -- (10,72);
\fill[grua] (135,0) circle (3); \node[font=\scriptsize,grua,right] at (137,8) {342 (K3), $R \ge 50$, amolado};
\node[font=\bfseries\small] at (80,95) {PROPUESTA};
\end{scope}
\end{tikzpicture}
\caption{Extremo de la chapa sobre el riel: hoy a escuadra; propuesta con radio tangente y filete amolado. Esquemático.}\end{figure}
"""


# ---- filetes: tensión normal σ⊥ (sufijo s) y corte en el plano de la cara (sufijo l), ISO 5049-1 §7.3
_FIL = ('ft', 'fv', 'fc', 'fk5', 'fcol')
_DET_S = {'ft': 448, 'fk5': 448, 'fcol': 448, 'fv': 451, 'fc': 451}
_fam0, _det0 = familia_fat, detalle


def _parte(k):
    p, q = k.split('@')
    if p[:-1] in _FIL and p[-1] in 'sl':
        return p[:-1], p[-1], q
    return p, None, q


def familia_fat(k):
    p, c, q = _parte(k)
    if c is None:
        return _fam0(k)
    base = _fam0(p + '@' + q)
    return base + (f' -- tensión normal ({_DET_S[p]}, K4)' if c == 's' else ' -- corte')


def detalle(k):
    p, c, q = _parte(k)
    if c is None:
        return _det0(k)
    if c == 's':
        return f'ISO 5049-1 §7.3, t.21 con t.18 n.º {_DET_S[p]} (K4), clase C; techo $F_y/1{{,}}5$'
    return 'ISO 5049-1 §7.3, t.24 (corte en filetes, clase C)'
