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
    ("10.10.02 Container ventilación", 700, 17850, "10.10.02", 850, 0, None),
    ("10.10.02 Container ventilación", 700, 16600, "Container ventilación", 680, 0, None),
    ("10.07.03 CT Colectora", 20700, -7700, "10.07.03", 1000, 0, None),
    ("10.07.03 CT Colectora", 20700, -9150, "CT Colectora", 1000, 0, None),
    ("10.07.01 CT Puente", 3100, -2450, "10.07.01", 760, 0, None),
    ("10.07.01 CT Puente", 3100, -3750, "CT Puente", 760, 0, None),
    ("10.00.01 Acopio de arena", 11900, 6500, "10.00.01", 1000, 0, None),
    ("10.00.01 Acopio de arena", 11900, 5100, "Acopio", 1000, 0, None),
    ("10.00.01 Acopio de arena", 11900, 3700, "de arena", 1000, 0, None),
    ("Arco 1", 700, 11700, "Arco 1", 900, 0, None),
    ("Arco 2", 11600, 11700, "Arco 2", 900, 0, None),
    ("10.03 Puente", -7300, 800, "10.03 Puente", 1050, 1, None),
    ("10.07.02 CT Móvil", -5600, 8800, "10.07.02", 760, 0, None),
    ("10.07.02 CT Móvil", -5600, 7700, "CT Móvil", 760, 0, ((-5750, 8000), (-6577, 8000))),
    ("10.04 Carro", -5600, 3300, "10.04", 850, 0, None),
    ("10.04 Carro", -5600, 2050, "Carro", 850, 0, ((-4600, 1800), (-4600, -730))),
    ("Vía del puente", -5600, -6900, "Vía del", 850, 0, None),
    ("Vía del puente", -5600, -8200, "puente", 850, 0, ((-4600, -8600), (-4600, -10859))),
]


CUERPOS = {"10.10.01 Container control": (-11739.9, 13496.0, 452.1, 15934.0), "10.10.02 Container ventilación": (-11652.4, -16407.0, 539.6, -13969.0)}
EQUIPOS = "Plano de planta - equipos"


class Plano:
    """Arma en una pieza el croquis que manda, los equipos que viajan con un sistema, las franjas y los nombres. Todo queda acotado a los lados de su rectángulo."""

    def __init__(self, doc, D):
        import plano_planta as pp
        self.doc, self.pp = doc, pp
        self.cajas = dict(pd.CAJA)
        self.nombres, self.estado = pp.dibujar(doc, D)
        self.lados = {n: {l: ("Plano de planta", s) for l, s in R.items()} for n, R in self.nombres.items()}
        self.estados = {}

    def seg(self, n, l):
        cr, s = self.lados[n][l]
        q = como("ISketch", next(f for f in cp.operaciones(self.doc) if f.Name == cr).GetSpecificFeature2())
        return next(x for x in (como("ISketchSegment", z) for z in q.GetSketchSegments()) if x.GetName() == s)

    def abrir(self):
        self.doc.ClearSelection2(True)
        assert self.doc.Extension.SelectByID2(planos_de(self.doc)[1], "PLANE", 0, 0, 0, False, 0, None, 0)
        self.doc.SketchManager.InsertSketch(True)
        return self.pp.herramientas(self.doc)

    def cerrar(self, nombre):
        self.doc.ClearSelection2(True)
        self.estados[nombre] = como("ISketch", self.doc.GetActiveSketch2()).GetConstrainedStatus()
        self.doc.SketchManager.InsertSketch(True)
        f = [x for x in cp.operaciones(self.doc) if x.GetTypeName2() == "ProfileFeature"][-1]
        f.Name = nombre
        return f

    def atar(self, H, n, p, x, y, et):
        """Punto p (x, y del dibujo) a los lados izquierdo e inferior del rectángulo n; sobre el lado, coincidente."""
        _, _, _, rel, cota, _ = H
        x0, _, _, z1 = self.cajas[n]
        for eje, d, l in (("x", x - x0, "izq"), ("y", y + z1, "abajo")):
            if abs(d) < 1:
                rel("sgCOINCIDENT", p, self.seg(n, l))
            else:
                cota(f"{et} {eje}", x, y, p, self.seg(n, l), oculta=True)

    def equipos(self):
        H = P, seg, elegir, rel, cota, rect = self.abrir()
        for n, dueno, caja in [(k, "10.03 Puente", pd.CAJA[k]) for k in pd.AUX] + [(k + " - cuerpo", k, v) for k, v in CUERPOS.items()]:
            x0, z0, x1, z1 = caja
            R = rect(*caja)
            cota(f"{n} - largo X", x0, -z1, R["abajo"], oculta=True)
            cota(f"{n} - largo Z", x0, -z1, R["izq"], oculta=True)
            self.atar(H, dueno, P(R["abajo"]), x0, -z1, n)
            self.lados[n] = {l: (EQUIPOS, s.GetName()) for l, s in R.items()}
        self.cerrar(EQUIPOS)

    def franja(self, nombre, ancho, color):
        e = self.doc.FeatureManager.FeatureExtrusionThin2(True, False, False, 0, 0, ALTO, 0, False, False, False, False, 0, 0, False, False, False, False, False, ancho, 0, 0, 1, 0, False, 0, True, True, 0, 0, False)
        assert e, nombre
        e = como("IFeature", e)
        e.Name = nombre
        pintar(e, color)

    def marcos(self):
        for n in list(self.lados):
            base = n.replace(" - cuerpo", "")
            con_rampas = n in CUERPOS
            S = [self.seg(n, l) for l in ("abajo", "der", "arriba", "izq")]
            H = self.abrir()
            H[2](S)
            assert self.doc.SketchManager.SketchUseEdge3(False, False), n
            for x in como("ISketch", self.doc.GetActiveSketch2()).GetSketchSegments():
                como("ISketchSegment", x).ConstructionGeometry = False
            f = self.cerrar(f"Lados {n}")
            f.Select2(False, 0)
            self.franja(f"Marco {n}" + (" con rampas" if con_rampas else ""), FINO if con_rampas or n in FINOS else GRUESO, COLOR[base])

    def letreros(self):
        doc = self.doc
        for i, (n, x, y, t, alto, vertical, g) in enumerate(N):
            dueno = "10.03 Puente" if n in pd.AUX else n
            H = P, seg, elegir, rel, cota, rect = self.abrir()
            sm = doc.SketchManager
            if vertical:
                sm.AddToDB = True
                u = seg(x, y, x, y + 9000, aux=True)
                sm.AddToDB = False
                rel("sgVERTICAL2D", u)
                cota("largo", x, y, u, oculta=True)
                self.atar(H, dueno, P(u), x, y, "nombre")
                doc.ClearSelection2(True)
                sd = como("ISelectData", como("ISelectionMgr", doc.SelectionManager).CreateSelectData())
                sd.Mark = 1
                assert u.Select4(False, sd)
            sm.AddToDB = True
            tx = como("ISketchText", doc.InsertSketchText(x / 1000, y / 1000, 0, t, 0, 0, 0, 100, 100))
            f = como("ITextFormat", tx.GetTextFormat())
            f.CharHeight, f.TypeFaceName, f.Bold = alto / 1000, LETRA, False
            tx.SetTextFormat(False, f)
            sm.AddToDB = False
            for w in como("ISketch", doc.GetActiveSketch2()).GetSketchPoints2():
                w = como("ISketchPoint", w)
                if w.Status != 3 and abs(w.X - x / 1000) < 1e-6 and abs(w.Y - y / 1000) < 1e-6:
                    if vertical:
                        rel("sgCOINCIDENT", w, P(u))
                    else:
                        self.atar(H, dueno, w, x, y, "nombre")
            f = self.cerrar(f"Texto {i:02d} {t}")
            f.Select2(False, 0)
            e = doc.FeatureManager.FeatureExtrusion3(True, False, False, 0, 0, ALTO, 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, 0, 0, False)
            assert e, t
            e = como("IFeature", e)
            e.Name = f"Nombre {i:02d} {t}"
            pintar(e, COLOR[n])
            if g:
                (xa, ya), (xb, yb) = g
                H = P, seg, elegir, rel, cota, rect = self.abrir()
                sm.AddToDB = True
                u = seg(xa, ya, xb, yb)
                sm.AddToDB = False
                self.atar(H, dueno, P(u), xa, ya, "desde")
                self.atar(H, dueno, P(u, True), xb, yb, "hasta")
                f = self.cerrar(f"Línea {i:02d} {t}")
                f.Select2(False, 0)
                self.franja(f"Guía {i:02d} {t}", FINO, COLOR[n])


def pintar(e, color):
    e.SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*color, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0]), 2, None)
