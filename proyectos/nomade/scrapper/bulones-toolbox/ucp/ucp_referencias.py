"""Prepara los ensambles de la copia para G:: los copia a una carpeta aparte y les cambia las referencias de la copia por las de G:. No abre documentos ni escribe en G:.

python ucp_referencias.py <copia del puente> <carpeta de salida nueva> <ensamble relativo> [...]
Controla contra el archivo que hoy está en G:: tiene que apuntar a los mismos documentos.
"""
import os
import shutil
import sys

from ucp_medir import cp

sys.stdout.reconfigure(encoding="utf-8")
G = r"G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\V_Actual"
COPIA, SAL = map(os.path.abspath, sys.argv[1:3])
assert not SAL.lower().startswith("g:")
if os.path.exists(SAL):
    sys.exit("FRENO: la carpeta de salida ya existe")
refs = lambda sw, a: set((sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2])
fallas = 0
sw, propio = cp.conectar()
try:
    for r in sys.argv[3:]:
        n = os.path.join(SAL, r)
        os.makedirs(os.path.dirname(n), exist_ok=True)
        shutil.copyfile(os.path.join(COPIA, r), n)
        cambiadas = 0
        for q in sorted(refs(sw, n)):
            if q.lower().startswith(COPIA.lower() + "\\"):
                destino = G + q[len(COPIA):]
                if not os.path.exists(destino) or not sw.ReplaceReferencedDocument(n, q, destino):
                    fallas += 1
                    print("FALLA", q)
                cambiadas += 1
        hoy, nuevo = ({q.lower() for q in refs(sw, a)} for a in (os.path.join(G, r), n))
        locales = [q for q in nuevo if q.startswith("c:\\ingenieria")]
        fallas += bool(locales) + (hoy != nuevo)
        print(r, "| referencias", len(nuevo), "| reapuntadas", cambiadas, "| a C:\\ingenieria", locales[:3], "| solo en G: hoy", sorted(hoy - nuevo)[:5], "| solo en el nuevo", sorted(nuevo - hoy)[:5])
finally:
    if propio:
        sw.ExitApp()
print("Resumen", "OK" if not fallas else f"{fallas} fallas")
sys.exit(bool(fallas))
