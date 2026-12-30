"""Árbol de un STEP con posiciones relativas, y firma geométrica de cada pieza en sus propios ejes. No usa SolidWorks.

python arbol_step.py <archivo.STEP>   imprime los ensambles distintos y si las copias de una misma pieza son iguales
"""
import collections
import re
import sys

import numpy as np

REF = lambda s: re.findall(r"#(\d+)", s)
NUM = lambda s: [float(z) for z in re.findall(r"-?\d+\.\d*(?:E[-+]?\d+)?", s)]


def base(s: str) -> str:
    """Nombre sin los agregados de cada exportación."""
    s, a = re.sub(r"\\X2\\(....)\\X0\\", lambda m: chr(int(m[1], 16)), s), None
    while a != s:
        a, s = s, re.sub(r"(\.STEP|\.STE|\.SLDPRT|\.SLDASM|_\d+|_Predeterminado(-\d+)?|_Como mecanizada_?(-\d+)?|_Default|_|-\d+)$", "", s, flags=re.I)
    return re.sub(r"^FLB - ", "", s)


class Step:
    def __init__(self, ruta: str) -> None:
        self.E = E = dict(re.findall(r"#(\d+)\s*=\s*([^;]*);", open(ruta, encoding="latin-1").read()))
        self.reps, self.sr, self.hijos, self.memo = {}, collections.defaultdict(set), collections.defaultdict(list), {}
        for v in E.values():
            if v.startswith("SHAPE_DEFINITION_REPRESENTATION"):
                a, b = REF(v)[:2]
                q = next((x for x in REF(E[a]) if self.tipo(x) == "PRODUCT_DEFINITION"), None)
                if q:
                    self.reps[q] = b
            elif v.startswith("SHAPE_REPRESENTATION_RELATIONSHIP"):
                a, b = REF(v)[:2]
                self.sr[a].add(b)
                self.sr[b].add(a)
            elif v.startswith("CONTEXT_DEPENDENT_SHAPE_REPRESENTATION"):
                rr, pds = REF(v)[:2]
                n = next((x for x in REF(E[pds]) if self.tipo(x) == "NEXT_ASSEMBLY_USAGE_OCCURRENCE"), None)
                if n:
                    p, h = REF(E[n])[:2]
                    t = next(x for x in REF(E[rr]) if self.tipo(x) == "ITEM_DEFINED_TRANSFORMATION")
                    a, b = REF(E[t])[-2:]
                    self.hijos[p].append((h, self.marco(a) @ np.linalg.inv(self.marco(b))))
        usados = {h for v in self.hijos.values() for h, _ in v}
        self.raices = [k for k in E if self.tipo(k) == "PRODUCT_DEFINITION" and k not in usados]

    def tipo(self, k: str) -> str:
        m = re.match(r"\(?\s*(\w+)", self.E.get(k, "") or " ")
        return m[1] if m else ""

    def nombre(self, pd: str) -> str:
        f = next(k for k in REF(self.E[pd]) if self.tipo(k).startswith("PRODUCT_DEFINITION_FORMATION"))
        return re.search(r"'(.*?)'", self.E[next(k for k in REF(self.E[f]) if self.tipo(k) == "PRODUCT")])[1]

    def marco(self, a: str) -> np.ndarray:
        r = REF(self.E[a])
        m = np.eye(4)
        z = np.array(NUM(self.E[r[1]])) if len(r) > 1 else m[:3, 2]
        x = np.array(NUM(self.E[r[2]])) if len(r) > 2 else m[:3, 0]
        z = z / np.linalg.norm(z)
        x = x - z * (x @ z)
        x = x / np.linalg.norm(x)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, NUM(self.E[r[0]])
        return m

    def pieza(self, pd: str):
        """(caras por tipo, radios, vértices ordenados en sus ejes) o None si no tiene sólidos."""
        if pd in self.memo:
            return self.memo[pd]
        E, caras, radios, P = self.E, collections.Counter(), [], set()
        r = self.reps.get(pd)
        for s in (k for q in ({r} | self.sr[r] if r else ()) for k in REF(E[q]) if self.tipo(k) in ("MANIFOLD_SOLID_BREP", "SHELL_BASED_SURFACE_MODEL")):
            for c in (c for cas in (REF(E[s]) if self.tipo(s)[0] == "S" else REF(E[s])[:1]) for c in REF(E[cas])):
                *cola, su = REF(E[c])
                caras[self.tipo(su)] += 1
                if self.tipo(su) == "CYLINDRICAL_SURFACE":
                    radios.append(NUM(E[su])[-1])
                vis = set()
                while cola:
                    i = cola.pop()
                    if i in vis:
                        continue
                    vis.add(i)
                    if self.tipo(i) == "VERTEX_POINT":
                        P.add(tuple(np.round(NUM(E[REF(E[i])[0]]), 2) + 0.0))
                    elif self.tipo(i) != "CARTESIAN_POINT":
                        cola += REF(E[i])
        self.memo[pd] = (dict(caras), np.sort(radios), np.array(sorted(P))) if P else None
        return self.memo[pd]


def iguales(a, b) -> str:
    """'iguales' en los mismos ejes, 'otros ejes' si solo cambia el origen o el giro, 'distintas' si cambia la forma."""
    if a[0] != b[0] or len(a[2]) != len(b[2]) or not np.allclose(a[1], b[1], atol=0.01):
        return "distintas"
    d = np.linalg.norm(a[2][:, None] - b[2][None], axis=2)
    if d.min(1).max() < 0.03 and d.min(0).max() < 0.03:
        return "iguales"
    r = lambda v: np.sort(np.linalg.norm(v - v.mean(0), axis=1))
    return "otros ejes" if np.allclose(r(a[2]), r(b[2]), atol=0.03) else "distintas"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    S = Step(sys.argv[1])
    pzs = collections.defaultdict(list)
    for pd in S.reps:
        if S.pieza(pd):
            pzs[base(S.nombre(pd))].append(pd)
    for k, v in sorted(pzs.items()):
        e = collections.Counter(iguales(S.pieza(v[0]), S.pieza(x)) for x in v[1:])
        print(len(v), "copias", k[:52], dict(e), "| caras", sum(S.pieza(v[0])[0].values()))
    a = S.pieza(max(S.memo, key=lambda k: len(S.memo[k][2]) if S.memo[k] and len(S.memo[k][2]) < 400 else 0))
    corr = a[2].copy()
    corr[0] = corr[0] + [0.5, 0, 0]
    print("CONTROL negativo, un vértice corrido 0,5 mm:", iguales(a, (a[0], a[1], corr)), "| todo corrido 5 mm:", iguales(a, (a[0], a[1], a[2] + 5)))
    vistos = {}

    def forma(pd):
        return tuple(sorted((base(S.nombre(h)), tuple(np.round(t[:3].ravel(), 2) + 0.0)) for h, t in S.hijos[pd]))
    for pd in S.hijos:
        vistos.setdefault((base(S.nombre(pd)), forma(pd)), []).append(pd)
    for (n, f), v in vistos.items():
        al = sum(np.allclose(np.sort(np.abs(np.array(t).reshape(3, 4)[:, :3]).ravel())[-3:], 1, atol=1e-6) for _, t in f)
        print("ENSAMBLE", n[:55], "| veces", len(v), "| hijos", len(f), "| alineados a los planos", al, dict(collections.Counter(h[:26] for h, _ in f)))
