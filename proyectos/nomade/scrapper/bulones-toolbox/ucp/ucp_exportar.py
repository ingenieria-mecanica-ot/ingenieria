"""Exporta UCP - Fijo y UCP - Movil desde la copia local de Apoyos cinta, regenerado sin guardar; reimporta y mide lo exportado; capturas.

python ucp_exportar.py <ensamble> <carpeta con los STEP viejos> <salida> <STEP del nudo UCP-F>
"""
import json
import os
import sys

from ucp_medir import abrir, como, cp, cuerpos

ASM, VIEJOS, SAL, NUDO = (os.path.abspath(a) for a in sys.argv[1:5])
assert not SAL.lower().startswith("g:"), "la salida es local"
os.makedirs(SAL, exist_ok=True)


def foto(m, destino: str) -> None:
    m.ShowNamedView2("*Isometric", 7)
    m.ViewZoomtofit2()
    print("captura", m.SaveBMP(destino, 1400, 1000), os.path.basename(destino), flush=True)


def caras_columna(asm) -> list:
    def baja(c):
        for h in c.GetChildren() or ():
            yield from baja(como("IComponent2", h))
        if "Columna" in c.Name2 and not c.GetChildren():
            yield c
    for c in asm.GetComponents(True):
        for x in baja(como("IComponent2", c)):
            return sorted(round(como("IFace2", f).GetArea() * 1e6, 1) for f in como("IBody2", x.GetBodies3(0, None)[0][0]).GetFaces())
    return []


sw, propio = cp.conectar()
R = {}
try:
    sw.SetUserPreferenceIntegerValue(75, 214)                 # swStepAP
    m = abrir(sw, ASM)
    for n in ("Fijo", "Movil"):
        m.ShowConfiguration2(n)
        como("IAssemblyDoc", m).ResolveAllLightWeightComponents(False)
        m.ForceRebuild3(False)
        m.ClearSelection2(True)
        activa = como("IConfiguration", m.GetActiveConfiguration()).Name
        ok = m.Extension.SaveAs3(os.path.join(SAL, f"UCP - {n}.STEP"), 0, 1, None, None, 0, 0)
        R[n] = {"modelo": cuerpos(como("IAssemblyDoc", m)), "col_modelo": caras_columna(como("IAssemblyDoc", m))}
        print(n, "config activa", activa, "| exportado", ok, "| avisos", m.Extension.GetWhatsWrongCount(), flush=True)
    sw.CloseAllDocuments(True)
    for n in ("Fijo", "Movil"):
        for k, p in (("nuevo", SAL), ("viejo", VIEJOS)):
            s = abrir(sw, os.path.join(p, f"UCP - {n}.STEP"))
            R[n][k] = cuerpos(como("IAssemblyDoc", s))
            R[n]["col_" + k] = caras_columna(como("IAssemblyDoc", s))
            foto(s, os.path.join(SAL, f"{k}-{n}.bmp"))
            sw.CloseAllDocuments(True)
    d = sw.LoadFile4(NUDO, "r", None, 0)
    s = como("IPartDoc", d[0] if isinstance(d, tuple) else d)
    R["nudo"] = [{"vol": round(b.GetMassProperties(1.0)[3] * 1e9, 1), "caja": [round(v * 1000, 2) for v in b.GetBodyBox()]} for b in (como("IBody2", x) for x in s.GetBodies2(0, False))] if s else []
finally:
    json.dump(R, open(os.path.join(SAL, "control.json"), "w", encoding="utf-8"), ensure_ascii=False)
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
