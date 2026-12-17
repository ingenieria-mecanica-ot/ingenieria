"""Liberaciones de la opción P1 (pivote en J2) sobre Redler_V8.r3d.

Uso: python v8_liberaciones.py Redler_V8.r3d Redler_V8_P1.r3d Redler_V8_P1_montaje.r3d

Código de liberaciones de RISA (campo 10 después de los nudos en MEMBERS_MAIN_DATA):
máscara de 12 bits, extremo I = bits 0-5 y extremo J = bits 6-11, en el orden
dx, dy, dz, rx, ry, rz. Se dedujo de un modelo del Drive con barras ya liberadas
(Arcos_Reticulados_redler_v1.r3d): las barras D22 de solo tracción tienen 3120
(ry y rz liberados en los dos extremos) y las UPN100 articuladas en J tienen 3584.

1. Servicio (P1): pasador en J2 con eje paralelo a X global. En J2 llegan del
   redler M85/M87 (extremo J) y M86/M88 (extremo I, barras a lo largo de X).
   - M85, M87: se liberan los tres giros del extremo J (3584).
   - M86, M88: se libera la torsión (rx) del extremo I (8): como la barra va a lo
     largo de X, su torsión es el giro alrededor del pasador.
   Los giros alrededor de Y y Z los sigue tomando M86/M88. J1 queda abulonado.
2. Montaje (P1): además, J1 queda suelto. Los rígidos M111/M113, que unen el nudo
   del carro (±612,5; 3000; 750) con la silla del redler (±510; 3029; 946), pasan a
   salir del nudo de la torre (±612,5; 3000; −350): son el vínculo L2 (cilindro),
   articulado en los dos extremos y con la torsión liberada en I (3128).
No se agregan ni se borran nudos ni barras; las cargas no cambian.
"""
import re
import sys

V8, SERV, MONT = sys.argv[1:4]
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
J2 = {"M85": (None, 3584), "M87": (None, 3584), "M86": (None, 8), "M88": (None, 8)}
L2 = {"M111": (ND[(612.5, 3000.0, -350.0)], 3128), "M113": (ND[(-612.5, 3000.0, -350.0)], 3128)}

for ruta, cambios in ((SERV, J2), (MONT, {**J2, **L2})):
    open(ruta, "w", encoding="latin-1", newline="\r\n").write(editar(t0, cambios))  # RISA guarda en CRLF
    print(ruta, "barras cambiadas:", ", ".join(cambios))
