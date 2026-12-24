"""Lámina con las tres posiciones del redler y gráfico de la punta. Lee recorrido-punta.csv y las capturas. python lamina_redler.py <carpeta>"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

S = sys.argv[1]
TINTA, SUAVE, AZUL, FONDO = "#1a1a19", "#6b6a63", "#2a78d6", "#fcfcfb"
T = [[float(x.replace(",", ".")) for x in f] for f in list(csv.reader(open(os.path.join(S, "recorrido-punta.csv"), encoding="utf-8-sig"), delimiter=";"))[1:]]
n = lambda v, d=1: f"{v:.{d}f}".replace(".", ",").replace("-", "−")

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10})
fig, ax = plt.subplots(figsize=(8.6, 6.4), dpi=200, facecolor=FONDO)
ax.set_facecolor(FONDO)
ax.plot([t[3] for t in T], [t[2] for t in T], color=AZUL, lw=2, marker="o", ms=8, mec=FONDO, mew=2)
for i, t in enumerate(T):
    if i in (0, 4, 8):
        que = {0: "Cilindro cerrado, 520 mm", 4: "Hoy, 633,8 mm", 8: "Cilindro abierto, 723 mm"}[i]
        ax.annotate(f"{que}\ninclinación {n(t[1])}°\naltura {n(t[2], 0)} · avance {n(t[3], 0)}", (t[3], t[2]), xytext=(-20, 14) if i != 8 else (30, -16), textcoords="offset points",
                    ha="right" if i != 8 else "left", va="center", color=TINTA, fontsize=9.5)
    else:
        ax.annotate(n(t[0], 0 if t[0] == int(t[0]) else 1), (t[3], t[2]), xytext=(10, -10), textcoords="offset points", color=SUAVE, fontsize=8.5)
ax.set_aspect("equal")
ax.set_xlim(3100, 3950)
ax.set_ylim(-2850, -2200)
ax.grid(color="#e4e3dd", lw=.7)
ax.set_axisbelow(True)
for b in ("top", "right"):
    ax.spines[b].set_visible(False)
for b in ("left", "bottom"):
    ax.spines[b].set_color("#c9c8c0")
ax.tick_params(colors=SUAVE)
ax.set_xlabel("Avance de la punta, eje Z del carro [mm]", color=SUAVE)
ax.set_ylabel("Altura de la punta, eje Y del carro [mm]", color=SUAVE)
fig.suptitle("Recorrido de la punta de abajo del redler (cangilón más saliente)", x=.02, ha="left", color=TINTA, fontsize=13, weight="bold")
ax.set_title("9 posiciones medidas en SolidWorks, sin choques. Junto a cada punto, el largo del cilindro entre ojos en mm.", loc="left", color=SUAVE, fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(S, "recorrido-punta.png"))

caja, ancho = (150, 250, 1320, 1310), 900
alto = round(ancho * (caja[3] - caja[1]) / (caja[2] - caja[0]))
hoja = Image.new("RGB", (3 * ancho, alto + 120), "white")
d, g, c = ImageDraw.Draw(hoja), ImageFont.truetype("segoeuib.ttf", 34), ImageFont.truetype("segoeui.ttf", 27)
for i, (cual, que, t) in enumerate((("mínimo", "Cilindro cerrado", T[0]), ("actual", "Hoy", T[4]), ("máximo", "Cilindro abierto", T[8]))):
    hoja.paste(Image.open(os.path.join(S, f"redler-{cual}.bmp")).convert("RGB").crop(caja).resize((ancho, alto)), (i * ancho, 120))
    d.text((i * ancho + 24, 12), f"{que}: {n(t[0], 0 if t[0] == int(t[0]) else 1)} mm entre ojos", fill=TINTA, font=g)
    d.text((i * ancho + 24, 62), f"inclinación {n(t[1])}° · punta: altura {n(t[2], 0)}, avance {n(t[3], 0)} mm", fill=SUAVE, font=c)
hoja.save(os.path.join(S, "redler-tres-posiciones.png"))
