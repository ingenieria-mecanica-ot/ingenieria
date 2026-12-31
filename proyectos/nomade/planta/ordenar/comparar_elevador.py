"""HOY al lado de PROPUESTA del corrimiento del elevador: planta, cabezal-tolva y bajada sobre la CT Puente."""
import re
src = open(r"C:\ingenieria\planta-20261230\guiones\anotar_zona.py", encoding="utf-8").read()
exec(src[:re.search(r"^\w+ = Vista|^v = Vista|^# ---|^if ", src[src.index("class Vista"):], re.M).start() + src.index("class Vista")])


PL, FR, BA = E["planta"], E["frente"], (.5, 7433., 6295.)               # escala y origen medidos sobre las capturas (caras conocidas del elevador)
for n in ("hoy", "prop", "p900"):
    E[f"{n}_planta"], E[f"{n}_frente"] = PL, FR
E["baj_frente"] = E["b900_frente"] = BA
TT, FONDO, BORDE = -12582, 2630, 2379                              # punta del tambor, su parte baja y el borde de la tolva


def pagina(vs, tit, sal, caja, alto=1500):
    L = []
    for v, t in zip(vs, tit):
        a = v.im.crop(caja); a = a.resize((round(a.width * alto / a.height), alto), Image.LANCZOS)
        b = Image.new("RGB", (a.width, alto + 110), "white"); b.paste(a, (0, 110)); ImageDraw.Draw(b).text((a.width / 2, 55), t, fill=NE, font=F(46), anchor="mm"); L.append(b)
    m = Image.new("RGB", (sum(b.width for b in L) + 20 * (len(L) - 1), alto + 110), NE); x = 0
    for b in L:
        m.paste(b, (x, 0)); x += b.width + 20
    m.save(sal)


P = []
for n, dx in (("hoy", 0), ("prop", 340)):
    v = Vista(n + "_planta")
    v.nombre(-13130, -9000, (1400, 2300), "Chilindrina", 80); v.nombre(-10700 - dx, -900, (1900, 500), "Elevador", 80); v.nombre(-6000, -2500, (3700, 1900), "CT Puente", 80)
    v.nombre(-16500, -14800, (900, 4300), "Antecámara", 80); v.nombre(-7500, -15000, (3300, 4300), "Container", 80); P.append(v)
pagina(P, ("HOY", "PROPUESTA: elevador 340 mm hacia la Chilindrina"), "elevador-a-planta.png", (0, 250, 4800, 4600))
P = []
for n, dx in (("hoy", 0), ("prop", 340), ("p900", 900)):
    v = Vista(n + "_frente"); b = -12195 - dx; c = AZ if b > TT else RO
    for u, y0 in ((TT, FONDO), (b, BORDE)):
        v.d.line((v.p(u, y0), v.p(u, 3900)), fill=c, width=5)
    q = v.p((TT + b) / 2, 3900); v.d.line((v.p(TT, 3900), v.p(b, 3900)), fill=c, width=9)
    v.texto((q[0], q[1] - 110), f"faltan {b - TT}" if b > TT else f"{TT - b - 7} del tambor\nsobre la boca", c, 90); P.append(v)
a, b = P[0].p(-14900, 4900), P[0].p(-10000, -150)
pagina(P, ("HOY", "PROPUESTA: 340 mm", "Con 900 mm (no aplicado)"), "elevador-b-cabezal-tolva.png", tuple(map(int, (*a, *b))), 1300)
P = []
for n, dx in (("baj", 340), ("b900", 900)):
    v = Vista(n + "_frente"); v.nombre(-9900 - dx, 9700, (700, 900), "Bajada del\nelevador", 80); v.nombre(-9300, 9500, (3000, 900), "Banda y encauzador\nde la CT Puente", 80); v.nombre(-11300, 8850, (700, 2450), "Cobertor del\ntambor de cola", 80); P.append(v)
pagina(P, ("PROPUESTA 340 mm: cae sobre la banda", "Con 900 mm: cae sobre el cobertor"), "elevador-c-bajada-ct-puente.png", (0, 200, 3600, 2700), 1300)
