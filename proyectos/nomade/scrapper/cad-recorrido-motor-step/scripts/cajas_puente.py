"""Caja de recorte de un nudo de cada tipo del puente (memorias/nudos-v19/INVENTARIO.md), en ejes del maestro: x lateral, y = y de RISA - 1225, z a lo largo de la luz.

Escribe ../_control/cajas_puente.json y muestra qué piezas toca cada caja.
"""
import collections
import json
import re
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
D = [(n, np.array(a), np.array(b)) for n, a, b in json.load(open("../_control/censo_puente.json", encoding="utf-8"))]
NO = r"Riel 2\.25in|Riel Macizo|10\.03\.01\.05|^10\.03\.03|Apoyo (Horizontal|Vertical)|Refuerzo UC|KBR M20x50|KBP M12x110|TS80 - (Motorreductor|Rueda|Placa)"   # riel del carro, apoyos de cinta y vía: no son del nudo
MARGEN = 150.0


def cod(n: str) -> str:
    return re.sub(r"-\d+$", "", n.split("/")[-1])


def medio(n: str) -> str:
    return n.split("/")[0]


sal = []


def nudo(ident: str, nombre: str, p, lo, hi, fuera: str = "") -> None:
    p = np.array(p, float)
    sal.append({"id": ident, "nombre": nombre, "min": (p - lo).tolist(), "max": (p + hi).tolist(), "centro": p.tolist(), "fuera": NO + (f"|{fuera}" if fuera else "")})


def union(ident: str, nombre: str, chapas: str, cerca, margen=MARGEN) -> None:
    v = [d for d in D if re.search(rf"10\.03\.01\.0[123] - ({chapas})$", cod(d[0])) and np.linalg.norm((d[1] + d[2]) / 2 - cerca) < 450]
    a, b = np.min([d[1] for d in v], 0), np.max([d[2] for d in v], 0)
    sal.append({"id": ident, "nombre": nombre, "min": (a - margen).tolist(), "max": (b + margen).tolist(), "centro": ((a + b) / 2).tolist(), "fuera": NO})


otro = next(medio(d[0]) for d in D if "Medio" in d[0] and (d[1] + d[2])[2] > 8000)   # el medio puente de z positivo
nudo("NS-1", "Nudo superior intermedio sobre riel HEB 120", (750, 975, -4219), (420, 450, 420), (420, 300, 420))
nudo("NS-2", "Nudo inferior intermedio sobre larguero 120x120", (750, -975, -4219), (420, 300, 420), (420, 450, 420))
nudo("NS-3", "Montante 50x50 contra riel HEB 120", (750, 975, -3138), (200, 350, 250), (200, 200, 250))
nudo("NS-4", "Montante 50x50 con diagonal 80x80", (750, 0, -3138), (250, 350, 350), (250, 350, 350))
nudo("NS-5", "Cruce en X de cruces 50x50", (0, -975, -3194), (350, 200, 350), (350, 200, 350))
nudo("NS-6", "Cruce de cruz vertical 80x80", (0, 0, -10313), (350, 350, 200), (350, 350, 200))
nudo("NS-7b", "Nudo superior de cabecera sin refuerzo", (-750, 975, -10313), (420, 450, 200), (420, 300, 420))
nudo("NS-7a", "Nudo superior de cabecera con refuerzo", (750, 975, -10313), (420, 450, 200), (420, 300, 420))
nudo("NS-8", "Nudo inferior de cabecera", (750, -975, -10313), (420, 300, 300), (300, 450, 420), "10\\.03\\.02")
nudo("NS-9", "Punta de riel en voladizo", (750, 975, -10713), (420, 300, 200), (420, 300, 200))
nudo("NS-10a", "Nudo superior junto a union central", (750, 975, -63), (420, 450, 420), (420, 300, 63), f"^{otro}|^10\\.03\\.01\\.03|^KB")
nudo("NS-10b", "Nudo inferior junto a union central", (750, -975, -63), (420, 300, 420), (420, 450, 63), f"^{otro}|^10\\.03\\.01\\.03|^KB")
union("UA-1", "Junta del larguero inferior EI-HI", "EI|HI", (-750, -975, 0))
union("UA-2", "Llave superior de columnas ES-HS", "ES|HS", (-750, 535, 0))
union("UA-3", "Llave inferior de columnas E-H", "E|H", (-750, -300, 0))
union("UA-4", "Empalme del riel HEB 120 BPJ", "BPJ - P|BPJ - R", (750, 975, 0))
union("UA-5", "Brida lateral a testera BLT", "BLT - G|BLT - UT|BLT - G - G1|BLT - G - G2", (750, -960, -10212))
union("UA-6", "Brida superior a testera BS", "BS - G|BS - UT|BS - G - G1|BS - G - G2", (660, -740, -10369))
union("UA-7", "Brida del refuerzo a testera BSR", "BSR - G|BSR - UT|BSR - G - G1", (1212, -740, -10369))
for ident, cual, z in (("UCP-M", "movil", -2169), ("UCP-F", "fijo", 10369)):
    sal.append({"id": ident, "nombre": f"Apoyo {cual} de la cinta colectora sobre transversal", "min": [330, 850, z - 300], "max": [730, 1420, z + 300], "centro": [530, 1100, z], "fuera": r"10\.03\.03|Riel|^KBP|HEB|R - AL"})
json.dump(sal, open("../_control/cajas_puente.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n in sal:
    a, b = np.array(n["min"]), np.array(n["max"])
    k = collections.Counter(re.sub(r"^10\.03\.01\.0\d - ", "", cod(d[0]))[:26] for d in D if (d[1] <= b).all() and (d[2] >= a).all() and not re.search(n["fuera"], d[0]))
    print(n["id"], ", ".join(f"{x}×{y}" for x, y in sorted(k.items())))
