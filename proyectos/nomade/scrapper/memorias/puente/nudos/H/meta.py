"""Textos y nombres propios del nudo NS-8 para lib/memnudo.py."""
TIPO = 'H'
TITULO = 'Nudo NS-8: inferior de cabecera sobre la testera (IDEA «BLT + BS»): soldaduras de las barras'
CORTO = 'Nudo NS-8'
ARCHIVO = 'memoria-nudo-NS-8'
CUBO = 660

PIEZA = {'GP': 'chapa BLT-G2 (diagonal Pratt)', 'GX': 'chapa BLT-G1 (cruz de piso)', 'GS': 'chapa BS-G1 (saliente)',
         'GV': 'chapa BS-G2 (cruz vertical)'}
MODO = {'rotura': 'rotura de la barra en la ranura', 'corte_pared': 'corte de las paredes de la barra junto a la ranura',
        'filete_tubo': 'filetes barra--chapa', 'whitmore': 'sección de Whitmore', 'bloque': 'bloque de corte',
        'filete_viga': 'filete con la cara de apoyo «viga»', 'filete_col': 'filete con la cara de apoyo «columna»',
        'borde_viga': 'borde junto a la «viga»', 'borde_col': 'borde junto a la «columna»'}
APOYO = {'GP': ('larguero', 'placa BLT-G'), 'GX': ('larguero', 'placa BLT-G'), 'GS': ('placa BS-G', 'columna'),
         'GV': ('placa BS-G', 'columna')}
CARAS = {'LAR_sup_GP': 'Pared superior del larguero bajo BLT-G2', 'LAR_lat_GX': 'Pared lateral del larguero junto a BLT-G1',
         'COL_GS': 'Pared de la columna junto a BS-G1', 'COL_GV': 'Pared de la columna junto a BS-G2',
         'PGP.punz': 'Corte de la pared del larguero a los lados de BLT-G2', 'PGX.punz': 'Corte de la pared del larguero a los lados de BLT-G1',
         'PGS.punz': 'Corte de la pared de la columna a los lados de BS-G1', 'PGV.punz': 'Corte de la pared de la columna a los lados de BS-G2',
         'LAR.filete_tope': 'Filete perimetral larguero--placa BLT-G', 'COL.filete_tope': 'Filete perimetral columna--placa BS-G'}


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


_DET_S = {'ft': 451, 'fp': 448, 'fv': 451, 'fc': 451}
_TUBO = {'L': 'larguero', 'C': 'columna'}
NOMCH = {'GP': 'BLT-G2', 'GX': 'BLT-G1', 'GS': 'BS-G1', 'GV': 'BS-G2'}


def _parte(k):
    p, q = k.split('@')
    if p[:-1] in _DET_S and p[-1] in 'sl':
        return p[:-1], p[-1], q
    return p, None, q


def _prop(k):
    p, q = k.split('@')
    return int(p[1:-3]) if p.startswith('P') and p[1].isdigit() else None


def familia_fat(k):
    hp = _prop(k)
    if hp:
        return f'PROPUESTA: filete {NOMCH[k.split("@")[1]]}--larguero de {hp} mm -- tensión normal (451, K4)'
    p, c, q = _parte(k)
    if p == 'rtub':
        return f"{_TUBO[q[0]].capitalize()} en los extremos de sus chapas (442, K4)"
    if p == 'tr':
        return f"Barra en {NOMCH[q]}, fin de la ranura (443, K4)"
    if p == 'ft':
        base = f'Filetes barra--{NOMCH[q]}'
    elif p == 'fv':
        base = f'Filete {NOMCH[q]}--{APOYO[q][0]}'
    elif p == 'fc':
        base = f'Filete {NOMCH[q]}--{APOYO[q][1]}'
    else:
        base = f'Filete perimetral {_TUBO[q]}--placa'
    return base + (f' -- tensión normal ({_DET_S[p]}, K4)' if c == 's' else ' -- corte')


def detalle(k):
    if _prop(k):
        return f'ISO 5049-1 §7.3, t.21 con t.18 n.º 451 (K4), clase C; cateto {_prop(k)}~mm (Decisión interna D-108)'
    p, c, q = _parte(k)
    if p == 'rtub':
        return 'ISO 5049-1 t.18 n.º 442 (K4), clase C; techo $F_y/1{,}5$'
    if p == 'tr':
        return 'ISO 5049-1 t.18 n.º 443 (K4), clase C; techo $F_y/1{,}5$'
    if c == 's':
        return f'ISO 5049-1 §7.3, t.21 con t.18 n.º {_DET_S[p]} (K4), clase C; techo $F_y/1{{,}}5$'
    return 'ISO 5049-1 §7.3, t.24 (corte en filetes, clase C)'


OBJETO = r"""Se verifican a resistencia estática y a fatiga las soldaduras de las barras del nudo NS-8 del puente recuperador: nudo inferior de cabecera, sobre la testera, donde llegan el larguero 120$\times$120, la columna 80$\times$80, la diagonal Pratt 80$\times$80, la cruz vertical 80$\times$80, la cruz de piso 50$\times$50 y el saliente 50$\times$50.

\begin{itemize}[nosep]
\item \textbf{Piezas:} larguero a tope contra la placa BLT-G y columna a tope sobre la placa BS-G (filete perimetral); chapas de 12,7~mm BLT-G2 (diagonal), BLT-G1 (cruz de piso), BS-G1 (saliente) y BS-G2 (cruz vertical) con la barra ranurada; filetes de 6~mm, salvo los dos de BLT-G2 contra la placa BLT-G, de 8~mm (Decisión interna D-132).
\item \textbf{Modos de falla:} barra en la ranura (rotura, corte de paredes), filetes barra--chapa, chapa frente a la barra (Whitmore, bloque de corte, bordes), filetes de cada chapa con sus dos apoyos (larguero o columna, y placa BLT-G o BS-G), paredes de larguero y columna bajo las chapas, filetes perimetrales a tope.
\item \textbf{Frontera:} los rigidizadores N1, las placas G y UT, los bulones, las roscas de la base y la soldadura con la testera son de las memorias de la brida lateral BLT y de la brida superior BS. La brida del refuerzo BSR no llega a este nudo.
\item \textbf{Fuera del alcance:} las barras en su tramo libre (memoria de barras del puente).
\end{itemize}
"""

DATOS = r"""La geometría sale del STEP del CAD (7 dic 2026), esquina $x<0$, $z<0$: contornos de las chapas en su plano, solapes y ángulos medidos sobre el sólido. El punto de trabajo (PT) es la intersección de los ejes del larguero y de la columna; los ejes de las cuatro barras ranuradas pasan por él (desvío medido menor que 1~mm). Los 4 nudos del tipo son iguales salvo simetría. Códigos de chapa en tablas y esquemas: GP = BLT-G2 (diagonal Pratt), GX = BLT-G1 (cruz de piso), GS = BS-G1 (saliente), GV = BS-G2 (cruz vertical). Los filetes de interfaz cubren solo el tramo de borde en contacto con su apoyo: las placas BLT-G y BS-G terminan antes que las chapas BLT-G2, BLT-G1 y BS-G1.

\begin{table}[H]\centering\small\caption{Tubos a tope (CAD, mm).}
\begin{tabular}{@{}lccc@{}}\toprule Tubo & Sección & Placa de apoyo & Del PT a la cara soldada\\\midrule
Larguero & 120$\times$120$\times$6,35 & BLT-G (12,7) & 185,5\\
Columna & 80$\times$80$\times$6,35 & BS-G (12,7) & 244,4\\\bottomrule\end{tabular}\end{table}
"""

DEMANDA = r"""Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo I/J, ejes locales), tal cual. Para cada chequeo se recorren los 4 nudos, las 7 posiciones del carro y todas las combinaciones de la estática (casos I, II con $\pm$ rozamiento y III); se informa la combinación de mayor relación.

\begin{itemize}[nosep]
\item \textbf{Barras de alma} (diagonal Pratt, cruz de piso, cruz vertical): axil y cortes del extremo; momentos y torsión nulos. \hfill\textit{Decisión interna D-107}
\item \textbf{Chapas:} el axil de la barra se reparte entre las dos caras de apoyo por el método de fuerza uniforme (UFM). El corte, la torsión y los momentos del extremo, trasladados al extremo del tubo, van a la interfaz «viga»: el larguero en BLT-G1 y BLT-G2 (como el cordón en el nudo NS-2), la placa BS-G en BS-G1 y BS-G2. \hfill\textit{Decisión interna D-91, D-107; Interpretación I-H1}
\item \textbf{Control de equilibrio:} en cada chapa, la suma de las acciones sobre sus dos apoyos iguala la acción de la barra (error menor que $10^{-6}$).
\item \textbf{Filetes perimetrales a tope:} esfuerzo de extremo del larguero (o de la columna) en el PT más lo que le descargan sus dos chapas por la interfaz, trasladados al baricentro del filete. Los rigidizadores N1 junto a la columna no se cuentan. \hfill\textit{Interpretación I-H3}
\item \textbf{Fatiga:} las mismas magnitudes con el caso~I del modelo V19\_V2 dividido por 1,5; larguero y columna con la tensión normal en el eje de sus cuatro caras en las estaciones del modelo vecinas al nudo.
\end{itemize}
"""

SUPUESTOS_PORTADA = ('S-046 (radios de los tubos), S-048 (corrimiento STEP--RISA), S-U08 (análisis directo), '
                     'S-PN2 (una posición corrida con 40~kN); interpretaciones I-H1 a I-H4.')

SUPUESTOS = [
    r'S-046 & Radios de los tubos & exterior $2t$, interior $t$ & Criterio de cálculo & a verificar',
    r'S-048 & Corrimiento STEP--modelo & 56~mm (PT del CAD contra nudo del modelo) & Alineación de la columna extrema & a verificar',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Tercero: control de reacciones & a definir',
    r'I-H1 & Interfaz que recibe el momento (D-91) & larguero en BLT-G1 y BLT-G2; placa BS-G en BS-G1 y BS-G2 & Interpretación de D-91 & a aprobar',
    r'I-H2 & Chapas de 12,7 sobre paredes de 5,9 & superan el límite de DG 24 ec.~7-1; se verifica el corte de la pared con la fuerza real & Interpretación de DG 24 ec.~7-1 & a aprobar',
    r'I-H3 & Rigidizadores N1 de la columna & sin carga en el filete perimetral & Lado seguro & a aprobar',
    r'I-H4 & Momento de cierre de BLT-G2 & repartido entre larguero y placa BLT-G: 0,8 del camino entre $\bar\beta$ y excentricidades mínimas & Manual AISC 15.ª, parte 13 & aprobado (D-132)',
]


def _propuesta():
    """Texto de pendientes con los valores de datos.json (calc.py)."""
    import json
    from pathlib import Path
    D = json.load(open(Path(__file__).resolve().parent / 'datos.json'))
    f, e = D['fatiga'], D['estatica']
    c = lambda x: f"{x:.2f}".replace('.', '{,}')
    c1 = lambda x: f"{abs(x):.1f}".replace('.', '{,}')
    filas = [(f'6~mm (CAD)', f['fvs@GP'])] + [(f'{h}~mm', f[f'P{h}fvs@GP']) for h in (8, 10)]
    tab = '\n'.join(f"{a} & {c1(r['smax'])} & {c1(r['cap'])} & {c(r['dcr'])}\\\\" for a, r in filas)
    up = e['PGP.punz']
    return r"""
\section{Pendientes y propuesta}\label{sec:prop}
Dos verificaciones no cumplen, las dos en la chapa BLT-G2 de la diagonal Pratt, sobre la cara superior del larguero.

\begin{enumerate}[nosep]
\item \textbf{Fatiga del filete BLT-G2--larguero} (tensión normal $\sigma_\perp$, t.18 n.º 451, K4): $U = """ + c(f['fvs@GP']['dcr']) + r"""$ con cateto 6~mm. La calidad especial no tiene caso K3 para filetes de chapa sobre la pared de un tubo (n.º 348 es de barras tubulares; n.º 351 pide doble bisel). Se aplica el aumento de garganta de la Decisión interna D-108: $\sigma_\perp$ baja con $1/a$.
\item \textbf{Corte de la pared del larguero a los lados de BLT-G2}: $U = """ + f"{up['dcr']:.3f}".replace('.', '{,}') + r"""$. No depende del cateto: depende del espesor de la pared y del reparto de la Interpretación I-H1.
\end{enumerate}

\begin{table}[H]\centering\small\caption{Propuesta para el filete BLT-G2--larguero (fatiga, misma serie de combinaciones).}
\begin{tabular}{@{}lccc@{}}\toprule Cateto & $\sigma_{\max}$ [MPa] & $\sigma_D$ [MPa] & $U$\\\midrule
""" + tab + r"""
\bottomrule\end{tabular}\end{table}

Queda abierto hasta su definición (Decisión interna D-81): cateto del filete BLT-G2--larguero e Interpretaciones I-H1 e I-H2.
"""


if __import__("os").environ.get('PUENTE_FATIGA') == '1':
    PROPUESTA = _propuesta()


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
REV2 = 'Emisión con el momento de la chapa sobre la pared del larguero según AISC DG 24.\\\\\n3 & 22 dic 2026 & Emisión con filetes de 8~mm entre BLT-G2 y la placa BLT-G.'
REV = '3'

FILETES = r'Filetes de 6~mm, salvo el de la chapa BLT-G2 contra la placa BLT-G, de 8~mm; electrodo E70 ($F_{EXX} = 480$~MPa). \hfill\textit{Decisión interna D-94, D-132}'
