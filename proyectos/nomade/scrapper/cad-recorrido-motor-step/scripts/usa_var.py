"""Qué piezas y ensambles usan una variable y de qué archivo la leen. Solo lectura. python usa_var.py <carpeta> <variable> <parte> <partes>"""
import glob
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
k, n = int(sys.argv[3]), int(sys.argv[4])
v, vistos, vinc = '"' + sys.argv[2] + '"', 0, 0
sw, propio = cp.conectar()
try:
    for a in sorted(x for x in glob.glob(sys.argv[1] + r"\**\*.SLD[AP][SR][MT]", recursive=True) if "~$" not in x)[k::n]:
        d = como("IModelDoc2", sw.OpenDoc6(a, 2 if a.upper().endswith("ASM") else 1, 3, "", 0, 0)[0])
        e = d.GetEquationMgr()
        vistos += 1
        vinc += bool(e.LinkToFile)
        q = [(e.Equation(i), e.Value(i)) for i in range(e.GetCount()) if v in e.Equation(i)]
        if q:
            print(a[len(sys.argv[1]):], "|", q, "|", e.FilePath if e.LinkToFile else "sin vínculo", flush=True)
        sw.CloseAllDocuments(True)
finally:
    if propio:
        sw.ExitApp()
print("Resumen: vistos", vistos, "vinculados", vinc)
