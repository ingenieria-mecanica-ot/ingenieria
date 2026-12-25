"""Pasa a su destino el carro con recorrido, el motorreductor del puente y los STEP. Respalda antes, controla después y solo borra los STEP viejos con --borrar-viejos.

python pasar_a_g.py <carro destino> <puente destino> <carpeta de respaldo nueva> [base.csv de un ensayo] [--borrar-viejos]
Se detiene sin escribir nada si un archivo por reemplazar cambió desde que se preparó el pase (REVISAR\\4 - Para pasar a G\\base.csv).
"""
import csv
import glob
import hashlib
import os
import shutil
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
PIL = r"C:\ingenieria\piloto-solidworks"
S = PIL + r"\REVISAR\4 - Para pasar a G"
VAR = "Ecuaciones - RISA V14.txt"
GENERAL = "10.04 - Carro Redler.SLDASM"
T80 = r"Comerciales\Testera 80t"
TESTERO = T80 + r"\Testero motorizado 80 t SLS.SLDASM"
STEP = r"Archivos Exportados\STEP"


def sha(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def copiar(a: str, b: str) -> None:
    os.makedirs(os.path.dirname(b), exist_ok=True)
    shutil.copy2(a, b)
    if sha(a) != sha(b):
        sys.exit(f"[ERROR] La copia no coincide: {b}")


def main() -> None:
    borrar = "--borrar-viejos" in sys.argv
    carro, puente, resp, *otra = [os.path.abspath(a) for a in sys.argv[1:] if not a.startswith("--")]
    destino = {"carro": carro, "puente": puente}
    if os.path.exists(resp):
        sys.exit(f"[ERROR] Ya existe el respaldo {resp}")

    # 1. nada cambió desde que se preparó, y todo lo nuevo está
    base = list(csv.DictReader(open(otra[0] if otra else S + r"\base.csv", encoding="utf-8-sig"), delimiter=";"))
    cambio = [b["archivo"] for b in base if not os.path.exists(os.path.join(destino[b["equipo"]], b["archivo"])) or sha(os.path.join(destino[b["equipo"]], b["archivo"])) != b["sha256"]]
    if cambio:
        sys.exit(f"[ERROR] Cambiaron en el destino, no se toca nada: {cambio}")
    motor = [os.path.join(T80, "Motorreductor NMRV110", os.path.basename(p)) for p in glob.glob(os.path.join(PIL, "puente", T80, "Motorreductor NMRV110", "*.SLD*")) if "~$" not in p]
    cad = [("carro", GENERAL), ("puente", TESTERO)] + [("puente", m) for m in motor]
    steps = [(p, os.path.join(puente, STEP, "Conjuntos", os.path.basename(p))) for p in glob.glob(S + r"\Conjuntos\*.STEP")]
    for eq in ("Puente", "Carro"):
        steps += [(p, os.path.join(destino[eq.lower()], STEP, "Nudos", os.path.basename(p))) for p in glob.glob(PIL + rf"\REVISAR\3 - STEP de nudos\{eq}\*.STEP")]
    print("CAD por copiar:", len(cad), "| STEP por copiar:", len(steps))

    # 2. respaldo comprobado de todo lo que se pisa o se borra
    for b in base:
        copiar(os.path.join(destino[b["equipo"]], b["archivo"]), os.path.join(resp, b["equipo"], b["archivo"]))
    print("respaldados y comprobados:", len(base), "en", resp)

    # 3. CAD: contar los avisos de hoy, copiar, cambiar referencias y archivo de variables
    ver = [("carro", GENERAL), ("puente", TESTERO), ("puente", "10.03 - Scrapper.SLDASM")]
    fallas, avisos_hoy = [], {}
    sw, propio = cp.conectar()
    try:
        for eq, r in ver:
            d, _, _ = sw.OpenDoc6(os.path.join(destino[eq], r), 2, 3, "", 0, 0)
            como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)
            avisos_hoy[r] = como("IModelDoc2", d).Extension.GetWhatsWrongCount()
            sw.CloseAllDocuments(True)
        print("avisos de hoy:", avisos_hoy)
        for eq, r in cad:
            copiar(os.path.join(PIL, eq, r), os.path.join(destino[eq], r))
        for eq, r in cad:
            a, viejo = os.path.join(destino[eq], r), os.path.join(PIL, eq)
            for q in sorted(set((sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2])):
                if q.lower().startswith(viejo.lower() + "\\"):
                    n = destino[eq] + q[len(viejo):]
                    if not os.path.exists(n) or not sw.ReplaceReferencedDocument(a, q, n):
                        fallas.append(("referencia", r, q))
        v, antes = os.path.join(carro, VAR), open(os.path.join(carro, VAR), "rb").read()
        g = como("IModelDoc2", sw.OpenDoc6(os.path.join(carro, GENERAL), 2, 1, "", 0, 0)[0])
        como("IAssemblyDoc", g).ResolveAllLightWeightComponents(False)          # con piezas livianas, guardar abre un aviso de SolidWorks CAM
        em = g.GetEquationMgr()
        if em.LinkToFile and em.FilePath.lower() != v.lower():
            em.LinkToFile = False
            em.FilePath, em.LinkToFile = v, True
            em.UpdateValuesFromExternalEquationFile()
            g.ForceRebuild3(False)
            ok, err, _ = g.Save3(1, 0, 0)
            if not ok or err or em.FilePath.lower() != v.lower():
                fallas.append(("variables", GENERAL, em.FilePath))
        sw.CloseAllDocuments(True)
        if open(v, "rb").read() != antes:
            fallas.append(("variables", VAR, "cambió el contenido"))

        # 4. control: abre sin errores ni avisos nuevos, sin FIX y sin nada que apunte a la carpeta de prueba
        for eq, r in ver:
            d, err, _ = sw.OpenDoc6(os.path.join(destino[eq], r), 2, 3, "", 0, 0)
            como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)
            cs = [como("IComponent2", c) for c in como("IAssemblyDoc", d).GetComponents(True)]
            todos = [como("IComponent2", c).GetPathName() for c in como("IAssemblyDoc", d).GetComponents(False)]
            ajenos = sorted({p for p in todos if not p.lower().startswith(destino[eq].lower())})
            fijos = [c.Name2 for c in cs if c.GetSuppression2() and c.IsFixed()]
            avisos = como("IModelDoc2", d).Extension.GetWhatsWrongCount()
            print(r, "| error", err, "| avisos", avisos, "| componentes", len(todos), "| fijos", len(fijos), "| de afuera", len(ajenos), ajenos[:3])
            if err or avisos > avisos_hoy[r] or fijos or any(p.lower().startswith(PIL.lower()) for p in ajenos):
                fallas.append(("control", r, (err, avisos, fijos, ajenos[:3])))
            sw.CloseAllDocuments(True)
    finally:
        if propio:
            sw.ExitApp()
    if fallas:
        sys.exit(f"[ERROR] CAD con fallas; el respaldo está en {resp}. No se tocaron los STEP: {fallas}")

    # 5. STEP nuevos y, si se pidió, borrado de los viejos ya respaldados
    for a, b in steps:
        copiar(a, b)
    print("STEP copiados y comprobados:", len(steps))
    viejos = [b for b in base if b["accion"] == "borrar"]
    if borrar:
        for b in viejos:
            r = os.path.join(puente, b["archivo"])
            if sha(os.path.join(resp, b["equipo"], b["archivo"])) == b["sha256"] and sha(r) == b["sha256"]:
                os.remove(r)
        print("viejos borrados:", sum(not os.path.exists(os.path.join(puente, b["archivo"])) for b in viejos), "de", len(viejos))
    print("Resumen: pase completo, 0 fallas")


if __name__ == "__main__":
    main()
