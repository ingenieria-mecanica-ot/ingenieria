"""Tabla por unión de los empalmes de una cinta: cada agujero de placa o plegado contra el agujero más cercano del bastidor que tapa.

python empalmes.py <agujeros.json> <texto del camino que identifica la cinta> <salida.csv>
Solo cuentan los agujeros de placa que caen sobre el bastidor. Medidas en mm desde bordes del bastidor: a la punta más cercana y a la cara de abajo del ala. Corrido: más de 0,2 mm.
Bulón M20 entra: el mayor cilindro recto que cruza los dos agujeros es de 20 mm o más. Falta: ningún agujero del bastidor a menos de 30 mm.
"""
import collections
import csv
import json
import re
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
L = [x for x in json.load(open(sys.argv[1], encoding="utf-8")) if sys.argv[2] in x["camino"]]
Z = lambda x: (x["min"][2], x["max"][2])
eje_x = lambda x: [a for a in x["agujeros"] if abs(a["eje"][0]) > 0.99 and a["D"] > 15]
marcos = [x for x in L if re.search("Estructura bastidor|est cab (mando|tensor)", x["pieza"])]
placas = [x for x in L if re.search("PlacaUnion|Plegado empalme", x["pieza"])]
filas = []
for p in placas:
    lado = "+x" if p["min"][0] + p["max"][0] > 0 else "-x"
    vistos = set()
    for a in eje_x(p):
        x, y, z = a["c"]
        if (round(y, 1), round(z, 1)) in vistos:
            continue
        vistos.add((round(y, 1), round(z, 1)))
        for m in (m for m in marcos if Z(m)[0] < z < Z(m)[1] and m["min"][1] < y < m["max"][1]):
            s = 1 if lado == "+x" else -1
            h = [b for b in eje_x(m) if b["c"][0] * s > 0 and abs(b["c"][0] - x) < 25]
            q = min(h, key=lambda b: np.hypot(b["c"][1] - y, b["c"][2] - z), default=None)
            d = float(np.hypot(q["c"][1] - y, q["c"][2] - z)) if q else 1e9
            punta = min(Z(m), key=lambda e: abs(e - z))
            falta = d > 30
            paso = None if falta else min(a["D"], q["D"], (a["D"] + q["D"]) / 2 - d)
            estado = "falta" if falta else "coincide" if d <= 0.2 else "corrido"
            filas.append((round(punta), lado, re.sub(r"_Predeterminado.*|\.step", "", p["pieza"]), m["camino"].split("/")[2].replace(".STEP", ""), round(a["D"], 1), "" if falta else round(q["D"], 1), round(abs(z - punta), 1), round(y - m["min"][1], 1),
                          "" if falta else round(abs(q["c"][2] - punta), 1), "" if falta else round(q["c"][1] - m["min"][1], 1), "" if falta else round(d, 2), "" if falta else round(paso, 2), estado, "no" if falta or paso < 20 else "sí"))
filas.sort(key=lambda f: (f[0], f[1], f[2], f[3], f[6], f[7]))
with open(sys.argv[3], "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f, delimiter=";").writerows([("empalme z", "lado", "placa", "bastidor", "Ø placa", "Ø bastidor", "placa: a la punta", "placa: a la base", "bastidor: a la punta", "bastidor: a la base", "corrimiento", "paso libre", "estado", "M20 entra"), *filas])
print("placas", len(placas), "| marcos", len(marcos), "| agujeros de placa", len(filas), dict(collections.Counter(f[12] for f in filas)), "| M20 no entra", sum(f[13] == "no" for f in filas))
g = collections.defaultdict(list)
for f in filas:
    g[(f[0], f[2][:32], f[3])].append(f)
for k, v in g.items():
    print(k, dict(collections.Counter((f[12], f[10], f[13]) for f in v)), "placa", sorted({(f[6], f[7]) for f in v}), "bastidor", sorted({(f[8], f[9]) for f in v}, key=str))


