"""UA-5 Brida lateral BLT: demanda desde RISA (extremos de barra en los 4 nudos inferiores sobre la testera)."""
import sys
from pathlib import Path
import numpy as np
LIB = Path(__file__).resolve().parents[2] / 'lib'
sys.path.insert(0, str(LIB))
import risa, nudo, base as B

# nudos de RISA (x, y, z) y signos (sx, sz); barras que entran por la BLT (frontera con NS-8: cordón, Pratt, cruz de piso)
NUDOS = {'N373': (-1, -1), 'N19': (-1, 1), 'N383': (1, -1), 'N17': (1, 1)}
SETS = {'1_Larguero C120': 'cordon', '1_Pratt C80': 'pratt', '1_Cruces C50': 'cruz'}
OFF_X, OFF_Y = 56.0, 1225.0          # S-048 (|x_RISA| = |z_STEP| - 56) y eje del cordón (y_STEP -975 = y_RISA 250)


def a_risa(p, sx, sz):
    """Punto del STEP de la instancia (-x, -z) a RISA en la instancia (sx, sz)."""
    xs, ys, zs = p
    return np.array([sx * (-zs - OFF_X), ys + OFF_Y, sz * (-xs)])


def barras(d, n):
    return {SETS[b['set']]: b for b in nudo.barras_en(d, n) if b['set'] in SETS}


def accion(d, lc, bs):
    """Fuerza y momento (en el nudo) de cada barra sobre el nudo [kN, kN·m]."""
    out = {}
    for k, b in bs.items():
        v, F, M = nudo.extremo(d, lc, b)
        out[k] = (F, M)
    return out


def corridas():
    return {p: risa.corrida(p, risa.VIG) for p in risa.AMBAS}, {p: risa.corrida(p, risa.VIG) for p in risa.AMBAS}
