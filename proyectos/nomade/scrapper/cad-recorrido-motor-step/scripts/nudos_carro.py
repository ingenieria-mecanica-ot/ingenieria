"""Tipos de nudo del carro por geometría: dónde se cruzan los ejes de los tubos y qué barras llegan (lado, si pasa o termina, dirección).

Dos nudos son del mismo tipo si coinciden, directos o en espejo. Lee las mallas de Pistones; escribe ../_control/nudos_carro.json.
"""
import collections
import itertools
import json
import re
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
CERCA, PUNTA, JUNTAR = 12.0, 170.0, 100.0                     # mm: ejes que se cruzan; retiro máximo de una punta; nudos que son el mismo
Z = np.load("../_control/mallas_general_Pistones.npz")
T = []
for k in Z.files:
    m = re.search(r"10\.04\.01 - .*(50x50x3\.2|80x80x6\.35)", k)
    if not m:
        continue
    tri = Z[k]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    u = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    e = np.linalg.eigh(u.T @ n)[1][:, 0]                      # las caras largas son paralelas al eje
    P = tri.reshape(-1, 3)
    o1 = np.array([1., 0, 0]) if abs(e[0]) < .5 else np.array([0, 1., 0])
    o1 = o1 - e * (o1 @ e)
    o1 /= np.linalg.norm(o1)
    o2 = np.cross(e, o1)
    base = sum(o * ((P @ o).min() + (P @ o).max()) / 2 for o in (o1, o2))
    T.append((int(m[1][:2]), base + e * (P @ e).min(), base + e * (P @ e).max(), e, k.split("|")[0]))
grupos = []
for (i, a), (j, b) in itertools.combinations(enumerate(T), 2):
    c, r = a[3] @ b[3], b[1] - a[1]
    if abs(c) > .999:
        continue
    s, t = (r @ a[3] - c * (r @ b[3])) / (1 - c * c), (c * (r @ a[3]) - r @ b[3]) / (1 - c * c)
    p, q = a[1] + a[3] * s, b[1] + b[3] * t
    if np.linalg.norm(p - q) < CERCA and all(-PUNTA < v < np.linalg.norm(x[2] - x[1]) + PUNTA for v, x in ((s, a), (t, b))):
        g = next((g for g in grupos if np.linalg.norm(np.mean(g[0], 0) - (p + q) / 2) < JUNTAR), None)
        if g is None:
            grupos.append([[(p + q) / 2], {i, j}])
        else:
            g[0].append((p + q) / 2)
            g[1] |= {i, j}


def firma(g) -> tuple:
    p, S = np.median(g[0], 0), []
    for i in g[1]:
        lado, a, b, e, _ = T[i]
        s, largo = (p - a) @ e, np.linalg.norm(b - a)
        S.append((lado, bool(60 < s < largo - 60), e if (a + b) / 2 @ e > p @ e else -e))
    ops = []
    for f in itertools.product((1, -1), repeat=3):
        x = []
        for lado, pasa, d in S:
            v = tuple((np.round(d * f, 1) + 0.).tolist())
            x.append((lado, pasa, max(v, tuple(-c + 0. for c in v)) if pasa else v))
        ops.append(tuple(sorted(x)))
    return min(ops), p


tipos = collections.defaultdict(list)
for g in grupos:
    f, p = firma(g)
    tipos[f].append((p.round(1).tolist(), sorted(T[i][4] for i in g[1])))
print(len(T), "tubos;", len(grupos), "nudos;", len(tipos), "tipos")
salida = []
for f, v in sorted(tipos.items(), key=lambda x: (-len(x[1]), x[1][0][0])):
    salida.append({"barras": f, "nudos": v})
    print(len(v), v[0][0], "; ".join(f"{a}{' pasa' if b else ''} {d}" for a, b, d in f))
json.dump(salida, open("../_control/nudos_carro.json", "w", encoding="utf-8"), ensure_ascii=False)
