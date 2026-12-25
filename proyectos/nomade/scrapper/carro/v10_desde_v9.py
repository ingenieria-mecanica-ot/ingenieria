"""Genera la V10 a partir de la V9 (carro del redler, RISA-3D): arriostramiento en X.

Uso: python v10_desde_v9.py "Redler_V9 - Tensores.r3d" "Redler_V10 - Tensores.r3d"
     (igual para la variante Piston)

Pedido de Fede (17 dic): todos los paños en rombo (diamante), en K o en V pasan a X.
En cada paño rectangular se borran las diagonales viejas y se ponen las dos diagonales
de esquina a esquina, con un nudo nuevo en el cruce (4 medias diagonales de tubo
50x50x4,75, copiadas de M187). Paños:
- caras laterales de la torre (x = ±612,5): y 3000-3700 y 3700-4400, z -350/-1150 (rombos);
- caras laterales sobre el canasto (x = ±612,5): y 2300-3000, z -750/-1150 y -1150/-1850 (K);
- planos horizontales de la torre y = 3700 e y = 4400 (rombos);
- cara trasera z = -1150: y 2300-3000, 3000-3700, 3700-4400 (V);
- cara delantera z = -350: y 3000-3700, 3700-4400 (V).
No se borra ningún nudo ni se toca ninguna carga ni apoyo; los vínculos de la
regulación (M104/M105, M131/M132, M111/M113) quedan como en la V9.
"""
import re
import sys
import uuid

V9, V10 = sys.argv[1], sys.argv[2]
t = open(V9, encoding="latin-1").read()
BLOQUES = [".MEMBERS_MAIN_DATA", ".MEMBERS_DESIGN_PARAMETERS", ".MEMBERS_BRB_DATA",
           ".MEMBERS_SUPPLEMENTARY_DATA", ".MEMBERS_DETAILING_DATA",
           ".MEMBERS_DESIGN_CALCMODE_PARAMETERS"]
BORRAR = ["M185", "M186", "M187", "M188", "M189", "M190", "M191", "M192",  # rombos laterales
          "M165", "M166", "M193", "M194",                                  # K sobre el canasto
          "M177", "M180", "M200", "M201", "M202", "M203", "M204", "M205",  # rombos horizontales
          "M141", "M197", "M167", "M198", "M164", "M199",                  # V cara z = -1150
          "M98", "M195", "M99", "M196"]                                    # V cara z = -350
MOLDE = "M187"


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
xyz = [tuple(round(float(c), 1) for c in l.split('"')[2].split()[:3]) for l in nodos]
idx = {p: i + 1 for i, p in enumerate(xyz)}
base = nodos[idx[(0.0, 2300.0, -1150.0)] - 1].split('"')[2].split()[3:]


def nodo(p):
    p = tuple(float(c) for c in p)
    if p not in idx:
        lab = f"N{max(int(re.match(r'\"N(\d+)', l)[1]) for l in nodos) + 1}"
        nodos.append(fmt_nodo(lab, p, base))
        xyz.append(p)
        idx[p] = len(nodos)
    return idx[p]


def esquina(p):
    assert tuple(float(c) for c in p) in idx, ("falta la esquina", p)
    return idx[tuple(float(c) for c in p)]


B = {n: lineas(n) for n in BLOQUES}
etiq = [re.match(r'"(\S+)', l)[1] for l in B[".MEMBERS_MAIN_DATA"]]
assert all(len(B[n]) == len(etiq) for n in BLOQUES)
# ninguna otra tabla (cargas de barra, etc.) nombra las barras que se borran
for lab in BORRAR:
    assert t.count(f'"{lab} ') == len([n for n in BLOQUES if n != BLOQUES[-1]]), lab
k0 = etiq.index(MOLDE)
molde = {n: B[n][k0] for n in BLOQUES}
q = re.findall(r'"[^"]*"', molde[".MEMBERS_MAIN_DATA"])
assert molde[".MEMBERS_MAIN_DATA"].split(q[2], 1)[1].split(" ")[10] == "0"  # sin liberaciones
pos = {etiq.index(x) for x in BORRAR}
for n in BLOQUES:
    B[n] = [l for i, l in enumerate(B[n]) if i not in pos]
nmax = max(int(e[1:]) for e in etiq)


def barra(i, j):
    global nmax
    nmax += 1
    for n in BLOQUES:
        l = molde[n]
        if n == ".MEMBERS_MAIN_DATA":
            qq = re.findall(r'"[^"]*"', l)
            cab, cola = l.split(qq[2], 1)
            v = cola.split(" ")
            v[1], v[2] = str(i), str(j)
            l = cab + qq[2] + " ".join(v)
        if n == ".MEMBERS_SUPPLEMENTARY_DATA":
            l = re.sub(r'"[0-9a-f]{8}-[0-9a-f-]{27}"', f'"{uuid.uuid4()}"', l)
        if l.startswith('"'):
            l = f'"{"M" + str(nmax):<32}"' + l.split('"', 2)[2]
        B[n].append(l)


def cruz(a, b, c, d):
    """Paño a-b-c-d (en orden de vuelta): diagonales a-c y b-d con nudo en el cruce."""
    m = tuple((x + y) / 2 for x, y in zip(a, c))
    assert m == tuple((x + y) / 2 for x, y in zip(b, d))
    nm = nodo(m)
    for p in (a, b, c, d):
        barra(esquina(p), nm)


for s in (1, -1):
    X = s * 612.5
    for y0, y1 in ((3000, 3700), (3700, 4400)):           # caras laterales de la torre
        cruz((X, y0, -350), (X, y1, -350), (X, y1, -1150), (X, y0, -1150))
    for z0, z1 in ((-750, -1150), (-1150, -1850)):        # caras laterales sobre el canasto
        cruz((X, 2300, z0), (X, 3000, z0), (X, 3000, z1), (X, 2300, z1))
for y in (3700, 4400):                                     # planos horizontales
    cruz((612.5, y, -350), (-612.5, y, -350), (-612.5, y, -1150), (612.5, y, -1150))
for z, bandas in ((-1150, ((2300, 3000), (3000, 3700), (3700, 4400))),
                  (-350, ((3000, 3700), (3700, 4400)))):  # caras trasera y delantera
    for y0, y1 in bandas:
        cruz((612.5, y0, z), (-612.5, y0, z), (-612.5, y1, z), (612.5, y1, z))

nuevos = {"NODES": nodos, **B}
for nombre in sorted(nuevos, key=lambda n: -rango(n)[0]):
    i, j, k = rango(nombre)
    cab = re.sub(r"<\d+>", f"<{len(nuevos[nombre])}>", t[i:j])
    t = t[:i] + cab + "\n".join(nuevos[nombre]) + "\n" + t[k + 1:]

open(V10, "w", encoding="latin-1", newline="\r\n").write(t)  # RISA guarda en CRLF
print("nodos", len(nodos), "barras", len(B[".MEMBERS_MAIN_DATA"]))
