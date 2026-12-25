"""Textos y nombres propios del nudo NS-2 para lib/memnudo.py."""
TIPO = 'A'
TITULO = 'Nudo NS-2: inferior intermedio sobre el larguero: resistencia y fatiga'
CORTO = 'Nudo NS-2'
ARCHIVO = 'memoria-nudo-NS-2'

PIEZA = {'G8': 'chapa G8 (diagonal Pratt)', 'G3': 'chapa G3 (cruz vertical)', 'G5': 'chapa G5 (cruz horizontal)'}
MODO = {'rotura': 'rotura de la barra en la ranura', 'corte_pared': 'corte de las paredes de la barra junto a la ranura', 'filete_tubo': 'filetes barra--chapa', 'whitmore': 'sección de Whitmore',
        'bloque': 'bloque de corte', 'filete_viga': 'filete con la cara de apoyo «viga»', 'filete_col': 'filete con la cara de apoyo «columna»',
        'borde_viga': 'borde junto a la «viga»', 'borde_col': 'borde junto a la «columna»'}
APOYO = {'G8': ('cordón', 'columna'), 'G3': ('transversal', 'columna'), 'G5': ('cordón', 'transversal')}
CARAS = {'cordon_sup_G8±': 'Pared superior del cordón bajo G8', 'cordon_lat_G5±': 'Pared lateral del cordón bajo G5',
         'TI_lat_G5±': 'Pared lateral de la transversal bajo G5', 'col_G8±': 'Pared de la columna junto a G8',
         'TI_sup_G3': 'Pared superior de la transversal bajo G3', 'col_G3': 'Pared de la columna junto a G3',
         'TI.filete': 'Filete transversal--cordón (K5)', 'TI.pared': 'Pared del cordón bajo la transversal',
         'COL.filete': 'Filete columna--cordón (K5)', 'COL.pared': 'Pared del cordón bajo la columna'}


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
        return 'Cordón en las caras soldadas: extremos de G8 y G5, pie de columna y transversal (442, K4)'
    if p == 'fk5':
        return {'TI': 'Filete transversal--cordón', 'COL': 'Filete columna--cordón'}[q]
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
    if p in ('ft', 'fv', 'fc', 'fk5'):
        return 'ISO 5049-1 t.24 (corte en filetes, clase C)'
    if p == 'rcord':
        return 'ISO 5049-1 t.18 n.º 442 (K4), clase C; techo $F_y/1{,}5$'
    return 'ISO 5049-1 t.18 n.º 443 (K4), clase C; techo $F_y/1{,}5$'


OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo NS-2 del puente recuperador: nudo del cordón inferior 120$\times$120 donde llegan la columna 50$\times$50, las dos diagonales Pratt 80$\times$80, la transversal 80$\times$80 y tres cruces 50$\times$50 (una vertical y dos horizontales).

\begin{itemize}[nosep]
\item \textbf{Piezas:} dos chapas G8 (una por diagonal), una chapa G3 (cruz vertical), dos chapas G5 (cruces horizontales), todas de 6,35~mm, y los filetes de 6~mm entre tubos y chapas.
\item \textbf{Modos de falla:} barra (rotura en la ranura), filetes barra--chapa, chapa (Whitmore, bloque de corte, bordes), filetes de interfaz, paredes de tubo cargadas por chapas y por barras, y fatiga de filetes y metal base.
\item \textbf{Fuera del alcance:} las barras en su tramo libre (memoria de barras del puente) y las uniones abulonadas.
\end{itemize}
"""

DATOS = r"""La geometría sale del STEP del CAD (7 dic 2026): contornos de las chapas en su plano, solapes y ángulos medidos sobre el sólido, con origen en el punto de trabajo (intersección de ejes del modelo estructural). Los 16 nudos del tipo son iguales salvo simetría.

"""

DEMANDA = r"""Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo I/J, ejes locales), tal cual. Para cada chequeo se recorren los 16 nudos, las 7 posiciones del carro y todas las combinaciones de la estática (casos I, II con $\pm$ rozamiento y III); se informa la combinación de mayor relación.

\begin{itemize}[nosep]
\item \textbf{Chapas:} el axil de la barra se reparte entre las dos caras de apoyo por el método de fuerza uniforme (UFM). El corte, la torsión y los momentos del extremo, trasladados al extremo del tubo, van a la interfaz más rígida («viga»).
\item \textbf{Barras sobre la cara de un tubo:} axil y momentos del extremo, trasladados a la cara del tubo.
\item \textbf{Fatiga:} las mismas magnitudes con el caso~I del modelo V19\_V2 dividido por 1,5; el cordón con la tensión normal en el eje de cada cara en las estaciones del modelo vecinas al nudo.
\end{itemize}
"""

SUPUESTOS_PORTADA = ('S-046 (radios de los tubos), S-048 (corrimiento STEP--RISA), S-U08 (análisis directo), '
                     'S-PN2 (una posición corrida con 40~kN).')

SUPUESTOS = [
    r'S-046 & Radios de los tubos & exterior $2t$, interior $t$ & Criterio de cálculo & a verificar',
    r'S-048 & Corrimiento STEP--modelo & 56~mm & Alineación de la columna extrema & a verificar',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Tercero: control de reacciones & a definir',
]




# ---- filetes: tensión normal σ⊥ (sufijo s) y corte en el plano de la cara (sufijo l), ISO 5049-1 §7.3
_FIL = ('ft', 'fv', 'fc', 'fk5', 'fcol')
_DET_S = {'ft': 451, 'fk5': 448, 'fcol': 448, 'fv': 451, 'fc': 451}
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
REV2 = 'Emisión con el ancho de Whitmore centrado en el eje de la barra.'
