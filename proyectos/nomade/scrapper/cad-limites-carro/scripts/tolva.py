"""Mide (sin guardar) la tolva de descarga: posición de cada chapa y distancia a cada pieza vecina. python tolva.py <raíz> <salida sin extensión>"""
import json
import os
import re
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
raiz, salida = os.path.abspath(sys.argv[1]), sys.argv[2]
sw, propio = cp.conectar()
r = {}
try:
    d, err, av = sw.OpenDoc6(os.path.join(raiz, "10.04 - Carro Redler.SLDASM"), 2, 3, "", 0, 0)
    asm = como("IModelDoc2", d)
    ens = como("IAssemblyDoc", asm)
    ens.ResolveAllLightWeightComponents(False)
    r["abre"] = [err, av, asm.ConfigurationManager.ActiveConfiguration.Name, list(asm.GetConfigurationNames()), asm.Extension.GetWhatsWrongCount()]
    hojas = []
    for c in ens.GetComponents(False):
        c = como("IComponent2", c)
        if c.GetSuppression2() and not c.GetPathName().lower().endswith("asm") and c.GetBox(False, False):
            hojas.append((c, np.array(c.GetBox(False, False)) * 1000))
    tv = [(c, b) for c, b in hojas if re.search(r" - TV\d", c.GetPathName())]
    r["tv"] = {}
    for c, b in tv:
        x = {"arch": c.GetPathName(), "caja": b.round(1).tolist(), "t": [round(v * (1000 if i in (9, 10, 11) else 1), 4) for i, v in enumerate(como("IMathTransform", c.Transform2).ArrayData)], "cerca": []}
        ag = []
        for bd in c.GetBodies3(0, None)[0] or ():
            for f in como("IBody2", bd).GetFaces():
                s = como("ISurface", como("IFace2", f).GetSurface())
                if s.IsCylinder():
                    ag.append(round(s.CylinderParams[6] * 1000, 2))
        x["radios"] = sorted(ag)
        for k, q in hojas:
            if k.Name2 == c.Name2 or max(np.maximum(b[:3] - q[3:], q[:3] - b[3:])) > 120:
                continue
            dd = asm.ClosestDistance(c, k)
            x["cerca"].append([k.Name2, round(dd[0] * 1000, 2), [round(v * 1000, 1) for v in dd[1] or ()], [round(v * 1000, 1) for v in dd[2] or ()]])
        x["cerca"].sort(key=lambda z: z[1])
        r["tv"][c.Name2] = x
    for i, v in enumerate(("*Isometric", "*Right", "*Front")):
        asm.ShowNamedView2(v, -1)
        asm.ViewZoomtofit2()
        asm.SaveBMP(f"{salida}-{i}.bmp", 1400, 1400)
finally:
    json.dump(r, open(salida + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
print("listo", r.get("abre"))
