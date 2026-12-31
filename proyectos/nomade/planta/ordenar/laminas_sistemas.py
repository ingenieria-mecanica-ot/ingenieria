"""Láminas por sistema: vista isométrica en Light Weight más los nombres nuevos del primer nivel."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
from laminas_planta import C, recortar
F = lambda t, n="arial.ttf": ImageFont.truetype(n, t)
A = json.load(open(C + r"\_arbol.json", encoding="utf-8"))
for k, (nom, cfg, L) in A.items():
    f = f"{C}\\sistema-{k}.png"
    if "recortar" in sys.argv and Image.open(f).size == (3200, 2000): recortar(f, C + r"\_fondo_iso.png")
    a = Image.open(f).convert("RGB"); a.thumbnail((2000, 1500))
    L = [(n, c) for n, c in L]; W = 3300; H = max(1640, 190 + 46 * len(L)); m = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(m)
    d.text((40, 30), nom, fill="black", font=F(52, "arialbd.ttf")); m.paste(a, (40 + (2000 - a.width) // 2, 130 + (1500 - a.height) // 2))
    d.text((2120, 60), f"Primer nivel ({cfg})", fill="#1f4e79", font=F(34, "arialbd.ttf"))
    for i, (n, c) in enumerate(L):
        t = f"{n}" + (f"  × {c}" if c > 1 else ""); z = 30
        while d.textlength(t, F(z)) > W - 2160: z -= 1
        d.text((2120, 125 + 46 * i), t, fill="black", font=F(z))
    m.save(f"{C}\\lamina-{k}.png", optimize=True)
