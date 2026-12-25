"""Liberaciones de la regulación de altura sobre Redler_V8.r3d (D-CR1).
El redler PIVOTA en el agarre inferior J1 (±612,5; 3000; 750) y se REGULA en el superior J2 (±612,5; 4394,9; 164,6).
Uso: python v9_desde_v8.py Redler_V8.r3d "Redler_V9 - Tensores.r3d" "Redler_V9 - Piston.r3d"

Formato (deducido de Arcos_Reticulados_redler_v1.r3d): en MAIN_DATA, tras la sección, el campo v[10] es la
máscara de liberaciones de 12 bits: extremo I bits 0–5 y extremo J bits 6–11, en el orden dx dy dz rx ry rz.
- J1, pivote: M111/M113 (rígidos del redler, extremo I en la esquina del carro) con los tres giros liberados en I
  (56). Dos rótulas sobre el mismo eje X (x = ±612,5) = bisagra del redler alrededor de X.
Dos archivos (Fede, 17 dic):
- Tensores: los DOS vínculos por lado (M104/M105 y M131/M132, 4 tensores) articulados en los dos extremos (3128).
  Los tensores no toman compresión: revisar el signo del axial en todas las combinaciones. El flag «solo tracción»
  de RISA no se escribe acá (su campo no se pudo identificar con certeza); se puede activar a mano en RISA.
- Pistón: UN vínculo regulable por lado (un cilindro por lado): M131/M132 (de la torre,
  y = 3700, z = -350, al agarre superior), articulado en los dos extremos: giros en I y flexión en J (3128). Su axial
  es la fuerza del cilindro o tensor; si se comprime en alguna combinación, ahí no sirve un tensor.
- Se borran M104/M105 (de la torre, y = 4400, al agarre superior) en los 6 bloques de barras.
Simplificación declarada: el vínculo llega al nudo del agarre superior; en la propuesta el ojo va más abajo en la
placa del fabricante. Secciones (rigidez axial real de los vínculos, Fede 17 dic): barra redonda maciza «BAR Dxx», como el set «Tensor»
(BAR D22) del modelo de arcos de Fede. Tensor ¾″-10 UNC: área resistente de la rosca At = π/4·(d − 0,9743/n)²
= 216 mm² → D16.6. Pistón trabado: vástago Ø38,1 → D38.1. Se agrega un set de secciones laminadas y la forma a
SHAPES_LIST (propiedades en pulgadas, como las escribe RISA). Material: el mismo acero de los tubos (índice 8).
No se agregan ni se borran nudos; las cargas no cambian.
"""
import re
import sys

V8, TENS, PIST = sys.argv[1:4]
t0 = open(V8, encoding="latin-1").read()


def bloque(t, nombre):
    i = t.index("\n[" + nombre + "]") + 1
    j = t.index("\n", i) + 1
    return j, t.index("\n[", j)


def nudos(t):
    j, k = bloque(t, "NODES")
    out = {}
    for n, l in enumerate([l for l in t[j:k].split("\n") if l.startswith('"')], 1):
        out[tuple(round(float(c), 1) for c in l.split('"')[2].split()[:3])] = n
    return out


def editar(t, cambios):
    """cambios: etiqueta -> (nudo_I nuevo o None, máscara de liberación)."""
    j, k = bloque(t, ".MEMBERS_MAIN_DATA")
    ls = t[j:k].split("\n")
    hechos = set()
    for n, l in enumerate(ls):
        lab = re.match(r'"(\S+)', l)
        if not lab or lab[1] not in cambios:
            continue
        q = re.findall(r'"[^"]*"', l)
        cab, cola = l.split(q[2], 1)
        v = cola.split(" ")  # v[0] = "" (espacio tras la comilla); v[1] nudo I, v[2] nudo J
        nudo_i, mascara = cambios[lab[1]]
        assert v[10] == "0", (lab[1], "ya tenía liberaciones")
        if nudo_i:
            v[1] = str(nudo_i)
        v[10] = str(mascara)
        ls[n] = cab + q[2] + " ".join(v)
        hechos.add(lab[1])
    assert hechos == set(cambios), set(cambios) - hechos
    return t[:j] + "\n".join(ls) + t[k:]


ND = nudos(t0)
ESQ = {ND[(612.5, 3000.0, 750.0)], ND[(-612.5, 3000.0, 750.0)]}
PIVOTE = {"M111": (None, 56), "M113": (None, 56)}
VINC = {"M131": (None, 3128), "M132": (None, 3128)}
CAMBIOS = {**PIVOTE, **VINC}
TENSORES = {**CAMBIOS, "M104": (None, 3128), "M105": (None, 3128)}
BORRAR = ("M104", "M105")
BLOQUES = [".MEMBERS_MAIN_DATA", ".MEMBERS_DESIGN_PARAMETERS", ".MEMBERS_BRB_DATA",
           ".MEMBERS_SUPPLEMENTARY_DATA", ".MEMBERS_DETAILING_DATA", ".MEMBERS_DESIGN_CALCMODE_PARAMETERS"]


def borrar(t, labs):
    j, k = bloque(t, ".MEMBERS_MAIN_DATA")
    et = [re.match(r'"(\S+)', l)[1] for l in t[j:k].split("\n") if l.strip()]
    pos = {et.index(x) for x in labs}
    for n in BLOQUES:  # los 6 bloques van en el mismo orden de barras; CALCMODE no tiene etiqueta
        j, k = bloque(t, n)
        ls = [l for l in t[j:k].split("\n") if l.strip()]
        assert len(ls) == len(et), n
        ls = [l for i, l in enumerate(ls) if i not in pos]
        i = t.index("\n[" + n + "]") + 1
        cab = re.sub(r"<\d+>", f"<{len(ls)}>", t[i:j])
        t = t[:i] + cab + "\n".join(ls) + "\n" + t[k + 1:]
    assert all(f'"{x} ' not in t for x in labs)
    return t

j, k = bloque(t0, ".MEMBERS_MAIN_DATA")
for l in t0[j:k].split("\n"):  # el extremo I de M111/M113 tiene que ser la esquina del carro
    lab = re.match(r'"(M11[13])\s', l)
    if lab:
        q = re.findall(r'"[^"]*"', l)
        assert int(l.split(q[2], 1)[1].split(" ")[1]) in ESQ, lab[1]
import math


def seccion(t, labs, nombre_set, d_mm):
    """Agrega el set (BAR Dd) y la forma, y se lo asigna a las barras labs."""
    forma = f"D{d_mm:g}"
    A = math.pi / 4 * d_mm ** 2
    I = math.pi * d_mm ** 4 / 64
    J = 2 * I
    q = lambda x: f'"{x:<32}"'
    j, k = bloque(t, ".HR_STEEL_SECTION_SETS")
    sets = [l for l in t[j:k].split("\n") if l.strip()]
    idx = len(sets)
    sets.append(f"{q(nombre_set)} {q('BAR')} {q(forma)} 1 1 8 0 0 {A:.6f} {I:.6f} {I:.6f} {J:.6f} -1;")
    i = t.index("\n[.HR_STEEL_SECTION_SETS]") + 1
    t = t[:i] + re.sub(r"<\d+>", f"<{len(sets)}>", t[i:j]) + "\n".join(sets) + "\n" + t[k + 1:]
    j, k = bloque(t, "SHAPES_LIST")
    sh = [l for l in t[j:k].split("\n") if l.strip()]
    di = d_mm / 25.4
    sh.append(f"{q(forma)} 10 9 1 {math.pi/4*di**2:.6f} {di:.6f} 0.000000 0.000000 0.000000 0.000000 "
              f"{math.pi*di**4/64:.6f} {math.pi*di**4/64:.6f} {di**3/6:.6f} {di**3/6:.6f} {math.pi*di**4/32:.6f} "
              + "0.000000 " * 12 + "0.050000;")
    i = t.index("\n[SHAPES_LIST]") + 1
    t = t[:i] + re.sub(r"<\d+>", f"<{len(sh)}>", t[i:j]) + "\n".join(sh) + "\n" + t[k + 1:]
    j, k = bloque(t, ".MEMBERS_MAIN_DATA")
    ls = t[j:k].split("\n")
    hechos = 0
    for n, l in enumerate(ls):
        lab = re.match(r'"(\S+)', l)
        if not lab or lab[1] not in labs:
            continue
        qq = re.findall(r'"[^"]*"', l)
        cola = l.split(qq[2], 1)[1].split(" ")
        cola[5] = str(idx)
        ls[n] = qq[0] + " " + q("BAR") + " " + q(forma) + " ".join(cola)
        hechos += 1
    assert hechos == len(labs)
    return t[:j] + "\n".join(ls) + t[k:]


TEN_SEC = ("Tensor 3/4 G-6313", 16.6)     # At de ¾″-10 UNC = 216 mm²
PIS_SEC = ("Piston vastago 38.1", 38.1)  # cilindro trabado: vástago
open(TENS, "w", encoding="latin-1", newline="\r\n").write(seccion(editar(t0, TENSORES), ("M104", "M105", "M131", "M132"), *TEN_SEC))  # RISA guarda en CRLF
print(TENS, "liberaciones:", ", ".join(TENSORES))
open(PIST, "w", encoding="latin-1", newline="\r\n").write(seccion(borrar(editar(t0, CAMBIOS), BORRAR), ("M131", "M132"), *PIS_SEC))
print(PIST, "liberaciones:", ", ".join(CAMBIOS), "· borradas:", ", ".join(BORRAR))
