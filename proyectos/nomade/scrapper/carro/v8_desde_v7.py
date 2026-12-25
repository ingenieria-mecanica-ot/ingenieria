"""Genera Redler_V8.r3d a partir de Redler_V7.r3d (carro del redler, RISA-3D).

Uso: python v8_desde_v7.py Redler_V7.r3d Redler_V8.r3d

Objetivo: menos tipos de pieza y simetría también respecto del plano medio de la
torre (z = -750). Ningún nodo cargado ni apoyo se toca; no se borra ningún nodo.
1. Niveles de la torre: y = 3550 -> 3700 e y = 4100 -> 4400. Los paños de la torre
   pasan de 550 a 700 mm, igual que el paño superior del canasto (2300 -> 3000):
   las diagonales de las caras laterales (680) pasan a ser del mismo tipo que las
   del canasto (806) y las medias diagonales en V (823) del mismo tipo que la V del
   canasto (930).
2. Arriostramiento horizontal de la torre en rombo: en los planos y = 3700 e
   y = 4400, las dos medias diagonales que iban de la cara z = -350 al punto medio
   de la cara z = -1150 pasan a ir desde el nodo lateral (x = ±612,5; z = -750) a
   los puntos medios de las dos caras (4 barras por plano en lugar de 2).
"""
import re
import sys
import uuid

V7, V8 = sys.argv[1], sys.argv[2]
t = open(V7, encoding="latin-1").read()
NIVEL = {3550.0: 3700.0, 4100.0: 4400.0}


def rango(nombre):
    i = t.index("\n[" + nombre + "]") + 1
    j = t.index("\n", i) + 1
    return i, j, t.index("\n[", j)


def lineas(nombre):
    _, j, k = rango(nombre)
    return [l for l in t[j:k].split("\n") if l.strip()]


def fmt_nodo(lab, p, resto):
    return f'"{lab:<32}"' + "".join(f"{c:21.12e}" for c in p) + "   " + " ".join(resto)


nodos = lineas("NODES")
xyz = []
for k, l in enumerate(nodos):
    lab = re.match(r'"(\S+)', l)[1]
    v = l.split('"')[2].split()
    p = [round(float(c), 1) for c in v[:3]]
    if p[1] in NIVEL and abs(p[0]) <= 612.5 and -1150 <= p[2] <= -350:
        p[1] = NIVEL[p[1]]
        nodos[k] = fmt_nodo(lab, p, v[3:])
    xyz.append(tuple(p))
idx = {p: i + 1 for i, p in enumerate(xyz)}


def nodo(p):
    p = tuple(float(c) for c in p)
    if p not in idx:
        base = nodos[idx[(0.0, 2300.0, -1150.0)] - 1].split('"')[2].split()[3:]
        lab = f"N{max(int(re.match(r'\"N(\d+)', l)[1]) for l in nodos) + 1}"
        nodos.append(fmt_nodo(lab, p, base))
        xyz.append(p)
        idx[p] = len(nodos)
    return idx[p]


BLOQUES = [".MEMBERS_MAIN_DATA", ".MEMBERS_DESIGN_PARAMETERS", ".MEMBERS_BRB_DATA",
           ".MEMBERS_SUPPLEMENTARY_DATA", ".MEMBERS_DETAILING_DATA",
           ".MEMBERS_DESIGN_CALCMODE_PARAMETERS"]
B = {n: lineas(n) for n in BLOQUES}
etiq = [re.match(r'"(\S+)', l)[1] for l in B[".MEMBERS_MAIN_DATA"]]
nmax = max(int(e[1:]) for e in etiq)


def con_nodos(linea, i, j):
    q = re.findall(r'"[^"]*"', linea)
    cab, cola = linea.split(q[2], 1)
    v = cola.split(" ")
    v[1], v[2] = str(i), str(j)
    return cab + q[2] + " ".join(v)


# rombos: barra de V7 -> (lado x, nivel y nuevo)
ROMBO = {"M180": (-1, 3700), "M200": (1, 3700), "M177": (-1, 4400), "M201": (1, 4400)}
for lab, (s, y) in ROMBO.items():
    k = etiq.index(lab)
    lado = nodo((s * 612.5, y, -750))
    B[".MEMBERS_MAIN_DATA"][k] = con_nodos(B[".MEMBERS_MAIN_DATA"][k], lado, nodo((0, y, -350)))
    nmax += 1
    for n in BLOQUES:
        l = B[n][k]
        if n == ".MEMBERS_MAIN_DATA":
            l = con_nodos(l, lado, nodo((0, y, -1150)))
        if n == ".MEMBERS_SUPPLEMENTARY_DATA":
            l = re.sub(r'"[0-9a-f]{8}-[0-9a-f-]{27}"', f'"{uuid.uuid4()}"', l)
        if l.startswith('"'):
            l = f'"{"M" + str(nmax):<32}"' + l.split('"', 2)[2]
        B[n].append(l)

nuevos = {"NODES": nodos, **B}
for nombre in sorted(nuevos, key=lambda n: -rango(n)[0]):
    i, j, k = rango(nombre)
    cab = re.sub(r"<\d+>", f"<{len(nuevos[nombre])}>", t[i:j])
    t = t[:i] + cab + "\n".join(nuevos[nombre]) + "\n" + t[k + 1:]

open(V8, "w", encoding="latin-1", newline="\r\n").write(t)  # RISA guarda en CRLF
print("nodos", len(nodos), "barras", len(B[".MEMBERS_MAIN_DATA"]))
