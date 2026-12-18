"""Genera la V11 (perfiles optimizados) a partir de la V10 corrida por Fede (carro del redler, RISA-3D).

Uso: python v11_desde_v10.py "Redler_V10 - Tensores.r3d" CodeCheck-V10_Tensores.xlsx "Redler_V11 - Tensores.r3d"
     (igual para la variante Piston)

Base: los archivos V10 que Fede corrió y guardó en Drive (17 dic 22:06 ART) y su code check
de RISA (AISC 360, tabla «Steel Code Checks» exportada a Excel). Criterio de prediseño:
- Se conserva el ancho exterior de cada tubo (no cambian nudos, cortes ni uniones);
  se baja el espesor de pared.
- Uso estimado = uso de la V10 × máx(A_vieja/A_nueva, Z_vieja/Z_nueva). Es una cota para
  elegir el perfil, NO una verificación: los esfuerzos cambian con la rigidez y el uso real
  sale de la corrida de la V11 en RISA (normas §6.8).
- Se exige uso estimado ≤ 0,75; la barra que no cumple conserva su perfil.
- Tensores: ¾″ → 1″ (G-6313), porque el axial de M104/M105 sin ν supera la carga de
  trabajo (WLL) del de ¾″. Área resistente de la rosca 1″-8 UNC: 390,8 mm² → barra D22.3.
Propiedades de tubo como las guarda RISA: A = 4t(b-t), I = (b⁴-(b-2t)⁴)/12,
Z = (b³-(b-2t)³)/4, J = t(b-t)³ (verificadas contra las de 50X50X4.75 del archivo).
"""
import math
import re
import sys

import openpyxl

V10, XLS, V11 = sys.argv[1:4]
t = open(V10, encoding="latin-1").read()
IN = 25.4
LIM = 0.75


def tubo(b, e):
    return dict(A=4 * e * (b - e), I=(b ** 4 - (b - 2 * e) ** 4) / 12,
                Z=(b ** 3 - (b - 2 * e) ** 3) / 4, J=e * (b - e) ** 3, b=b, e=e)


def barra(d):
    return dict(A=math.pi / 4 * d ** 2, I=math.pi * d ** 4 / 64, Z=d ** 3 / 6,
                J=math.pi * d ** 4 / 32, d=d)


VIEJO = {"50X50X4.75": tubo(50, 4.75), "80X80X6.35": tubo(80, 6.35), "120X120X6.35": tubo(120, 6.35)}
NUEVO = {"50X50X4.75": "50X50X3.2", "80X80X6.35": "80X80X4.75", "120X120X6.35": "120X120X4.75"}
PROP = {"50X50X3.2": tubo(50, 3.2), "80X80X4.75": tubo(80, 4.75), "120X120X4.75": tubo(120, 4.75),
        "D22.3": barra(22.3)}
assert abs(VIEJO["50X50X4.75"]["Z"] - 0.893538 * IN ** 3) < 1  # mismo criterio que RISA

uso = {r[0]: r[2] for r in openpyxl.load_workbook(XLS, data_only=True).active.iter_rows(min_row=2, values_only=True) if r[0]}


def rango(nombre):
    i = t.index("\n[" + nombre + "]") + 1
    j = t.index("\n", i) + 1
    return i, j, t.index("\n[", j)


def lineas(nombre):
    _, j, k = rango(nombre)
    return [l for l in t[j:k].split("\n") if l.strip()]


def q32(s):
    return f'"{s:<32}"'


# 1. formas nuevas (pulgadas, mismo formato que las del archivo)
formas = lineas("SHAPES_LIST")
for n, p in PROP.items():
    if n.startswith("D"):
        v = [10, 9, 1, p["A"] / IN ** 2, p["d"] / IN, 0.0, 0.0, 0.0, 0.0]
    else:
        v = [5, 2, 1, p["A"] / IN ** 2, p["b"] / IN, p["e"] / IN, p["b"] / IN, 0.0, 0.0]
    v += [p["I"] / IN ** 4] * 2 + [p["Z"] / IN ** 3] * 2 + [p["J"] / IN ** 4] + [0.0] * 12 + [0.05]
    formas.append(q32(n) + " " + " ".join(str(x) if isinstance(x, int) else f"{x:.6f}" for x in v) + ";")

# 2. barras: perfil nuevo si el uso estimado da <= LIM; si no, set aparte con el perfil viejo
sets = lineas(".HR_STEEL_SECTION_SETS")
main = lineas(".MEMBERS_MAIN_DATA")
quedan, cambian, tens = [], {}, []
for k, l in enumerate(main):
    q = re.findall(r'"[^"]*"', l)
    lab, shp = q[0].strip('" '), q[2].strip('" ')
    if shp in VIEJO:
        vie, nue = VIEJO[shp], PROP[NUEVO[shp]]
        est = uso[lab] * max(vie["A"] / nue["A"], vie["Z"] / nue["Z"])
        if est <= LIM:
            cambian[lab] = (shp, NUEVO[shp], uso[lab], est)
        else:
            quedan.append((k, lab, shp, uso[lab], est))
    elif shp == "D16.6":
        tens.append(k)
assert set(uso) >= {re.findall(r'"[^"]*"', l)[0].strip('" ') for l in main
                    if re.findall(r'"[^"]*"', l)[2].strip('" ') in VIEJO}, "faltan barras en el code check"


def set_linea(l, forma, nombre=None):
    q = re.findall(r'"[^"]*"', l)
    p = PROP[forma]
    v = l.split(q[2], 1)[1].strip().rstrip(";").split()
    v[5:9] = [f"{p['A']:.6f}", f"{p['I']:.6f}", f"{p['I']:.6f}", f"{p['J']:.6f}"]
    return (q32(nombre) if nombre else q[0]) + " " + q[1] + " " + q32(forma) + " " + " ".join(v) + ";"


viejos = list(sets)
for i, l in enumerate(sets):
    shp = re.findall(r'"[^"]*"', l)[2].strip('" ')
    if shp in NUEVO:
        sets[i] = set_linea(l, NUEVO[shp])
    elif shp == "D16.6":
        sets[i] = set_linea(l, "D22.3", "Tensor 1 G-6313")
extra = {}  # perfil viejo que se conserva -> índice de su set nuevo
for k, lab, shp, u, est in quedan:
    if shp not in extra:
        base = next(l for l in viejos if re.findall(r'"[^"]*"', l)[2].strip('" ') == shp)
        q = re.findall(r'"[^"]*"', base)
        sets.append(q32(f"2_Se mantiene {shp}") + base[len(q[0]):])
        extra[shp] = len(sets) - 1


def con(l, forma, iset=None):
    q = re.findall(r'"[^"]*"', l)
    cab, cola = l.split(q[2], 1)
    v = cola.split(" ")
    if iset is not None:
        v[5] = str(iset)
    return cab + q32(forma) + " ".join(v)


for k, l in enumerate(main):
    q = re.findall(r'"[^"]*"', l)
    lab = q[0].strip('" ')
    if lab in cambian:
        main[k] = con(l, cambian[lab][1])
for k, lab, shp, u, est in quedan:
    main[k] = con(main[k], shp, extra[shp])
for k in tens:
    main[k] = con(main[k], "D22.3")

nuevos = {"SHAPES_LIST": formas, ".HR_STEEL_SECTION_SETS": sets, ".MEMBERS_MAIN_DATA": main}
for nombre in sorted(nuevos, key=lambda n: -rango(n)[0]):
    i, j, k = rango(nombre)
    cab = re.sub(r"<\d+>", f"<{len(nuevos[nombre])}>", t[i:j])
    t = t[:i] + cab + "\n".join(nuevos[nombre]) + "\n" + t[k + 1:]
open(V11, "w", encoding="latin-1", newline="\r\n").write(t)  # RISA guarda en CRLF

print("cambian", len(cambian), "quedan", [(lab, shp, u, round(est, 2)) for _, lab, shp, u, est in quedan],
      "tensores", len(tens))
print("uso estimado máx por perfil nuevo:",
      {n: round(max(e for s, f, u, e in cambian.values() if f == n), 2) for n in set(f for _, f, _, _ in cambian.values())})
