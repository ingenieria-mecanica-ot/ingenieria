"""En la copia: las piezas y conjuntos que toman variables del archivo de C:\\ingenieria\\carro-v8 pasan a tomarlas del de la propia copia.

Solo guarda los que cambia. Al final controla que el archivo de variables de la copia siga idéntico al de origen. Uso: python vincular_copia.py <raíz>
"""
import glob
import os
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
ORIGEN, raiz = r"C:\ingenieria\carro-v8", os.path.abspath(sys.argv[1])
NOMBRE = "Ecuaciones - RISA V14.txt"
VAR = os.path.join(raiz, NOMBRE)
assert raiz.lower() != ORIGEN.lower() and os.path.exists(VAR)
antes = open(VAR, "rb").read()
n = {"revisados": 0, "vinculados": 0, "fallas": 0}
sw, propio = cp.conectar()
try:
    for a in sorted(glob.glob(raiz + r"\**\*.SLD[AP][SR][MT]", recursive=True)):
        if os.path.basename(a).startswith("~$") or "\\Comerciales\\" in a:
            continue
        d = como("IModelDoc2", sw.OpenDoc6(a, 2 if a.lower().endswith("asm") else 1, 1, "", 0, 0)[0])
        n["revisados"] += 1
        em = d.GetEquationMgr()
        if em.LinkToFile and em.FilePath.lower() != VAR.lower():
            if a.lower().endswith("asm"):
                como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)   # con piezas livianas, guardar abre un aviso de SolidWorks CAM
            em.LinkToFile = False
            em.FilePath, em.LinkToFile = VAR, True
            em.UpdateValuesFromExternalEquationFile()
            d.ForceRebuild3(False)
            ok, err, _ = d.Save3(1, 0, 0)
            bien = ok and not err and em.FilePath.lower() == VAR.lower() and d.Extension.GetWhatsWrongCount() == 0
            n["vinculados"] += 1
            n["fallas"] += not bien
            print("OK" if bien else "FALLA", os.path.basename(a), flush=True)
        sw.CloseAllDocuments(True)
finally:
    if propio:
        sw.ExitApp()
n["fallas"] += open(VAR, "rb").read() != antes
print("Resumen vincular", n)
