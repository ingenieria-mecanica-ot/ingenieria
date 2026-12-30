"""Lee por qué no se ven los rodillos de retorno de la CT Móvil: visibilidad, supresión, configuración y estado de visualización. Solo lectura.

python ocultos.py <ensamble del puente> <CT MOVIL - REAL.SLDASM> <salida.json>
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bulones-toolbox", "ucp"))
from ucp_medir import como, cp

sys.stdout.reconfigure(encoding="utf-8")
PUENTE, CINTA, SAL = (os.path.abspath(a) for a in sys.argv[1:4])
assert not PUENTE.lower().startswith("g:") and not CINTA.lower().startswith("g:"), "solo en copia local"


def leer(sw, ruta: str) -> dict:
    d, err, av = sw.OpenDoc6(ruta, 2, 3, "", 0, 0)
    m, a = como("IModelDoc2", d), como("IAssemblyDoc", d)
    a.ResolveAllLightWeightComponents(False)
    cfg = como("IConfiguration", m.GetActiveConfiguration())
    r = {"err": err, "aviso": av, "config": cfg.Name, "configs": list(m.GetConfigurationNames()), "estados": list(cfg.GetDisplayStates() or ()), "comp": {}}
    for c in (como("IComponent2", x) for x in a.GetComponents(False)):
        if re.search(r"CT MOVIL|REV L|M[236]m|Cabezal|PlacaUnion", c.Name2, re.I):
            r["comp"][c.Name2] = [c.Visible, c.GetSuppression2(), bool(c.IsHidden(False)), bool(c.ExcludeFromBOM), c.ReferencedConfiguration, c.ReferencedDisplayState2 if hasattr(c, "ReferencedDisplayState2") else ""]
    sw.CloseAllDocuments(True)
    return r


sw, propio = cp.conectar()
R = {}
try:
    for k, p in (("cinta", CINTA), ("puente", PUENTE)):
        R[k] = leer(sw, p)
        json.dump(R, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        C = R[k]["comp"]
        print(k, {x: v for x, v in R[k].items() if x != "comp"}, "| componentes", len(C), "| (visible, supresión, oculto)", collections.Counter(tuple(v[:3]) for v in C.values()))
        # el nivel más alto que está oculto por sí mismo: su padre no lo está
        raiz = [n for n, v in C.items() if v[2] and not C.get(n.rpartition("/")[0], [0, 0, False])[2]]
        print("  ocultos en su nivel más alto:", len(raiz))
        for n in raiz[:80]:
            print("   ", "/".join(n.split("/")[-3:])[:150], C[n])
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
