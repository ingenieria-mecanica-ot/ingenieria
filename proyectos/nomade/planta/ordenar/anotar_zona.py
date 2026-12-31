"""Nombres y cotas sobre las capturas de SolidWorks de la zona antecámara - Chilindrina - elevador (escala medida sobre la captura)."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
os.chdir(r"C:\ingenieria\planta-20261230\salida")
E = json.load(open("zona_esc.json"))
F = lambda t: ImageFont.truetype("arialbd.ttf", t)
AZ, RO, NE = (0, 70, 160), (200, 20, 20), (25, 25, 25)
EJE, TOL, BOT = -13107.0, (-12194.4, -11438.0), -11438.0           # eje de la cinta, boca de la tolva con su borde, cara de la bota
CEN = -11813.0                                                      # centro de la boca
TAM, Z_TAM = (-13657.0, -12557.0), 1600.5                          # extremos del tambor y su eje


class Vista:
    def __init__(s, n):
        s.im = Image.open(f"zona_{n}.png").convert("RGB"); s.d = ImageDraw.Draw(s.im, "RGBA"); s.e = E[n]; s.n = n
    def p(s, u, v):
        return s.e[1] + s.e[0] * u, s.e[2] - s.e[0] * v
    def texto(s, xy, t, c=NE, k=60):
        b = s.d.multiline_textbbox(xy, t, font=F(k), anchor="mm", align="center")
        s.d.rectangle((b[0] - 12, b[1] - 8, b[2] + 12, b[3] + 8), fill=(255, 255, 255, 225)); s.d.multiline_text(xy, t, fill=c, font=F(k), anchor="mm", align="center")
    def nombre(s, u, v, a, t, k=60):
        q = s.p(u, v); s.d.line((q, a), fill=NE, width=5); s.d.ellipse((q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10), fill=NE); s.texto(a, t, k=k)
    def cota(s, a, b, t, en, c=AZ, ref=(), k=60):
        a, b = s.p(*a), s.p(*b)
        for r, q in zip(ref, (a, b)):
            s.d.line((s.p(*r), q), fill=c, width=3)
        s.d.line((a, b), fill=c, width=6)
        v = np.subtract(b, a); L = np.hypot(*v); v = v / L; n = np.array([-v[1], v[0]]); f = min(28, L / 3)
        for o, g in ((np.array(a), 1), (np.array(b), -1)):
            s.d.polygon([tuple(o), tuple(o + g * f * v + f * .4 * n), tuple(o + g * f * v - f * .4 * n)], fill=c)
        s.texto(en, t, c, k)
    def fin(s, sal, recorte=None):
        im = s.im.crop(recorte) if recorte else s.im
        im.thumbnail((2400, 2400)); im.save(sal); print(sal, im.size)


v = Vista("planta")                                                # u = X, v = -Z
v.nombre(-17500, -15900, (700, 3000), "Antecámara real\n(2 módulos)", 80); v.nombre(-13107, -9000, (1500, 2100), "Chilindrina", 80)
v.nombre(-10500, -900, (3300, 500), "Elevador a cangilones", 80); v.nombre(-12000, -900, (1700, 560), "Tolva inferior", 80); v.nombre(-5000, -14700, (3700, 2500), "Container de control", 80)
v.nombre(-3000, -2700, (4000, 1750), "CT Puente (cola)", 80); v.fin("zona-a-planta.png", (300, 350, 4800, 4500))

v = Vista("iso")
q = lambda x, y, z: ((x - z) * .70711, -.40825 * x + .8165 * y - .40825 * z)
for P, a, t in (((-17500, 5045, 15900), (1100, 700), "Antecámara real"), ((-13107, 900, 7000), (1950, 1050), "Chilindrina"), ((-10400, 3500, 1584), (3500, 1300), "Elevador"),
                ((-11900, 2200, 1000), (3400, 1720), "Tolva inferior\n(detrás de la torre)"), ((-5000, 2896, 15900), (1900, 2700), "Container de control"), ((-9900, 8000, 2600), (2300, 300), "CT Puente (cola)")):
    v.nombre(*q(*P), a, t, 75)
v.fin("zona-b-isometrica.png")

v = Vista("lado")                                                  # u = Z, v = Y
v.nombre(905, 9000, (1650, 500), "Elevador"); v.nombre(700, 2000, (300, 2000), "Tolva\ninferior"); v.nombre(8000, 900, (2500, 2100), "Chilindrina"); v.nombre(16500, 4200, (3700, 1450), "Antecámara real")
v.nombre(3600, 8200, (2100, 900), "CT Puente (cola)"); v.nombre(2100, 4500, (1650, 1700), "Torre de la CT Puente")
v.cota((-200, 2630), (-200, 2379), "Caída 251", (260, 2450), ref=((Z_TAM, 2630), (299, 2379))); v.fin("zona-c-costado.png")

v = Vista("frente")                                                # u = X, v = Y
v.nombre(-10600, 4500, (4000, 500), "Bota del elevador"); v.nombre(-11900, 2250, (3000, 2700), "Tolva inferior"); v.nombre(EJE, 3300, (1900, 480), "Cabezal de la Chilindrina")
v.cota((TAM[1], 4000), (TOL[0], 4000), "363 del tambor al borde de la tolva", (2560, 1080), ref=((TAM[1], 2900), (TOL[0], 2379)))
v.cota((EJE, 4900), (CEN, 4900), "1294 entre el eje de la cinta y el centro de la boca", (2500, 700), ref=((EJE, 300), (CEN, 2379)))
v.cota((-12000, 2630), (-12000, 2379), "Caída 251", (3000, 2130), ref=((TAM[0], 2630), (TOL[1], 2379)))
h = v.p(CEN - 812, 3148), v.p(CEN + 812, 2443); v.d.rectangle((*h[0], *h[1]), outline=RO, width=8)
h = v.p(BOT, 3148), v.p(CEN + 812, 2443); v.d.rectangle((*h[0], *h[1]), fill=(220, 20, 20, 130))
v.cota((BOT, 3350), (CEN + 812, 3350), "Si se centra en la tolva (recuadro rojo),\nel cabezal se mete 437 en la bota", (4000, 1330), RO)
v.fin("zona-d-cabezal-tolva.png", (1300, 300, 4800, 3300))
