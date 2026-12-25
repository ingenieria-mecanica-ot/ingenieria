"""Inventario de una cinta sobre copia local: árbol con cantidades, importadas, FIX, relaciones con error, documentos cargados de otra carpeta. No guarda.

python inventario.py <ensamble> <salida.json>
"""
import collections
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bulones-toolbox", "ucp"))
from ucp_medir import como, cp

sys.stdout.reconfigure(encoding="utf-8")
RUTA, SAL, T0 = os.path.abspath(sys.argv[1]), sys.argv[2], time.time()
assert not RUTA.lower().startswith("g:"), "solo copia local"
sw, propio = cp.conectar()
try:
    d, err, av = sw.OpenDoc6(RUTA, 2, 3, "", 0, 0)
    m, ens = como("IModelDoc2", d), como("IAssemblyDoc", d)
    ens.ResolveAllLightWeightComponents(False)
    nodos = []
    for c in (como("IComponent2", x) for x in ens.GetComponents(False)):
        x = c.GetModelDoc2()
        tipos = set()
        if x and c.GetPathName().lower().endswith("prt"):
            f = como("IFeature", como("IModelDoc2", x).FirstFeature())
            while f and len(tipos) < 60:
                tipos.add(f.GetTypeName2())
                f = como("IFeature", f.GetNextFeature())
        nodos.append({"nombre": c.Name2, "ruta": c.GetPathName(), "cfg": c.ReferencedConfiguration, "fijo": bool(c.IsFixed()), "supr": c.GetSuppression2(), "virtual": bool(c.IsVirtual), "restr": c.GetConstrainedStatus(), "importada": "BaseBody" in tipos or "ImportedFeature" in tipos, "tipos": sorted(tipos)})
    rel = []
    f = como("IFeature", m.FirstFeature())
    while f:
        if f.GetTypeName2() == "MateGroup":
            s = como("IFeature", f.GetFirstSubFeature())
            while s:
                rel.append((s.Name, s.GetTypeName2(), s.GetErrorCode2()[0]))
                s = como("IFeature", s.GetNextSubFeature())
        f = como("IFeature", f.GetNextFeature())
    malos = m.Extension.GetWhatsWrongCount()
    json.dump({"error": err, "aviso": av, "malos": malos, "nodos": nodos, "relaciones": rel}, open(SAL, "w", encoding="utf-8"), ensure_ascii=False)
    N = lambda p: sum(1 for n in nodos if p(n))
    print(f"[{time.time() - T0:.0f} s]", os.path.basename(RUTA), "| error", err, "aviso", av, "malos", malos, "| componentes", len(nodos), "| virtuales", N(lambda n: n["virtual"]), "| fijos", N(lambda n: n["fijo"]), "| importadas", N(lambda n: n["importada"]), "| suprimidos", N(lambda n: n["supr"] == 0))
    top = [n for n in nodos if "/" not in n["nombre"]]
    print("primer nivel", len(top), "fijos", sum(n["fijo"] for n in top), "| relaciones", len(rel), "con error", [r for r in rel if r[2]][:10])
    print("tipos de operación", collections.Counter(t for n in nodos for t in n["tipos"]).most_common(12))
    print("carpetas", collections.Counter(os.path.dirname(n["ruta"]) for n in nodos).most_common(6))
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
