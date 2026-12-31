"""Láminas finales: recorta las vistas contra el fondo vacío y dibuja el croquis maestro (geometría y cotas leídas del modelo)."""
import glob, json, os, sys
import numpy as np
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

C = r"C:\ingenieria\planta-20261230\capturas-final"
AZ, GR, RO = "#1f4e79", "#666666", "#b03a2e"


def recortar(f, fondo):
    a = np.asarray(Image.open(f).convert("RGB")).astype(int); b = np.asarray(Image.open(fondo).convert("RGB")).astype(int)
    m = np.abs(a - b).max(2) > 10
    ys, xs = np.where(m); q = 60
    y0, y1, x0, x1 = max(0, ys.min() - q), ys.max() + q, max(0, xs.min() - q), xs.max() + q
    a[~m] = 255
    Image.fromarray(a[y0:y1, x0:x1].astype("uint8")).save(f, optimize=True)


def croquis():
    K = json.load(open(C + r"\_croquis.json", encoding="utf-8")); D = K["dim"]; S = K["sis"]
    nom = {"10.05-Antecámara-1": "10.05 Antecámara", "10.09 - Chilindrina-1": "10.09 Chilindrina", "10.08 - Elevador a Cangilones-1": "10.08 Elevador a Cangilones",
           "10.02-Torre CT Puente-1": "10.02 Torre CT Puente", "10.07.01 - CT Puente-1": "10.07.01 CT Puente", "10.07.03 - CT Colectora-1": "10.07.03 CT Colectora",
           "10.03 - Scrapper-1": "10.03 Puente (Scrapper)", "10.10.01 - Container control-1": "10.10.01 Container control", "10.10.02 - Container ventilación-1": "10.10.02 Container ventilación",
           "Arco_altura10500_col1800_liviano - pieza-1": "Arco 1", "Arco_altura10500_col1800_liviano - pieza-2": "Arco 2", "10.00.01-Acopio de Arena-1": "Acopio de arena", "10.00.02-Carpa-1": "Carpa"}
    P = {nom[n]: (o[0], -o[2], b[0], -b[5], b[3], -b[2]) for n, (o, b) in S.items()}      # X, Y del dibujo = -Z de la planta
    if abs(P["Arco 1"][0] + 146.6) > 1: P["Arco 1"], P["Arco 2"] = P["Arco 2"], P["Arco 1"]
    # control: cada origen dibujado coincide con las cotas del croquis (0,2 mm)
    val = sorted(round(abs(v), 1) for v in D.values())
    for n, p in P.items():
        for v in p[:2]: assert abs(v) < .2 or min(abs(abs(v) - w) for w in val) < .2, (n, v)
    num = {n: i + 1 for i, n in enumerate(sorted(P, key=lambda n: (not n[0].isdigit(), n)))}
    fmt = lambda v: f"{v + 0.0 if abs(v) > .05 else 0:.1f}".rstrip("0").rstrip(".")

    def cota(ax, a, b, t, ro=0, tam=13, col=AZ):
        ax.annotate("", b, a, arrowprops=dict(arrowstyle="<|-|>", color=col, lw=1.3, shrinkA=0, shrinkB=0))
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, t, rotation=ro, ha="center", va="center", fontsize=tam, color=col, bbox=dict(fc="white", ec="none", pad=1.5))

    def cota_x(ax, x, Y, t):                                                          # texto afuera de la flecha, del lado del origen
        ax.annotate("", (x, Y), (0, Y), arrowprops=dict(arrowstyle="<|-|>", color=AZ, lw=1.3, shrinkA=0, shrinkB=0))
        ax.text(x + (350 if x > 0 else -350), Y, t, ha="left" if x > 0 else "right", va="center", fontsize=15, color=AZ, bbox=dict(fc="white", ec="none", pad=1.5))

    def marcas(ax, sis):                                                              # número en el centro de la caja; punto rojo en el origen, unidos
        for n in sis:
            x, y, x0, y0, x1, y1 = P[n]; cx, cy = ((x0 + x1) / 2, (y0 + y1) / 2) if n != "Carpa" else (17000, 13500)
            cx, cy = {"10.03 Puente (Scrapper)": (cx - 4000, 7000), "Acopio de arena": (8000, 6500), "Arco 1": (cx, 11500), "Arco 2": (cx, 11500), "10.07.01 CT Puente": (4500, cy), "10.08 Elevador a Cangilones": (cx - .1, cy), "10.09 Chilindrina": (cx, -8500), "10.07.03 CT Colectora": (3500, cy), "10.02 Torre CT Puente": (cx + 700, cy - 300)}.get(n, (cx, cy))
            ax.plot([cx, x], [cy, y], color=RO, lw=.8, ls=":", zorder=4); ax.plot(x, y, "o", ms=8, color=RO, zorder=6)
            ax.plot(cx, cy, "o", ms=27, mfc="white", mec="black", mew=2, zorder=7); ax.text(cx, cy, num[n], ha="center", va="center", fontsize=15, weight="bold", zorder=8)

    def base(ax, sis):
        for r, ls in ((("Carpa medio largo", "Carpa medio ancho"), "-"), (("Anclajes de eslingas medio largo", "Anclajes de eslingas medio ancho"), "-.")):
            x, y = D[r[0]], D[r[1]]; ax.plot([-x, x, x, -x, -x], [-y, -y, y, y, -y], ls, color="black", lw=1.6)
        ax.axhline(0, color=GR, lw=.8, ls=(0, (12, 4, 2, 4))); ax.axvline(0, color=GR, lw=.8, ls=(0, (12, 4, 2, 4)))
        for n in sis:
            _, _, x0, y0, x1, y1 = P[n]
            if n != "Carpa": ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#dce6f1" if n != "Acopio de arena" else "#f3ecc2", ec=GR, lw=1, alpha=.55, zorder=1 if n != "Acopio de arena" else 0))
        ax.set_aspect("equal"); ax.axis("off")

    # 1) general
    fig = plt.figure(figsize=(24, 15)); ax = fig.add_axes([.01, .02, .66, .92]); base(ax, P)
    marcas(ax, P)
    L, A, EL, EA = D["Carpa largo"], D["Carpa ancho"], D["Anclajes de eslingas largo"], D["Anclajes de eslingas ancho"]
    cota(ax, (-L / 2, 24000), (L / 2, 24000), f"Carpa largo {fmt(L)}", tam=17); cota(ax, (-EL / 2, 26500), (EL / 2, 26500), f"Anclajes de eslingas largo {fmt(EL)}", tam=17)
    cota(ax, (-33000, -A / 2), (-33000, A / 2), f"Carpa ancho {fmt(A)}", 90, 17); cota(ax, (-35500, -EA / 2), (-35500, EA / 2), f"Anclajes de eslingas ancho {fmt(EA)}", 90, 17)
    ax.annotate("Centro de planta (origen)", (0, 0), (3500, -4200), fontsize=16, arrowprops=dict(arrowstyle="->"), bbox=dict(fc="white", ec=GR)); ax.set_xlim(-37500, 32000); ax.set_ylim(-25500, 28500)
    fig.text(.02, .955, "Croquis maestro de planta – general (mm)", fontsize=26, weight="bold")
    fig.text(.69, .885, "Origen de cada sistema desde el centro de planta (mm)", fontsize=17, weight="bold")
    t = fig.add_axes([.69, .25, .30, .62]); t.axis("off")
    tb = t.table([[num[n], n, fmt(P[n][0]), fmt(P[n][1])] for n in sorted(P, key=num.get)], colLabels=["N.º", "Sistema", "A lo largo", "A lo ancho"], colWidths=[.09, .53, .19, .19], bbox=[0, 0, 1, 1], cellLoc="right")
    tb.auto_set_font_size(False); tb.set_fontsize(14.5)
    for (i, j), c in tb.get_celld().items():
        c.set_edgecolor("#bbbbbb"); c.set_text_props(ha="left" if j == 1 else "right", weight="bold" if i == 0 else "normal")
    fig.text(.69, .13, "A lo largo: positivo hacia la derecha del dibujo.\nA lo ancho: positivo hacia arriba.\nPunto rojo: origen del modelo de cada sistema.\nNúmero y rectángulo: caja envolvente del sistema.\nTrazo y punto: línea de anclajes de las eslingas.", fontsize=15, color="#333333", linespacing=1.6)
    fig.savefig(C + r"\croquis-maestro-1-general.png", dpi=150); plt.close(fig)

    # 2 y 3) acercamientos con las cotas de cada origen al centro
    for k, tit, sis in ((2, "sector de carga: antecámara, Chilindrina, elevador, torre y CT Colectora", ["10.05 Antecámara", "10.09 Chilindrina", "10.08 Elevador a Cangilones", "10.02 Torre CT Puente", "10.07.03 CT Colectora"]),
                        (3, "acopio, arcos, puente, CT Puente, containers y carpa", ["Acopio de arena", "Arco 1", "Arco 2", "10.03 Puente (Scrapper)", "10.07.01 CT Puente", "10.10.01 Container control", "10.10.02 Container ventilación", "Carpa"])):
        fig, ax = plt.subplots(figsize=(24, 17)); fig.subplots_adjust(0.01, 0.01, .99, .94); base(ax, [n for n in sis if n != "Acopio de arena"] if k == 2 else sis)
        arr = max(max(P[n][1] for n in sis), 0) + 2500; izq = min(min(P[n][0] for n in sis), 0) - 2500
        if k == 3: arr, izq = 23500, -22500
        for i, n in enumerate(sorted((n for n in sis if abs(P[n][0]) > 60), key=lambda n: abs(P[n][0]))):          # a lo largo, escalonadas arriba
            x, y = P[n][:2]; Y = arr + 1250 * i; ax.plot([x, x], [y, Y], color=AZ, lw=.6, ls=":"); cota_x(ax, x, Y, f"{n}: {fmt(abs(x))}")
        for i, n in enumerate(sorted((n for n in sis if abs(P[n][1]) > .2), key=lambda n: abs(P[n][1]))):           # a lo ancho, escalonadas a la izquierda
            x, y = P[n][:2]; X = izq - 1250 * i; ax.plot([x, X], [y, y], color=RO, lw=.6, ls=":"); cota(ax, (X, 0), (X, y), f"{n}: {fmt(abs(y))}" if abs(y) > 5500 else "", 90, 15, RO)
            if abs(y) <= 5500: ax.text(X, y - 300, f"{n}: {fmt(abs(y))}", rotation=90, ha="center", va="top", fontsize=15, color=RO, bbox=dict(fc="white", ec="none", pad=1.5))
        marcas(ax, sis)
        ax.text(200, 350, "centro de planta", fontsize=15, va="bottom", bbox=dict(fc="white", ec="none", pad=1))
        n1 = sum(abs(P[n][0]) > 60 for n in sis); n2 = sum(abs(P[n][1]) > .2 for n in sis)
        ax.set_xlim(izq - 1250 * n2 - 500, 10500 if k == 2 else 22500); ax.set_ylim(-18500 if k == 2 else -21500, arr + 1250 * n1)
        fig.text(.02, .96, f"Croquis maestro – acercamiento {k - 1}: {tit} (mm)", fontsize=24, weight="bold")
        fig.savefig(C + rf"\croquis-maestro-{k}-acercamiento.png", dpi=150); plt.close(fig)
    print({n: (num[n], P[n][:2]) for n in P})


if __name__ == "__main__":
    if "recortar" in sys.argv:
        for f in glob.glob(C + r"\planta-*.png"):
            recortar(f, C + "\\_fondo_" + next(v for v, k in (("iso", "-iso-"), ("planta", "-planta-"), ("frente", "-frente-"), ("lado", "-lado-")) if k in os.path.basename(f)) + ".png")
    croquis()
