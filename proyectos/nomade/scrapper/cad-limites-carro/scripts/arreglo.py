"""Arreglo del general: tolva apoyada en los largueros y tope de giro del redler en Recorrido. Recibe la sesión y el ensamble ya abierto en Recorrido."""
import crear_perfil as cp
from crear_perfil import como, exigir
from limite import NOMBRE, crear_limite
from movil_base import matriz, relaciones

TOLVA = "10.04.04 - Tolva Descarga-1"
ALTURA = "Tolva - altura (eje del larguero)"
VIEJO = "Cilindro - límites de carrera"


def lista(*n):
    return cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_BSTR, list(n))


def borrar(asm, nombre):
    asm.ClearSelection2(True)
    exigir(relaciones(asm)[nombre].Select2(False, 0), f"selección {nombre}")
    exigir(asm.Extension.DeleteSelection2(0), f"borrada {nombre}")


def tolva(asm, C):
    """El plano horizontal de la tolva pasa del punto a 740 mm al punto YLarguero, a 700: ahí las TV4 apoyan en el tubo de 80, como en V7."""
    ens, titulo = como("IAssemblyDoc", asm), asm.GetTitle().replace(".SLDASM", "")
    cro = next(f for f in cp.operaciones(asm) if f.Name == "Croquis maestro centro")
    pts = [como("ISketchPoint", p) for p in como("ISketch", cro.GetSpecificFeature2()).GetSketchPoints2()]
    p, = [q for q in pts if abs(q.X) < 1e-6 and abs(q.Y - .7) < 1e-6]
    m = como("IModelDoc2", C[TOLVA].GetModelDoc2())
    planta = [f.Name for f in cp.operaciones(m) if f.GetTypeName2() == "RefPlane"][1]
    borrar(asm, "Coincident15")
    asm.ClearSelection2(True)
    exigir(asm.Extension.SelectByID2(f"{planta}@{TOLVA}@{titulo}", "PLANE", 0, 0, 0, False, 1, None, 0), f"selección {planta} de la tolva")
    s = como("ISelectData", como("ISelectionMgr", asm.SelectionManager).CreateSelectData())
    s.Mark = 1
    exigir(p.Select4(True, s), "selección del punto YLarguero")
    r, e = ens.AddMate5(0, 2, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0, 0)
    exigir(r is not None and e == 1, f"relación de altura de la tolva (estado {e})")
    list(relaciones(asm).values())[-1].Name = ALTURA


def aplicar(sw, asm, C):
    cfgs = list(asm.GetConfigurationNames())
    borrar(asm, VIEJO)
    tolva(asm, C)
    crear_limite(sw, asm, C)
    rel = relaciones(asm)
    rel[ALTURA].SetSuppression2(1, 3, lista(*cfgs))
    rel[NOMBRE].SetSuppression2(0, 3, lista(*[g for g in cfgs if g != "Recorrido"]))
    rel[NOMBRE].SetSuppression2(1, 3, lista("Recorrido"))
    asm.ForceRebuild3(False)
    for n in (ALTURA, NOMBRE):
        print(n, {g: not relaciones(asm)[n].IsSuppressed2(3, lista(g))[0] for g in cfgs})
    print("origen de la tolva", matriz(C[TOLVA])[1].round(3), "| estado", C[TOLVA].GetConstrainedStatus())
