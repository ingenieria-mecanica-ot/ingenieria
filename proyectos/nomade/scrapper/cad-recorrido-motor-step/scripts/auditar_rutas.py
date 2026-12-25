"""Todo lo que un V_Actual guarda apuntando fuera de su propia carpeta. Solo lectura.

python auditar_rutas.py refs <V_Actual> <salida.csv>       referencias guardadas (no abre documentos)
python auditar_rutas.py vars <V_Actual> <salida.csv>       archivo de variables vinculado de cada pieza y ensamble (los abre solo lectura)
"""
import csv
import glob
import os
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
modo, raiz, salida = sys.argv[1:4]
sw, propio = cp.conectar()
filas, n = [], 0
try:
    for a in sorted(a for e in ("SLDASM", "SLDPRT", "SLDDRW") for a in glob.glob(raiz + rf"\**\*.{e}", recursive=True)):
        if "~$" in a or (modo == "vars" and a.upper().endswith("SLDDRW")):
            continue
        n += 1
        if modo == "refs":
            rs = set((sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2])
        else:
            d = sw.OpenDoc6(a, 2 if a.upper().endswith("ASM") else 1, 3, "", 0, 0)[0]
            if d is None:
                filas.append((os.path.relpath(a, raiz), "NO ABRE"))
                continue
            em = como("IModelDoc2", d).GetEquationMgr()
            rs = {em.FilePath} if em.LinkToFile else set()
            sw.CloseAllDocuments(True)
        filas += [(os.path.relpath(a, raiz), r) for r in sorted(rs) if not r.lower().startswith(raiz.lower() + "\\")]
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
csv.writer(open(salida, "w", encoding="utf-8-sig", newline=""), delimiter=";").writerows([("archivo", "apunta a")] + filas)
print("Resumen", modo, "archivos", n, "| apuntan afuera", len(filas))
