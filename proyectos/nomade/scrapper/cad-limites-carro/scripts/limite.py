"""Límite de giro del redler equivalente a la carrera del cilindro Moro 70008, de 520 a 723 mm entre ojos."""
import numpy as np

import crear_perfil as cp
from crear_perfil import como, exigir
from movil_base import CIL, ENG, matriz

NOMBRE = "Redler - límite de giro (cilindro 520 a 723)"
CERRADO, ABIERTO = 520.0, 723.0


def angulos(C):
    """Inclinación del redler, en grados, con el cilindro cerrado y abierto. Sale de las posiciones medidas del bulón y de los dos ojos."""
    R, o = matriz(C[ENG])
    fijo, movil = matriz(C[CIL + "1"])[1], matriz(C[CIL + "4"])[1]
    a, b = (fijo - o)[1:], (movil - o)[1:]
    ra, rb, dx = np.hypot(*a), np.hypot(*b), (fijo - movil)[0]
    hoy = np.degrees(np.arctan2(-R[1][2], R[1][1]))
    entre = lambda L: np.degrees(np.arccos((ra**2 + rb**2 - (L**2 - dx**2)) / (2 * ra * rb)))
    ahora = float(np.linalg.norm(fijo - movil))
    return tuple(float(hoy - (entre(L) - entre(ahora))) for L in (CERRADO, ABIERTO))


def crear_limite(sw, asm, C):
    ens, ext, titulo = como("IAssemblyDoc", asm), asm.Extension, asm.GetTitle().replace(".SLDASM", "")
    maximo, minimo = angulos(C)
    print("ángulos límite", round(minimo, 4), round(maximo, 4))
    sm = como("ISelectionMgr", asm.SelectionManager)

    def plano(nombre, comp=None):
        asm.ClearSelection2(True)
        exigir(ext.SelectByID2(nombre + (f"@{comp}@{titulo}" if comp else ""), "PLANE", 0, 0, 0, False, 0, None, 0), f"selección {nombre} {comp}")
        return sm.GetSelectedObject6(1, -1)

    m = como("IModelDoc2", C[ENG].GetModelDoc2())
    pl = [f.Name for f in cp.operaciones(m) if f.GetTypeName2() == "RefPlane"][:3]
    a, b, ref = plano(pl[0], ENG), plano("Front Plane"), plano("Right Plane")
    md = como("IAngleMateFeatureData", ens.CreateMateData(6))
    md.EntitiesToMate = cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_DISPATCH, [a, b])
    md.IsAdvancedMate = True
    md.MateAlignment = 0
    md.Angle = np.radians(30.0)
    md.MaximumAngle = np.radians(maximo)
    md.MinimumAngle = np.radians(minimo)
    try:
        md.ReferenceEntity = ref
    except Exception as e:
        print("sin entidad de referencia:", e)
    asm.ClearSelection2(True)
    r = ens.CreateMate(md)
    exigir(r is not None, f"límite angular creado (estado {como('IMateFeatureData', md).ErrorStatus})")
    f = como("IFeature", r)
    f.Name = NOMBRE
    return f
