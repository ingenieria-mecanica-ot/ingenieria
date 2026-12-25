"""Abre un ensamble de G: solo lectura y dice qué carga de fuera de G:. python control_g.py <ensamble> <salida.json>"""
import collections
import json
import os
import re
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
sw, propio = cp.conectar()
try:
    d, err, _ = sw.OpenDoc6(sys.argv[1], 2, 3, "", 0, 0)
    asm, m = como("IAssemblyDoc", d), como("IModelDoc2", d)
    asm.ResolveAllLightWeightComponents(False)
    cs = [como("IComponent2", c) for c in asm.GetComponents(False)]
    fuera = collections.defaultdict(lambda: [0, set()])
    for c in cs:
        p = c.GetPathName()
        if p and p[:2].lower() != "g:" and not re.search(r"\\swx\d+\\", p):
            padre = c.GetParent()
            fuera[p][0] += 1
            fuera[p][1].add(como("IComponent2", padre).GetPathName() if padre else "(general)")
    carpetas = collections.Counter("virtual" if re.search(r"\\swx\d+\\", c.GetPathName()) else c.GetPathName()[:2].upper() for c in cs)
    r = {"error": err, "avisos": m.Extension.GetWhatsWrongCount(), "piezas": len(cs), "kg": round(m.Extension.CreateMassProperty().Mass, 3), "unidades": carpetas,
         "fuera de G:": {k: [v[0], sorted(v[1])] for k, v in sorted(fuera.items())}}
    json.dump(r, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: v for k, v in r.items() if k != "fuera de G:"}, "| archivos fuera de G:", len(fuera))
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
print("Resumen: fin")
