"""Pasa a G: los archivos de la lista base (ruta en G: y sha1 que tienen hoy). Frena sin escribir si algo cambió en G: o si alguien tiene abierto el puente.

python ucp_pasar.py <base.json> <copia del puente> <STEP nuevos> <respaldo> [pasar]
Sin "pasar" solo controla.
"""
import csv
import hashlib
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
G = r"G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\V_Actual"
base, copia, step, resp = json.load(open(sys.argv[1], encoding="utf-8")), *map(os.path.abspath, sys.argv[2:5])


def sha(p: str) -> str:
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def nuevo(r: str) -> str:
    return os.path.join(step, os.path.relpath(r, r"Archivos Exportados\STEP")) if r.endswith(".STEP") else os.path.join(copia, r)


abiertos = [f for _, _, fs in os.walk(G) for f in fs if f.startswith("~$")]
mal = [r for r, h in base.items() if sha(os.path.join(G, r)) != h]
falta = [r for r in base if not os.path.exists(nuevo(r))]
print("archivos", len(base), "| abiertos por alguien", abiertos, "| cambiados en G:", mal, "| sin nuevo", falta)
if abiertos or mal or falta or not base:
    sys.exit("FRENO: no se escribió nada")
if "pasar" in sys.argv:
    if os.path.exists(resp):
        sys.exit("FRENO: el respaldo ya existe")
    for r, h in base.items():
        q = os.path.join(resp, r)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copy2(os.path.join(G, r), q)
        if sha(q) != h:
            sys.exit(f"FRENO: respaldo distinto {r}")
    filas = []
    for r, h in base.items():
        n = sha(nuevo(r))
        shutil.copyfile(nuevo(r), os.path.join(G, r))
        ok = sha(os.path.join(G, r)) == n
        filas.append((r, h, n, "OK" if ok else "FALLA"))
        print("OK" if ok else "FALLA", r)
    with open(os.path.join(resp, "sha1.csv"), "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([("archivo", "sha1 anterior", "sha1 nuevo", "control"), *filas])
    print(sum(x[3] != "OK" for x in filas), "fallas")
