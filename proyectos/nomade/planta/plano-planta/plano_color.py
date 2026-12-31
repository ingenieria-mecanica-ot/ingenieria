"""Plano de planta en una pieza: el croquis «Plano de planta» (cotas) más marcos y nombres planos de color.
Fuera de edición SolidWorks pinta todo croquis con el gris del programa; el color de un cuerpo sí queda guardado en el archivo."""
import pythoncom
from win32com.client import VARIANT
import crear_perfil as cp
from armador import planos_de
from crear_perfil import como
import plano_datos as pd

GRUESO, FINO, ALTO, LETRA = 0.30, 0.10, 0.01, "Segoe UI Semibold"
rgb = lambda c: ((c & 255) / 255, (c >> 8 & 255) / 255, (c >> 16 & 255) / 255)
OSC = (0.15, 0.15, 0.15)
COLOR = {n: rgb(v[1]) for n, v in pd.S.items()} | {"carpa": OSC, "anclajes": (0.45, 0.45, 0.45), "Arco 1": (0.35, 0.35, 0.35), "Arco 2": (0.35, 0.35, 0.35), "10.00.01 Acopio de arena": (0.72, 0.52, 0.10)}
FINOS = {"anclajes", "10.00.01 Acopio de arena", "10.07.02 CT Móvil", "10.04 Carro", "Vía del puente"}
#  sistema, x, y, texto, alto, vertical, punta de la línea de referencia (desde, hasta)
N = [
    ("10.05 Antecámara", -29500, -17000, "10.05", 1000, 0, ((-25400, -17000), (-19985, -17000))),
    ("10.05 Antecámara", -29500, -18250, "Antecámara", 1000, 0, None),
    ("10.09 Chilindrina", -29500, -9000, "10.09", 1000, 0, ((-25400, -9000), (-14126, -9000))),
    ("10.09 Chilindrina", -29500, -10350, "Chilindrina", 1000, 0, None),
    ("10.08 Elevador", -29500, 4200, "10.08", 1000, 0, None),
    ("10.08 Elevador", -29500, 2850, "Elevador", 1000, 0, ((-23700, 3000), (-12534, 0))),
    ("10.02 Torre", -29500, -4700, "10.02", 1000, 0, ((-25400, -4700), (-11688, -3100))),
    ("10.02 Torre", -29500, -6050, "Torre", 1000, 0, None),
    ("10.10.01 Container control", -10300, -20050, "10.10.01 Container control", 1000, 0, None),
    ("10.10.02 Container ventilación", 1000, 17600, "10.10.02", 850, 0, None),
    ("10.10.02 Container ventilación", 1000, 16350, "Container ventilación", 680, 0, None),
    ("10.07.03 CT Colectora", 20700, -7700, "10.07.03", 1000, 0, None),
    ("10.07.03 CT Colectora", 20700, -9150, "CT Colectora", 1000, 0, None),
    ("10.07.01 CT Puente", 3100, -2350, "10.07.01", 950, 0, None),
    ("10.07.01 CT Puente", 3100, -3750, "CT Puente", 950, 0, None),
    ("10.00.01 Acopio de arena", 11900, 6500, "10.00.01", 1000, 0, None),
    ("10.00.01 Acopio de arena", 11900, 5100, "Acopio", 1000, 0, None),
    ("10.00.01 Acopio de arena", 11900, 3700, "de arena", 1000, 0, None),
    ("Arco 1", 900, 13800, "Arco 1", 900, 0, None),
    ("Arco 2", 11600, 13800, "Arco 2", 900, 0, None),
    ("10.03 Puente", -7300, 800, "10.03 Puente", 1050, 1, None),
    ("10.07.02 CT Móvil", -5600, 8800, "10.07.02", 760, 0, None),
    ("10.07.02 CT Móvil", -5600, 7700, "CT Móvil", 760, 0, ((-5750, 8000), (-6577, 8000))),
    ("10.04 Carro", -5600, 3300, "10.04", 850, 0, None),
    ("10.04 Carro", -5600, 2050, "Carro", 850, 0, ((-4600, 1800), (-4600, -730))),
    ("Vía del puente", -5600, -6900, "Vía del", 850, 0, None),
    ("Vía del puente", -5600, -8200, "puente", 850, 0, ((-4600, -8600), (-4600, -10859))),
]


def croquis(doc, dibujo):
    sm = doc.SketchManager
    doc.ClearSelection2(True)
    assert doc.Extension.SelectByID2(planos_de(doc)[1], "PLANE", 0, 0, 0, False, 0, None, 0)
    sm.InsertSketch(True)
    sm.AddToDB = True
    dibujo(sm)
    sm.AddToDB = False
    sm.InsertSketch(True)
    return [f for f in cp.operaciones(doc) if f.GetTypeName2() == "ProfileFeature"][-1]


def pintar(e, color):
    e.SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*color, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0]), 2, None)


def banda(doc, nombre, lineas, ancho, color):
    """Franja plana centrada en las líneas (mm)."""
    f = croquis(doc, lambda sm: [sm.CreateLine(a / 1000, b / 1000, 0, c / 1000, d / 1000, 0) for a, b, c, d in lineas])
    f.Select2(False, 0)
    e = doc.FeatureManager.FeatureExtrusionThin2(True, False, False, 0, 0, ALTO, 0, False, False, False, False, 0, 0, False, False, False, False, False, ancho, 0, 0, 1, 0, False, 0, True, True, 0, 0, False)
    assert e, nombre
    e = como("IFeature", e)
    e.Name = nombre
    pintar(e, color)


def letrero(doc, nombre, x, y, texto, alto, vertical, color):
    def d(sm):
        if vertical:
            g = como("ISketchSegment", sm.CreateLine(x / 1000, y / 1000, 0, x / 1000, y / 1000 + 12, 0))
            g.ConstructionGeometry = True
            sd = como("ISelectData", como("ISelectionMgr", doc.SelectionManager).CreateSelectData())
            sd.Mark = 1
            doc.ClearSelection2(True)
            g.Select4(False, sd)
        t = como("ISketchText", doc.InsertSketchText(x / 1000, y / 1000, 0, texto, 0, 0, 0, 100, 100))
        f = como("ITextFormat", t.GetTextFormat())
        f.CharHeight, f.TypeFaceName, f.Bold = alto / 1000, LETRA, False
        t.SetTextFormat(False, f)
    f = croquis(doc, d)
    f.Select2(False, 0)
    e = doc.FeatureManager.FeatureExtrusion3(True, False, False, 0, 0, ALTO, 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, 0, 0, False)
    assert e, texto
    e = como("IFeature", e)
    e.Name = nombre
    pintar(e, color)


def marcos(doc, cajas):
    for n, (x0, z0, x1, z1) in cajas.items():
        a, b, c, d = x0, -z1, x1, -z0
        w = FINO if n in FINOS or n.endswith("con rampas") else GRUESO
        banda(doc, f"Marco {n}", ((a, b, c, b), (c, b, c, d), (c, d, a, d), (a, d, a, b)), w, COLOR[n.split(" - ")[0]])


def nombres(doc):
    for i, (n, x, y, t, h, v, g) in enumerate(N):
        letrero(doc, f"Nombre {i:02d} {t}", x, y, t, h, v, COLOR[n])
        if g:
            banda(doc, f"Guía {t}", ((*g[0], *g[1]),), FINO, COLOR[n])
