"""Choques de las dos cintas con todo lo demás, solo entre cuerpos vecinos, y altura de apoyo. Compara varias copias del puente en una sesión. No guarda.

python ucp_choques.py <salida.json> <raíz> [<raíz> ...]
"""
import json
import os
import re
import sys
import time

import numpy as np

import ucp_medir                                              # deja lista la ruta de los módulos comunes
import nudos_step
import ucp_regenerar_util
from ucp_medir import como, cp

T0, LIMITE = time.time(), 240                                 # s por raíz para cortar cuerpos
nudos_step.AJENOS = r"(?!)"                                   # aquí sí entran las cintas


def di(*a) -> None:
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


def cuerpos(c) -> list:
    r = []
    for x in c.GetBodies3(0, None)[0] or ():
        y = como("IBody2", como("IBody2", x).Copy())
        y.ApplyTransform(c.Transform2)
        r.append(y)
    return r


sal, sw, propio = {}, *cp.conectar()
try:
    for raiz in map(os.path.abspath, sys.argv[2:]):
        d, err, av = sw.OpenDoc6(os.path.join(raiz, "10.03 - Scrapper.SLDASM"), 2, 3, "", 0, 0)
        m, ens = como("IModelDoc2", d), como("IAssemblyDoc", d)
        ucp_regenerar_util.resolver(ens)
        malos, total = m.Extension.GetWhatsWrongCount(), len(ens.GetComponents(False))
        fijos = [como("IComponent2", c).Name2 for c in ens.GetComponents(True) if como("IComponent2", c).IsFixed()]
        ajenos = sorted({q for q in (como("IModelDoc2", x).GetPathName() for x in sw.GetDocuments()) if q.lower().startswith("c:\\ingenieria") and not q.lower().startswith(raiz.lower())})
        di("error", err, "aviso", av, "malos", malos, "| componentes", total, "| fijos en el maestro", fijos, "| cargados de otra copia local", len(ajenos), ajenos[:3])
        for c in (como("IComponent2", c) for c in ens.GetComponents(True)):
            c.Visible = 1                                     # el estado de vista guardado no esconde piezas del control
        P = nudos_step.hojas(ens)
        de = lambda p: next((i for i, q in enumerate((r"CT MOVIL|10\.07 ", r"FLB - REV K|10\.08 ")) if re.match(q, p[0])), 2)      # 0 Móvil, 1 Colectora, 2 puente
        A, B = [p for p in P if de(p) < 2], [p for p in P if de(p)]
        lo, hi = np.array([p[3] for p in B]), np.array([p[4] for p in B])
        pares = [(a, B[j]) for a in A for j in np.flatnonzero(((lo < a[4] - 0.05) & (hi > a[3] + 0.05)).all(1)) if de(B[j]) > de(a)]
        di(raiz, "| piezas", len(P), "| de cintas", len(A), "| pares vecinos", len(pares))
        r, t, hechos = [], time.time(), 0
        for a, b in pares:
            if time.time() - t > LIMITE:
                break
            hechos += 1
            v = 0.0
            for x in cuerpos(a[1]):
                for y in cuerpos(b[1]):
                    q = como("IBody2", x.Copy()).Operations2(15901, como("IBody2", y.Copy()))
                    v += sum(como("IBody2", z).GetMassProperties(1.0)[3] * 1e9 for z in ((q[0] if isinstance(q, tuple) else q) or ()))
            if v > 1:
                r.append((a[0], b[0], round(v, 1)))
        apoyo = sorted({round(float(p[4][1]), 2) for p in B if re.search("Apoyos cinta.*Apoyo Horizontal-1$", p[0])})
        calce = sorted({round(float(p[4][1]), 2) for p in B if re.search("Apoyos cinta.*Apoyo Horizontal-2$", p[0])})
        cerca = sorted({round(float(a[3][1]), 2) for a, b in pares if "Apoyos cinta" in b[0] and not de(a)})
        sal[raiz] = {"pares": len(pares), "hechos": hechos, "choques": r, "malos": malos, "componentes": total, "asientos": apoyo, "calces": calce, "base cinta": cerca[:8]}
        di("cortados", hechos, "| choques", len(r), "| volumen", round(sum(x[2] for x in r), 1), "| cara de arriba de los asientos", apoyo, "de los calces", calce, "| base de las piezas de la cinta sobre los apoyos", cerca[:8])
        for x in sorted(r, key=lambda x: -x[2])[:12]:
            di("   ", x[2], "mm³", x[0][-60:], "×", x[1][-70:])
        json.dump(sal, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        sw.CloseAllDocuments(True)
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
    di("fin")
