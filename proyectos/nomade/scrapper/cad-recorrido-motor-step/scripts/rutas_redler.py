"""Rutas guardadas a C:\\ingenieria\\carro-v8 en el redler 10.06: pasan al mismo archivo dentro de V_Actual. No toca otra cosa.

python rutas_redler.py medir <V_Actual> <salida.json>              abre cada ensamble solo lectura: errores, avisos, piezas y peso
python rutas_redler.py corregir <V_Actual> <respaldo nuevo>        respalda, comprueba la copia y cambia las rutas
"""
import glob
import hashlib
import json
import os
import shutil
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
VIEJA = "C:\\ingenieria\\carro-v8\\"


def sha(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def rutas(sw, a: str) -> list[str]:
    return sorted(set((sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2]))


def medir(sw, raiz: str, salida: str) -> None:
    r = {}
    for a in sorted(glob.glob(raiz + r"\10.06 - Redler\**\*.SLDASM", recursive=True)) + [raiz + r"\10.04 - Carro Redler.SLDASM"]:
        if "~$" in a:
            continue
        d, err, _ = sw.OpenDoc6(a, 2, 3, "", 0, 0)
        asm, m = como("IAssemblyDoc", d), como("IModelDoc2", d)
        asm.ResolveAllLightWeightComponents(False)
        cs = [como("IComponent2", c) for c in asm.GetComponents(False)]
        r[os.path.relpath(a, raiz)] = {"error": err, "avisos": m.Extension.GetWhatsWrongCount(), "piezas": len(cs), "kg": round(m.Extension.CreateMassProperty().Mass, 4),
                                       "de C:": sorted({c.GetPathName() for c in cs if c.GetPathName().lower().startswith("c:\\ingenieria\\carro-v8")})}
        sw.CloseAllDocuments(True)
    json.dump(r, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Resumen medir: ensambles", len(r), "| con error", sum(v["error"] != 0 for v in r.values()), "| que toman piezas de C:", sum(bool(v["de C:"]) for v in r.values()))


def corregir(sw, raiz: str, resp: str) -> None:
    if os.path.exists(resp):
        sys.exit(f"[ERROR] Ya existe {resp}")
    todos = [a for e in ("SLDASM", "SLDPRT") for a in glob.glob(raiz + rf"\**\*.{e}", recursive=True)]
    if any("~$" in os.path.basename(a) for a in glob.glob(raiz + r"\**\~$*", recursive=True)):
        sys.exit("[ERROR] Hay archivos abiertos: no se toca nada")
    plan = {a: v for a in todos if (v := [r for r in rutas(sw, a) if r.lower().startswith(VIEJA.lower())])}
    fuera = [a for a in plan if "\\10.06 - Redler\\" not in a]
    sin_par = [r for v in plan.values() for r in v if not os.path.exists(raiz + "\\" + r[len(VIEJA):])]
    print("archivos", len(plan), "| rutas", sum(map(len, plan.values())), "| fuera del 10.06", fuera, "| sin par", sin_par)
    if len(plan) != 21 or fuera or sin_par:
        sys.exit("[ERROR] No es lo previsto: no se toca nada")
    for a in plan:
        b = os.path.join(resp, os.path.relpath(a, raiz))
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copy2(a, b)
        if sha(a) != sha(b):
            sys.exit(f"[ERROR] Respaldo distinto: {b}")
    print("respaldados y comprobados", len(plan), flush=True)
    mal = [(a, r) for a, v in plan.items() for r in v if not sw.ReplaceReferencedDocument(a, r, raiz + "\\" + r[len(VIEJA):])]
    quedan = [(os.path.relpath(a, raiz), r) for a in todos for r in rutas(sw, a) if r.lower().startswith(VIEJA.lower())]
    print("Resumen corregir: fallaron", len(mal), [os.path.basename(a) + " -> " + r for a, r in mal], "| rutas viejas que quedan", len(quedan), quedan[:5])


sw, propio = cp.conectar()
try:
    {"medir": medir, "corregir": corregir}[sys.argv[1]](sw, os.path.abspath(sys.argv[2]), sys.argv[3])
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
