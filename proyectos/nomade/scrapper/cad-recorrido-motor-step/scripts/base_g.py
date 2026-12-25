"""Huella de los archivos que el pase a G: va a pisar o borrar. Solo lee. python base_g.py <carro> <puente> <salida.csv>"""
import csv
import os
import sys

from pasar_a_g import GENERAL, S, STEP, TESTERO, sha

carro, puente, salida = sys.argv[1:4]
filas = [["carro", GENERAL, "reemplazar"], ["puente", TESTERO, "reemplazar"]]
for v in csv.DictReader(open(S + r"\viejos-a-borrar.csv", encoding="utf-8-sig"), delimiter=";"):
    filas.append(["puente", os.path.join(STEP, "Conjuntos", v["archivo"]), "reemplazar" if v["lo reemplaza"] == "mismo nombre" else "borrar"])
with open(salida, "w", encoding="utf-8-sig", newline="") as f:
    csv.writer(f, delimiter=";").writerows([["equipo", "archivo", "accion", "sha256"]] + [x + [sha(os.path.join({"carro": carro, "puente": puente}[x[0]], x[1]))] for x in filas])
print(len(filas))
