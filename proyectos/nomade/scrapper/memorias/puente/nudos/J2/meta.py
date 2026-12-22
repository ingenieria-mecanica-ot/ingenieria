"""Textos y nombres propios del nudo NS-10 abajo para lib/memnudo.py (con nudos/J1/gen.py)."""
TIPO = 'J2'
TITULO = 'Nudo NS-10 abajo: cordón inferior junto a la unión central: resistencia y fatiga'
CORTO = 'Nudo NS-10 abajo'
ARCHIVO = 'memoria-nudo-NS-10-inf'
CUBO = 500

PIEZA = {'G9': 'chapa G9 (diagonal Pratt)', 'G2': 'chapa G2 (cruz vertical)', 'G5': 'chapa G5 (cruz de piso)'}
MODO = {'rotura': 'rotura de la barra en la ranura', 'corte_pared': 'corte de las paredes de la barra junto a la ranura', 'filete_tubo': 'filetes barra--chapa',
        'whitmore': 'sección de Whitmore', 'bloque': 'bloque de corte', 'filete_viga': 'filete con la cara de apoyo «viga»',
        'filete_col': 'filete con la cara de apoyo «columna»', 'borde_viga': 'borde junto a la «viga»', 'borde_col': 'borde junto a la «columna»'}
APOYO = {'G9': ('cordón', 'columna'), 'G2': ('transversal', 'columna'), 'G5': ('cordón', 'transversal')}
CARAS = {'cordon_sup_G9': 'Pared superior del cordón bajo G9', 'cordon_lat_G5': 'Pared lateral del cordón junto a G5',
         'TI_lat_G5': 'Pared lateral de la transversal junto a G5', 'col_G9': 'Pared de la columna junto a G9',
         'TI_sup_G2': 'Pared superior de la transversal bajo G2', 'col_G2': 'Pared de la columna junto a G2',
         'TI.filete': 'Filete transversal--cordón (K5)', 'TI.pared': 'Pared lateral del cordón bajo la transversal',
         'COL.filete': 'Filete columna--cordón (K5)', 'COL.pared': 'Pared superior del cordón bajo la columna'}


def nombre(gid):
    if gid in CARAS:
        return CARAS[gid]
    p, m = gid.split('.')
    txt = MODO[m]
    if m.endswith('viga'):
        txt = txt.replace('«viga»', APOYO[p][0])
    if m.endswith('col'):
        txt = txt.replace('«columna»', APOYO[p][1])
    return f"{PIEZA[p][0].upper()}{PIEZA[p][1:]}: {txt}"


_DET_S = {'ft': 451, 'fk5': 448, 'fcol': 448, 'fv': 451, 'fc': 451}


def _base(p, q):
    if p == 'rcord':
        return 'Cordón en las caras soldadas: pie de columna, transversal y extremos de G9 y G5 (442, K4)'
    if p == 'fk5':
        return {'TI': 'Filete transversal--cordón', 'COL': 'Filete columna--cordón'}[q]
    if p == 'ft':
        return f'Filetes barra--{q}'
    if p == 'fv':
        return f'Filete {q}--{APOYO[q][0]}'
    if p == 'fc':
        return f'Filete {q}--{APOYO[q][1]}'
    if p == 'tr':
        return f'Barra de {q} en el fin de la ranura (443, K4)'


def familia_fat(k):
    p, q = k.split('@')
    if p[:-1] in _DET_S and p[-1] in 'sl':
        b = _base(p[:-1], q)
        return b + (f' -- tensión normal ({_DET_S[p[:-1]]}, K4)' if p[-1] == 's' else ' -- corte')
    return _base(p, q)


def detalle(k):
    p = k.split('@')[0]
    if p[:-1] in _DET_S and p[-1] == 's':
        return f'ISO 5049-1 §7.3, t.21 con t.18 n.º {_DET_S[p[:-1]]} (K4), clase C; techo $F_y/1{{,}}5$'
    if p[:-1] in _DET_S and p[-1] == 'l':
        return 'ISO 5049-1 §7.3, t.24 (corte en filetes, clase C)'
    if p == 'rcord':
        return 'ISO 5049-1 t.18 n.º 442 (K4), clase C; techo $F_y/1{,}5$'
    return 'ISO 5049-1 t.18 n.º 443 (K4), clase C; techo $F_y/1{,}5$'


OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo NS-10 abajo del puente recuperador: nudo del cordón inferior 120$\times$120 junto a la unión central, donde llegan la columna 80$\times$80 de la llave, la diagonal Pratt 80$\times$80, la transversal 80$\times$80, la cruz vertical y la cruz de piso 50$\times$50. Son cuatro nudos, uno en cada esquina inferior de la unión central.

\begin{itemize}[nosep]
\item \textbf{Piezas:} chapa G9 (diagonal, sobre la cara superior del cordón y contra la columna), chapa G2 (cruz vertical, sobre la transversal y contra la columna), chapa G5 (cruz de piso, contra la cara lateral del cordón y la transversal), todas de 6,35~mm, y filetes de 6~mm. La columna y la transversal van soldadas directo sobre el cordón.
\item \textbf{Modos de falla:} barra (rotura en la ranura, corte de paredes), filetes barra--chapa, chapa (Whitmore, bloque de corte, bordes), filetes de interfaz, paredes de tubo cargadas por chapas y por barras, y fatiga de filetes y metal base.
\item \textbf{Fuera del alcance:} la junta abulonada del cordón HI/EI y la llave de la columna (memorias de uniones abulonadas) y las barras en su tramo libre (memoria de barras).
\end{itemize}
"""

DATOS = r"""La geometría sale del STEP del CAD (7 dic 2026): contornos de las chapas en su plano, solapes y ángulos medidos sobre el sólido, con origen en el punto de trabajo (cruce de los ejes de las barras en el CAD). Los cuatro nudos son iguales salvo simetría.

\begin{itemize}[nosep]
\item \textbf{Cruz vertical:} en el CAD es un tubo 50$\times$50 (piezas CVCUP y CVL-UP); en el modelo estructural, 80$\times$80. La chapa y sus filetes se verifican con el tubo del CAD y los esfuerzos del modelo tal cual. \hfill\textit{Interpretación I-J1}
\item \textbf{Extremo del cordón:} cada mitad del cordón termina en la unión central, en el borde de la columna; por dentro lo cruzan las chapas HI de la junta, que no son tapa. La columna y la transversal quedan en el extremo ($l_{end} = 0$) y G9 y G5 a 80~mm. Por debajo de la distancia mínima de la ec.~K1-7 la resistencia de la pared se reduce al 50\,\%. \hfill\textit{AISC 360-22 K1.4; Interpretación I-J2}
\end{itemize}
"""

DEMANDA = r"""Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo I/J, ejes locales), tal cual. Para cada chequeo se recorren los 4 nudos, las 7 posiciones del carro y todas las combinaciones de la estática (casos I, II con $\pm$ rozamiento y III); se informa la combinación de mayor relación.

\begin{itemize}[nosep]
\item \textbf{Barras de alma} (diagonal, cruces): axil y corte del extremo; sin momentos ni torsión de extremo. \hfill\textit{Decisión interna D-107}
\item \textbf{Chapas:} el axil de la barra se reparte entre las dos caras de apoyo por el método de fuerza uniforme (UFM); el corte del extremo, trasladado al extremo del tubo, va a la interfaz más rígida («viga»). \hfill\textit{Decisiones internas D-90, D-91, D-106}
\item \textbf{Columna y transversal:} todos sus esfuerzos de extremo, trasladados a la cara del cordón.
\item \textbf{Barras del modelo:} los roles se asignan por dirección; en $x = +63$ el modelo rotula la transversal y una cruz vertical con grupos de otras barras.
\item \textbf{Fatiga:} las mismas magnitudes con el caso~I del modelo V19\_V2 dividido por 1,5; el cordón con la tensión normal en el eje de cada cara en las estaciones del modelo vecinas al nudo, a los dos lados (hacia la unión central y hacia el tramo).
\end{itemize}
"""

SUPUESTOS_PORTADA = ('S-046 (radios de los tubos), S-048 (corrimiento STEP--RISA), S-U08 (análisis directo), '
                     'S-PN2 (una posición corrida con 40~kN), I-J1 (cruz vertical 50 en el CAD y 80 en el modelo), I-J2 (extremo del cordón no reforzado), S-J3 (filetes de G9 junto a la junta).')

SUPUESTOS = [
    r'S-046 & Radios de los tubos & exterior $2t$, interior $t$ & Criterio de cálculo & a verificar',
    r'S-048 & Corrimiento STEP--modelo & 56~mm & Alineación de la columna extrema & a verificar',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Tercero: control de reacciones & a definir',
    r'I-J1 & Cruz vertical del pórtico central & tubo 50$\times$50 (CAD) con esfuerzos del modelo (80$\times$80) & CAD y modelo estructural difieren & a definir',
    r'I-J2 & Extremo del cordón en la unión central & no reforzado: 50\,\% (K1.4) & Las chapas HI no son tapa & a definir',
    r'S-J3 & Filetes de G9 contra la columna y el cordón & 6~mm en todo el largo & Las chapas HI de la junta quedan a 4,2~mm de cada cara de G9 & a verificar',
]

PROPUESTA = r"""
\section{Pendientes}\label{sec:pend}
\begin{enumerate}[nosep]
\item \textbf{Fatiga del cordón junto a la unión central: no verifica.} El metal base del cordón en el pie de la columna y de la transversal (t.18 n.º 442, K4) supera la tensión admisible de la clase C en el tramo del modelo entre el nudo y la unión central, con y sin la posición corrida con 40~kN (tabla de fatiga). Se requiere una decisión sobre el detalle de esa soldadura antes de emitir el nudo. \hfill\textit{Decisión pendiente}
\item \textbf{Cruz vertical del pórtico central:} el modelo estructural la representa como 80$\times$80 y el CAD como 50$\times$50; se requiere definir cuál es la real y, si es 50$\times$50, una corrida del modelo con esa sección. \hfill\textit{Interpretación I-J1}
\item \textbf{Filetes de G9:} las chapas HI de la junta quedan a 4,2~mm de cada cara de G9, menos que el cateto de 6~mm; se requiere confirmar en el taller la soldadura real de G9 contra el cordón y la columna. \hfill\textit{Supuesto S-J3}
\end{enumerate}
"""


# ---- chapa en el extremo de la barra soldada (sección de Whitmore): ISO 5049-1 t.18 n.º 345
# (elemento en cuyo extremo se fijan piezas de unión con filete; extremo del cordón de calidad especial, D-11)
_fam_gw, _det_gw = familia_fat, detalle


def familia_fat(k):
    p, q = k.split('@')
    if p == 'gw':
        nom = globals().get('NOMCH', {}).get(q, 'chapa ' + q.rstrip('+-'))
        return f'{nom[0].upper() + nom[1:]}: chapa en el extremo de la barra, sección de Whitmore (345, K3)'
    return _fam_gw(k)


def detalle(k):
    if k.split('@')[0] == 'gw':
        return 'ISO 5049-1 t.18 n.º 345 (K3, extremo del filete de calidad especial), clase C; techo $F_y/1{,}5$; Decisión interna D-11'
    return _det_gw(k)
REV2 = 'Emisión con el extremo no reforzado de AISC 360-22 K1.4 y el ancho de Whitmore centrado en el eje de la barra.'
