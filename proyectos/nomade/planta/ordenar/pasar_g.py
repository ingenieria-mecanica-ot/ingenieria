"""Copia las dos cintas a la carpeta nueva de G: y las compara por sha1 con la copia local. Nunca escribe sobre algo que exista.

python pasar_g.py <carpeta V_Actual local> <lista de salida .csv> [pasar]
Sin "pasar" solo controla el destino y escribe la lista.
"""
import concurrent.futures
import csv
import os
import shutil
import sys

from foto_g import P, archivos, sha1

DESTINO = os.path.join(P, "10.07 y 10.08 - Cintas")
LOCAL, LISTA = (os.path.abspath(a) for a in sys.argv[1:3])
filas = []
for r in sorted(os.path.relpath(f, LOCAL) for f in archivos(LOCAL)):
    if not r.lower().endswith((".sldprt", ".sldasm")):
        sys.exit(f"FRENO: archivo ajeno {r}")
    f = os.path.join(LOCAL, r)
    filas.append((os.path.join("10.07 y 10.08 - Cintas", "V_Actual", r), os.path.getsize(f), sha1(f)))
with open(LISTA, "w", newline="", encoding="utf-8-sig") as s:
    csv.writer(s, delimiter=";").writerows([("archivo nuevo, dentro de 10-Frac-sand Silo", "bytes", "sha1 de la copia local"), *filas])
print("archivos", len(filas), "| MB", round(sum(x[1] for x in filas) / 1e6, 1), "| ruta más larga", max(len(os.path.join(P, x[0])) for x in filas))
if os.path.exists(DESTINO):
    sys.exit(f"FRENO: ya existe {DESTINO}")
if "pasar" in sys.argv:
    for r, _, _ in filas:
        q = os.path.join(P, r)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(os.path.join(LOCAL, os.path.relpath(r, r"10.07 y 10.08 - Cintas\V_Actual")), "rb") as a, open(q, "xb") as b:
            shutil.copyfileobj(a, b)
    with concurrent.futures.ThreadPoolExecutor(4) as x:
        mal = [r for (r, _, h), g in zip(filas, x.map(lambda f: sha1(os.path.join(P, f[0])), filas)) if g != h]
    sobra = {os.path.relpath(f, P) for f in archivos(DESTINO)} ^ {r for r, _, _ in filas}
    print("en G:", len(filas), "| sha1 distinto", mal, "| falta o sobra", sorted(sobra))
    sys.exit(bool(mal or sobra))
