"""Después del pase: compara G: con la foto previa y cada STEP con su origen. Solo lee."""
import csv
import hashlib
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
B = r"G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo"
D = {"carro": B + r"\10.04-Carro Redler\V_Actual", "puente": B + r"\10.03-Scrapper\V_Actual"}
S = r"C:\ingenieria\piloto-solidworks\REVISAR"


def sha(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


antes = {a: (b, c) for a, b, c in (x.rstrip("\n").rsplit("|", 2) for x in open(r"C:\ingenieria\carro-v8\_control\g-antes-pase.txt", encoding="utf-8"))}
hoy = {}
for v in D.values():
    for d, _, fs in os.walk(v):
        for f in fs:
            p = os.path.join(d, f)
            s = os.stat(p)
            hoy[p] = (str(s.st_size), str(int(s.st_mtime)))
base = {os.path.join(D[r["equipo"]], r["archivo"]): r["accion"] for r in csv.DictReader(open(S + r"\4 - Para pasar a G\base.csv", encoding="utf-8-sig"), delimiter=";")}
nuevos, faltan = hoy.keys() - antes.keys(), antes.keys() - hoy.keys()
cambian = {p for p in hoy.keys() & antes.keys() if hoy[p] != antes[p]}
print("antes", len(antes), "| hoy", len(hoy), "| nuevos", len(nuevos), "| faltan", len(faltan), "| cambiados", len(cambian))
print("faltan fuera de la lista:", [p for p in faltan if base.get(p) != "borrar"])
print("cambiados fuera de la lista:", [os.path.relpath(p, B) for p in cambian if p not in base])
print("nuevos que no son STEP ni motorreductor:", [os.path.relpath(p, B) for p in nuevos if not p.upper().endswith(".STEP") and "Motorreductor NMRV110" not in p])
n = mal = 0
for a, b in ((r"\4 - Para pasar a G\Conjuntos", D["puente"] + r"\Archivos Exportados\STEP\Conjuntos"), (r"\3 - STEP de nudos\Puente", D["puente"] + r"\Archivos Exportados\STEP\Nudos"), (r"\3 - STEP de nudos\Carro", D["carro"] + r"\Archivos Exportados\STEP\Nudos")):
    for x in os.listdir(S + a):
        if x.upper().endswith(".STEP"):
            n += 1
            q = os.path.join(b, x)
            mal += not (os.path.exists(q) and sha(q) == sha(os.path.join(S + a, x)))
print("STEP comparados", n, "| distintos", mal)
