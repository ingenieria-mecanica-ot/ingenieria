"""Cambia en 5 ensambles de G: las rutas viejas a C:\\ingenieria\\carro-v8 por las de V_Actual. Recibe la sesión propia, sin documentos, y la lista (archivo relativo, ruta vieja)."""
import os
import shutil

import pase_g
from pase_g import COPIA, G, sha

RESP = r"C:\ingenieria\respaldo-G-20261228-rutas"
VIEJA = "C:\\ingenieria\\carro-v8\\"
GENERAL_HOY = "2411170299b905328948eddad25444a27b3536a4"


def frenos():
    return [m for m in pase_g.impedimentos() if m != "cambió " + pase_g.N or sha(os.path.join(G, pase_g.N)) != GENERAL_HOY]


def pasar(sw, cambios):
    archivos = sorted({a for a, _ in cambios})
    paso = os.path.join(COPIA, "_control", "paso-rutas")
    for a in archivos:
        os.makedirs(os.path.dirname(os.path.join(paso, a)), exist_ok=True)
        shutil.copy2(os.path.join(G, a), os.path.join(paso, a))
    for a, r in cambios:
        n = os.path.join(G, r[len(VIEJA):])
        assert r.startswith(VIEJA) and os.path.exists(n), r
        assert sw.ReplaceReferencedDocument(os.path.join(paso, a), r, n), (a, r)
    mal = frenos()
    if mal:
        print("[NO SE ESCRIBE]", mal[:10])
        return False
    os.makedirs(RESP)
    lineas = []
    for a in archivos:
        b = os.path.join(RESP, a)
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copy2(os.path.join(G, a), b)
        assert sha(b) == sha(os.path.join(G, a))
        lineas.append(f"{sha(b)}  {a}\n")
    open(os.path.join(RESP, "sha1.txt"), "w", encoding="utf-8").writelines(lineas)
    for a in archivos:
        shutil.copyfile(os.path.join(paso, a), os.path.join(G, a))
        assert sha(os.path.join(paso, a)) == sha(os.path.join(G, a))
        print("reemplazado", a, sha(os.path.join(G, a))[:12])
    return True
