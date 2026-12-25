"""Muda las dos cintas a otra carpeta local y comprueba que abren sus propios archivos aunque los originales sigan existiendo. No toca los originales: los aparta y los devuelve.

python mudanza.py <carpeta con 10.07, 10.08 y Comerciales> <carpeta destino, que no exista>
"""
import glob
import os
import shutil
import sys

import numpy as np

from armador import como, cp, di, exigir, matriz
from ucp_regenerar_util import resolver

sys.stdout.reconfigure(encoding="utf-8")
RAICES = ["10.07 - CT Móvil\\10.07 - CT Móvil.SLDASM", "10.08 - CT Colectora\\10.08 - CT Colectora.SLDASM"]


def abrir(sw, ruta: str) -> tuple:
    d, err, av = sw.OpenDoc6(ruta, 2, 1, "", 0, 0)
    exigir(d and not err, f"{ruta}: error {err}")
    exigir(not resolver(como("IAssemblyDoc", d)), "livianos")
    C = [como("IComponent2", x) for x in como("IAssemblyDoc", d).GetComponents(False)]
    return como("IModelDoc2", d), C


def lugares(C) -> dict:
    return {c.Name2: matriz(como("IMathTransform", c.Transform2).ArrayData) for c in C}


def main() -> int:
    exigir(not os.path.exists(A), "el destino ya existe")
    archivos = [f for f in glob.glob(DE + r"\**\*.SLD*", recursive=True) if not os.path.basename(f).startswith("~$")]
    for f in archivos:
        q = os.path.join(A, os.path.relpath(f, DE))
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copy2(f, q)
    apartada, fallas = DE + "-apartado", 0
    sw, propio = cp.conectar()
    try:
        antes = {}
        for r in RAICES:
            antes[r] = lugares(abrir(sw, os.path.join(DE, r))[1])
            sw.CloseAllDocuments(True)
        os.rename(DE, apartada)                               # sin los originales, los conjuntos encuentran a sus hijos al lado y guardan esa ruta
        try:
            conjuntos = sorted((f for f in glob.glob(A + r"\**\*.SLDASM", recursive=True)), key=lambda f: f.endswith(tuple(RAICES)))
            for f in conjuntos:
                m, C = abrir(sw, f)
                exigir(all(c.GetPathName().lower().startswith(A.lower()) for c in C), f"{f}: abre algo de otra carpeta")
                m.ForceRebuild3(False)
                exigir(m.Save3(1, 0, 0)[0], f"guardar {f}")
                sw.CloseAllDocuments(True)
        finally:
            sw.CloseAllDocuments(True)
            os.rename(apartada, DE)
        di("conjuntos guardados en el destino", len(conjuntos))
        for r in RAICES:
            m, C = abrir(sw, os.path.join(A, r))
            hoy = lugares(C)
            ajenos = sorted({c.GetPathName() for c in C if not c.GetPathName().lower().startswith(A.lower())})
            dif = max(np.abs(hoy[k] - antes[r][k]).max() for k in hoy) if set(hoy) == set(antes[r]) else float("inf")
            for ok, t in ((not ajenos, f"{r}: con los originales presentes abre solo lo suyo {ajenos[:2]}"), (dif < 1e-3, f"{len(hoy)} componentes, mayor corrimiento {dif:.6f} mm"), (m.Extension.GetWhatsWrongCount() == 0, "0 avisos")):
                di("OK   " if ok else "FALLA", t)
                fallas += not ok
            sw.CloseAllDocuments(True)
    finally:
        sw.CloseAllDocuments(True)
        if propio:
            sw.ExitApp()
    di("Resumen", "OK" if not fallas else f"{fallas} fallas", "| archivos", len(archivos))
    return fallas


if __name__ == "__main__":
    DE, A = (os.path.abspath(a) for a in sys.argv[1:3])
    assert all(x.lower().startswith("c:\\ingenieria\\") for x in (DE, A)), "solo copia local"
    sys.exit(main())
