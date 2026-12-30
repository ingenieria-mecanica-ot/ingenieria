"""Clip soldable VA 105/36/13 en piezas nativas. Ejes: origen en el centro del frente de la base, sobre el asiento; +X se aleja del ala, +Z hacia arriba.
ACOTADO = lo dice la ficha. ESCALA = medido sobre los vectores de la ficha (1 mm = 0.7375 pt en la hoja 1 y 1.84 pt en el detalle de soldadura), decisión D-UC4."""
import math
import os

import crear_perfil as cp
from crear_perfil import como

SAL = r"C:\ingenieria\clip-va105-20261230\salida"
N = 13.0                                             # ACOTADO: goma 13
BULON = (16.6, -2.8)                                 # ESCALA
# base: 45 x 71 x 20 ACOTADO; chaflán, escalón y colisa ESCALA
BASE = [(0, -3.9), (0, 35.5), (45, 35.5), (45, -35.5), (18.0, -35.5)]
ALTO_BASE, ASIENTO_TAPA = 20.0, 16.7                 # 20 ACOTADO; 16.7 ESCALA
CUNA = [(45, 3.2), (45, 35.5), (23.2, 35.5)]         # esquina que queda a 20 y traba la tapa
COLISA_BASE = ((16.6, -2.8), (26.7, 1.5), 8.6)
# tapa: 74 x 60 x 36 ACOTADO; la nariz baja hasta 2.2 (ESCALA). En la ficha el tramo de 10.1 a 2.2 puede ser más angosto que 60: su ancho no se ve; se toma 60, como el clip de hoy
TAPA_PERFIL = [(42.2, 16.7), (42.2, 27.0), (2.8, 27.0), (-4.6, 35.4), (-6.0, 36.0), (-31.8, 36.0), (-31.8, 27.9), (-28.4, 27.9), (-11.6, 26.5), (-6.9, 21.7), (-6.9, 2.2), (-3.2, 2.2), (-3.2, 16.7)]
TAPA_PLANTA = [(42.2, -20.7), (42.2, 17.9), (31.3, 28.6), (-10.7, 28.6), (-31.8, 26.9), (-31.8, -29.7), (-10.7, -31.4), (31.3, -31.4)]
COLISA_TAPA = ((22.6, -10.8), (12.5, 6.7), 9.3)
GOMA = [(-28.2, -20.0), (-15.3, -20.0), (-15.3, 20.0), (-28.2, 20.0)]     # ESCALA en X; el ancho 40 no está en la ficha: el del clip de hoy
GOMA_Z = 15.2                                        # apoya en el ala de la UPN 140 sobre el calce de 6.35; con 13 entra 0.3 a 1.3 en la tapa
ARANDELA, TUERCA, PUNTA = (30.0, 17.0, 5.1), (24.0, 13.0), 48.0     # 48 ACOTADO; el resto ESCALA y rosca M16


def capsula(a, b, r):
    """Colisa: dos rectas y dos arcos."""
    L = math.dist(a, b)
    n = ((a[1] - b[1]) / L * r, (b[0] - a[0]) / L * r)
    m = lambda p, s: (p[0] + s * n[0], p[1] + s * n[1])
    return m(a, 1), m(b, 1), m(b, -1), m(a, -1)


class Pieza:
    def __init__(self, sw, nombre: str):
        self.sw, self.nombre = sw, nombre
        self.d = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
        self.d.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
        self.pl = [f.Name for f in cp.operaciones(self.d) if f.GetTypeName2() == "RefPlane"][:3]
        self.sm, self.fm = self.d.SketchManager, self.d.FeatureManager

    def croquis(self, plano: int, dibuja, nombre: str):
        """plano 0 frontal (X, Y), 1 superior (X, -Z del croquis)."""
        self.d.ClearSelection2(True)
        assert self.d.Extension.SelectByID2(self.pl[plano], "PLANE", 0, 0, 0, False, 0, None, 0)
        self.sm.InsertSketch(True)
        self.sm.AddToDB = True
        dibuja(self.sm)
        self.sm.AddToDB = False
        self.d.ClearSelection2(True)
        s = como("ISketch", self.d.GetActiveSketch2())
        for relaciones in (True, False):                          # si con relaciones deducidas no cierra, solo cotas
            self.d.ClearSelection2(True)
            assert self.d.Extension.SelectByID2("", "EXTSKETCHPOINT", 0, 0, 0, False, 6, None, 0)      # el origen, referencia de las dos direcciones
            r = self.sm.FullyDefineSketch(True, relaciones, 1023, True, 1, None, 1, None, 1, 1)
            estado = s.GetConstrainedStatus()
            if estado == 3:
                break
        self.sm.InsertSketch(True)
        f = list(cp.operaciones(self.d))[-1]
        f.Name = nombre
        assert estado == 3, f"{self.nombre}: {nombre} sin definir del todo ({estado}, {r})"
        return f

    def poli(self, P, pl=0):
        def g(sm):
            for a, b in zip(P, P[1:] + P[:1]):
                assert sm.CreateLine(a[0] / 1000, a[1] / 1000, 0, b[0] / 1000, b[1] / 1000, 0)
        return g

    def colisa(self, a, b, r):
        def g(sm):
            p, q, s, t = capsula(a, b, r)
            e = lambda v: [v[0] / 1000, v[1] / 1000, 0]
            sm.CreateLine(*e(p), *e(q))
            sm.CreateLine(*e(s), *e(t))
            sm.CreateArc(*e(b), *e(q), *e(s), -1)
            sm.CreateArc(*e(a), *e(t), *e(p), -1)
        return g

    def circulos(self, c, *radios):
        return lambda sm: [sm.CreateCircleByRadius(c[0] / 1000, c[1] / 1000, 0, r / 1000) for r in radios]

    def saliente(self, f, z0: float, z1: float, nombre: str, une: bool = True):
        f.Select2(False, 0)
        x = self.fm.FeatureExtrusion3(True, False, False, 0, 0, (z1 - z0) / 1000, 0, False, False, False, False, 0, 0, False, False, False, False, une, True, True, 3 if z0 else 0, z0 / 1000, False)
        assert x, f"{self.nombre}: {nombre}"
        como("IFeature", x).Name = nombre

    def corte(self, f, z0: float, prof: float, nombre: str, lado: bool = False, ambos: bool = False):
        """Desde z0, prof hacia +Z. lado: saca lo de afuera del contorno. ambos: por todo, a los dos lados del plano."""
        f.Select2(False, 0)
        for hacia in (False, True):                        # todo el material está en +Z: hacia el otro lado no corta nada y devuelve None
            f.Select2(False, 0)
            x = self.fm.FeatureCut4(not ambos, lado, hacia, 1 if ambos else 0, 1 if ambos else 0, prof / 1000, prof / 1000, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 3 if z0 else 0, z0 / 1000, False, False)
            if x:
                break
        assert x, f"{self.nombre}: {nombre}"
        como("IFeature", x).Name = nombre

    def cerrar(self, material: str, rgb):
        import pythoncom
        from win32com.client import VARIANT
        p = como("IPartDoc", self.d)
        p.SetMaterialPropertyName2("", "SOLIDWORKS Materials", material)
        assert p.GetMaterialPropertyName2("", "")[0] == material
        v = list(p.MaterialPropertyValues)
        v[:3] = rgb
        p.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, v)
        self.d.ForceRebuild3(False)
        b = [como("IBody2", x) for x in p.GetBodies2(-1, False)]
        r = [round(v * 1000, 2) for v in b[0].GetBodyBox()], len(b), self.d.Extension.GetWhatsWrongCount(), round(self.d.Extension.CreateMassProperty2().Mass, 4)
        os.makedirs(SAL, exist_ok=True)
        cp.guardar(self.d, os.path.join(SAL, self.nombre + ".SLDPRT"))
        self.sw.CloseAllDocuments(True)
        return r


ACERO, GRIS, NEGRO = "Plain Carbon Steel", (0.651, 0.62, 0.588), (0.12, 0.12, 0.12)


def base(sw):
    p = Pieza(sw, "Clip VA 105 - Base soldable")
    p.saliente(p.croquis(0, p.poli(BASE), "Contorno 45x71"), 0, ASIENTO_TAPA, "Base hasta el asiento de la tapa")
    p.saliente(p.croquis(0, p.poli(CUNA), "Cuña de traba"), 0, ALTO_BASE, "Esquina a 20")
    p.corte(p.croquis(0, p.colisa(*COLISA_BASE), "Colisa del bulón"), 0, 30, "Colisa", ambos=True)
    return p.cerrar(ACERO, GRIS)


def tapa(sw):
    p = Pieza(sw, "Clip VA 105 - Tapa")
    f = p.croquis(1, p.poli([(x, -z) for x, z in TAPA_PERFIL]), "Perfil 74x36")
    f.Select2(False, 0)
    x = p.fm.FeatureExtrusion3(True, False, False, 6, 0, 0.08, 0, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False)
    assert x
    como("IFeature", x).Name = "Tapa, ancho sin recortar"
    p.corte(p.croquis(0, p.poli(TAPA_PLANTA), "Planta 74x60"), 0, 60, "Recorte en planta", lado=True, ambos=True)
    p.corte(p.croquis(0, p.poli([(46, 1.72), (46, 40), (20.16, 40)]), "Calce de la cuña"), 0, ALTO_BASE, "Calce de la cuña")
    p.corte(p.croquis(0, p.colisa(*COLISA_TAPA), "Colisa del bulón"), 0, 60, "Colisa", ambos=True)
    p.corte(p.croquis(0, p.poli(GOMA), "Alojamiento de la goma"), 0, GOMA_Z + N, "Alojamiento de la goma")
    return p.cerrar(ACERO, GRIS)


def goma(sw):
    p = Pieza(sw, "Clip VA 105 - Goma 13")
    p.saliente(p.croquis(0, p.poli(GOMA), "Goma 12.9x40"), GOMA_Z, GOMA_Z + N, "Goma de 13")
    return p.cerrar("Rubber", NEGRO)


def comprados(sw):
    r = []
    p = Pieza(sw, "Clip VA 105 - Bulón M16")
    p.saliente(p.croquis(0, p.circulos(BULON, 8), "Vástago Ø16"), 0, PUNTA, "Vástago hasta 48")
    r.append(p.cerrar(ACERO, GRIS))
    z = 27.0
    p = Pieza(sw, "Clip VA 105 - Arandela M16")
    p.saliente(p.croquis(0, p.circulos(BULON, ARANDELA[0] / 2, ARANDELA[1] / 2), "Arandela"), z, z + ARANDELA[2], "Arandela")
    r.append(p.cerrar(ACERO, GRIS))
    z += ARANDELA[2]
    p = Pieza(sw, "Clip VA 105 - Tuerca M16")
    e = TUERCA[0] / math.sqrt(3)
    p.saliente(p.croquis(0, p.poli([(BULON[0] + e * math.cos(math.radians(60 * i + 30)), BULON[1] + e * math.sin(math.radians(60 * i + 30))) for i in range(6)]), "Hexágono e/c 24"), z, z + TUERCA[1], "Tuerca")
    p.corte(p.croquis(0, p.circulos(BULON, 8), "Agujero"), 0, 60, "Agujero M16", ambos=True)
    r.append(p.cerrar(ACERO, GRIS))
    return r


PIEZAS = ("Base soldable", "Tapa", "Goma 13", "Bulón M16", "Arandela M16", "Tuerca M16")


def junta(sw):
    """Pieza única con las seis adentro, mismo origen y mismos planos: es la que puede reemplazar al clip del puente sin tocar las relaciones."""
    p = Pieza(sw, "Clip VA 105-36-13")
    for n in PIEZAS:
        f = como("IPartDoc", p.d).InsertPart3(os.path.join(SAL, f"Clip VA 105 - {n}.SLDPRT"), 1, "")
        assert f, n
    p.d.ForceRebuild3(False)
    como("IPartDoc", p.d).SetMaterialPropertyName2("", "SOLIDWORKS Materials", ACERO)      # shortcut: la goma también pesa como acero (0.05 kg de más)
    r = [(b.Name, [round(v * 1000, 2) for v in b.GetBodyBox()], round(b.GetMassProperties(1.0)[3] * 1e9, 1)) for b in (como("IBody2", x) for x in como("IPartDoc", p.d).GetBodies2(-1, False))]
    p.d.ForceRebuild3(False)
    masa = p.d.Extension.CreateMassProperty2().Mass
    cp.guardar(p.d, os.path.join(SAL, p.nombre + ".SLDPRT"))
    sw.CloseAllDocuments(True)
    return r, masa
