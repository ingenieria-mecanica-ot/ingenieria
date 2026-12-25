"""Compara el STEP nuevo de cada apoyo con el modelo y con el STEP del 11 dic. Lee control.json; no abre SolidWorks. python ucp_comparar.py <control.json>"""
import collections
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
R = json.load(open(sys.argv[1], encoding="utf-8"))
TOL_V, TOL_P = 1.0, 0.05                                      # mm³ y mm


def tipo(x: dict) -> str:
    n = x["nombre"].split("/")[-1]
    for k in ("7412", "7414", "7416", "bolt", "nut", "washer", "G10", "Columna", "Vertical", "Refuerzo", "AHF", "AHM", "AHC", "AHG", "AHS"):
        if k in n or k == x["cfg"]:
            return {"bolt": "bulón", "7412": "bulón", "nut": "tuerca", "7414": "tuerca", "washer": "arandela", "7416": "arandela"}.get(k, k)
    return n


def igual(a: dict, b: dict) -> bool:
    # GetBodyBox es aproximada en los hexágonos: en bulón y tuerca valen volumen y centro de gravedad
    k = ("cg",) if tipo(a) in ("bulón", "tuerca") else ("min", "max", "cg")
    return abs(a["vol"] - b["vol"]) <= TOL_V and all(abs(p - q) <= TOL_P for c in k for p, q in zip(a[c], b[c]))


for n in ("Fijo", "Movil"):
    orden = lambda L: sorted(L, key=lambda x: (tipo(x), [round(v) + 0 for v in x["cg"]]))
    mod, nue, vie = (orden(R[n][k]) for k in ("modelo", "nuevo", "viejo"))
    print("OK" if len(mod) == len(nue) and all(igual(a, b) for a, b in zip(orden(mod), nue)) else "FALLA", n, "STEP nuevo = modelo,", len(nue), "cuerpos; genéricos:", sum("Preview" in x["nombre"] or "hardened" in x["nombre"] for x in nue))
    c = lambda L: collections.Counter(map(tipo, L))
    print("OK" if c(nue) == c(vie) else "FALLA", n, "mismas piezas y cantidades que el viejo", dict(c(nue)))
    for a, b in zip(vie, nue):
        if not igual(a, b):
            print("   cambia", tipo(a), "| vol", a["vol"], "→", b["vol"], "| min", a["min"], "→", b["min"], "| max", a["max"], "→", b["max"])
    v, w = collections.Counter(R[n]["col_viejo"]), collections.Counter(R[n]["col_nuevo"])
    print("   caras de la columna, mm²: solo en el viejo", sorted((v - w).elements()), "| solo en el nuevo", sorted((w - v).elements()))
if R.get("nudo"):
    print("nudo UCP-F de G:", len(R["nudo"]), "cuerpos")
    for x in R["nudo"]:
        print("  ", x["vol"], x["caja"])
