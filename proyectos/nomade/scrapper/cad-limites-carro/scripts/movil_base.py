"""Funciones comunes: piezas, relaciones, medición del cilindro."""
import numpy as np

import crear_perfil as cp
from crear_perfil import como

CIL, ENG, RED = "Cilindro Moro 70008-", "10.04.05 - Enganches Redler-1", "10.06 - Redler-1"
VARR = cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_R8


def matriz(c):
    t = como("IMathTransform", c.Transform2).ArrayData
    return np.array(t[:9]).reshape(3, 3), np.array(t[9:12]) * 1000


def comps(ens):
    return {como("IComponent2", c).Name2: como("IComponent2", c) for c in ens.GetComponents(True)}


def relaciones(asm):
    r, f = {}, como("IFeature", next(o for o in cp.operaciones(asm) if o.GetTypeName2() == "MateGroup").GetFirstSubFeature())
    while f is not None:
        r[f.Name] = f
        f = como("IFeature", f.GetNextSubFeature())
    return r


def estado(C):
    """(giro de los enganches en grados, izquierdo entre ojos, derecho entre ojos)"""
    R = matriz(C[ENG])[0]
    a, b, c, d = (matriz(C[CIL + n]) for n in "1423")
    return tuple(round(float(v), 2) for v in (np.degrees(np.arctan2(R[1][2], R[1][1])), np.linalg.norm(a[1] - b[1]), np.linalg.norm(c[1] - d[1])))
