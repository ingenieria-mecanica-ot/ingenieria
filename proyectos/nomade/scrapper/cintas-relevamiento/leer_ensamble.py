"""Lee un ensamble nativo entero para poder rearmarlo: posición, configuración, visibilidad y medidas de cada pieza; dependencias y operaciones propias de cada archivo. No guarda.

python leer_ensamble.py <ensamble local> <salida.json>
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bulones-toolbox", "ucp"))
from ucp_medir import como, cp
from ucp_regenerar_util import resolver

sys.stdout.reconfigure(encoding="utf-8")
RUTA, SAL = os.path.abspath(sys.argv[1]), sys.argv[2]
assert not RUTA.lower().startswith("g:"), "solo copia local"
NORMALES = {"CommentsFolder", "FavoriteFolder", "HistoryFolder", "SelectionSetFolder", "SensorFolder", "DocsFolder", "DetailCabinet", "NotesAreaFtrFolder", "SurfaceBodyFolder", "SolidBodyFolder", "EnvFolder", "InkMarkupFolder", "EqnFolder", "MaterialFolder",
            "RefPlane", "OriginProfileFeature", "MateGroup", "Reference", "AmbientLight", "DirectionLight", "LiveSectionFolder", "BlockFolder", "GridDetailFolder", "ReferencePattern"}


def medidas(cuerpos) -> list:
    b = [como("IBody2", x) for x in cuerpos or ()]
    return [len(b), sum(x.GetFaceCount() for x in b), sum(x.GetMassProperties(1.0)[3] for x in b) * 1e9]


sw, propio = cp.conectar()
try:
    d, err, av = sw.OpenDoc6(RUTA, 2, 3, "", 0, 0)
    a = como("IAssemblyDoc", d)
    print("livianos que quedan", resolver(a))
    R = {"err": err, "aviso": av, "raiz": RUTA, "comp": [], "docs": {}}
    memo = {}
    for c in (como("IComponent2", x) for x in a.GetComponents(False)):
        viva = c.GetSuppression2() != 0
        t = como("IMathTransform", c.Transform2) if viva else None
        pieza = c.GetPathName().lower().endswith("prt")
        k = (c.GetPathName().lower(), c.ReferencedConfiguration)
        if viva and pieza and k not in memo:
            memo[k] = medidas(c.GetBodies3(0, None)[0])
        R["comp"].append({"nombre": c.Name2, "ruta": c.GetPathName(), "cfg": c.ReferencedConfiguration, "supr": c.GetSuppression2(), "t": list(t.ArrayData[:13]) if t else None, "visible": not c.IsHidden(False), "fijo": bool(c.IsFixed()), "restr": c.GetConstrainedStatus(),
                          "flexible": c.Solving == 1, "cuerpos": len(c.GetBodies3(0, None)[0] or ()) if viva and pieza else 0, "caras": sum(como("IBody2", b).GetFaceCount() for b in c.GetBodies3(0, None)[0] or ()) if viva and pieza else 0, "med": memo.get(k)})
    for q in {c.GetPathName().lower(): como("IModelDoc2", c.GetModelDoc2()) for c in (como("IComponent2", x) for x in a.GetComponents(False)) if c.GetSuppression2()}.values():
        tipos, f = collections.Counter(), como("IFeature", q.FirstFeature())
        while f:
            if f.GetTypeName2() not in NORMALES:
                tipos[f.GetTypeName2()] += 1
            f = como("IFeature", f.GetNextFeature())
        dep = sw.GetDocumentDependencies2(q.GetPathName(), False, False, False) or ()
        R["docs"][q.GetPathName()] = {"tipo": q.GetType(), "configs": list(q.GetConfigurationNames())[:40], "operaciones": dict(tipos), "dep": list(dep[1::2]), "ecuaciones": como("IEquationMgr", q.GetEquationMgr()).GetCount(), "malos": q.Extension.GetWhatsWrongCount()}
    json.dump(R, open(SAL, "w", encoding="utf-8"), ensure_ascii=False)
    print("componentes", len(R["comp"]), "| documentos", len(R["docs"]), "| error", err, "aviso", av)
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
