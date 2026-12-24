"""En una copia: toda referencia guardada a la carpeta de origen pasa a la misma ruta dentro de la copia. No abre los documentos.

python corregir_de.py <origen> <copia>
"""
import glob
import os
import sys

import crear_perfil as cp

sys.stdout.reconfigure(encoding="utf-8")
ORIGEN, raiz = os.path.abspath(sys.argv[1]).lower(), os.path.abspath(sys.argv[2])
n, falta, fuera = 0, set(), set()
sw, propio = cp.conectar()
try:
    todos = [a for e in ("SLDASM", "SLDPRT", "SLDDRW") for a in glob.glob(raiz + r"\**\*." + e, recursive=True) if not os.path.basename(a).startswith("~$")]
    for a in todos:
        for r in sorted(set((sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2])):
            if r.lower().startswith(raiz.lower()):
                continue
            nuevo = raiz + r[len(ORIGEN):] if r.lower().startswith(ORIGEN + "\\") else ""
            if nuevo and os.path.exists(nuevo):
                if sw.ReplaceReferencedDocument(a, r, nuevo):
                    n += 1
                else:
                    falta.add((os.path.relpath(a, raiz), r))
            else:
                fuera.add((os.path.relpath(a, raiz), r))
finally:
    if propio:
        sw.ExitApp()
print("archivos", len(todos), "| corregidas", n, "| fallaron", len(falta), "| de afuera", len(fuera))
for a, r in sorted(falta) + sorted(fuera):
    print("  ", a, "->", r)
