"""Piezas (hojas) de un STEP, con repeticiones, expandiendo el árbol de productos. python contar_step.py <archivo> ..."""
import collections
import re
import sys
from functools import lru_cache

sys.stdout.reconfigure(encoding="utf-8")


def contar(p: str) -> collections.Counter:
    t = open(p, encoding="latin-1").read()
    e = {m[1]: (m[2], m[3]) for m in re.finditer(r"#(\d+)\s*=\s*(NEXT_ASSEMBLY_USAGE_OCCURRENCE|PRODUCT_DEFINITION|PRODUCT_DEFINITION_FORMATION\w*|PRODUCT)\s*\((.*?)\)\s*;", t, re.S)}
    ref = lambda s: re.findall(r"#(\d+)", s)
    hijos, padres = collections.defaultdict(list), set()
    for tipo, a in e.values():
        if tipo.startswith("NEXT"):
            x, y = ref(a)[:2]
            hijos[x].append(y)
            padres.add(y)

    def nombre(pd: str) -> str:
        f = next(r for r in ref(e[pd][1]) if e.get(r, ("",))[0].startswith("PRODUCT_DEFINITION_FORMATION"))
        return re.match(r"\s*'(.*?)'", e[next(r for r in ref(e[f][1]) if e.get(r, ("",))[0] == "PRODUCT")][1])[1]

    @lru_cache(None)
    def hojas(pd: str) -> collections.Counter:
        if pd not in hijos:
            return collections.Counter([nombre(pd)])
        return sum((hojas(h) for h in hijos[pd]), collections.Counter())

    return sum((hojas(k) for k, v in e.items() if v[0] == "PRODUCT_DEFINITION" and k not in padres), collections.Counter())


if __name__ == "__main__":
    for p in sys.argv[1:]:
        c = contar(p)
        print(p[-60:], "| piezas", sum(c.values()), "| distintas", len(c), c.most_common(6))
