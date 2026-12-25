"""Relaciones que sostienen las dos cintas en el puente: tipo, valor, sentido y a qué pieza y entidad se toman. Solo lectura.

python relaciones_puente.py <copia del puente> <salida.json>
"""
import json
import os
import re
import sys

from armador import como, cp, matriz
from ucp_regenerar_util import resolver

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(sys.argv[1])
assert not RAIZ.lower().startswith("g:"), "solo copia local"
sw, propio = cp.conectar()
try:
    d, err, av = sw.OpenDoc6(os.path.join(RAIZ, "10.03 - Scrapper.SLDASM"), 2, 3, "", 0, 0)
    m, a = como("IModelDoc2", d), como("IAssemblyDoc", d)
    R = {"primer nivel": [], "relaciones": []}
    for c in (como("IComponent2", x) for x in a.GetComponents(True)):
        es = bool(re.search(r"CT MOVIL|CT Colectora", c.Name2))
        R["primer nivel"].append([c.Name2, c.GetPathName(), c.GetSuppression2(), c.GetConstrainedStatus(), bool(c.IsFixed()), c.Visible, matriz(como("IMathTransform", c.Transform2).ArrayData).tolist() if es else None])
    f = como("IFeature", m.FirstFeature())
    while f:
        if f.GetTypeName2() == "MateGroup":
            s = como("IFeature", f.GetFirstSubFeature())
            while s:
                x = s.GetSpecificFeature2()
                if x is not None and s.GetTypeName2().startswith("Mate"):
                    x, E = como("IMate2", x), []
                    for i in range(x.GetMateEntityCount()):
                        e = como("IMateEntity2", x.MateEntity(i))
                        E.append([como("IComponent2", e.ReferenceComponent).Name2 if e.ReferenceComponent else "", e.ReferenceType2, [round(v * (1000 if j < 3 else 1), 4) for j, v in enumerate(e.EntityParams or ())]])
                    if any(re.search(r"CT MOVIL|CT Colectora", e[0]) for e in E):
                        dd = x.DisplayDimension2(0) if x.Type in (5, 6) else None
                        R["relaciones"].append([s.Name, x.Type, x.Alignment, s.IsSuppressed(), como("IDimension", como("IDisplayDimension", dd).GetDimension2(0)).GetSystemValue2("") if dd else None, E])
                s = como("IFeature", s.GetNextSubFeature())
        f = como("IFeature", f.GetNextFeature())
    json.dump(R, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in R["primer nivel"]:
        print(x[:6], [round(v, 4) for v in sum(x[6][:3], [])] if x[6] else "")
    for x in R["relaciones"]:
        print(x)
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
