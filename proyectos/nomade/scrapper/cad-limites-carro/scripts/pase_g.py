"""Pasa el general corregido a G:. Recibe la sesión propia, sin documentos abiertos. Se detiene sin escribir si alguien tiene abierto el carro o si algo cambió en G: desde la copia."""
import csv
import hashlib
import os
import shutil

G = r"G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.04-Carro Redler\V_Actual"
COPIA = r"C:\ingenieria\carro-limites-20261228"
RESP = r"C:\ingenieria\respaldo-G-20261228"
N = "10.04 - Carro Redler.SLDASM"


def sha(p):
    return hashlib.sha1(open(p, "rb").read()).hexdigest()


def impedimentos():
    base = {r["archivo"]: r["sha1"] for r in csv.DictReader(open(COPIA + r"\_control\base-g.csv", encoding="utf-8-sig"), delimiter=";")}
    hoy, mal = set(), []
    for d, _, fs in os.walk(G):
        for x in fs:
            r = os.path.relpath(os.path.join(d, x), G)
            if x.startswith("~$"):
                mal.append("abierto " + r)
            else:
                hoy.add(r)
    mal += ["falta o es nuevo " + r for r in hoy ^ set(base)]
    mal += ["cambió " + r for r in hoy & set(base) if sha(os.path.join(G, r)) != base[r]]
    with open(os.path.join(G, N), "r+b"):
        pass
    return mal


def pasar(sw):
    paso = os.path.join(COPIA, "_control", "paso", N)
    os.makedirs(os.path.dirname(paso), exist_ok=True)
    shutil.copy2(os.path.join(COPIA, "V_Actual", N), paso)
    dep = lambda: sorted({x for x in (sw.GetDocumentDependencies2(paso, False, False, False) or ())[1::2]})
    raiz = os.path.join(COPIA, "V_Actual")
    for r in dep():
        if r.lower().startswith(raiz.lower()):
            n = G + r[len(raiz):]
            assert os.path.exists(n) and sw.ReplaceReferencedDocument(paso, r, n), r
    assert all(r.startswith(G) for r in dep()), dep()
    mal = impedimentos()
    if mal:
        print("[NO SE ESCRIBE]", mal[:10], len(mal))
        return False
    os.makedirs(RESP)
    shutil.copy2(os.path.join(G, N), os.path.join(RESP, N))
    s = sha(os.path.join(RESP, N))
    assert s == sha(os.path.join(G, N))
    open(os.path.join(RESP, "sha1.txt"), "w", encoding="utf-8").write(f"{s}  {N}\n")
    shutil.copyfile(paso, os.path.join(G, N))
    assert sha(paso) == sha(os.path.join(G, N))
    print("respaldo", s, "| nuevo en G:", sha(paso), "| referencias", len(dep()))
    return True
