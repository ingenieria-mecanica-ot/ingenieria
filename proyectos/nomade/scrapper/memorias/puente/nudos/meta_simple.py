"""Textos comunes de las memorias de nudos tubo a tubo (tipos C, D, E, F y F2), para lib/memnudo.py."""

NOMBRES = {'MON.filete_perim': 'Filete montante--ala del HEB', 'alma_MON': 'Alma del HEB sobre el montante (J10)',
           'MON.filete': 'Filete montante--diagonal (K5)', 'MON.pared': 'Pared de la diagonal bajo el montante',
           'DIAG.filete': 'Filete de la diagonal interrumpida sobre la pasante (K5)', 'DIAG.pared': 'Pared de la diagonal pasante (nudo en X)',
           'RAMA.filete': 'Filete de la cruz interrumpida sobre la pasante (K5)', 'RAMA.pared': 'Pared de la cruz pasante (nudo en X)'}
FAMF = {'fcol': 'Filete montante--ala del HEB', 'fk5': 'Filete barra--tubo pasante'}


def _fam(k):
    p, q = k.split('@')
    if p == 'fk5' and q.startswith('MON'):
        return 'Filete montante--diagonal'
    if p == 'fk5' and q.startswith('DIAG'):
        return 'Filete diagonal interrumpida--pasante'
    return FAMF[p]


def nombre(gid):
    return NOMBRES[gid]


def familia_fat(k):
    return _fam(k)


def detalle(k):
    return 'ISO 5049-1 t.24 (corte en filetes, clase C)'


DEMANDA = r"""Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo I/J, ejes locales), tal cual, trasladados a la cara de apoyo. Para cada chequeo se recorren todos los nudos del tipo, las 7 posiciones del carro y todas las combinaciones de la estática (casos I, II con $\pm$ rozamiento y III); se informa la combinación de mayor relación. La fatiga usa el caso~I del modelo V19\_V2 dividido por 1,5.
"""

SUPUESTOS_PORTADA = 'S-046 (radios de los tubos), S-U08 (análisis directo), S-PN2 (una posición corrida con 40~kN).'

SUPUESTOS = [
    r'S-046 & Radios de los tubos & exterior $2t$, interior $t$ & Criterio de cálculo & a verificar',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Tercero: control de reacciones & a definir',
]

DATOS = r"""Nudo sin chapas: la barra se suelda con filete perimetral de 6~mm (electrodo E70) sobre la cara del tubo o del perfil que la recibe. Secciones y ángulos del modelo estructural; disposición de las piezas del STEP del CAD (7 dic 2026). Tubos IRAM-IAS U 500-218 grado I ($F_y = 205$, $F_u = 310$~MPa) con espesor de diseño $0{,}93\,t$.

"""


# ---- filetes: tensión normal σ⊥ (sufijo s) y corte en el plano de la cara (sufijo l), ISO 5049-1 §7.3
_FIL = ('ft', 'fv', 'fc', 'fk5', 'fcol')
_DET_S = {'ft': 448, 'fk5': 448, 'fcol': 348, 'fv': 451, 'fc': 451}
_GR = lambda p: 'K3, calidad especial t.9' if _DET_S[p] == 348 else 'K4'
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
    return base + (f' -- tensión normal ({_DET_S[p]}, {_GR(p)})' if c == 's' else ' -- corte')


def detalle(k):
    p, c, q = _parte(k)
    if c is None:
        return _det0(k)
    if c == 's':
        return f'ISO 5049-1 §7.3, t.21 con t.18 n.º {_DET_S[p]} ({_GR(p)}), clase C; techo $F_y/1{{,}}5$'
    return 'ISO 5049-1 §7.3, t.24 (corte en filetes, clase C)'
