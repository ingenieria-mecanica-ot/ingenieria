"""Fijos, relaciones y avisos de cada ensamble cargado, leídos en su propio documento, y archivos de los que depende. Solo copia local, no guarda.

python subconjuntos.py <salida.json> <ensamble> [...]
"""
import collections
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bulones-toolbox", "ucp"))
from ucp_medir import como, cp

sys.stdout.reconfigure(encoding="utf-8")
sal, T0 = {}, time.time()
sw, propio = cp.conectar()
try:
    for ruta in map(os.path.abspath, sys.argv[2:]):
        assert not ruta.lower().startswith("g:"), "solo copia local"
        dep = (sw.GetDocumentDependencies2(ruta, False, False, False) or ())[1::2]
        d, err, av = sw.OpenDoc6(ruta, 2, 3, "", 0, 0)
        como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)
        filas = []
        for q in (como("IModelDoc2", x) for x in sw.GetDocuments()):
            if q.GetType() != 2:
                continue
            H = [como("IComponent2", x) for x in como("IAssemblyDoc", q).GetComponents(True) or ()]
            rel, mal, f = 0, [], como("IFeature", q.FirstFeature())
            while f:
                if f.GetTypeName2() == "MateGroup":
                    s = como("IFeature", f.GetFirstSubFeature())
                    while s:
                        rel += 1
                        if s.GetErrorCode2()[0]:
                            mal.append(s.Name)
                        s = como("IFeature", s.GetNextSubFeature())
                f = como("IFeature", f.GetNextFeature())
            filas.append({"doc": os.path.basename(q.GetPathName()), "hijos": len(H), "fijos": sum(bool(h.IsFixed()) for h in H), "ocultos": sum(h.Visible == 0 for h in H), "relaciones": rel, "con error": mal, "malos": q.Extension.GetWhatsWrongCount(), "grados libres": sum(h.GetConstrainedStatus() == 2 for h in H)})
        sal[os.path.basename(ruta)] = {"depende": list(dep), "docs": filas}
        json.dump(sal, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        t = lambda k: sum(x[k] for x in filas)
        print(f"[{time.time() - T0:.0f} s]", os.path.basename(ruta), "| ensambles", len(filas), "| hijos", t("hijos"), "| fijos", t("fijos"), "| ocultos", t("ocultos"), "| relaciones", t("relaciones"), "| con error", sum(len(x["con error"]) for x in filas), "| avisos", t("malos"), "| con grados libres", t("grados libres"), flush=True)
        for x in sorted(filas, key=lambda x: -x["fijos"])[:8] + [x for x in filas if x["con error"] or x["malos"]][:8]:
            print("   ", x)
        print("   depende de", len(dep), collections.Counter(os.path.dirname(x) for x in dep).most_common(5), list(dep)[:9])
        sw.CloseAllDocuments(True)
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
