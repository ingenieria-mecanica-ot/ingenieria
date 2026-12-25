"""Pieza y configuración que tiene guardadas cada ensamble, leídas del archivo sin abrir SolidWorks. python leer_conjunto.py <archivo.SLDASM>..."""
import os
import re
import struct
import sys
import zlib

sys.stdout.reconfigure(encoding="utf-8")


def bloques(archivo: str):
    """Bloques comprimidos del archivo de SolidWorks: nombre (con los medios bytes invertidos) y contenido."""
    b = open(archivo, "rb").read()
    for m in re.finditer(b"\x14\x00\x06\x00\x08\x00", b):
        p = m.start()
        n = struct.unpack_from("<I", b, p + 22)[0]
        nombre = bytes(((x << 4) & 255) | (x >> 4) for x in b[p + 26:p + 26 + n]).decode("latin1")
        try:
            yield nombre, zlib.decompressobj(-15).decompress(b[p + 26 + n:])
        except zlib.error:
            pass


for archivo in sys.argv[1:]:
    print("==", os.path.basename(archivo))
    arbol = next((d.decode("utf-8") for n, d in bloques(archivo) if "COMPINSTANCETREE" in n), None)
    if arbol is None:
        print("   sin árbol de componentes legible")
        continue
    rutas = dict(re.findall(r'<swFile id="(\d+)"[^>]*swPath="([^"]*)"', arbol))
    for m in re.findall(r"<swModel [^>]*", arbol):
        ruta = rutas.get(re.search(r'swFileRef="([^"]*)"', m)[1], "")
        print("  ", re.search(r'swConfigurationName="([^"]*)"', m)[1], "|", ruta, "|", "existe" if os.path.exists(ruta) else "FALTA")
