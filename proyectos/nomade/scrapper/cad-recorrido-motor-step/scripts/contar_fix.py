"""Componentes fijos (FIX) de primer nivel en cada ensamble. No guarda nada. python contar_fix.py <raíz> <salida.csv> [excluir]"""
import csv
import glob
import os
import re
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
raiz, salida = sys.argv[1:3]
no = sys.argv[3] if len(sys.argv) > 3 else r"\\Nesting\\|\\Buloner"
sw, propio = cp.conectar()
filas = []
try:
    for a in sorted(glob.glob(raiz + r"\**\*.SLDASM", recursive=True)):
        if re.search(no + r"|~\$", a):
            continue
        d, err, _ = sw.OpenDoc6(a, 2, 3, "", 0, 0)            # 3 = silencioso + solo lectura
        if not d:
            print("ERROR", err, os.path.relpath(a, raiz))
            continue
        como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)   # en un componente liviano IsFixed siempre da False
        cs = [como("IComponent2", c) for c in como("IAssemblyDoc", d).GetComponents(True) or []]
        f = [c.Name2 for c in cs if c.GetSuppression2() and c.IsFixed()]
        filas.append([os.path.relpath(a, raiz), len(cs), len(f), ", ".join(f[:8]) + (" …" if len(f) > 8 else "")])
        print("cfgs", como("IModelDoc2", d).GetConfigurationCount(), como("IModelDoc2", d).ConfigurationManager.ActiveConfiguration.Name, "| suprimidos", sum(c.GetSuppression2() == 0 for c in cs), "|", len(f), "de", len(cs), filas[-1][0], "|", filas[-1][3][:110], flush=True)
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
with open(salida, "w", encoding="utf-8-sig", newline="") as h:
    csv.writer(h, delimiter=";").writerows([["ensamble", "componentes", "fijos", "cuáles"]] + filas)
print("Resumen:", len(filas), "ensambles,", sum(x[2] for x in filas), "fijos")
