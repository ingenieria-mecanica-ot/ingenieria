"""Compara dos corridas de RISA del carro (reportes planos VerifUniones_completa), misma combinación contra misma combinación.

Uso: python comparar_v15.py <carpeta con los .txt V15> <carpeta con los .txt V14>
No interpreta ni verifica uniones: solo diferencias de lo que reporta RISA. Unidades: kN, kN·m, mm.
"""
import collections
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
EXTREMOS = "M118 M119 M120 M121 M169 M170 M171 M172 M2 M4 M5 M6 M21 M22".split()
COMP = ("N", "Vy", "Vz", "T", "My", "Mz")
q = lambda s: s.strip("'")


def leer(ruta: str) -> dict:
    """Separa el reporte por tablas: cada una arranca cuando la primera columna vuelve a 1."""
    tablas, prev = [], None
    with open(ruta, encoding="latin-1") as f:
        for l in f:
            c = re.findall(r"'[^']*'|[^,]+|(?<=,)(?=,)", l.rstrip("\r\n"))
            if not c or not c[0].isdigit():
                continue
            if c[0] == "1" and prev != 0:
                tablas.append([])
            tablas[-1].append(c)
    barras = next(t for t in tablas if t[0][1] == "'M1'" and len(t[0]) == 11)
    combos = next(t for t in tablas if "AUX-R1" in t[0][1])
    reac = next(t for t in tablas if len(t[0]) == 9 and t[0][2].startswith("'N") and t is not barras)
    diez = [t for t in tablas if len(t[0]) == 10 and t[0][2] == "'M1'"]
    ext = next(t for t in diez if t[0][3] == "I")
    env = next(t for t in tablas if len(t[0]) == 16 and t[0][1].startswith("'M"))
    r = {"extremos nodo": {q(b[1]): (q(b[2]), q(b[3])) for b in barras}, "combos": {int(c[0]): q(c[1]) for c in combos}, "reac": {}, "ext": {}, "uso": {}}
    for c in reac:
        if len(c) == 9 and c[2].startswith("'N"):
            r["reac"][int(c[1]), q(c[2])] = tuple(map(float, c[3:6]))
    lc = m = None
    for c in ext:
        if q(c[2]):
            lc, m = int(c[1]), q(c[2])
        r["ext"][lc, m, c[3]] = tuple(map(float, c[4:10]))
    for c in env:
        r["uso"][q(c[1])] = (q(c[2]), float(c[3]), int(c[5]), float(c[6]), int(c[9]))
    return r


def f(x: float, d: int = 3) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def tabla(cab: list, filas: list) -> str:
    return "\n".join("| " + " | ".join(map(str, x)) + " |" for x in [cab, ["---"] * len(cab), *filas]) + "\n"


def guardar(ruta: str, cab: list, filas: list) -> None:
    with open(ruta, "w", newline="", encoding="utf-8-sig") as h:
        csv.writer(h, delimiter=";").writerows([cab, *[[f(x) if isinstance(x, float) else x for x in r] for r in filas]])


def main() -> None:
    nuevo, base = sys.argv[1:3]
    md = []
    for v, vert in (("Piston", 2), ("Tensores", 1)):
        a, b = leer(os.path.join(base, f"Redler_V14 - {v}.txt")), leer(os.path.join(nuevo, f"Redler_V15 - {v}.txt"))
        assert a["combos"] == b["combos"] and a["extremos nodo"] == b["extremos nodo"] and all(a[k].keys() == b[k].keys() for k in ("reac", "ext", "uso"))
        n = a["combos"]
        usos = [(m, x[0], x[1], n[x[2]], y[1], n[y[2]], y[1] - x[1], x[3], y[3]) for m, x in a["uso"].items() for y in [b["uso"][m]]]
        guardar(os.path.join(nuevo, f"uso-por-barra-{v}.csv"), "barra perfil uso_V14 comb_V14 uso_V15 comb_V15 diferencia corte_V14 corte_V15".split(), usos)
        eje = ["X", "Y", "Z"]
        reac = [(nd, n[lc], *x, *b["reac"][lc, nd]) for (lc, nd), x in a["reac"].items()]
        guardar(os.path.join(nuevo, f"reacciones-{v}.csv"), ["rueda", "comb"] + [f"{e}_V14" for e in eje] + [f"{e}_V15" for e in eje], reac)
        ext = [(m, s, a["extremos nodo"][m][s == "J"], n[lc], *x, *b["ext"][lc, m, s]) for (lc, m, s), x in a["ext"].items() if m in EXTREMOS]
        guardar(os.path.join(nuevo, f"extremos-{v}.csv"), ["barra", "extremo", "nudo", "comb"] + [c + "_V14" for c in COMP] + [c + "_V15" for c in COMP], ext)

        top = sorted(usos, key=lambda x: -abs(x[6]))[:10]
        ua, ub = max(usos, key=lambda x: x[2]), max(usos, key=lambda x: x[4])
        pasan = [x[0] for x in usos if max(x[4], x[8]) > 1]
        md += [f"## {'Pistones' if v == 'Piston' else v}\n",
               f"- Uso máximo: V14 **{f(ua[2])}** ({ua[0]}, {ua[3]}); V15 **{f(ub[4])}** ({ub[0]}, {ub[5]}).",
               f"- Barras con uso mayor que 1 en V15 (flexión-axial o corte): **{', '.join(pasan) or 'ninguna'}**, de {len(usos)} con code check.\n",
               "### Las 10 mayores diferencias de uso\n",
               tabla(["Barra", "Perfil", "V14", "Comb.", "V15", "Comb.", "Diferencia"], [(x[0], x[1], f(x[2]), x[3], f(x[4]), x[5], f(x[6])) for x in top]),
               "### Reacción vertical por rueda (kN)\n"]
        r = []
        for nd in sorted({x[0] for x in reac}, key=lambda s: int(s[1:])):
            s = [x for x in reac if x[0] == nd]
            r.append((nd, *(f(g(x[k] for x in s), 2) for g in (max, min) for k in (2 + vert, 5 + vert)), f(max(abs(x[5 + k] - x[2 + k]) for x in s for k in range(3)), 2)))
        md += [tabla(["Rueda", "Máx V14", "Máx V15", "Mín V14", "Mín V15", "Mayor cambio, cualquier eje y comb."], r)]
        for tit, ks in (("fuerza (kN)", (0, 1, 2)), ("momento (kN·m)", (3, 4, 5))):
            d = sorted(((abs(x[10 + k] - x[4 + k]), x, k) for x in ext for k in ks), key=lambda t: -t[0])[:10]
            md += [f"### Las 10 mayores diferencias de {tit} en los extremos pedidos\n",
                   tabla(["Barra", "Extremo", "Nudo", "Comb.", "Comp.", "V14", "V15", "Diferencia"], [(x[0], x[1], x[2], x[3], COMP[k], f(x[4 + k]), f(x[10 + k]), f(x[10 + k] - x[4 + k])) for _, x, k in d])]
        mx = []
        for m in EXTREMOS:
            s = [x for x in ext if x[0] == m]
            mx.append((m, *(f"{f(max((x[o + k] for x in s), key=abs), 2)}" for k in (0, 1, 2, 4, 5) for o in (4, 10))))
        md += ["### Valor de mayor módulo por barra, V14 y V15 (kN, kN·m)\n",
               tabla(["Barra"] + [f"{c} {w}" for c in ("N", "Vy", "Vz", "My", "Mz") for w in ("V14", "V15")], mx)]
    with open(os.path.join(nuevo, "COMPARACION-V15-V14.md"), "w", encoding="utf-8") as h:
        h.write("# RISA del carro: V15 contra V14\n\nV15 = V14 con los 18 nudos a la altura de la testera (15 nudos de 2300 a 2336 mm; N116, N120 y N123 de 2650 a 2668 mm). Nada más cambia. "
                "Misma combinación contra misma combinación, 74 combinaciones resueltas. Signo de RISA: N negativo = tracción. Los esfuerzos ya traen ν.\n\n"
                "Control del método: el V14 sin cambios, corrido de nuevo, da en Tensores un reporte idéntico byte a byte al de Drive; en Pistones coinciden todos los esfuerzos y solo cambian los nombres de los ejes "
                "(el modelo de Drive se giró después de exportar ese reporte) y posiciones o combinaciones empatadas.\n\n" + "\n".join(md))


if __name__ == "__main__":
    main()
