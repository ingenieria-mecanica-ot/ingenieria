"""Genera Redler_V7.r3d a partir de Redler_V6.r3d (carro del redler, RISA-3D).

Uso: python v7_desde_v6.py Redler_V6.r3d Redler_V7.r3d

Cambios (todos fuera de los nodos cargados, que no se tocan):
1. Simetría respecto del plano x = 0: las 7 diagonales sueltas que cruzan de un
   lado al otro (M98, M99, M141, M164, M167, M177, M180) pasan a ser diagonales
   en V: cada una se convierte en dos medias diagonales iguales que bajan desde
   las dos esquinas al punto medio (x = 0) del travesaño. Se agregan 5 nodos en
   x = 0 sobre travesaños existentes (RISA los une solo: barras físicas) y se
   reutiliza N95. Se agregan 7 barras, copia de la original con otro nodo.
2. Cargas de inercia del contrapeso (nodo N39): en V5/V6 quedaron calculadas
   para 27,5 kN (V4) aunque el peso pasó a 35 kN. Se multiplican por 35/27,5,
   la misma relación que usan las del redler (45 kN).
No se borra ningún nodo (los índices de las cargas quedan igual).
"""
import re
import sys
import uuid

V6, V7 = sys.argv[1], sys.argv[2]
t = open(V6, encoding="latin-1").read()


def rango(nombre):
    i = t.index("\n[" + nombre + "]") + 1
    j = t.index("\n", i) + 1
    k = t.index("\n[", j)
    return i, j, k  # inicio del encabezado, inicio de datos, fin de datos


def lineas(nombre):
    _, j, k = rango(nombre)
    return t[j:k].split("\n")


nodos = [l for l in lineas("NODES") if l.startswith('"')]
xyz = [tuple(round(float(v), 1) for v in l.split('"')[2].split()[:3]) for l in nodos]
idx = {p: i + 1 for i, p in enumerate(xyz)}  # índices 1-based de RISA


def nodo(p):
    if p in idx:
        return idx[p]
    base = nodos[idx[(0.0, 2300.0, -1150.0)] - 1]  # N95, nodo suelto sobre barra
    lab = f"N{max(int(re.match(r'\"N(\d+)', l)[1]) for l in nodos) + 1}"
    resto = base.split('"')[2].split()[3:]
    nodos.append(f'"{lab:<32}"' + "".join(f"{c:21.12e}" for c in p) + "   " + " ".join(resto))
    xyz.append(p)
    idx[p] = len(nodos)
    return idx[p]


a = 612.5
# barra original -> (extremo izquierdo, extremo derecho, punto medio común)
V = {
    "M98": ((-a, 3550, -350), (a, 3550, -350), (0, 3000, -350)),
    "M99": ((-a, 4100, -350), (a, 4100, -350), (0, 3550, -350)),
    "M141": ((-a, 3000, -1150), (a, 3000, -1150), (0, 2300, -1150)),
    "M167": ((-a, 3550, -1150), (a, 3550, -1150), (0, 3000, -1150)),
    "M164": ((-a, 4100, -1150), (a, 4100, -1150), (0, 3550, -1150)),
    "M180": ((-a, 3550, -350), (a, 3550, -350), (0, 3550, -1150)),
    "M177": ((-a, 4100, -350), (a, 4100, -350), (0, 4100, -1150)),
}
V = {k: tuple(tuple(float(c) for c in p) for p in v) for k, v in V.items()}

BLOQUES = [".MEMBERS_MAIN_DATA", ".MEMBERS_DESIGN_PARAMETERS", ".MEMBERS_BRB_DATA",
           ".MEMBERS_SUPPLEMENTARY_DATA", ".MEMBERS_DETAILING_DATA",
           ".MEMBERS_DESIGN_CALCMODE_PARAMETERS"]
B = {n: [l for l in lineas(n) if l.strip()] for n in BLOQUES}
etiq = [re.match(r'"(\S+)', l)[1] for l in B[".MEMBERS_MAIN_DATA"]]
nmax = max(int(e[1:]) for e in etiq)


def con_nodos(linea, i, j):
    q = re.findall(r'"[^"]*"', linea)
    cab, cola = linea.split(q[2], 1)
    v = cola.split(" ")
    v[1], v[2] = str(i), str(j)  # v[0] es el espacio tras la comilla
    return cab + q[2] + " ".join(v)


for lab, (izq, der, med) in V.items():
    k = etiq.index(lab)
    m = nodo(med)
    B[".MEMBERS_MAIN_DATA"][k] = con_nodos(B[".MEMBERS_MAIN_DATA"][k], nodo(izq), m)
    nmax += 1
    nuevo = f"M{nmax}"
    for n in BLOQUES:
        l = B[n][k]
        if n == ".MEMBERS_MAIN_DATA":
            l = con_nodos(l, nodo(der), m)
        if n == ".MEMBERS_SUPPLEMENTARY_DATA":
            l = re.sub(r'"[0-9a-f]{8}-[0-9a-f-]{27}"', f'"{uuid.uuid4()}"', l)
        if l.startswith('"'):
            l = f'"{nuevo:<32}"' + l.split('"', 2)[2]
        B[n].append(l)

# cargas de inercia del contrapeso: 27,5 kN -> 35 kN
cargas = lineas("NODE_LOADS")
n39 = idx[(0.0, 1850.0, -1500.0)]
for i, l in enumerate(cargas):
    v = l.split(" ")
    if l.strip() and int(v[0]) == n39 and v[1] != "89":
        v[2] = f"{float(v[2]) * 35 / 27.5:.6f}"
        cargas[i] = " ".join(v)

# reescritura de los bloques (de atrás hacia adelante para no correr índices)
nuevos = {"NODES": nodos, "NODE_LOADS": [l for l in cargas if l.strip()], **B}
for nombre in sorted(nuevos, key=lambda n: -rango(n)[0]):
    i, j, k = rango(nombre)
    cab = re.sub(r"<\d+>", f"<{len(nuevos[nombre])}>", t[i:j])
    t = t[:i] + cab + "\n".join(nuevos[nombre]) + "\n" + t[k + 1:]

open(V7, "w", encoding="latin-1", newline="\r\n").write(t)  # RISA guarda en CRLF
print("nodos", len(nodos), "barras", len(B[".MEMBERS_MAIN_DATA"]))
