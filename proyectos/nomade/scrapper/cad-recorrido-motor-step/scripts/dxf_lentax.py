"""Rompe el enlace 3D Interconnect del motorreductor LENTAX del redler con su DXF: el sólido queda guardado en la pieza. Controla volumen, caras, cuerpos y peso. python dxf_lentax.py <pieza>"""
import os
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
a = os.path.abspath(sys.argv[1])


def medidas(d) -> tuple:
    m = d.Extension.CreateMassProperty()
    kg = m.Mass                                    # antes que el volumen: leer el volumen descarta el peso asignado a mano
    cuerpos = como("IPartDoc", d).GetBodies2(-1, False) or ()
    return len(cuerpos), sum(como("IBody2", b).GetFaceCount() for b in cuerpos), round(m.Volume * 1e9, 3), round(kg, 6)


def abrir():
    return como("IModelDoc2", sw.OpenDoc6(a, 1, 1, "", 0, 0)[0])


sw, propio = cp.conectar()
try:
    d = abrir()
    f = como("IFeature", d.FirstFeature())
    while f and f.GetTypeName2() != "MBimport":
        n = f.GetNextFeature()
        f = como("IFeature", n) if n else None
    antes = medidas(d)
    print("antes", f.Name, antes)
    print("enlace roto", f.BreakLink(True, True), medidas(d))
    if medidas(d) == antes:
        print("guardado", d.Save3(1, 0, 0))
    sw.CloseAllDocuments(True)
    refs = (sw.GetDocumentDependencies2(a, False, False, False) or ())[1::2]
    d = abrir()
    print("Resumen:", "OK" if medidas(d) == antes and not refs else "FALLA", medidas(d), "| avisos", d.Extension.GetWhatsWrongCount(), "|", refs)
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
