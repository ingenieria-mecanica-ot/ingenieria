"""Despiece y codificación de los perfiles del carro del redler (RISA V8).

Uso: python piezas_v8.py Redler_V8.r3d [piezas_v8.json]

Mismo criterio que piezas_v5.py (pieza = tubo entero; tipo = perfil + largo + corte),
pero el módulo de cada pieza sale de su geometría y no de una lista de barras:
  A  10.04.01.08.01  Pórtico de ruedas +Z          (las dos puntas en z = +750)
  B  10.04.01.08.02  Pórtico de ruedas -Z          (z = -750 e y <= 3000)
  C  10.04.01.08.03  Cara frontal de la torre      (z = -350)
  E  10.04.01.08.04  Canasto y cara trasera        (z <= -1150)
  D  suelta          Arriostres de la torre y J2   (y >= 3000)
  F  suelta          Largueros y puntales          (el resto)
Código CAD de cada tipo: 10.04.01.01.NN, en el orden de la tabla.
"""
import collections
import json
import sys

from piezas_v5 import KG_M, PERFIL, leer, unir

MODULOS = {
    "A": ("10.04.01.08.01", "Pórtico de ruedas +Z"),
    "B": ("10.04.01.08.02", "Pórtico de ruedas −Z"),
    "C": ("10.04.01.08.03", "Cara frontal de la torre"),
    "E": ("10.04.01.08.04", "Canasto y cara trasera de la torre"),
    "D": ("suelta", "Arriostres de la torre y apoyos de J2"),
    "F": ("suelta", "Largueros y puntales"),
}


def modulo(p):
    (_, ya, za), (_, yb, zb) = p["a"], p["b"]
    z, y = (round(za, 1), round(zb, 1)), (ya, yb)
    if z == (750.0, 750.0):
        return "A"
    if z == (-750.0, -750.0) and max(y) <= 3000:
        return "B"
    if z == (-350.0, -350.0):
        return "C"
    if max(z) <= -1150:
        return "E"
    return "D" if min(y) >= 3000 - 0.1 else "F"


def codificar(piezas):
    orden = ["120X120X6.35", "80X80X6.35", "50X50X4.75"]
    piezas.sort(key=lambda p: (orden.index(p["shp"]), not p["recto"], round(p["L"])))
    tipos, cnt = {}, collections.Counter()
    for p in piezas:
        p["mod"] = modulo(p)
        k = (p["shp"], round(p["L"]), p["recto"])
        if k not in tipos:
            cnt[p["shp"]] += 1
            tipos[k] = (f'{PERFIL[p["shp"]]}-{cnt[p["shp"]]:02d}', f"10.04.01.01.{len(tipos) + 1:02d}")
        p["code"], p["cad"] = tipos[k]
        p["kg"] = p["L"] / 1000 * KG_M[p["shp"]]
    return piezas


if __name__ == "__main__":
    _, barras = leer(sys.argv[1])
    piezas = codificar(unir(barras))
    assert len(piezas) == 81 and len({p["code"] for p in piezas}) == 20, "el modelo cambió: revisar"
    if len(sys.argv) > 2:
        json.dump(piezas, open(sys.argv[2], "w"), ensure_ascii=False)
    t = collections.OrderedDict()
    for p in piezas:
        r = t.setdefault(p["code"], dict(cad=p["cad"], shp=p["shp"], L=round(p["L"]), recto=p["recto"],
                                          n=0, kg=0.0, mods=set()))
        r["n"] += 1
        r["kg"] += p["kg"]
        r["mods"].add(p["mod"])
    for c, r in t.items():
        print(c, r["cad"], r["shp"], r["L"], "recto" if r["recto"] else "diag", r["n"],
              "".join(sorted(r["mods"])), f'{r["kg"]:.1f}')
    print("tipos", len(t), "piezas", len(piezas), "kg", round(sum(p["kg"] for p in piezas)))
    for k, (cod, nom) in MODULOS.items():
        print(k, cod, nom, sum(p["mod"] == k for p in piezas),
              round(sum(p["kg"] for p in piezas if p["mod"] == k)), "kg")
