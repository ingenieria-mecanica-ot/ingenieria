"""Los dos ensambles del motorreductor del puente pasan a tomar sus piezas de la carpeta en que están. Respalda también la pieza LENTAX, que corrige dxf_lentax.py.

python asociar_g.py <V_Actual carro> <V_Actual puente> <respaldo nuevo>
"""
import glob
import hashlib
import os
import shutil
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
carro, puente, resp = map(os.path.abspath, sys.argv[1:4])
MOTOR = os.path.join(puente, r"Comerciales\Testera 80t\Motorreductor NMRV110")
LENTAX = os.path.join(carro, r"10.06 - Redler\Comerciales\LENTAX\Lentax KL45-180 30HP.SLDPRT")


def sha(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def medir(a: str) -> tuple:
    d, err, _ = sw.OpenDoc6(a, 2, 3, "", 0, 0)
    asm, m = como("IAssemblyDoc", d), como("IModelDoc2", d)
    asm.ResolveAllLightWeightComponents(False)
    cs = [como("IComponent2", c).GetPathName() for c in asm.GetComponents(False)]
    r = err, m.Extension.GetWhatsWrongCount(), len(cs), round(m.Extension.CreateMassProperty().Mass, 4)
    sw.CloseAllDocuments(True)
    return r, sorted({os.path.dirname(c) for c in cs})


ens = sorted(glob.glob(MOTOR + r"\*.SLDASM"))
if len(ens) != 2 or os.path.exists(resp) or any(os.path.exists(os.path.join(os.path.dirname(a), "~$" + os.path.basename(a))) for a in ens + [LENTAX]):
    sys.exit("[ERROR] No es lo previsto o hay un archivo abierto: no se toca nada")
for a in ens + [LENTAX]:
    b = os.path.join(resp, os.path.basename(a))
    os.makedirs(resp, exist_ok=True)
    shutil.copy2(a, b)
    if sha(a) != sha(b):
        sys.exit(f"[ERROR] Respaldo distinto: {b}")
print("respaldados y comprobados", len(ens) + 1)
sw, propio = cp.conectar()
fallas = 0
try:
    for a in ens:
        antes, _ = medir(a)
        for r in sorted(set((sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2])):
            n = os.path.join(MOTOR, os.path.basename(r))
            if r.lower() != n.lower() and not (os.path.exists(n) and sw.ReplaceReferencedDocument(a, r, n)):
                fallas += 1
        despues, carpetas = medir(a)
        quedan = [r for r in (sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2] if not r.lower().startswith(MOTOR.lower())]
        bien = antes == despues and not antes[0] and not quedan and [c.lower() for c in carpetas] == [MOTOR.lower()]
        fallas += not bien
        print("OK" if bien else "FALLA", os.path.basename(a), "(error, avisos, piezas, kg)", antes, despues, quedan, carpetas if not bien else "")
finally:
    if propio:
        sw.ExitApp()
print("Resumen asociar: fallas", fallas)
