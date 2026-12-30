"""Agujeros cilíndricos de cada pieza de un STEP con árbol, en ejes del conjunto elegido. No usa SolidWorks.

python agujeros_step.py <archivo.STEP> <nombre del conjunto> <salida.json>
Salida: por pieza, nombre, camino, caja y agujeros (centro, eje, diámetro, largo), en mm del archivo.
"""
import collections
import json
import re
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
RUTA, RAIZ, SAL = sys.argv[1:4]
E = dict(re.findall(r"#(\d+)\s*=\s*([^;]*);", open(RUTA, encoding="latin-1").read()))
ref = lambda s: re.findall(r"#(\d+)", s)
num = lambda s: [float(z) for z in re.findall(r"-?\d+\.\d*(?:E[-+]?\d+)?", s)]
tipo = lambda k: re.match(r"\(?\s*(\w+)", E.get(k, "") or " ")
es = lambda k, t: bool(tipo(k)) and tipo(k)[1] == t


def marco(a: str) -> np.ndarray:
    r = ref(E[a])
    o, z = np.array(num(E[r[0]])), np.array(num(E[r[1]])) if len(r) > 1 else np.array([0, 0, 1.0])
    x = np.array(num(E[r[2]])) if len(r) > 2 else np.array([1.0, 0, 0])
    z = z / np.linalg.norm(z)
    x = x - z * (x @ z)
    x /= np.linalg.norm(x)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, o
    return m


def nombre(pd: str) -> str:
    f = next(k for k in ref(E[pd]) if E[k].startswith("PRODUCT_DEFINITION_FORMATION"))
    p = next(k for k in ref(E[f]) if es(k, "PRODUCT"))
    return re.search(r"'(.*?)'", E[p])[1]


formas, hijos, enlaces = {}, collections.defaultdict(list), collections.defaultdict(set)
for k, v in E.items():
    if v.startswith("SHAPE_DEFINITION_REPRESENTATION"):
        a, b = ref(v)[:2]
        q = next((x for x in ref(E[a]) if es(x, "PRODUCT_DEFINITION")), None)
        if q:
            formas[q] = b
    elif v.startswith("SHAPE_REPRESENTATION_RELATIONSHIP"):
        a, b = ref(v)[:2]
        enlaces[a].add(b)
        enlaces[b].add(a)
    elif v.startswith("CONTEXT_DEPENDENT_SHAPE_REPRESENTATION"):
        rr, pds = ref(v)[:2]
        n = next((x for x in ref(E[pds]) if es(x, "NEXT_ASSEMBLY_USAGE_OCCURRENCE")), None)
        if n:
            padre, hijo = ref(E[n])[:2]
            t = next(x for x in ref(E[rr]) if es(x, "ITEM_DEFINED_TRANSFORMATION"))
            a, b = ref(E[t])[-2:]
            hijos[padre].append((hijo, marco(a) @ np.linalg.inv(marco(b))))


def geometria(pd: str):
    """Vértices y agujeros de una pieza en sus propios ejes."""
    reps = {formas.get(pd)} | enlaces.get(formas.get(pd), set())
    pts, cil = [], []
    for s in (k for r in reps if r for k in ref(E[r]) if es(k, "MANIFOLD_SOLID_BREP")):
        for c in ref(E[ref(E[s])[0]]):
            caras = ref(E[c])
            sup, V, vis, cola = caras[-1], [], set(), list(caras[:-1])
            while cola:
                i = cola.pop()
                if i in vis:
                    continue
                vis.add(i)
                if es(i, "VERTEX_POINT"):
                    V.append(num(E[ref(E[i])[0]]))
                elif not es(i, "CARTESIAN_POINT"):
                    cola += ref(E[i])
            pts += V
            if es(sup, "CYLINDRICAL_SURFACE") and E[c].rstrip(") \n").endswith(".F.") and V:
                m = marco(ref(E[sup])[0])
                h = (np.array(V) - m[:3, 3]) @ m[:3, 2]
                cil.append((m[:3, 3] + m[:3, 2] * h.mean(), m[:3, 2], 2 * num(E[sup])[-1], float(np.ptp(h))))
    return (np.array(pts), cil) if pts else None


memo, sal = {}, []


def baja(pd: str, T: np.ndarray, camino: str) -> None:
    if pd not in memo:
        memo[pd] = geometria(pd)
    g = memo[pd]
    if g:
        P = g[0] @ T[:3, :3].T + T[:3, 3]
        vistos, ag = set(), []
        for c, d, D, L in g[1]:
            c, d = T[:3, :3] @ c + T[:3, 3], T[:3, :3] @ d
            k = (*np.round(c, 1), round(D, 2))
            if k not in vistos:                               # las dos medias caras de un mismo agujero
                vistos.add(k)
                ag.append({"c": np.round(c, 3).tolist(), "eje": np.round(d, 4).tolist(), "D": round(D, 3), "L": round(L, 3)})
        sal.append({"pieza": camino.split("/")[-1], "camino": camino, "min": P.min(0).round(3).tolist(), "max": P.max(0).round(3).tolist(), "agujeros": ag})
    for h, t in hijos.get(pd, ()):
        baja(h, T @ t, f"{camino}/{nombre(h)}")


raiz = next(k for k in E if es(k, "PRODUCT_DEFINITION") and nombre(k) == RAIZ)
baja(raiz, np.eye(4), RAIZ)
json.dump(sal, open(SAL, "w", encoding="utf-8"), ensure_ascii=False)
print("piezas", len(sal), "| agujeros", sum(len(x["agujeros"]) for x in sal))
print("caja", np.min([x["min"] for x in sal], 0), np.max([x["max"] for x in sal], 0))
