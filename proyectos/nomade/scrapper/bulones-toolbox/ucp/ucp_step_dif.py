"""Lugar de cada pieza en dos STEP con árbol, y qué cambia. python ucp_step_dif.py <carpeta vieja> <carpeta nueva> <archivo> ...

Se compara cada relación padre-hijo con su punto y sus ejes, contando repeticiones (mm, 2 decimales).
"""
import collections
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
PAT = re.compile(r"#(\d+)\s*=\s*((?:NEXT_ASSEMBLY_USAGE_OCCURRENCE|PRODUCT_DEFINITION_FORMATION\w*|PRODUCT_DEFINITION_SHAPE|PRODUCT_DEFINITION|CONTEXT_DEPENDENT_SHAPE_REPRESENTATION|ITEM_DEFINED_TRANSFORMATION|AXIS2_PLACEMENT_3D|CARTESIAN_POINT|DIRECTION|\(\s*REPRESENTATION_RELATIONSHIP)[^;]*);")
PROD = re.compile(r"#(\d+)\s*=\s*PRODUCT\s*\(\s*'(.*?)'")


def ref(s: str) -> list:
    return re.findall(r"#(\d+)", s)


def leer(p: str) -> collections.Counter:
    t = open(p, encoding="latin-1").read()
    pr, e = {m[1]: m[2] for m in PROD.finditer(t)}, dict(PAT.findall(t))
    nombres = {}

    def nombre(pd: str) -> str:
        if pd not in nombres:
            f = next(x for x in ref(e[pd]) if e.get(x, "").startswith("PRODUCT_DEFINITION_FORMATION"))
            nombres[pd] = next(pr[x] for x in ref(e[f]) if x in pr)
        return nombres[pd]

    def eje(a: str) -> tuple:
        return tuple(tuple(round(float(z), 2) + 0.0 for z in re.findall(r"-?\d+\.\d*(?:E[-+]?\d+)?", e[x])) for x in ref(e[a]))

    r = collections.Counter()
    for v in e.values():
        if v.startswith("CONTEXT_DEPENDENT"):
            rr, pds = ref(v)[:2]
            n = next((x for x in ref(e[pds]) if e.get(x, "").startswith("NEXT")), None)
            if n:
                a, b = ref(e[n])[:2]
                idt = next(x for x in ref(e[rr]) if e.get(x, "").startswith("ITEM_DEF"))
                r[(nombre(a), nombre(b), frozenset(eje(x) for x in ref(e[idt])[-2:]))] += 1
    return r


if __name__ == "__main__":
    viejo, nuevo = sys.argv[1:3]
    for f in sys.argv[3:]:
        a, b = leer(os.path.join(viejo, f)), leer(os.path.join(nuevo, f))
        fuera, dentro = a - b, b - a
        print(f, "| relaciones", sum(a.values()), sum(b.values()), "| salen", sum(fuera.values()), "| entran", sum(dentro.values()))
        for signo, c in (("-", fuera), ("+", dentro)):
            for (p, h, k), n in c.items():
                print("  ", signo, n, "×", h, "en", p, sorted(x[0] for x in k))
