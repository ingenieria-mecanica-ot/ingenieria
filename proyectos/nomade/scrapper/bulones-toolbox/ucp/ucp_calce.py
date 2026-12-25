"""En la copia del puente, Coincident37 pasa del asiento al calce AHC del mismo apoyo fijo. Guarda solo el ensamble general de la copia.

python ucp_calce.py <copia del puente>
Los documentos de fuera de la copia que tengan cambios quedan en solo lectura antes de guardar.
"""
import os
import sys
import time

import numpy as np

from ucp_medir import como, cp
from ucp_regenerar_util import foto, movidos

RAIZ = os.path.abspath(sys.argv[1])
assert not RAIZ.lower().startswith("g:"), "solo en copia local"
MATE, APOYO, T0 = "Coincident37", "10.03.01.05 - Apoyos cinta-12", time.time()


def di(*a) -> None:
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


def relaciones(m) -> dict:
    """Relaciones de posición del ensamble, por nombre."""
    r, f = {}, como("IFeature", m.FirstFeature())
    while f:
        if f.GetTypeName2() == "MateGroup":
            s = como("IFeature", f.GetFirstSubFeature())
            while s:
                r[s.Name] = s
                s = como("IFeature", s.GetNextSubFeature())
        f = como("IFeature", f.GetNextFeature())
    return r


sw, propio = cp.conectar()
try:
    m = como("IModelDoc2", sw.OpenDoc6(os.path.join(RAIZ, "10.03 - Scrapper.SLDASM"), 2, 1, "", 0, 0)[0])
    ens = como("IAssemblyDoc", m)
    ens.ResolveAllLightWeightComponents(False)
    di("abierto, malos", m.Extension.GetWhatsWrongCount())
    antes = foto(m)
    previas = relaciones(m)
    f = previas[MATE]
    k = como("IMate2", f.GetSpecificFeature2())
    lados = [como("IMateEntity2", k.MateEntity(i)) for i in range(2)]
    cinta = next(e for e in lados if como("IComponent2", e.ReferenceComponent).Name2.startswith("CT MOVIL"))
    asiento = como("IComponent2", next(e for e in lados if e is not cinta).ReferenceComponent)
    alin = k.Alignment
    di("relación", MATE, "tipo", k.Type, "alineación", alin, "|", asiento.Name2, "| cara de la cinta", np.round(np.array(cinta.EntityParams[:6]) * 1000, 2).tolist())
    calce = como("IComponent2", ens.GetComponentByName(asiento.Name2.replace("Apoyo Horizontal-1", "Apoyo Horizontal-2")) or next(como("IComponent2", c) for c in ens.GetComponents(False) if como("IComponent2", c).Name2 == asiento.Name2.replace("Apoyo Horizontal-1", "Apoyo Horizontal-2")))
    if calce.ReferencedConfiguration != "AHC" or APOYO not in calce.Name2:
        sys.exit(f"FRENO: no es el calce esperado {calce.Name2} {calce.ReferencedConfiguration}")
    t = np.array(como("IMathTransform", calce.Transform2).ArrayData)
    R, o, caras = t[:9].reshape(3, 3), t[9:12], []
    for b in calce.GetBodies3(0, None)[0]:
        for c in (como("IFace2", x) for x in como("IBody2", b).GetFaces()):
            s = como("ISurface", c.GetSurface())
            if s.IsPlane() and (np.array(c.Normal) @ R)[1] > 0.999:
                caras.append((round((np.array(s.PlaneParams[3:6]) @ R + o)[1] * 1000, 2), c.GetArea() * 1e6, c))
    caras.sort(key=lambda x: (-x[0], -x[1]))
    di("caras del calce hacia arriba (altura, mm²)", [(a, round(b)) for a, b, _ in caras])

    ref = cinta.Reference
    m.ClearSelection2(True)
    f.Select2(False, 0)
    m.EditDelete()
    m.ClearSelection2(True)
    a, b = como("IEntity", ref).Select2(False, 1), como("IEntity", caras[0][2]).Select2(True, 1)
    n = ens.AddMate5(0, alin, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0)
    n, e = n if isinstance(n, tuple) else (n, None)
    di("selección", a, b, "| relación nueva", bool(n), "estado", e)
    if not n:
        sys.exit("FRENO: no se creó la relación")
    nuevas = [v for x, v in relaciones(m).items() if x not in previas]
    if len(nuevas) != 1:
        sys.exit(f"FRENO: relaciones nuevas {len(nuevas)}")
    nuevas[0].Name = MATE
    m.ForceRebuild3(False)
    d = movidos(antes, foto(m))
    di("se mueven", len(d), "| por conjunto y desplazamiento", {(x[0].split("/")[0], str(x[1])) for x in d}, "| malos", m.Extension.GetWhatsWrongCount(), "| componentes", len(antes))
    if m.Extension.GetWhatsWrongCount():
        sys.exit("FRENO: el puente queda con avisos, no se guarda")
    docs = [como("IModelDoc2", x) for x in sw.GetDocuments()]
    tocados = [q for q in docs if q.GetSaveFlag() and q.GetPathName() and not q.GetPathName().lower().startswith(RAIZ.lower())]
    for q in tocados:                                         # nada de fuera de la copia se guarda
        q.SetReadOnlyState(True)
    if any(not q.IsOpenedReadOnly() for q in tocados):
        sys.exit("FRENO: hay documentos externos que se podrían guardar")
    di("documentos", len(docs), "| externos con cambios, en solo lectura", len(tocados))
    di("guardado", m.Save3(1, 0, 0))
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
    di("fin")
