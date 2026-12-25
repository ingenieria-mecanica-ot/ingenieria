"""Despiece y codificación del carro del redler, V10 final de Fede (dos variantes: Tensores y Pistón).

Uso: python piezas_v10.py "Redler_V10 - Tensores.txt" "Redler_V10 - Piston.txt" [salida.json]

Lee la exportación de texto de RISA (Program Version 23.00): nudos, barras y tabla de secciones.
Mismo criterio que piezas_v8.py (pieza = tubo entero; tipo = perfil + largo + corte; módulo por geometría).
Los tipos se numeran una sola vez para las dos variantes: un tipo común lleva la misma marca y el mismo código CAD.
Tensores y vástagos (secciones BAR) no son tubos: se listan aparte como vínculos de la regulación.
"""
import collections
import json
import sys

from piezas_v5 import unir
from piezas_v8 import MODULOS, modulo

PERFIL = {"160X160X4.8": "T160", "80X80X4.75": "T80", "80X80X6.35": "T80G", "50X50X3.2": "T50"}
ORDEN = list(PERFIL)


def leer_txt(ruta):
    L = [l.split(",") for l in open(ruta, encoding="latin-1").read().replace("\r", "").split("\n")]
    q = lambda s: s.strip("'")
    nodos = {q(c[1]): (q(c[1]), float(c[2]), float(c[3]), float(c[4])) for c in L if len(c) == 7 and c[1].startswith("'N")}
    sets = {q(c[1]): (q(c[2]), q(c[4]), float(c[7])) for c in L if len(c) == 11 and c[4] in ("'Tube'", "'BAR'")}
    barras = []
    for c in L:
        if len(c) == 11 and c[1].startswith("'M") and c[2].startswith("'N"):
            s = q(c[6])
            if s == "RIGID":
                barras.append(dict(lab=q(c[1]), shp="RIGID", mat=7, a=nodos[q(c[2])], b=nodos[q(c[3])]))
            else:
                shp, tipo, area = sets[s]
                barras.append(dict(lab=q(c[1]), shp=shp, mat=8 if tipo == "Tube" else 9, area=area,
                                   a=nodos[q(c[2])], b=nodos[q(c[3])]))
    return barras, {shp: area for shp, _, area in sets.values()}


def variante(ruta):
    barras, areas = leer_txt(ruta)
    piezas = unir(barras)
    for p in piezas:
        p["mod"] = modulo(p)
        p["kg"] = p["L"] / 1000 * areas[p["shp"]] * 1e-6 * 7850
    rig = [[list(m["a"][1:]), list(m["b"][1:])] for m in barras if m["mat"] == 7]
    vin = [dict(lab=m["lab"], shp=m["shp"], a=list(m["a"][1:]), b=list(m["b"][1:])) for m in barras if m["mat"] == 9]
    return piezas, rig, vin


def codificar(var):
    claves = sorted({(p["shp"], round(p["L"]), p["recto"]) for ps, _, _ in var.values() for p in ps},
                    key=lambda k: (ORDEN.index(k[0]), not k[2], k[1]))
    cnt, tipos = collections.Counter(), {}
    for i, k in enumerate(claves, 1):
        cnt[k[0]] += 1
        tipos[k] = (f"{PERFIL[k[0]]}-{cnt[k[0]]:02d}", f"10.04.01.01.{i:02d}")
    for ps, _, _ in var.values():
        for p in ps:
            p["code"], p["cad"] = tipos[(p["shp"], round(p["L"]), p["recto"])]
    return tipos


if __name__ == "__main__":
    var = {"T": variante(sys.argv[1]), "P": variante(sys.argv[2])}
    tipos = codificar(var)
    for v, (ps, rig, vin) in var.items():
        assert all(p["shp"] in PERFIL for p in ps), "perfil nuevo: agregarlo a PERFIL"
        print(v, "piezas", len(ps), "tipos", len({p["code"] for p in ps}), "kg", round(sum(p["kg"] for p in ps)),
              "rígidos", len(rig), "vínculos", [(x["lab"], x["shp"]) for x in vin])
    print("tipos totales", len(tipos))
    if len(sys.argv) > 3:
        json.dump({v: dict(P=ps, R=rig, V=vin) for v, (ps, rig, vin) in var.items()}, open(sys.argv[3], "w"), ensure_ascii=False)
