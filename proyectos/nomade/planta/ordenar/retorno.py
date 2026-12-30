"""Vista «Retorno oculto» de la 10.07: repite las piezas ocultas de la cinta de hoy y deja todo visible en la principal.

python retorno.py <10.07 - CT Móvil.SLDASM local> <medidas de la 10.07 .json>
"""
import collections
import json
import os
import sys

import numpy as np

from armador import como, cp, di, exigir, matriz
from ucp_regenerar_util import resolver

VISTA = "Retorno oculto"


def ocultar_retorno(sw, ruta: str, medidas: str) -> None:
    """La cinta de hoy trae 208 piezas ocultas, algunas por su conjunto; la nueva las guarda en una vista aparte y deja todo visible en la principal."""
    m = como("IModelDoc2", sw.OpenDoc6(ruta, 2, 1, "", 0, 0)[0])
    ens, cfg = como("IAssemblyDoc", m), como("IConfiguration", m.GetActiveConfiguration())
    exigir(not resolver(ens), "livianos")
    principal = next(v for v in cfg.GetDisplayStates() if v != VISTA)
    if VISTA not in cfg.GetDisplayStates():
        exigir(cfg.CreateDisplayState(VISTA), "vista nueva")
    exigir(cfg.ApplyDisplayState(VISTA), "vista")
    faltan = collections.defaultdict(list)
    for r, t, visible, _ in json.load(open(medidas, encoding="utf-8"))[1]:
        if not visible:
            faltan[os.path.basename(r).lower()].append(np.array(t))
    total, n, cambios = sum(map(len, faltan.values())), 0, 0
    todas = [como("IComponent2", x) for x in ens.GetComponents(False)]
    for c in todas:
        L = faltan.get(os.path.basename(c.GetPathName()).lower())
        if L:
            t = matriz(como("IMathTransform", c.Transform2).ArrayData)
            i = next((i for i, u in enumerate(L) if np.abs(u - t).max() < 0.01), None)
            if i is not None:
                L.pop(i)
                n += 1
                if c.Visible:
                    c.Visible = 0
                    cambios += 1
    exigir(n == total == sum(c.IsHidden(False) for c in todas), f"ocultas {n} de {total}")
    cfg.ApplyDisplayState(principal)
    di("vista", VISTA, "| ocultas", n, "| en la principal", sum(c.IsHidden(False) for c in todas), "| guardado", m.Save3(1, 0, 0) if cambios else "sin cambios")
    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    RUTA, MED = (os.path.abspath(a) for a in sys.argv[1:3])
    assert RUTA.lower().startswith("c:\\ingenieria\\"), "solo copia local"
    sw, propio = cp.conectar()
    try:
        ocultar_retorno(sw, RUTA, MED)
    finally:
        sw.CloseAllDocuments(True)
        if propio:
            sw.ExitApp()
