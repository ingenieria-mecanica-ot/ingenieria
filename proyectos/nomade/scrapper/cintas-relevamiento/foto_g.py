"""Foto de las carpetas de G: que no se pueden tocar (ruta, tamaño, fecha) y sha1 de las cintas originales; también compara dos fotos. Solo lectura.

python foto_g.py <salida.json>            saca la foto
python foto_g.py <antes.json> <ahora.json>   compara
"""
import hashlib
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
P = r"G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo"
CINTAS = {"movil": rf"{P}\Planos Sur Técnica\ST + FLB\CT Movil FLB V2", "colectora": rf"{P}\10.00-Planta de Acopio\Sur Técnica\CT Colectora FLB"}
INTOCABLES = [rf"{P}\10.03-Scrapper\V_Actual", rf"{P}\10.04-Carro Redler\V_Actual", rf"{P}\Planos Sur Técnica", rf"{P}\10.00-Planta de Acopio\Sur Técnica"]


def archivos(raiz: str):
    if not os.path.isdir(raiz):
        sys.exit(f"no se ve {raiz}")
    for q, _, F in os.walk(raiz, onerror=lambda e: sys.exit(f"no se puede leer {e.filename}")):
        yield from (os.path.join(q, f) for f in F if not f.startswith("~$"))


def sha1(ruta: str) -> str:
    h = hashlib.sha1()
    with open(ruta, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = (json.load(open(x, encoding="utf-8")) for x in sys.argv[1:3])
        dif = {k: sorted(r for r in a[k].keys() | b[k].keys() if a[k].get(r) != b[k].get(r)) for k in a}
        for k, v in dif.items():
            print(k, "| archivos", len(a[k]), "| distintos", len(v), v[:5])
        sys.exit(any(dif.values()))
    R = {"estado": {}, "sha1 cintas": {}}
    for raiz in INTOCABLES:
        for f in archivos(raiz):
            s = os.stat(f)
            R["estado"][f] = [s.st_size, round(s.st_mtime)]
    for raiz in CINTAS.values():
        for f in archivos(raiz):
            R["sha1 cintas"][f] = sha1(f)
    json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print({k: len(v) for k, v in R.items()})
