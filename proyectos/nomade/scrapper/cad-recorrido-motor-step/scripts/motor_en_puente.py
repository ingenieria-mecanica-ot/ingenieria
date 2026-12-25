"""Motorreductores dentro del puente completo: qué piezas ajenas tocan su caja (vacío = no puede haber choque). Captura del testero HOY y PROPUESTA. No guarda. python motor_en_puente.py <raíz> <respaldo del testero de hoy> <carpeta>"""
import os
import re
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import como, exigir

sys.stdout.reconfigure(encoding="utf-8")
raiz, hoy, sal = sys.argv[1:4]
sw, propio = cp.conectar()
try:
    d, err, _ = sw.OpenDoc6(os.path.join(raiz, "10.03 - Scrapper.SLDASM"), 2, 3, "", 0, 0)
    asm, ens = como("IModelDoc2", d), como("IAssemblyDoc", d)
    exigir(err == 0, "Abre el puente")
    ens.ResolveAllLightWeightComponents(False)
    motores, resto = [], []

    def baja(c, dentro=None):
        m = dentro or (c if re.search(r"Motorreductor puente", c.Name2.split("/")[-1]) else None)
        if m is c:
            motores.append(c)
        hijos = c.GetChildren()
        if hijos:
            for h in hijos:
                baja(como("IComponent2", h), m)
        elif m is None and not c.IsSuppressed():
            resto.append(c)

    for c in ens.GetComponents(True):
        baja(como("IComponent2", c))
    exigir(len(motores) == 4, f"Motorreductores en el puente: {len(motores)}")
    cajas = {}

    def caja(c):                                                                # caja de la pieza medida una vez y llevada a cada copia
        k = c.GetPathName() + "|" + c.ReferencedConfiguration
        if k not in cajas:
            p = como("IPartDoc", c.GetModelDoc2())
            b = p.GetPartBox(True) if p else None
            cajas[k] = None if b is None else np.array([[b[i], b[j], b[l], 1] for i in (0, 3) for j in (1, 4) for l in (2, 5)])
        if cajas[k] is None:
            return None
        t = c.Transform2.ArrayData
        q = cajas[k][:, :3] @ np.array(t[:9]).reshape(3, 3) + np.array(t[9:12])
        return q.min(0), q.max(0)

    R = [(c, caja(c)) for c in resto]
    print("piezas del puente comparadas:", sum(b is not None for _, b in R), "de", len(R))
    for m in motores:
        b = np.array(m.GetBox(False, False)) * 1
        a, z = b[:3], b[3:]
        cerca = [c for c, q in R if q is not None and (q[0] < z - 1e-6).all() and (q[1] > a + 1e-6).all()]
        print(m.Name2, "caja mm", (b * 1000).round().tolist(), "| piezas en su caja:", len(cerca), sorted({c.Name2.split("/")[-1] for c in cerca})[:8])
    sw.CloseAllDocuments(True)
    for nombre, ruta in (("testero-hoy", hoy), ("testero-propuesta", os.path.join(raiz, r"Comerciales\Testera 80t\Testero motorizado 80 t SLS.SLDASM"))):
        d, err, _ = sw.OpenDoc6(ruta, 2, 3, "", 0, 0)
        asm = como("IModelDoc2", d)
        asm.ShowNamedView2("*Isometric", 7)
        asm.ViewZoomtofit2()
        asm.SaveBMP(os.path.join(sal, nombre + ".bmp"), 1600, 900)
        print(nombre, "abre con error", err)
        sw.CloseAllDocuments(True)
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
print("Resumen: fin")
