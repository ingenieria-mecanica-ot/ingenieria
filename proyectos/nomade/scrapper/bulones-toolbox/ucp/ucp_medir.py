"""Mide cada cuerpo de un STEP o ensamble: pieza, configuración, volumen, área, caras y caja en ejes del conjunto. No guarda nada.

python ucp_medir.py <salida.json> <archivo> [filtro de componente]
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cad-recorrido-motor-step", "scripts"))
import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")


def cuerpos(asm, filtro: str = "") -> list:
    r = []

    def baja(c) -> None:
        if c.GetSuppression2() == 0:
            return
        hijos = c.GetChildren()
        for h in hijos or ():
            baja(como("IComponent2", h))
        if hijos or not re.search(filtro, c.Name2):
            return
        for x in c.GetBodies3(0, None)[0] or ():
            y = como("IBody2", como("IBody2", x).Copy())
            y.ApplyTransform(c.Transform2)
            m = y.GetMassProperties(1.0)
            b = (np.array(y.GetBodyBox()) * 1000).round(2)
            r.append({"nombre": c.Name2, "ruta": c.GetPathName(), "cfg": c.ReferencedConfiguration, "visible": c.Visible == 1, "vol": round(m[3] * 1e9, 1), "area": round(m[4] * 1e6, 1),
                      "caras": y.GetFaceCount(), "cg": [round(v * 1000, 2) for v in m[:3]], "min": b[:3].tolist(), "max": b[3:].tolist()})

    for c in asm.GetComponents(True):
        baja(como("IComponent2", c))
    return r


def abrir(sw, ruta: str):
    if ruta.upper().endswith((".STEP", ".STP")):
        d = sw.LoadFile4(ruta, "r", None, 0)
        d = d[0] if isinstance(d, tuple) else d
    else:
        d = sw.OpenDoc6(ruta, 2, 3, "", 0, 0)[0]             # silencioso y solo lectura
    m = como("IModelDoc2", d)
    como("IAssemblyDoc", m).ResolveAllLightWeightComponents(False)
    return m


if __name__ == "__main__":
    sal, ruta = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    sw, propio = cp.conectar()
    try:
        m = abrir(sw, ruta)
        L = cuerpos(como("IAssemblyDoc", m), sys.argv[3] if len(sys.argv) > 3 else "")
        json.dump(L, open(sal, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for x in L:
            print(x["nombre"][-70:], "|", x["cfg"], "| vis", x["visible"], "| vol", x["vol"], "| caras", x["caras"], "|", x["min"], x["max"])
    finally:
        sw.CloseAllDocuments(True)
        if propio:
            sw.ExitApp()
