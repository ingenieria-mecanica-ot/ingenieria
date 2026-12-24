"""Pasa a PNG las capturas BMP de una carpeta y arma una hoja de contacto. python hoja.py <carpeta> <hoja.png>"""
import glob
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

fs = sorted(glob.glob(os.path.join(sys.argv[1], "*.bmp"))) or sorted(glob.glob(os.path.join(sys.argv[1], "[NU]*.png")))
W, H, N = 560, 430, 5
hoja = Image.new("RGB", (W * N, H * math.ceil(len(fs) / N)), "white")
d, f = ImageDraw.Draw(hoja), ImageFont.truetype("segoeui.ttf", 20)
for i, a in enumerate(fs):
    im = Image.open(a).convert("RGB")
    if a.endswith(".bmp"):
        im.save(a[:-4] + ".png")
    hoja.paste(im.resize((W - 6, 396)), (W * (i % N) + 3, H * (i // N) + 31))
    d.text((W * (i % N) + 8, H * (i // N) + 2), os.path.basename(a)[:-4][:52], fill="#1a1a19", font=f)
hoja.save(sys.argv[2])
print(len(fs))
