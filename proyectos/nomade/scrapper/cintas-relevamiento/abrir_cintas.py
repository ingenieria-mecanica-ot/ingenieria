"""Abre las dos cintas en solo lectura desde una carpeta: errores, avisos, fijos, rutas de otra carpeta y posición contra una lectura anterior. No guarda.

python abrir_cintas.py <carpeta V_Actual> <salida.json> [lectura anterior.json | -] [carpeta para capturas]
"""
import json
import os
import sys

import numpy as np

from armador import como, cp, di, exigir, matriz
from mudanza import RAICES
from ucp_regenerar_util import resolver

RAIZ, SAL = (os.path.abspath(a) for a in sys.argv[1:3])
REF = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 and sys.argv[3] != "-" else None
CAPTURAS = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else ""
ESPERADAS = dict(zip(RAICES, (4115, 6179)))
sw, propio = cp.conectar()
R, fallas = {}, 0
try:
    for r in RAICES:
        d, err, av = sw.OpenDoc6(os.path.join(RAIZ, r), 2, 3, "", 0, 0)
        exigir(d, f"no abre {r} ({err})")
        m, a = como("IModelDoc2", d), como("IAssemblyDoc", d)
        livianos = resolver(a)
        C = [como("IComponent2", x) for x in a.GetComponents(False)]
        R[r] = {c.Name2: [os.path.relpath(c.GetPathName(), RAIZ), matriz(como("IMathTransform", c.Transform2).ArrayData).tolist()] for c in C}
        docs = {c.GetPathName().lower(): como("IModelDoc2", c.GetModelDoc2()) for c in C}
        malos = m.Extension.GetWhatsWrongCount() + sum(q.Extension.GetWhatsWrongCount() for q in docs.values())
        ajenos = sorted({x for x in [*docs, *(como("IModelDoc2", q).GetPathName().lower() for q in sw.GetDocuments())] if x and not x.startswith(RAIZ.lower() + "\\")})
        piezas = sum(c.GetPathName().lower().endswith("prt") for c in C)
        fijos = sum(bool(c.IsFixed()) for c in (como("IComponent2", x) for x in a.GetComponents(True)))
        pruebas = [(err == 0, f"{r}: error {err}, aviso {av} (2 = solo lectura, 32 = pide regenerar)"), (m.IsOpenedReadOnly(), "abierta en solo lectura"), (not livianos, f"livianos {livianos}"), (malos == 0, f"errores y avisos {malos} en {len(docs) + 1} archivos"),
                   (piezas == ESPERADAS[r], f"piezas {piezas} de {ESPERADAS[r]}"), (not fijos, f"fijos en el primer nivel {fijos}"), (not ajenos, f"cargados de otra carpeta {len(ajenos)} {ajenos[:2]}")]
        if REF:
            iguales = {k: v[0] for k, v in R[r].items()} == {k: v[0] for k, v in REF[r].items()}
            dif = max(np.abs(np.array(v[1]) - REF[r][k][1]).max() for k, v in R[r].items()) if iguales else float("inf")
            pruebas.append((dif < 1e-3, f"{len(R[r])} componentes, mayor corrimiento contra la lectura anterior {dif:.6f} mm"))
        if CAPTURAS:
            m.ShowNamedView2("*Isometric", 7)
            m.ViewZoomtofit2()
            f = os.path.join(CAPTURAS, os.path.basename(r)[:-7] + ".bmp")
            pruebas.append((m.SaveBMP(f, 3200, 1800), f"captura {os.path.basename(f)}"))
        for ok, t in pruebas:
            di("OK   " if ok else "FALLA", t)
            fallas += not ok
        sw.CloseAllDocuments(True)
    json.dump(R, open(SAL, "w", encoding="utf-8"), ensure_ascii=False)
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
di("Resumen", "OK" if not fallas else f"{fallas} fallas")
sys.exit(bool(fallas))
