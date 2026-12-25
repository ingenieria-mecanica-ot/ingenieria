"""Cajas de recorte de un nudo de cada tipo del carro: 300 mm a cada lado, o la mitad de la distancia al nudo vecino. Escribe ../_control/cajas_carro.json."""
import collections
import json
import re
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
MEDIA, MARGEN = 300.0, 200.0
Z = np.load("../_control/mallas_general_Pistones.npz")
tipos = json.load(open("../_control/nudos_carro.json", encoding="utf-8"))
nudos = [np.array(n[0]) for t in tipos for n in t["nudos"]]
sal, tabla = [], []
for i, t in enumerate(tipos, 1):
    p = np.array(max(t["nudos"], key=lambda n: (n[0][0], n[0][2]))[0])
    lo, hi = p - MEDIA, p + MEDIA
    for q in nudos:
        d = q - p
        for e in range(3):
            if abs(d[e]) > 60 and all(abs(d[o]) < 60 for o in range(3) if o != e):
                if d[e] > 0:
                    hi[e] = min(hi[e], p[e] + d[e] / 2)
                else:
                    lo[e] = max(lo[e], p[e] + d[e] / 2)
    lados = [b[0] for b in t["barras"]]
    cruz = len(lados) == 3 and set(lados) == {50} and sum(b[1] for b in t["barras"]) == 1
    if cruz:
        lo, hi = np.maximum(lo, p - 230), np.minimum(hi, p + 230)
    barras = " + ".join(f"{lados.count(s)} de {s}x{s}" for s in (80, 50) if s in lados)
    sal.append({"id": f"NC-{i:02d}", "nombre": "Cruce en X de 50x50" if cruz else barras, "min": lo.tolist(), "max": hi.tolist(), "centro": p.tolist(), "fuera": r"^10\.06|Cilindro|Tensor|10\.04\.03|10\.04\.02\.02|LENTAX|DRS|Rueda"})
    tabla.append((f"NC-{i:02d}", len(t["nudos"]), p.round().tolist(), sal[-1]["nombre"]))
grupos = collections.defaultdict(list)
for k in Z.files:
    m = re.search(r"(10\.04\.01\.03\.0[12] - Brida[^/]*)/", k)
    if m:
        P = Z[k].reshape(-1, 3)
        grupos[m[1]].append((P.min(0), P.max(0)))
vistos = collections.defaultdict(list)
for g, v in sorted(grupos.items()):
    c = [np.min([x[0] for x in v], 0), np.max([x[1] for x in v], 0)]
    pie, costado = "pie" in g, (c[1] - c[0])[2] < 130         # placa parada: une el larguero bajo con el costado de la testera
    vistos["Brida pie de diagonal T80-05 a testera" if pie else "Brida larguero 80x80 a costado de testera" if costado else "Brida columna 80x80 sobre testera"].append(c)
for j, (nombre, v) in enumerate(vistos.items(), 1):
    c = max(v, key=lambda x: (x[0] + x[1])[0] + (x[0] + x[1])[2])
    sal.append({"id": f"UC-{j:02d}", "nombre": nombre, "min": (c[0] - MARGEN).tolist(), "max": (c[1] + MARGEN).tolist(), "centro": ((c[0] + c[1]) / 2).tolist(), "fuera": r"^10\.06|Cilindro|Tensor|10\.04\.03|10\.04\.02\.02|LENTAX|DRS|Rueda"})
    tabla.append((f"UC-{j:02d}", len(v), ((c[0] + c[1]) / 2).round().tolist(), nombre))
json.dump(sal, open("../_control/cajas_carro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for t in tabla:
    print(*t)
