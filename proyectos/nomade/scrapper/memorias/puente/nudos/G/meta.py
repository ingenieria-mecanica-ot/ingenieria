"""Textos y nombres propios del nudo NS-7 para lib/memnudo.py (vía gen.py)."""
import sys, json
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import calc as K
import esquema
from doc import fm

TIPO = 'G'
TITULO = 'Nudo NS-7: superior de cabecera sobre la testera (IDEA «Extremo superior»): resistencia y fatiga'
CORTO = 'Nudo NS-7'
ARCHIVO = 'memoria-nudo-NS-7'
CUBO = 800

PIEZA = {'G9': 'chapa G9 (diagonal Pratt)', 'G7': 'chapa G7 (cruz vertical)', 'G5': 'chapa G5 (cruz horizontal)',
         'G6': 'chapa G6 (refuerzo)'}
MODO = {'rotura': 'rotura de la barra en la ranura', 'corte_pared': 'corte de las paredes de la barra junto a la ranura',
        'filete_tubo': 'filetes barra--chapa', 'whitmore': 'sección de Whitmore', 'bloque': 'bloque de corte',
        'filete_viga': 'filete con la cara de apoyo «viga»', 'filete_col': 'filete con la cara de apoyo «columna»',
        'borde_viga': 'borde junto a la «viga»', 'borde_col': 'borde junto a la «columna»',
        'filete_unico': 'filete con la columna (única interfaz)', 'borde_unico': 'borde junto a la columna'}
APOYO = {'G9': ('riel', 'columna'), 'G7': ('transversal', 'columna'), 'G5': ('riel (R-ALA)', 'transversal'),
         'G6': ('riel', 'columna')}
CARAS = {'alma_G9': 'Alma del HEB sobre G9 (J10)', 'col_G9': 'Pared de la columna junto a G9',
         'TI_inf_G7': 'Pared inferior de la transversal sobre G7', 'col_G7': 'Pared de la columna junto a G7',
         'rala_G5': 'Chapa de cierre R-ALA junto a G5', 'TI_lat_G5': 'Pared lateral de la transversal junto a G5',
         'alma_COL': 'Alma del HEB sobre la columna (J10)', 'COL.filete_perim': 'Filete columna--ala del HEB',
         'col_G6': 'Pared exterior de la columna junto a G6', 'TI.filete': 'Filete transversal--R-ALA (K5)',
         'TI.pared': 'Chapa R-ALA bajo la transversal'}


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


def _parte(k):
    p, q = k.split('@')
    if p[:-1] in _DET_S and p[-1] in 'sl':
        return p[:-1], p[-1], q
    return p, None, q


def familia_fat(k):
    p, c, q = _parte(k)
    if p == 'rcord':
        return 'Riel HEB, ala inferior en los extremos de G9, de la columna y de R-ALA (442, K4)'
    if p == 'tr':
        return f'Barra de {q} en el fin de la ranura (443, K4)'
    if p == 'fk5':
        base = 'Filete transversal--R-ALA'
    elif p == 'fcol':
        base = 'Filete columna--ala del HEB'
    elif p == 'ft':
        base = f'Filetes barra--{q}'
    elif p == 'fv':
        base = f'Filete {q}--{APOYO[q][0]}'
    else:
        base = f'Filete {q}--{APOYO[q][1]}'
    return base + (f' -- tensión normal ({_DET_S[p]}, K4)' if c == 's' else ' -- corte')


def detalle(k):
    p, c, q = _parte(k)
    if p == 'rcord':
        return 'ISO 5049-1 t.18 n.º 442 (K4), clase C; techo $F_y/1{,}5$ (Decisión interna D-109)'
    if p == 'tr':
        return 'ISO 5049-1 t.18 n.º 443 (K4), clase C; techo $F_y/1{,}5$'
    if c == 's':
        return f'ISO 5049-1 §7.3, t.21 con t.18 n.º {_DET_S[p]} (K4), clase C; techo $F_y/1{{,}}5$'
    return 'ISO 5049-1 §7.3, t.24 (corte en filetes, clase C)'


g = json.load(open(AQUI / 'datos.json'))['geo']
_g6 = g['G6']

OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo NS-7 del puente recuperador (NS-7): nudo superior de cabecera, sobre la testera, en los cuatro extremos del riel HEB 120 ($x = \pm 10\,313$~mm, $y = 2200$~mm del modelo estructural). El riel pasa por el nudo (2050~mm hacia la luz y un voladizo de 400~mm hacia el extremo), cerrado del lado interior con la chapa R-ALA (6,35~mm) y con el diafragma R-AL en el plano de la columna. Llegan la columna 80$\times$80 (bajo el ala inferior, en línea con el alma), la diagonal Pratt 80$\times$80, la cruz vertical 80$\times$80, la cruz horizontal 50$\times$50, la transversal 80$\times$80 y, en los nudos N43 y N47, el refuerzo 80$\times$80 hacia la testera.

\begin{itemize}[nosep]
\item \textbf{Piezas:} chapa G9 bajo el ala inferior (diagonal Pratt), chapa G7 bajo la transversal (cruz vertical), chapa G5 sobre R-ALA (cruz horizontal), chapa G6 en la cara exterior de la columna (refuerzo, solo N43 y N47), todas de 6,35~mm, y filetes de 6~mm.
\item \textbf{Modos de falla:} barra (rotura en la ranura y corte de las paredes), filetes barra--chapa, chapa (Whitmore, bloque de corte, bordes), filetes de interfaz, alma del HEB bajo cargas concentradas, chapa R-ALA y paredes de tubo cargadas, filete de la columna y de la transversal, y fatiga de filetes y metal base.
\item \textbf{Fuera del alcance:} las barras en su tramo libre y el riel entre nudos (memoria de barras del puente); la carga de la rueda del carro sobre el riel (barra rígida del modelo en N43 y N362) y el contacto rueda--riel (memoria de traslación); la chapa L100 y el diafragma R-AL del extremo del voladizo (nudo del extremo, $x = \pm 10\,713$~mm); las uniones abulonadas de la testera.
\end{itemize}
"""

DATOS = r"""La geometría sale del STEP del CAD (7 dic 2026): contornos de las chapas en su plano (pieza, normal y espesor de cada chapa), y extremos de los tubos medidos sobre el sólido, con origen en el punto de trabajo PT (eje de la columna en el eje del riel; en el STEP, $(\pm750;\ 975;\ \pm10\,369)$~mm). Los cuatro nudos son iguales salvo simetría; G6 y el refuerzo están solo en N43 y N47. La chapa R-ALA se verifica como la pared de un tubo de 120~mm de lado y 6,35~mm, sin contar el diafragma R-AL (del lado seguro).

\begin{itemize}[nosep]
\item \textbf{G6:} toca el ala inferior del HEB en 10~mm (entre el chaflán de la esquina y la punta del ala); ese contacto no se cuenta y toda la acción del refuerzo pasa por el filete doble con la cara exterior de la columna, de """ + fm(_g6['lc'], 0) + r"""~mm. \hfill\textit{Interpretación I-NG1}
\item \textbf{Eje del refuerzo:} en el CAD forma """ + fm(_g6['th'], 1) + r"""° con la vertical; en el modelo estructural, """ + fm(_g6['th_risa'], 1) + r"""°. La chapa G6, el solape y la sección de Whitmore se toman del CAD y los esfuerzos del extremo, tal como los reporta el modelo, se aplican sobre el eje del CAD. \hfill\textit{Supuesto S-NG1}
\end{itemize}
""" + esquema.figura()

DEMANDA = r"""Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo I/J, ejes locales), tal cual. En las diagonales Pratt y las cruces se toman $N$ y $V$, con torsión y momentos nulos (Decisión interna D-107); el refuerzo no está en esa lista y conserva sus momentos de extremo. Para cada chequeo se recorren los cuatro nudos (N43, N47, N356, N362), las 7 posiciones del carro y todas las combinaciones de la estática (casos I, II con $\pm$ rozamiento y III); se informa la combinación de mayor relación.

\begin{itemize}[nosep]
\item \textbf{G9, G7 y G5:} el axil de la barra se reparte entre las dos caras de apoyo por el método de fuerza uniforme (UFM). El corte, la torsión y los momentos del extremo, trasladados al extremo del tubo, van a la interfaz más rígida («viga»). \hfill\textit{Decisión interna D-90, D-91, D-106}
\item \textbf{G6:} una sola interfaz (columna); la acción completa del refuerzo se traslada del extremo del tubo al centro del filete. La pared de la columna se verifica con la fuerza normal equivalente al pico de $q_\perp$ del filete en todo su largo: $R = 2\,q_{\perp,\max}\,l_c$. \hfill\textit{Interpretación I-NG1, I-NG2}
\item \textbf{Barras sobre una cara:} la columna sobre el ala del HEB y la transversal sobre R-ALA, con el axil y los momentos del extremo trasladados a la cara.
\item \textbf{Fatiga:} las mismas magnitudes con el caso~I del modelo V19\_V2 dividido por 1,5; el riel con la tensión del ala inferior (puntas y eje del alma) en las estaciones del modelo vecinas al nudo, a ambos lados.
\end{itemize}
"""

SUPUESTOS_PORTADA = ('S-046 (radios de los tubos), S-048 (corrimiento STEP--RISA), S-U08 (análisis directo), '
                     'S-PN2 (una posición corrida con 40~kN), S-NG1 (eje del refuerzo); interpretaciones I-NG1 e I-NG2 a confirmar.')

SUPUESTOS = [
    r'S-046 & Radios de los tubos & exterior $2t$, interior $t$ & Criterio de cálculo & a verificar',
    r'S-048 & Corrimiento STEP--modelo & 56~mm & Alineación de la columna extrema & a verificar',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Tercero: control de reacciones & a definir',
    r'S-NG1 & Eje del refuerzo en G6 & CAD ' + fm(_g6['th'], 1) + r'° (modelo ' + fm(_g6['th_risa'], 1) + r'°); esfuerzos del modelo sobre el eje del CAD & CAD y Modelo estructural no coinciden & a definir',
    r'I-NG1 & Interfaz de G6 & solo la columna; contacto de 10~mm con el ala no contado & Interpretación & a confirmar',
    r'I-NG2 & Pared de la columna bajo G6 & $R = 2\,q_{\perp,\max}\,l_c$ con DG 24 t.~7-2 & Interpretación (chapa con momento) & a confirmar',
]


def _pend():
    try:
        D0 = json.load(open(AQUI / 'datos_rf_sin_m.json'))['estatica']
    except FileNotFoundError:
        return ''
    D = json.load(open(AQUI / 'datos.json'))['estatica']
    w, w0 = D['G6.whitmore'], D0['G6.whitmore']
    x = w['res']
    return r"""
\section{Pendientes}\label{sec:pend}
\begin{enumerate}[nosep]
\item \textbf{G6, sección de Whitmore (no verifica, DCR """ + fm(w['dcr'], 2) + r"""):} gobierna el momento fuera del plano que el refuerzo transmite en su extremo ($M_{op} = """ + fm(abs(x['Mop']), 3) + r"""$~kN·m contra $\phi M_{op} = """ + fm(x['Mco'], 3) + r"""$~kN·m de la chapa de 6,35~mm). El refuerzo no figura entre las barras de alma de la Decisión interna D-107; con sus momentos de extremo nulos, como las diagonales, la misma verificación da DCR """ + fm(w0['dcr'], 2) + r""" (""" + w0['pos'].title() + r""", LC~""" + str(w0['lc']) + r"""). Decisión a tomar: extender D-107 al refuerzo o reforzar G6. \hfill\textit{Decisión pendiente}
\item \textbf{Eje del refuerzo:} el modelo estructural y el CAD difieren en """ + fm(_g6['th_risa'] - _g6['th'], 1) + r"""° (Supuesto S-NG1). \hfill\textit{Decisión pendiente}
\end{enumerate}
"""


PROPUESTA = _pend()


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
