"""Pasa a G: el puente (un archivo) y después el carro (39). Sin --escribir solo comprueba. Se detiene sin escribir si algo cambió en G: desde la copia o si hay un archivo abierto."""
import csv
import hashlib
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = r"G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo"
CARRO, PUENTE = RAIZ + r"\10.04-Carro Redler\V_Actual", RAIZ + r"\10.03-Scrapper\V_Actual"
CTL = r"C:\ingenieria\carro-uniones-20261228\_control"
RESP = r"C:\ingenieria\respaldo-G-20261228-uniones"
N = "10.03 - Scrapper.SLDASM"
# marcas de apertura del 4 dic 2026 cuyos archivos ya no existen
VIEJAS = {"~$10.03.01.04.01 - KBP M20x60.SLDASM", "~$10.03.01.04.01 - KBR M20x60.SLDASM"}


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def base(nombre):
    with open(os.path.join(CTL, nombre), encoding="utf-8-sig") as f:
        return {r["archivo"]: r["sha1"] for r in csv.DictReader(f, delimiter=";")}


def frenos():
    mal = []
    for carpeta, b in ((CARRO, base("base-g.csv")), (PUENTE, base("base-g-puente.csv"))):
        for d, _, fs in os.walk(carpeta):
            mal += ["abierto " + x for x in fs if x.startswith("~$") and x not in VIEJAS]
        mal += ["cambió o falta " + r for r, s in b.items() if not os.path.exists(os.path.join(carpeta, r)) or sha(os.path.join(carpeta, r)) != s]
    return mal


lista = json.load(open(CTL + r"\paso-lista.json", encoding="utf-8"))
pases = [(CTL + r"\paso-puente", PUENTE, "10.03", N)] + [(CTL + r"\paso", CARRO, "10.04", a) for a in lista]
mal = frenos() + ["respaldo distinto " + a for _, g, eq, a in pases if sha(os.path.join(RESP, eq, a)) != sha(os.path.join(g, a))]
if mal:
    raise SystemExit(f"[NO SE ESCRIBE] {len(mal)}: {mal[:10]}")
print("comprobado:", len(pases), "archivos por escribir, G: sin cambios, respaldo completo")
if "--escribir" in sys.argv:
    lineas = []
    for origen, g, eq, a in pases:
        s = sha(os.path.join(origen, a))
        shutil.copyfile(os.path.join(origen, a), os.path.join(g, a))
        assert sha(os.path.join(g, a)) == s, a
        lineas.append(f"{s}  {eq}\\{a}\n")
    with open(RESP + r"\sha1-nuevos.txt", "w", encoding="utf-8") as f:
        f.writelines(lineas)
    print("escritos y verificados", len(lineas))
