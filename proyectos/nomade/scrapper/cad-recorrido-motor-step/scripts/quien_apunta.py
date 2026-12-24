"""Referencias guardadas en cada archivo de una carpeta que apuntan a C:\\ingenieria. No abre ni modifica documentos. python quien_apunta.py <carpeta>"""
import collections
import glob
import os
import sys

import crear_perfil as cp

sys.stdout.reconfigure(encoding="utf-8")
raiz = sys.argv[1]
sw, propio = cp.conectar()
n, c = 0, collections.Counter()
try:
    for a in sorted(glob.glob(raiz + r"\**\*.SLD[AP][SR][MT]", recursive=True)):
        if "~$" in a:
            continue
        n += 1
        for busca in (False, True):                       # sin y con las reglas de búsqueda de SolidWorks
            for r in set((sw.GetDocumentDependencies2(a, False, busca, False) or ())[1::2]):
                if r.lower().startswith("c:\\ingenieria"):
                    c[busca] += 1
                    print("busca" if busca else "guardada", "|", os.path.relpath(a, raiz), "->", r, flush=True)
finally:
    if propio:
        sw.ExitApp()
print("Resumen: archivos", n, "| a C:\\ingenieria", dict(c))
