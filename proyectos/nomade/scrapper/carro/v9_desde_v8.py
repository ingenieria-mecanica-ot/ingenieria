"""Liberaciones de la regulación de altura sobre Redler_V8.r3d (D-CR1).
El redler PIVOTA en el agarre inferior J1 (±612,5; 3000; 750) y se REGULA en el superior J2 (±612,5; 4394,9; 164,6).
Uso: python v9_desde_v8.py Redler_V8.r3d Redler_V9.r3d

Formato (deducido de Arcos_Reticulados_redler_v1.r3d): en MAIN_DATA, tras la sección, el campo v[10] es la
máscara de liberaciones de 12 bits: extremo I bits 0–5 y extremo J bits 6–11, en el orden dx dy dz rx ry rz.
- J1, pivote: M111/M113 (rígidos del redler, extremo I en la esquina del carro) con los tres giros liberados en I
  (56). Dos rótulas sobre el mismo eje X (x = ±612,5) = bisagra del redler alrededor de X.
- J2, UN vínculo regulable por lado (Fede, 17 dic: un solo cilindro o tensor por lado): M131/M132 (de la torre,
  y = 3700, z = -350, al agarre superior), articulado en los dos extremos: giros en I y flexión en J (3128). Su axial
  es la fuerza del cilindro o tensor; si se comprime en alguna combinación, ahí no sirve un tensor.
- Se borran M104/M105 (de la torre, y = 4400, al agarre superior) en los 6 bloques de barras.
Simplificación declarada: el vínculo llega al nudo del agarre superior; en la propuesta el ojo va más abajo en la
placa del fabricante. No se agregan ni se borran nudos; las cargas no cambian.
"""
import re
import sys

V8, SAL = sys.argv[1:3]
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
CAMBIOS = {"M111": (None, 56), "M113": (None, 56),
           "M131": (None, 3128), "M132": (None, 3128)}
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
open(SAL, "w", encoding="latin-1", newline="\r\n").write(borrar(editar(t0, CAMBIOS), BORRAR))  # RISA guarda en CRLF
print(SAL, "liberaciones:", ", ".join(CAMBIOS), "· borradas:", ", ".join(BORRAR))
