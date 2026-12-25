"""Despiece de los perfiles del carro del redler a partir del modelo RISA-3D V5.

Entrada: Redler_V5.r3d (Drive: 10.04-Carro Redler/RISA, 16 dic 2026 14:28).
Salida: piezas_v5.json (una fila por pieza física) y la tabla de tipos por pantalla.

Una pieza física es la cadena de barras de RISA colineales, con el mismo perfil,
que comparten nudo (RISA parte las barras en cada nudo; en taller es un solo tubo).
Un tipo de pieza es perfil + largo + corte (recto o diagonal).

Uso: python piezas_v5.py <ruta a Redler_V5.r3d> [salida.json]
"""
import collections
import json
import math
import re
import sys

KG_M = {  # área de RISA [mm²] × 7850 kg/m³
    "120X120X6.35": 2886.71e-6 * 7850,
    "80X80X6.35": 1870.71e-6 * 7850,
    "50X50X4.75": 859.75e-6 * 7850,
}
PERFIL = {"120X120X6.35": "T120", "80X80X6.35": "T80", "50X50X4.75": "T50"}

# Módulos propuestos (código CAD 10.04.01.08.0n) y piezas sueltas del conjunto
MODULOS = {
    "A": ("10.04.01.08.01", "Pórtico de ruedas +Z", "M2 M21 M22 M64 M65"),
    "B": ("10.04.01.08.02", "Pórtico −Z y cara frontal de la torre",
          "M4 M17 M18 M7 M8 M9 M11 M12 M3 M19 M100 M20 M97"),
    "C": ("10.04.01.08.03", "Cara trasera de la torre", "M23 M76 M101 M79 M80 M98 M99"),
    "E": ("10.04.01.08.04", "Canasto del contrapeso",
          "M114 M115 M122 M140 M10 M117 M116 M126 M143 M145 M156 M144 M146 M157 "
          "M150 M151 M152 M153 M154 M155 M141"),
    "D": ("—", "Sueltas: arriostramiento de la torre y cabezal",
          "M81 M82 M95 M96 M93 M94 M123 M124 M24 M25 M77 M78 M102 M103 M104 M105 M131 M132 M129 M130"),
    "F": ("—", "Sueltas: largueros y puntales carro–canasto",
          "M127 M125 M118 M119 M165 M166 M128 M135 M136 M137 M133 M134"),
}


def bloque(lineas, nombre):
    i = next(k for k, l in enumerate(lineas) if l.startswith(nombre))
    n = int(re.search(r"<(\d+)>", lineas[i]).group(1))
    return lineas[i + 1:i + 1 + n]


def leer(ruta):
    L = open(ruta, encoding="latin-1").read().splitlines()
    nodos = []
    for l in bloque(L, "[NODES]"):
        p = l.split('"')
        v = p[2].split()
        nodos.append((p[1].strip(), float(v[0]), float(v[1]), float(v[2])))
    barras = []
    for l in bloque(L, "[.MEMBERS_MAIN_DATA]"):
        p = l.split('"')
        v = p[6].split()
        a, b = nodos[int(v[0]) - 1], nodos[int(v[1]) - 1]  # índices 1-based
        barras.append(dict(lab=p[1].strip(), shp=p[5].strip(), mat=int(v[8]), a=a, b=b))
    return nodos, barras


def unir(barras):
    acero = [m for m in barras if m["mat"] == 8]  # 8 = acero laminado en RISA

    def u(m):
        d = [m["b"][k] - m["a"][k] for k in (1, 2, 3)]
        n = math.hypot(*d)
        return [c / n for c in d]

    par = {m["lab"]: m["lab"] for m in acero}

    def raiz(x):
        while par[x] != x:
            x = par[x]
        return x

    por_nodo = collections.defaultdict(list)
    for m in acero:
        por_nodo[m["a"][0]].append(m)
        por_nodo[m["b"][0]].append(m)
    for ms in por_nodo.values():
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                a, b = ms[i], ms[j]
                if a["shp"] == b["shp"] and abs(abs(sum(x * y for x, y in zip(u(a), u(b)))) - 1) < 1e-6:  # 1e-6 ≈ 0,08°; 1e-4 unía barras con 0,6° de quiebre
                    par[raiz(a["lab"])] = raiz(b["lab"])
    grupos = collections.defaultdict(list)
    for m in acero:
        grupos[raiz(m["lab"])].append(m)
    piezas = []
    for ms in grupos.values():
        pts = {}
        for m in ms:
            pts[m["a"][0]] = m["a"]
            pts[m["b"][0]] = m["b"]
        P = list(pts.values())
        a, b = max(((p, q) for p in P for q in P), key=lambda t: math.dist(t[0][1:], t[1][1:]))
        d = [b[k] - a[k] for k in (1, 2, 3)]
        piezas.append(dict(shp=ms[0]["shp"], mems=sorted((m["lab"] for m in ms), key=lambda s: int(s[1:])),
                           L=math.dist(a[1:], b[1:]), a=a[1:], b=b[1:],
                           recto=sum(abs(c) > 1 for c in d) == 1))
    return piezas


def codificar(piezas):
    mod_de = {n: k for k, (_, _, s) in MODULOS.items() for n in s.split()}
    orden = ["120X120X6.35", "80X80X6.35", "50X50X4.75"]
    piezas.sort(key=lambda p: (orden.index(p["shp"]), not p["recto"], round(p["L"])))
    tipos, cnt = {}, collections.Counter()
    for p in piezas:
        p["mod"] = next(mod_de[m] for m in p["mems"] if m in mod_de)
        k = (p["shp"], round(p["L"]), p["recto"])
        if k not in tipos:
            cnt[p["shp"]] += 1
            tipos[k] = f'{PERFIL[p["shp"]]}-{cnt[p["shp"]]:02d}'
        p["code"] = tipos[k]
        p["kg"] = p["L"] / 1000 * KG_M[p["shp"]]
    return piezas


if __name__ == "__main__":
    _, barras = leer(sys.argv[1])
    piezas = codificar(unir(barras))
    assert len(piezas) == 78 and sum(len(p["mems"]) for p in piezas) == 95, "el modelo cambió: revisar"
    if len(sys.argv) > 2:
        json.dump(piezas, open(sys.argv[2], "w"), ensure_ascii=False)
    t = collections.OrderedDict()
    for p in piezas:
        r = t.setdefault(p["code"], dict(shp=p["shp"], L=round(p["L"]), recto=p["recto"], n=0, kg=0.0, mods=set(), mems=[]))
        r["n"] += 1
        r["kg"] += p["kg"]
        r["mods"].add(p["mod"])
        r["mems"].append("+".join(p["mems"]))
    for c, r in t.items():
        print(c, r["shp"], r["L"], "recto" if r["recto"] else "diag", r["n"], "".join(sorted(r["mods"])),
              f'{r["kg"]:.1f}', " ".join(r["mems"]))
    print("tipos", len(t), "piezas", len(piezas), "kg", round(sum(p["kg"] for p in piezas)))
    for k, (cod, nom, _) in MODULOS.items():
        print(k, cod, nom, round(sum(p["kg"] for p in piezas if p["mod"] == k)), "kg")
