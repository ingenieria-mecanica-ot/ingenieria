"""Compara el puente original con el modificado sin abrir SolidWorks: mismos componentes y configuraciones, salvo el carro. python comparar_puente.py <original> <modificado>"""
import collections
import os
import re
import struct
import sys
import zlib

sys.stdout.reconfigure(encoding="utf-8")


def arbol(archivo):
    b = open(archivo, "rb").read()
    for m in re.finditer(b"\x14\x00\x06\x00\x08\x00", b):
        p = m.start()
        n = struct.unpack_from("<I", b, p + 22)[0]
        nombre = bytes(((x << 4) & 255) | (x >> 4) for x in b[p + 26:p + 26 + n]).decode("latin1")
        if "COMPINSTANCETREE" in nombre:
            return zlib.decompressobj(-15).decompress(b[p + 26 + n:]).decode("utf-8")
    raise SystemExit("sin árbol legible: " + archivo)


def leer(archivo):
    t = arbol(archivo)
    rutas = dict(re.findall(r'<swFile id="(\d+)"[^>]*swPath="([^"]*)"', t))
    modelos = collections.Counter()
    for m in re.findall(r"<swModel [^>]*", t):
        modelos[(rutas.get(re.search(r'swFileRef="([^"]*)"', m)[1], ""), re.search(r'swConfigurationName="([^"]*)"', m)[1])] += 1
    instancias = collections.Counter(re.findall(r'<sw(?:Instance|Reference|ComponentInstance)[^>]*?name="([^"]*)"', t, re.I))
    # SolidWorks cambia al guardar las mayúsculas de la Toolbox y el número de la carpeta temporal de las piezas virtuales
    igual = lambda r: re.sub(r"swx\d+", "swx", r.lower())
    return (collections.Counter({(igual(r), c): n for (r, c), n in modelos.items()}),
            collections.Counter({k.lower(): n for k, n in instancias.items()}), {i: igual(r) for i, r in rutas.items()})


a, b = leer(sys.argv[1]), leer(sys.argv[2])
propio = os.path.basename(sys.argv[1]).lower()
quitar = lambda c: collections.Counter({k: v for k, v in c.items() if os.path.basename(k[0]).lower() != propio})
ma, mb = quitar(a[0]), quitar(b[0])
print("modelos", sum(ma.values()), "/", sum(mb.values()), "| instancias", sum(a[1].values()), "/", sum(b[1].values()))
print("solo en el original:", list((ma - mb).items()))
print("solo en el modificado:", list((mb - ma).items()))
print("instancias distintas:", list(((a[1] - b[1]) + (b[1] - a[1])).items())[:10])
fuera = [r for r in set(b[2].values()) - set(a[2].values()) if not r.upper().startswith("G:") and os.path.basename(r).lower() != propio]
print("rutas nuevas fuera de G:", sorted(set(fuera)))
otros = [k for k in ((ma - mb) + (mb - ma)) if "10.04-carro redler" not in k[0]]
print("RESULTADO", "distinto en algo más que el carro" if otros else "solo cambia el carro")
