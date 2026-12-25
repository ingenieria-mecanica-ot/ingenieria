"""Motorreductor del puente, solo exterior: motor IEC 112M B5 y reductor sinfín NMRV110 con brida FA, en dos manos, armados con relaciones (sin FIX).

python motor_sw.py <carpeta de salida>
Medidas, en mm. C = catálogo del reductor NMRV110; M = catálogo de motores, carcasa 112 B5; S = SUPUESTO de forma, no cambia ningún encuentro.
"""
from __future__ import annotations

import math
import os
import sys

import pythoncom
from win32com.client import VARIANT

import crear_perfil as cp
from cartelas_sw import Croquis
from crear_perfil import como, controlar, exigir

sys.stdout.reconfigure(encoding="utf-8")
CIEGA, MEDIO = 0, 6
MOTOR, REDUCTOR = "Motor TEM MS112M1-4 5,5 kW B5", "Reductor NMRV110 FA i30"
ENTRADA, LIBRE, BRIDA_FA = 160.0, 110.0, 131.0                # C: cara de la brida del motor al eje de salida; distancia entre ejes; cara de la brida FA al medio del cuerpo


class Pieza:
    def __init__(self, sw, ruta: str) -> None:
        self.sw, self.ruta = sw, ruta
        self.doc = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
        exigir(self.doc.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS), "MMGS")
        cp.guardar(self.doc, ruta)
        self.planos = [f for f in cp.operaciones(self.doc) if f.GetTypeName2() == "RefPlane"][:3]

    def croquis(self, nombre: str, plano: int, poligono=(), circulos=()):
        """Polígono con lados horizontales y verticales relacionados, y círculos (x, y, Ø); el resto se acota contra el origen."""
        k = Croquis(self.doc, self.planos[plano])
        n, grupos = len(poligono), []                         # grupos: puntos que comparten x (o y) por un lado vertical (u horizontal)
        ls = k.contorno(poligono) if n else []
        for i in range(n):
            p, q = poligono[i], poligono[(i + 1) % n]
            if p[0] == q[0] or p[1] == q[1]:
                k.rel("sgVERTICAL2D" if p[0] == q[0] else "sgHORIZONTAL2D", ls[i])
        for e in (0, 1):
            previo = [poligono[i][e] == poligono[i - 1][e] for i in range(n)]
            grupos += [(e, poligono[i][e], k.ini(ls[i]), poligono[i]) for i in range(n) if not previo[i]]
        cs = [como("ISketchSegment", k.sm.CreateCircleByRadius(x / 1000, y / 1000, 0, d / 2000)) for x, y, d in circulos]
        for s, (x, y, d) in zip(cs, circulos):
            grupos += [(e, (x, y)[e], como("ISketchPoint", como("ISketchArc", s).GetCenterPoint2()), (x, y)) for e in (0, 1)]
        for j, (e, v, punto, (x, y)) in enumerate(grupos):
            if abs(v) < 1e-9:
                k.rel("sgHORIZONTALPOINTS2D" if e else "sgVERTICALPOINTS2D", punto, "O")
            else:
                k.cota(f"{'XY'[e]}{j}", abs(v), (x + 5, y + 5 + j), punto, "O", metodo="AddVerticalDimension2" if e else "AddHorizontalDimension2")
        for j, (s, (x, y, d)) in enumerate(zip(cs, circulos)):
            k.cota(f"Diámetro {j + 1}", d, (x + d, y + d), s)
        k.sm.AddToDB = False
        sueltos = [i for i, s in enumerate([*ls, *cs]) if s.Status != 3]
        cp.anotar("OK" if not sueltos else "REVISAR", f"{nombre}: lados sin definir {[(poligono[i] if i < n else i) for i in sueltos]}")
        return k.cerrar(nombre)

    def poner(self, op, nombre: str):
        exigir(op is not None, nombre)
        op = como("IFeature", op)
        op.Name = nombre
        return op

    def extruir(self, nombre: str, croquis, largo: float, medio: bool = False, desde: float = 0, atras: bool = False):
        croquis.Select2(False, 0)
        return self.poner(self.doc.FeatureManager.FeatureExtrusion3(True, False, atras, MEDIO if medio else CIEGA, 0, largo / 1000, 0, False, False, False, False, 0, 0, False, False,
                                                                    False, False, True, False, True, 3 if desde else 0, desde / 1000, atras), nombre)

    def cortar(self, nombre: str, croquis, largo: float, desde: float = 0, atras: bool = False, afuera: bool = False, medio: bool = False):
        croquis.Select2(False, 0)
        return self.poner(self.doc.FeatureManager.FeatureCut4(True, afuera, not atras, MEDIO if medio else CIEGA, 0, largo / 1000, 0, False, False, False, False, 0, 0, False, False,
                                                              False, False, False, False, True, True, True, False, 3 if desde else 0, desde / 1000, atras, False), nombre)

    def girar(self, nombre: str, croquis, corte: bool = False):
        """El último lado del polígono es el eje."""
        croquis.Select2(False, 0)
        lado = como("ISketchSegment", como("ISketch", croquis.GetSpecificFeature2()).GetSketchSegments()[-1])
        self.doc.Extension.SelectByID2(f"{lado.GetName()}@{croquis.Name}", "EXTSKETCHSEGMENT", 0, 0, 0, True, 16, None, 0)
        return self.poner(self.doc.FeatureManager.FeatureRevolve2(True, True, False, corte, False, False, 0, 0, 2 * math.pi, 0, False, False, 0, 0, 0, 0, 0, True, False, True), nombre)

    def cerrar(self, material: str, color: tuple[float, float, float], datos: dict[str, str]) -> None:
        doc, parte = self.doc, como("IPartDoc", self.doc)
        doc.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*color, .5, 1, .5, .3, 0, 0])
        p = doc.Extension.CustomPropertyManager("")
        for n, v in datos.items():
            p.Add3(n, 30, v, 1)
        doc.ForceRebuild3(False)
        caja = [round(v * 1000, 1) for v in parte.GetPartBox(True)]
        n = parte.GetBodies2(0, False)
        controlar(len(n) == 1 and doc.Extension.GetWhatsWrongCount() == 0, f"{os.path.basename(self.ruta)}: cuerpos {len(n)}, caras {sum(como('IBody2', b).GetFaceCount() for b in n)}, caja {caja}")
        cp.guardar(doc, self.ruta)


def motor(sw, ruta: str) -> None:
    """Origen en la cara de la brida; el eje del motor es X y el motor va hacia +X."""
    p = Pieza(sw, ruta)
    #        eje Ø28x60 (M)      centrador Ø180x4 (M)            brida Ø250 (M), espesor 12 (S)   escudo (S)          carcasa (S)           tapa de ventilador Ø215 y largo 328,5 (M)
    perfil = [(-60, 0), (-60, 14), (-4, 14), (-4, 90), (0, 90), (0, 125), (12, 125), (12, 92), (57, 92), (57, 95), (224, 95), (224, 107.5), (294, 107.5), (328.5, 84), (328.5, 0)]
    p.girar("Carcasa y eje", p.croquis("Perfil", 0, perfil))
    aleta = p.extruir("Aleta", p.croquis("Croquis aleta", 0, [(57, 90), (57, 105), (224, 105), (224, 90)]), 4, medio=True)          # S
    cara = next(f for b in como("IPartDoc", p.doc).GetBodies2(0, False) for f in (como("IFace2", x) for x in como("IBody2", b).GetFaces())
                if como("ISurface", f.GetSurface()).IsCylinder() and abs(como("ISurface", f.GetSurface()).CylinderParams[6] - .1075) < 1e-6)
    d = como("ISelectData", como("ISelectionMgr", p.doc.SelectionManager).CreateSelectData())
    d.Mark = 1
    p.doc.ClearSelection2(True)
    como("IEntity", cara).Select4(False, d)
    aleta.Select2(True, 4)
    p.poner(p.doc.FeatureManager.FeatureCircularPattern5(28, 2 * math.pi, False, "", False, True, False, False, False, False, 1, 0, "", False), "Aletas")
    p.extruir("Caja de bornes", p.croquis("Croquis caja", 0, [(56, 80), (56, 152), (177, 152), (177, 80)]), 115, medio=True)         # M: 152 = V - R/2; resto S
    r = 215 / 2 * math.sqrt(.5)                                                                                                    # M: 4 agujeros de 14 en Ø215
    p.cortar("Agujeros de brida", p.croquis("Croquis agujeros", 2, circulos=[(x * r, y * r, 14) for x in (-1, 1) for y in (-1, 1)]), 12)
    p.cerrar("", (.10, .20, .55), {"Description": "Motor trifásico IEC 112M, brida B5, 5,5 kW, 1440 rpm, 380/660 V", "Proveedor": "TEM (Transpower)", "Estado": "Comprado"})


def reductor(sw, ruta: str, atras: bool) -> None:
    """Origen en el eje de salida, en el medio del cuerpo; Z es el eje de salida, X va hacia el motor e Y hacia el sinfín."""
    p = Pieza(sw, ruta)
    doc = p.doc
    c = 14                                                                                                                         # S: chaflán de las esquinas
    x0, x1, y0, y1 = -127.5, 125, -127.5, 167.5                                                                                    # C
    p.extruir("Cuerpo", p.croquis("Croquis cuerpo", 0, [(x0 + c, y0), (x0, y0 + c), (x0, y1 - c), (x0 + c, y1), (x1 - c, y1), (x1, y1 - c), (x1, y0 + c), (x1 - c, y0)]), 144, medio=True)
    p.extruir("Tapas laterales", p.croquis("Croquis tapas", 0, circulos=[(0, 0, 200)]), 148, medio=True)                             # C
    p.extruir("Eje hueco", p.croquis("Croquis eje hueco", 0, circulos=[(0, 0, 62)]), 155, medio=True)                                # C largo; S diámetro exterior
    a, o = LIBRE, ENTRADA
    p.girar("Brida de entrada", p.croquis("Perfil entrada", 0, [(100, a), (100, a + 57), (125, a + 57), (o - 12, a + 125), (o, a + 125), (o, a)]))
    p.girar("Alojamiento del motor", p.croquis("Perfil alojamiento", 0, [(92, a), (92, a + 14), (o - 5, a + 14), (o - 5, a + 90), (o, a + 90), (o, a)]), corte=True)
    r = 215 / 2 * math.sqrt(.5)
    p.cortar("Agujeros de entrada", p.croquis("Croquis agujeros entrada", 2, circulos=[(x * r, a + y * r, 14) for x in (-1, 1) for y in (-1, 1)]), 12, desde=o - 12)
    p.extruir("Cuello", p.croquis("Croquis cuello", 0, circulos=[(0, 0, 190)]), BRIDA_FA - 15, atras=atras)                          # S diámetro
    p.extruir("Brida FA", p.croquis("Croquis brida", 0, circulos=[(0, 0, 280)]), 15, desde=BRIDA_FA - 15, atras=atras)               # C
    p.cortar("Planos 260", p.croquis("Croquis planos", 0, [(-130, -130), (-130, 130), (130, 130), (130, -130)]), 15, desde=BRIDA_FA - 15, atras=atras, afuera=True)
    p.cortar("Centrador 170", p.croquis("Croquis centrador", 0, circulos=[(0, 0, 170)]), 6, desde=BRIDA_FA - 6, atras=atras)
    p.cortar("Agujeros de salida", p.croquis("Croquis agujeros salida", 0, circulos=[(115 * math.cos(i * math.pi / 4), 115 * math.sin(i * math.pi / 4), 14) for i in range(8)]), 15,
             desde=BRIDA_FA - 15, atras=atras)
    p.cortar("Agujero del eje", p.croquis("Croquis agujero eje", 0, circulos=[(0, 0, 42)]), 400, medio=True)                         # C
    p.cerrar("", (.10, .20, .55), {"Description": "Reductor sinfín y corona tamaño 110, i = 30, eje hueco Ø42, brida FA", "Proveedor": "", "Estado": "Comprado"})


def armar(sw, carpeta: str, mano: str) -> None:
    titulo = f"Motorreductor puente - {mano}"
    ruta = os.path.join(carpeta, titulo + ".SLDASM")
    asm = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA + 1), 0, 0, 0))
    exigir(asm is not None, "Ensamble nuevo")
    cp.guardar(asm, ruta)
    ens, ext = como("IAssemblyDoc", asm), asm.Extension
    planos = [f.Name for f in cp.operaciones(asm) if f.GetTypeName2() == "RefPlane"][:3]
    red, mot = (como("IComponent2", ens.AddComponent5(os.path.join(carpeta, n + ".SLDPRT"), 0, "", False, "", *p)) for n, p in ((f"{REDUCTOR} - {mano}", (0, 0, 0)), (MOTOR, (.3, .2, 0))))
    for c in (red, mot):
        c.Select4(False, None, False)
        ens.UnfixComponent()
    for c, dx, dy, quien in ((red, 0, 0, "Reductor"), (mot, ENTRADA, LIBRE, "Motor")):
        pl = [f.Name for f in cp.operaciones(como("IModelDoc2", c.GetModelDoc2())) if f.GetTypeName2() == "RefPlane"]
        for i, v in ((0, 0), (1, dy), (2, dx)):
            for inv in (False, True):
                asm.ClearSelection2(True)
                exigir(ext.SelectByID2(f"{pl[i]}@{c.Name2}@{titulo}", "PLANE", 0, 0, 0, False, 1, None, 0) and ext.SelectByID2(planos[i], "PLANE", 0, 0, 0, True, 1, None, 0), f"{quien}: planos {i}")
                m, e = ens.AddMate5(5 if v else 0, 0, inv, v / 1000, v / 1000, v / 1000, 0, 0, 0, 0, 0, False, False, 0, 0)
                exigir(m is not None and e == 1, f"{quien}: relación {i} (estado {e})")
                if abs(como("IMathTransform", c.Transform2).ArrayData[9 + 2 - i] * 1000 - v) < 1e-3:
                    break
                asm.EditUndo2(1)
    asm.ForceRebuild3(False)
    im = como("IInterferenceDetectionMgr", ens.InterferenceDetectionManager)
    im.TreatCoincidenceAsInterference = False
    n = len(im.GetInterferences() or ())
    im.Done()
    t = como("IMathTransform", mot.Transform2).ArrayData
    controlar(n == 0 and ext.GetWhatsWrongCount() == 0 and all(c.GetConstrainedStatus() == 3 and not c.IsFixed() for c in (red, mot)) and abs(t[0] - 1) + abs(t[4] - 1) < 1e-9,
              f"{titulo}: choques {n}, sin FIX, motor en {[round(v * 1000, 2) for v in t[9:12]]}, caja {[round(v * 1000, 1) for v in ens.GetBox(0)]}")
    asm.ShowNamedView2("*Isometric", 7)
    asm.ViewZoomtofit2()
    asm.SaveBMP(os.path.join(carpeta, f"motorreductor-{mano}.bmp"), 1600, 1100)
    cp.guardar(asm, ruta)
    asm.Extension.SaveAs3(os.path.join(carpeta, titulo + ".STEP"), 0, 1, None, None, 0, 0)


def main() -> None:
    carpeta = os.path.abspath(sys.argv[1])
    os.makedirs(carpeta, exist_ok=True)
    sw, propio = cp.conectar()
    try:
        motor(sw, os.path.join(carpeta, MOTOR + ".SLDPRT"))
        for mano, atras in (("mano izquierda", False), ("mano derecha", True)):
            reductor(sw, os.path.join(carpeta, f"{REDUCTOR} - {mano}.SLDPRT"), atras)
            armar(sw, carpeta, mano)
    finally:
        if propio:
            sw.CloseAllDocuments(True)
            sw.ExitApp()
    print("Resumen:", cp.CUENTA)


if __name__ == "__main__":
    main()
