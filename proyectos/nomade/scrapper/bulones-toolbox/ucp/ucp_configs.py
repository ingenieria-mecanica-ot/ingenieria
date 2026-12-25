"""Mide todas las configuraciones de un ensamble en una sola sesión, como están guardadas y después de regenerar. No guarda nada.

python ucp_configs.py <salida.json> <ensamble>
"""
import json
import os
import sys

from ucp_medir import abrir, como, cp, cuerpos

sal, ruta = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sw, propio = cp.conectar()
R = {}
try:
    m = abrir(sw, ruta)
    print("configuraciones", m.GetConfigurationNames(), "| activa", como("IConfiguration", m.GetActiveConfiguration()).Name, flush=True)
    for c in m.GetConfigurationNames():
        ok = m.ShowConfiguration2(c)
        como("IAssemblyDoc", m).ResolveAllLightWeightComponents(False)
        R[c] = {"guardado": cuerpos(como("IAssemblyDoc", m)), "malos": m.Extension.GetWhatsWrongCount()}
        m.ForceRebuild3(False)
        R[c]["regenerado"] = cuerpos(como("IAssemblyDoc", m))
        R[c]["malos_regenerado"] = m.Extension.GetWhatsWrongCount()
        print(c, ok, "cuerpos", len(R[c]["guardado"]), "| avisos", R[c]["malos"], R[c]["malos_regenerado"], flush=True)
        json.dump(R, open(sal, "w", encoding="utf-8"), ensure_ascii=False)
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
