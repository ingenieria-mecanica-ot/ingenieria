"""Dibujo acotado de los casos típicos de agujeros corridos y faltantes de la CT Móvil Real. python casos.py <ag-puente.json> <salida.png>"""
import json
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

L = [x for x in json.load(open(sys.argv[1], encoding="utf-8")) if "/CT MOVIL - REAL/" in x["camino"]]
bast = [x for x in L if "Estructura bastidor" in x["pieza"]]
ej = lambda p, e: [a for a in p["agujeros"] if abs(a["eje"][e]) > 0.99 and a["D"] > 12]
fig, ejes = plt.subplots(2, 2, figsize=(15, 8.6))
CASOS = [("Empalme módulo de 6 m con módulo de 2 m, lado motriz", 914, -1, "PlacaUnion6"), ("Bastidor de 3 m con cabezal motriz", 10914, -1, "Plegado empalme"), ("Bastidor de 2 m con cabezal tensor", -9086, 1, "Plegado empalme")]
for ax, (tit, z0, s, pl) in zip(ejes.flat, CASOS):
    m = next(x for x in bast if abs((x["max"] if s < 0 else x["min"])[2] - z0) < 1)
    p = next(x for x in L if re.search(pl, x["pieza"]) and x["min"][0] > 0 and x["min"][2] - 5 < z0 < x["max"][2] + 5)
    y0 = m["min"][1]
    ax.add_patch(plt.Rectangle((0, 0), 320, 140, fc="#eef3ef", ec="#333"))
    vistos = set()
    for a in ej(p, 0):
        u, v = (a["c"][2] - z0) * s, a["c"][1] - y0
        if 0 < u < 320 and 0 < v < 140 and (round(u), round(v)) not in vistos:
            vistos.add((round(u), round(v)))
            ax.add_patch(plt.Circle((u, v), a["D"] / 2, fill=False, ec="#c62828", lw=1.8, ls="--"))
            ax.annotate(f"{u:.0f} ; {v:.0f}", (u, v), xytext=(0, 13), textcoords="offset points", ha="center", color="#c62828", fontsize=9)
    vistos = set()
    for a in ej(m, 0):
        u, v = (a["c"][2] - z0) * s, a["c"][1] - y0
        if a["c"][0] > 0 and 0 < u < 320 and (round(u), round(v)) not in vistos:
            vistos.add((round(u), round(v)))
            ax.add_patch(plt.Circle((u, v), a["D"] / 2, fc="#1b5e3a", alpha=0.55, ec="#1b5e3a"))
            ax.annotate(f"{u:.0f} ; {v:.0f}", (u, v), xytext=(0, -20), textcoords="offset points", ha="center", color="#1b5e3a", fontsize=9)
    ax.set_title(tit, fontsize=11)
    ax.set_xlabel("mm desde la punta del bastidor")
    ax.set_ylabel("mm desde la cara de abajo")
    ax.set_xlim(-10, 330)
    ax.set_ylim(-15, 155)
    ax.set_aspect("equal")
ax = ejes.flat[3]
sp = min((x for x in L if "Soporte retorno" in x["pieza"]), key=lambda x: x["min"][0])
zc = (sp["min"][2] + sp["max"][2]) / 2
xc = ej(sp, 1)[0]["c"][0]
for a in ej(sp, 1):
    ax.add_patch(plt.Circle((a["c"][2] - zc, 0), a["D"] / 2, fill=False, ec="#c62828", lw=1.8, ls="--"))
    ax.annotate(f"{a['c'][2] - zc:+.1f}".replace(".", ","), (a["c"][2] - zc, 0), xytext=(0, 22), textcoords="offset points", ha="center", color="#c62828")
for x in bast:
    for a in ej(x, 1):
        if abs(a["c"][0] - xc) < 5 and abs(a["c"][2] - zc) < 60:
            ax.add_patch(plt.Circle((a["c"][2] - zc, 0), a["D"] / 2, fc="#1b5e3a", alpha=0.55, ec="#1b5e3a"))
            ax.annotate(f"{a['c'][2] - zc:+.1f}".replace(".", ","), (a["c"][2] - zc, 0), xytext=(0, -30), textcoords="offset points", ha="center", color="#1b5e3a")
ax.set_xlim(-60, 60)
ax.set_ylim(-25, 25)
ax.set_aspect("equal")
ax.set_yticks([])
ax.set_xlabel("mm desde el centro del soporte, a lo largo de la cinta")
ax.set_title("Soporte de rodillo de retorno (vista desde arriba)", fontsize=11)
fig.suptitle("CT Móvil Real: agujeros del bastidor (verde, lleno) contra agujeros de la placa o el soporte (rojo, punteado)", fontsize=13)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=110)
