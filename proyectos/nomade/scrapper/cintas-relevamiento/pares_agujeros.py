"""Agujeros corridos y sin par de una cinta, a partir de la salida de agujeros_step.py.

python pares_agujeros.py <agujeros.json> <texto del camino que identifica la cinta> <salida.csv>
Dos agujeros de piezas distintas forman par si son paralelos, sus extremos quedan a menos de 1,5 mm y los ejes a menos de un diámetro.
Corrido: ejes separados más de 0,2 mm. "Bulón entra": queda paso libre para el bulón nominal (menor agujero menos 2 mm).
"""
import collections
import csv
import json
import re
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
L = [x for x in json.load(open(sys.argv[1], encoding="utf-8")) if sys.argv[2] in x["camino"]]
corto = lambda s: re.sub(r"_Predeterminado|_Como mecanizada_?|_Default|(\.STEP)+|\.stp", "", s)
A = [(i, np.array(a["c"]), np.array(a["eje"]), a["D"], a["L"]) for i, x in enumerate(L) for a in x["agujeros"] if 6 < a["D"] < 40]
celdas = collections.defaultdict(list)
for k, a in enumerate(A):
    celdas[tuple(np.floor(a[1] / 60).astype(int))].append(k)
filas = []
for k, (i, c, e, D, La) in enumerate(A):
    b = np.floor(c / 60).astype(int)
    for q in (q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for q in celdas.get((b[0] + dx, b[1] + dy, b[2] + dz), ())):
        j, c2, e2, D2, Lb = A[q]
        if q <= k or j == i or abs(e @ e2) < 0.999:
            continue
        v = c2 - c
        h = abs(v @ e)
        r = v - (v @ e) * e
        n = float(np.linalg.norm(r))
        if -0.5 < h - (La + Lb) / 2 < 1.5 and n < max(D, D2):
            paso = min(D, D2, (D + D2) / 2 - n)               # mayor cilindro que cruza los dos
            filas.append((corto(L[i]["pieza"]), corto(L[j]["pieza"]), L[i]["camino"].split("/")[2] if L[i]["camino"].count("/") > 1 else "", round(D, 1), round(D2, 1), round(n, 2), *np.round(r, 2).tolist(), round(paso, 2), "sí" if paso >= min(D, D2) - 2 else "no", *np.round(c, 1).tolist()))
with open(sys.argv[3], "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f, delimiter=";").writerows([("pieza A", "pieza B", "módulo", "Ø A", "Ø B", "corrimiento", "dx", "dy", "dz", "paso libre", "bulón entra", "x", "y", "z"), *filas])
cor = [f for f in filas if f[5] > 0.2]
print("piezas", len(L), "| agujeros", len(A), "| pares", len(filas), "| corridos", len(cor), "| no entra", sum(f[10] == "no" for f in cor))
for (a, b, d), n in collections.Counter((f[0][:46], f[1][:46], f[5]) for f in cor).most_common(25):
    print(n, "|", a, "|", b, "|", d)
