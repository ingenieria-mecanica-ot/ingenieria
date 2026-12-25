# -*- coding: utf-8 -*-
"""Control independiente de una pieza de crear_perfil.py, y cambio de tamaño de un perfil que pasa.

python prueba_crear_perfil.py pieza.SLDPRT barras.csv --cambiar 80=100 --copia otra.SLDPRT

El largo esperado no usa la fórmula de crear_perfil.py: busca por bisección la punta cuya esquina más cercana
queda a la luz del perfil que pasa. Mide los cuerpos reabriendo la pieza, cambia una sola variable en una copia,
la guarda, la reabre y vuelve a medir. En `pruebas/` hay barras para 50x50x3,2, elegidas por la primera de cada
archivo, que es con la que se arma el croquis: a 45°, a 90°, con punta libre y entre perfiles iguales a la barra. La pieza original se abre en solo lectura. Sale con 1 si hay fallas.
"""
import argparse
import csv
import math
import os
import sys

import crear_perfil as cp


def punta(pasa, angulo, lado, luz):
    """Distancia del nudo a la punta del tubo, por bisección."""
    if pasa is None:
        return 0.0
    a = math.radians(angulo)

    def distancia(x):                       # de la testa a la cara del perfil que pasa
        return min(x * math.sin(a) - y * math.cos(a) for y in (-lado / 2, lado / 2)) - pasa / 2
    bajo, alto = 0.0, 1e5
    for _ in range(100):
        medio = (bajo + alto) / 2
        bajo, alto = (medio, alto) if distancia(medio) < luz else (bajo, medio)
    return alto


def leer(ruta):
    def n(x, defecto=None):
        return float(x.replace(",", ".")) if x.strip() else defecto
    with open(ruta, encoding="utf-8-sig") as f:
        filas = [x for x in csv.reader(f, delimiter=";") if x][1:]
    return {f[0]: (n(f[1]), n(f[2]), n(f[3], 90.0), n(f[4]), n(f[5], 90.0)) for f in filas}


def esperado(barras, cambio, lado, luz):
    def tam(x):
        return cambio.get(x, x)
    return {c: (r - punta(tam(pa), aa, lado, luz) - punta(tam(pb), ab, lado, luz), punta(tam(pa), aa, lado, luz))
            for c, (r, pa, aa, pb, ab) in barras.items()}


def medir(doc, configuraciones):
    salida = {}
    for c in configuraciones:
        doc.ShowConfiguration2(c)
        cuerpo = cp.como("IBody2", cp.como("IPartDoc", doc).GetBodies2(0, False)[0])
        z0, z1 = cuerpo.GetExtremePoint(0, 0, -1)[3] * 1000, cuerpo.GetExtremePoint(0, 0, 1)[3] * 1000
        maestro = cp.como("IFeature", cp.como("IPartDoc", doc).FeatureByName("Croquis maestro"))
        definido = cp.como("ISketch", maestro.GetSpecificFeature2()).GetConstrainedStatus() == cp.DEFINIDO
        salida[c] = z1 - z0, z0, definido and doc.Extension.GetWhatsWrongCount() == 0
    return salida


def comparar(titulo, esp, med):
    fallas = 0
    print(f"\n{titulo}\nConfiguración | esperado | medido | inicio esperado | inicio medido | croquis")
    for c, (largo, inicio) in esp.items():
        m = med[c]
        ok = abs(m[0] - largo) < 1e-3 and abs(m[1] - inicio) < 1e-3 and m[2]
        fallas += not ok
        print(f"{'[OK]' if ok else '[ERROR]'} {c} | {largo:.3f} | {m[0]:.3f} | {inicio:.3f} | {m[1]:.3f} | "
              f"{'definido, sin avisos' if m[2] else 'REVISAR'}")
    return fallas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pieza")
    p.add_argument("csv")
    p.add_argument("--cambiar", metavar="LADO=NUEVO", required=True)
    p.add_argument("--copia", required=True)
    p.add_argument("--lado", type=float, default=50.0)
    p.add_argument("--luz", type=float, default=1.0)
    a = p.parse_args()
    pieza, copia = os.path.abspath(a.pieza), os.path.abspath(a.copia)
    if os.path.exists(copia):
        sys.exit(f"[ERROR] Ya existe {copia}: no se sobrescribe.")
    viejo, nuevo = (float(x) for x in a.cambiar.split("="))
    barras = leer(a.csv)
    hoy, despues = (esperado(barras, x, a.lado, a.luz) for x in ({}, {viejo: nuevo}))
    # Control positivo: la comparación tiene que detectar un largo corrido 0,01 mm.
    falso = {c: (v[0] + 0.01, v[1], True) for c, v in hoy.items()}
    assert comparar("Control positivo (tiene que fallar entero)", hoy, falso) == len(hoy)

    sw, propio = cp.conectar()
    doc, fallas = None, 1
    try:
        doc = cp.como("IModelDoc2", sw.OpenDoc6(pieza, 1, 1 | 2, "", 0, 0)[0])
        antes = medir(doc, barras)
        fallas = comparar("Reabierta", hoy, antes)
        doc.Extension.SaveAs3(copia, 0, 1, None, None, 0, 0)
        em, variable = doc.GetEquationMgr(), f'"LadoPasa{viejo:g}"'
        i = next(i for i in range(em.GetCount()) if em.Equation(i).split("=")[0].strip() == variable)
        em.SetEquation(i, f"{variable} = {nuevo:g}mm")
        doc.Extension.ForceRebuildAll()
        doc.Save3(1, 0, 0)
        sw.CloseDoc(doc.GetTitle())
        doc = cp.como("IModelDoc2", sw.OpenDoc6(copia, 1, 1 | 2, "", 0, 0)[0])
        med = medir(doc, barras)
        fallas += comparar(f"{variable} pasa a {nuevo:g} mm; copia guardada y reabierta", despues, med)
        tocadas = {c for c, b in barras.items() if viejo in (b[1], b[3])}
        cambiadas = {c for c in barras if abs(med[c][0] - antes[c][0]) > 1e-6}
        fallas += tocadas != cambiadas
        print(f"Llegan a {viejo:g}: {sorted(tocadas)}\nCambiaron:  {sorted(cambiadas)}")
    finally:
        if doc is not None:
            sw.CloseDoc(doc.GetTitle())
        if propio and sw.GetDocumentCount() == 0:
            sw.ExitApp()
    print(f"\nFallas: {fallas}")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
