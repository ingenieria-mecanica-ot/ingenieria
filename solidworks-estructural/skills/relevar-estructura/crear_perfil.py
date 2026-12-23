# -*- coding: utf-8 -*-
"""Tubo cuadrado entre dos perfiles que pasan, una configuración por barra (ARB-12, ARB-15).

python crear_perfil.py --codigo C50 --lado 50 --espesor 3.2 --lado-pasa 80 --risa C50-01=1000 C50-02=1500 --salida carpeta
python crear_perfil.py --codigo C50 --lado 50 --espesor 3.2 --lado-pasa 80 --csv barras.csv --salida carpeta

El CSV lleva una fila "configuración;medida" por barra (también con coma, si los decimales van con punto).
La medida es la de RISA, entre nudos, en mm. No hay variable de largo: el largo real sale del croquis
maestro (RIS-4), con el perfil que pasa en cada nudo (PER-5) y la luz para soldar (PER-6).

Variables: Lado, Espesor, LadoPasa y Luz, más "Weight in Kg" (COD-4).
Límites: el mismo lado y el mismo ángulo en los dos nudos y en todas las barras del archivo; perfiles que
pasan centrados en el nudo; extremos cortados a 90° aunque la barra llegue inclinada; y todo en un plano.
Sin agujeros, cartelas ni grabado.

No sobrescribe: si la pieza o el registro existen, frena. No corre si hay un SolidWorks visible o con documentos.
Deja un registro con [OK] / [REVISAR] / [ERROR]; sale con 1 si hay algún [ERROR].
Requiere Windows, SolidWorks 2025 y pywin32.
"""
import argparse
import datetime
import getpass
import math
import os
import sys
import time
import winreg

import pythoncom
import win32com.client as w32
import win32gui
import win32net
import win32process
from win32com.client import VARIANT, gencache

# Datos de la pieza: los carga leer_argumentos()
LADO = ESP = LADO_PASA = LUZ = 0.0      # mm
ANGULO = 90.0                           # entre la barra y los perfiles que pasan, en grados
RISA = {}                               # configuración -> medida entre nudos, mm
PIEZA = NOMBRE = OPERACION = DIBUJO = ""
# Toda pieza de acero lleva este material en SolidWorks; la propiedad Material dice el de PER-8.
MAT_BASE, MAT_FISICO, MAT_PROP = "SOLIDWORKS Materials", "Plain Carbon Steel", "TE-20"

# Constantes de swconst.tlb (2025)
UNIDADES, MMGS = 263, 5                 # swUnitSystem, swUnitSystem_MMGS
COTA_PREGUNTA = 10                      # swInputDimValOnCreate
TODAS = 2                               # swAllConfiguration
ELEGIDAS = 3                            # swSetValue_InSpecificConfigurations
HASTA_VERTICE = 3                       # swEndCondUpToVertex
DESDE_VERTICE = 2                       # swStartVertex
PLANTILLA_PIEZA = 8                     # swDefaultTemplatePart
DEFINIDO, OCULTO = 3, 1                 # swFullyConstrained, swVisibilityStateHide
VER_CAJA = 684                          # swViewDispGlobalBBox
TEXTO, REEMPLAZAR = 30, 2               # swCustomInfoText, swCustomPropertyReplaceValue


def carpeta_solidworks():
    """Carpeta del SolidWorks registrado en esta PC."""
    clsid = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, r"SldWorks.Application\CLSID")
    exe = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, rf"CLSID\{clsid}\LocalServer32")
    return os.path.dirname(exe.lower().split(".exe")[0].strip('" ') + ".exe")


_a = pythoncom.LoadTypeLib(os.path.join(carpeta_solidworks(), "sldworks.tlb")).GetLibAttr()
SW = gencache.EnsureModule(_a[0], _a[1], _a[3], _a[4])
LOG, CUENTA = [], {"OK": 0, "REVISAR": 0, "ERROR": 0}


def anotar(estado, texto):
    CUENTA[estado] += 1
    LOG.append(f"[{estado}] {texto}")
    print(LOG[-1])


def exigir(cond, texto):
    """Paso obligatorio: si falla, se frena la corrida."""
    if not cond:
        raise RuntimeError(texto)
    anotar("OK", texto)


def controlar(cond, texto):
    anotar("OK" if cond else "ERROR", texto)


def como(interfaz, obj):
    if obj is None:
        return None
    cls = getattr(SW, interfaz)
    return cls(obj._oleobj_.QueryInterface(cls.CLSID, pythoncom.IID_IDispatch))


def textos(lista):
    return VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, lista)


def operaciones(doc):
    f = como("IFeature", doc.FirstFeature())
    while f:
        yield f
        f = como("IFeature", f.GetNextFeature())


def croquis_activo(doc):
    return como("ISketch", doc.SketchManager.ActiveSketch)


def puntos(croquis):
    return [como("ISketchPoint", p) for p in croquis.GetSketchPoints2() or ()]


def cerrar_croquis(doc, nombre):
    """Sale del croquis y le pone nombre; devuelve la operación."""
    doc.SketchManager.InsertSketch(True)
    op = como("IFeature", doc.FeatureByPositionReverse(0))
    op.Name = nombre
    return op


def nombrar_cotas(op, nombres):
    """nombres: función valor_mm -> nombre. Devuelve los nombres puestos."""
    puestos, d = [], op.GetFirstDisplayDimension()
    while d:
        dim = como("IDimension", como("IDisplayDimension", d).GetDimension2(0))
        dim.Name = nombres(dim.SystemValue * 1000)
        puestos.append(dim.Name)
        d = op.GetNextDisplayDimension(d)
    return puestos


def ecuacion(doc, texto):
    em = doc.GetEquationMgr()
    # Add3 falla si la pieza tiene una sola configuración
    n = (em.Add3(em.GetCount(), texto, True, TODAS, None) if len(RISA) > 1
         else em.Add2(em.GetCount(), texto, True))
    exigir(n >= 0, f"Ecuación {texto}")


def recorte():
    """Del nudo a la punta del tubo, en mm: la esquina más cercana queda a LUZ del perfil que pasa."""
    a = math.radians(ANGULO)
    medio = LADO / 2 if ANGULO != 90 else 0.0
    return (LADO_PASA / 2 + LUZ + medio * abs(math.cos(a))) / math.sin(a)


def croquis_maestro(doc, plano):
    """ARB-4: la línea entre nudos y el perfil que pasa en cada uno. Las puntas salen por relaciones.

    En cada nudo: un cuadrado de lado LadoPasa centrado en el nudo y un tramo de largo Luz, a escuadra
    de su cara. Si la barra llega inclinada, ese tramo sale de la esquina del tubo que toca primero.
    """
    ext, sm = doc.Extension, doc.SketchManager
    a, largo = math.radians(ANGULO), next(iter(RISA.values()))
    t, n = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))    # a lo largo de la cara y normal a ella
    recto = ANGULO == 90
    punta = recorte()
    esquina = 0 if recto else math.copysign(LADO / 2, math.cos(a))
    plano.Select2(False, 0)
    sm.InsertSketch(True)

    def linea(p, q):
        # En Right, la x del croquis es -Z. Sin relaciones automáticas: las pone solo este script.
        s = como("ISketchSegment", sm.CreateLine(-p[0] / 1000, p[1] / 1000, 0, -q[0] / 1000, q[1] / 1000, 0))
        s.ConstructionGeometry = True
        return s

    def extremos(s):
        l = como("ISketchLine", s)
        return como("ISketchPoint", l.GetStartPoint2()), como("ISketchPoint", l.GetEndPoint2())

    def relacion(tipo, *cosas):
        for k, x in enumerate(cosas):
            x.Select4(k > 0, None)
        doc.SketchAddConstraints(tipo)

    def cota(nombre, u, v, *cosas):
        doc.ClearSelection2(True)
        for x in cosas:
            x.Select4(True, None)
        # Con el croquis abierto, la posición va en coordenadas del modelo: Z = u, Y = v.
        d = como("IDisplayDimension", doc.AddDimension2(0, v / 1000, u / 1000))
        exigir(d is not None, f"Cota {nombre}")
        como("IDimension", d.GetDimension2(0)).Name = nombre

    def mas(p, k, d):
        return p[0] + k * d[0], p[1] + k * d[1]

    sm.AddToDB = True
    try:
        eje = linea((0, 0), (largo, 0))
        nudos = extremos(eje)
        relacion("sgHORIZONTAL2D", eje)
        nudos[0].Select4(False, None)
        ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
        doc.SketchAddConstraints("sgCOINCIDENT")

        caras, luces, testas, puntas, h = [], [], [], [], LADO_PASA / 2
        for i, s in enumerate((1, -1)):                            # s: hacia dónde mira la barra
            centro = (i * largo, 0)
            q = [mas(mas(centro, s * h * y, n), s * h * x, t) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
            lados = [linea(q[k], q[(k + 1) % 4]) for k in range(4)]
            for k in range(4):
                relacion("sgMERGEPOINTS", extremos(lados[k])[1], extremos(lados[(k + 1) % 4])[0])
            relacion("sgPERPENDICULAR", lados[0], lados[1])
            relacion("sgPARALLEL", lados[0], lados[2])
            relacion("sgPARALLEL", lados[1], lados[3])
            relacion("sgSAMELENGTH", lados[0], lados[1])
            diagonal = linea(q[0], q[2])
            relacion("sgMERGEPOINTS", extremos(diagonal)[0], extremos(lados[0])[0])
            relacion("sgMERGEPOINTS", extremos(diagonal)[1], extremos(lados[2])[0])
            relacion("sgATMIDDLE", nudos[i], diagonal)

            v = (centro[0] + s * punta, 0)
            c = (v[0], s * esquina)
            luz = linea(c, mas(c, -s * LUZ, n))
            relacion("sgPERPENDICULAR", luz, lados[0])
            relacion("sgCOINCIDENT", extremos(luz)[1], lados[0])
            if recto:
                relacion("sgCOINCIDENT", extremos(luz)[0], eje)
                puntas.append(v)
            else:
                testa = linea(v, c)
                relacion("sgPERPENDICULAR", testa, eje)
                relacion("sgCOINCIDENT", extremos(testa)[0], eje)
                relacion("sgMERGEPOINTS", extremos(testa)[1], extremos(luz)[0])
                testas.append(testa)
                puntas.append(v)
            caras.append(lados[0])
            luces.append(luz)
        relacion("sgPARALLEL", *caras)
        relacion("sgSAMELENGTH", *caras)
        relacion("sgSAMELENGTH", *luces)
        if recto:
            relacion("sgPERPENDICULAR", caras[0], eje)
        else:
            relacion("sgSAMELENGTH", *testas)
    finally:
        sm.AddToDB = False
    cota("RISA", largo / 2, -2 * h, eje)
    cota("LadoPasa", h * 3, h * 3, caras[0])
    cota("Luz", punta, h * 2, luces[0])
    if not recto:
        cota("Angulo", h, h / 3, eje, caras[0])
        cota("MedioLado", punta * 1.2, esquina / 2, testas[0])
    return cerrar_croquis(doc, "Croquis maestro"), puntas


def vertice(maestro, p):
    """El punto del croquis maestro que está en p."""
    return min(puntos(como("ISketch", maestro.GetSpecificFeature2())),
               key=lambda x: math.hypot(-x.X * 1000 - p[0], x.Y * 1000 - p[1]))


def modelar(sw, doc, ruta):
    ext, sm = doc.Extension, doc.SketchManager
    parte = como("IPartDoc", doc)
    exigir(ext.SetUserPreferenceInteger(UNIDADES, 0, MMGS)
           and ext.GetUserPreferenceInteger(UNIDADES, 0) == MMGS, "COD-6: documento en MMGS")

    # Configuraciones (COD-8: se llaman como el código)
    cfgs = list(RISA)
    doc.ConfigurationManager.ActiveConfiguration.Name = cfgs[0]
    for c in cfgs[1:]:
        doc.ConfigurationManager.AddConfiguration2(c, "", "", 0, "", "", True)
    doc.ShowConfiguration2(cfgs[0])
    exigir(sorted(doc.GetConfigurationNames()) == cfgs, f"ARB-12: configuraciones {', '.join(cfgs)}")
    for c in cfgs:
        parte.SetMaterialPropertyName2(c, MAT_BASE, MAT_FISICO)
        puesto = parte.GetMaterialPropertyName2(c, "")
        exigir(MAT_FISICO in puesto, f"{c}: material {MAT_FISICO}")

    # La ecuación del peso nombra al archivo: se guarda antes de crearla.
    guardar(doc, ruta)

    # ARB-6: variables generales al inicio
    ecuacion(doc, f'"Lado" = {LADO}mm')
    ecuacion(doc, f'"Espesor" = {ESP}mm')
    ecuacion(doc, f'"LadoPasa" = {LADO_PASA}mm')
    ecuacion(doc, f'"Luz" = {LUZ}mm')

    planos = [f for f in operaciones(doc) if f.GetTypeName2() == "RefPlane"][:3]   # Front, Top, Right

    maestro, puntas = croquis_maestro(doc, planos[2])
    for c in ("LadoPasa", "Luz"):
        ecuacion(doc, f'"{c}@Croquis maestro" = "{c}"')
    if ANGULO != 90:
        ecuacion(doc, '"MedioLado@Croquis maestro" = "Lado" / 2')

    # Sección centrada en el eje (RIS-3), radios según PER-2
    planos[0].Select2(False, 0)
    sm.InsertSketch(True)
    h = LADO / 2000
    sm.CreateCenterRectangle(0, 0, 0, h, h, 0)
    cr = croquis_activo(doc)
    # El rectángulo central no trae punto en el centro: el origen va al medio de una diagonal.
    diagonal = next(s for s in (como("ISketchSegment", s) for s in cr.GetSketchSegments())
                    if s.ConstructionGeometry)
    diagonal.Select4(False, None)
    ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
    doc.SketchAddConstraints("sgATMIDDLE")
    lados = [s for s in (como("ISketchSegment", s) for s in cr.GetSketchSegments())
             if s.GetType() == 0 and not s.ConstructionGeometry]
    horiz = [s for s in lados if abs(como("ISketchLine", s).GetStartPoint2().Y
                                     - como("ISketchLine", s).GetEndPoint2().Y) < 1e-9]
    vert = [s for s in lados if s not in horiz]
    horiz[0].Select4(False, None)
    vert[0].Select4(True, None)
    doc.SketchAddConstraints("sgSAMELENGTH")
    horiz[0].Select4(False, None)
    doc.AddDimension2(0, h + 0.01, 0)
    doc.ClearSelection2(True)
    esquinas = [p for p in puntos(cr) if abs(abs(p.X) - h) < 1e-9 and abs(abs(p.Y) - h) < 1e-9]
    for k, p in enumerate(esquinas):
        p.Select4(k > 0, None)
    exigir(len(esquinas) == 4 and sm.CreateFillet(2 * ESP / 1000, 1) is not None,
           "PER-2: radio externo en las cuatro esquinas")
    doc.ClearSelection2(True)
    for k, s in enumerate(como("ISketchSegment", s) for s in cr.GetSketchSegments()):
        if not s.ConstructionGeometry:
            s.Select4(True, None)
    exigir(sm.SketchOffset2(-ESP / 1000, False, False, 0, 0, True),
           "PER-2: contorno interno por equidistancia (radio interno = externo - espesor)")
    seccion = cerrar_croquis(doc, "Seccion")
    nombres = {round(LADO, 3): "Lado", round(2 * ESP, 3): "RadioExterno", round(ESP, 3): "Espesor"}
    cotas = nombrar_cotas(seccion, lambda v: nombres[round(v, 3)])
    exigir(sorted(cotas) == ["Espesor", "Lado", "RadioExterno"], f"Sección con tres cotas: {cotas}")
    for c, valor in (("Lado", '"Lado"'), ("Espesor", '"Espesor"'), ("RadioExterno", '2 * "Espesor"')):
        ecuacion(doc, f'"{c}@Seccion" = {valor}')

    # ARB-15: una sola extrusión entre las dos puntas del croquis maestro (marca 32: inicio; marca 1: final)
    doc.ClearSelection2(True)
    seccion.Select2(False, 0)
    for p, marca in zip(puntas, (32, 1)):
        datos = como("ISelectData", como("ISelectionMgr", doc.SelectionManager).CreateSelectData())
        datos.Mark = marca
        exigir(vertice(maestro, p).Select4(True, datos), f"Punta del tubo a {p[0]:.3f} mm del primer nudo")
    ext_op = como("IFeature", doc.FeatureManager.FeatureExtrusion3(
        True, False, False, HASTA_VERTICE, 0, 0, 0, False, False, False, False, 0, 0,
        False, False, False, False, True, False, True, DESDE_VERTICE, 0, False))
    exigir(ext_op is not None, "ARB-15: extrusión de punta a punta")
    ext_op.Name = "Perfil"

    # La medida de RISA es la única cota que cambia; se pone sin activar cada configuración
    medida = como("IDimension", doc.Parameter("RISA@Croquis maestro"))
    for c, risa in RISA.items():
        exigir(medida.SetSystemValue3(risa / 1000, ELEGIDAS, textos([c])) == 0, f"{c}: RISA = {risa:g} mm")
    exigir(doc.Extension.ForceRebuildAll(), "Reconstrucción de todas las configuraciones")

    # COD-7: caja envolvente
    caja, estado = doc.FeatureManager.InsertGlobalBoundingBox(1, False, False, 0)
    exigir(caja is not None and estado == 0, "COD-7: caja envolvente")

    # COD-4: peso. Se evalúa por configuración.
    archivo = os.path.basename(ruta)
    ecuacion(doc, f'"Weight in Kg" = "SW-Mass@{archivo}" / 1000')
    hoy = datetime.date.today().strftime("%d/%m/%Y")
    for c in cfgs:
        props = {
            "Description": f"Perfil cuadrado {NOMBRE}", "Perfil": f"Perfil estructural {NOMBRE}",
            "Material": MAT_PROP, "Weight": f'"Weight in Kg@{c}@{archivo}" kg',
            "Revision": "0", "DrawnDate": hoy,
            # Sin dato: quedan vacías y se informan. CheckedBy y CheckedDate se llenan a mano.
            "Project": "", "SubAssembly": "", "Quant": "", "QuantxSubassembly": "",
            "QuantxProject": "", "Operación Manuf": OPERACION, "DrawnBy": DIBUJO,
            "CheckedBy": "", "CheckedDate": ""}
        cpm = ext.CustomPropertyManager(c)
        for n, v in props.items():
            cpm.Add3(n, TEXTO, v, REEMPLAZAR)
    anotar("REVISAR", "COD-3: propiedades vacías por falta de dato: "
           + ", ".join(n for n, v in props.items() if not v and not n.startswith("Checked")))


def con_hijas(op):
    """La operación y las que cuelgan de ella (croquis absorbidos, plano de la caja)."""
    yield op
    h = como("IFeature", op.GetFirstSubFeature())
    while h:
        yield h
        h = como("IFeature", h.GetNextSubFeature())


def ocultar(doc):
    """ARB-11, en la configuración activa.

    La caja envolvente se oculta con la opción del documento: con BlankSketch en
    todas las configuraciones queda congelada en el largo de la primera.
    """
    doc.Extension.SetUserPreferenceToggle(VER_CAJA, 0, False)
    for f in operaciones(doc):
        for g in con_hijas(f):
            tipo = g.GetTypeName2()
            if tipo in ("RefPlane", "ProfileFeature"):
                doc.ClearSelection2(True)
                g.Select2(False, 0)
                doc.BlankRefGeom() if tipo == "RefPlane" else doc.BlankSketch()
    doc.ClearSelection2(True)


def guardar(doc, ruta):
    r = doc.Extension.SaveAs3(ruta, 0, 1, None, None, 0, 0)       # 1 = silencioso
    exigir(r[0] and os.path.exists(ruta), f"Guardado {os.path.basename(ruta)}")


def verificar(doc):
    parte, ext = como("IPartDoc", doc), doc.Extension
    esp, re_, ri = ESP, 2 * ESP, ESP
    area = (LADO**2 - (4 - math.pi) * re_**2) - ((LADO - 2 * esp)**2 - (4 - math.pi) * ri**2)   # mm2
    filas = []
    for c, risa in RISA.items():
        largo = risa - 2 * recorte()
        doc.ShowConfiguration2(c)
        controlar(doc.ForceRebuild3(False) and ext.GetWhatsWrongCount() == 0,
                  f"{c}: reconstrucción sin errores ni avisos")
        cuerpos = parte.GetBodies2(0, False) or ()
        controlar(len(cuerpos) == 1, f"{c}: un solo cuerpo")
        b = como("IBody2", cuerpos[0])
        zmax, zmin = b.GetExtremePoint(0, 0, 1)[3] * 1000, b.GetExtremePoint(0, 0, -1)[3] * 1000
        medido = zmax - zmin
        controlar(abs(medido - largo) < 1e-3, f"{c}: largo medido {medido:.3f} mm (RISA {risa:g} - 2 x {recorte():.3f} = {largo:.3f})")
        controlar(abs(zmin - recorte()) < 1e-3, f"{c}: empieza a {zmin:.3f} mm del primer nudo")
        mp = como("IMassProperty2", ext.CreateMassProperty2())
        kg_m, teo = mp.Mass / medido * 1000, area * 1e-6 * mp.Density
        controlar(abs(kg_m / teo - 1) < 1e-4,
                  f"{c}: masa {mp.Mass:.4f} kg; {kg_m:.4f} kg/m contra {teo:.4f} teórico "
                  f"(A = {area:.2f} mm2, densidad {mp.Density:.0f} kg/m3)")
        radios = sorted({round(como("ISurface", como("IFace2", f).GetSurface()).CylinderParams[6] * 1000, 4)
                         for f in b.GetFaces() if como("ISurface", como("IFace2", f).GetSurface()).IsCylinder()})
        controlar(radios == [ri, re_], f"{c}: radios medidos {radios} mm")
        cpm = ext.CustomPropertyManager(c)
        peso = cpm.Get6("Weight", False)[2]
        try:
            ok = abs(float(peso.replace(" kg", "").replace(",", ".")) - mp.Mass) < 0.01
        except ValueError:
            ok = False
        controlar(ok, f"{c}: propiedad Weight = '{peso}'")
        cb = cpm.Get6("Total Bounding Box Length", False)[2]
        controlar(cb.replace(",", ".") not in ("",) and abs(float(cb.replace(",", ".")) - largo) < 0.01,
                  f"{c}: Total Bounding Box Length = '{cb}'")
        extrusiones, visibles = 0, []
        for f in operaciones(doc):
            t = f.GetTypeName2()
            for g in con_hijas(f):
                tg = g.GetTypeName2()
                if tg in ("RefPlane", "ProfileFeature") and g.Visible != OCULTO:
                    visibles.append(g.Name)
                if tg == "ProfileFeature" and g.Name in ("Croquis maestro", "Seccion"):
                    st = como("ISketch", g.GetSpecificFeature2()).GetConstrainedStatus()
                    controlar(st == DEFINIDO, f"{c}: croquis '{g.Name}' totalmente definido (estado {st})")
            if t in ("Extrusion", "Boss", "ICE"):
                extrusiones += 1
                cond = como("IExtrudeFeatureData2", f.GetDefinition()).GetEndCondition(True)
                desde = como("IExtrudeFeatureData2", f.GetDefinition()).FromType
                controlar(desde == DESDE_VERTICE, f"{c}: '{f.Name}' empieza en un vértice (condición {desde})")
                controlar(cond == HASTA_VERTICE, f"{c}: '{f.Name}' termina en un vértice (condición {cond})")
        controlar(extrusiones == 1, f"{c}: {extrusiones} extrusión")
        if ext.GetUserPreferenceToggle(VER_CAJA, 0):
            visibles.append("caja envolvente")
        controlar(not visibles, f"{c}: planos y croquis ocultos" + (f"; visibles: {visibles}" if visibles else ""))
        filas.append((c, risa, medido, mp.Mass, kg_m, teo, peso, cb))
    em = doc.GetEquationMgr()
    ecs = [em.Equation(i) for i in range(em.GetCount())]
    variables = [e.split("=")[0].strip().strip('"') for e in ecs if "@" not in e.split("=")[0]]
    controlar(variables == ["Lado", "Espesor", "LadoPasa", "Luz", "Weight in Kg"],
              f"ARB-6: {len(variables)} variables ({', '.join(variables)}) y {len(ecs) - len(variables)} cotas atadas")
    return filas


def numero(texto):
    return float(texto.strip().replace(",", "."))


def leer_argumentos():
    global LADO, ESP, LADO_PASA, LUZ, ANGULO, PIEZA, NOMBRE, OPERACION, DIBUJO
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--codigo", required=True, help="código del perfil, por ejemplo C50")
    p.add_argument("--lado", required=True, type=numero, help="mm")
    p.add_argument("--espesor", required=True, type=numero, help="mm")
    p.add_argument("--lado-pasa", required=True, type=numero, help="lado del perfil que pasa en los nudos, mm")
    p.add_argument("--luz", type=numero, default=1.0, help="luz para soldar, mm (PER-6: 1)")
    p.add_argument("--angulo", type=numero, default=90.0, help="entre la barra y los perfiles que pasan, en grados")
    p.add_argument("--operacion", default="", help='propiedad Operación Manuf, por ejemplo "Corte láser"')
    p.add_argument("--dibujo", default="", help="propiedad DrawnBy; por defecto, el usuario de Windows")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--risa", nargs="+", metavar="CONFIG=MM")
    g.add_argument("--csv")
    p.add_argument("--salida", required=True, help="carpeta; se crea si no existe")
    a = p.parse_args()
    if a.csv:
        with open(a.csv, encoding="utf-8-sig") as f:
            filas = [l.strip().split(";" if ";" in l else ",", 1) for l in f if l.strip()]
    else:
        filas = [x.split("=", 1) for x in a.risa]
    for i, fila in enumerate(filas):
        try:
            c, risa = fila[0].strip(), numero(fila[1])
        except (IndexError, ValueError):
            if a.csv and i == 0:                                  # encabezado
                continue
            p.error(f"fila sin configuración y medida: {fila}")
        if c in RISA:
            p.error(f"configuración repetida: {c}")
        if not c.startswith(a.codigo + "-"):
            p.error(f"COD-8: la configuración {c} no empieza con {a.codigo}-")
        if not math.isfinite(risa):
            p.error(f"medida no válida en {c}: {risa}")
        RISA[c] = risa
    if not RISA:
        p.error("no hay ninguna barra")
    if not (a.espesor > 0 and a.lado > 4 * a.espesor):
        p.error("con radio externo 2e (PER-2), el lado tiene que ser mayor que 4 espesores")
    if not (a.lado_pasa > 0 and a.luz > 0 and 0 < a.angulo < 180):
        p.error("--lado-pasa y --luz tienen que ser positivos, y --angulo estar entre 0 y 180")
    if a.lado_pasa < a.lado:
        p.error("PER-5: pasa el perfil más grande; --lado-pasa no puede ser menor que --lado")
    LADO, ESP, LADO_PASA, LUZ, ANGULO = a.lado, a.espesor, a.lado_pasa, a.luz, a.angulo
    for c, risa in RISA.items():
        if risa <= 2 * recorte():
            p.error(f"{c}: la medida de RISA ({risa:g}) no alcanza para los dos recortes ({2 * recorte():.1f})")
    OPERACION = a.operacion
    usuario = getpass.getuser()
    try:
        DIBUJO = a.dibujo or win32net.NetUserGetInfo(None, usuario, 2)["full_name"] or usuario
    except win32net.error:                                        # cuenta de dominio sin acceso al servidor
        DIBUJO = usuario
    NOMBRE = f"{LADO:g}x{LADO:g}x{ESP:g}"
    PIEZA = f"{a.codigo} - Perfil cuadrado {NOMBRE}.SLDPRT"
    return os.path.abspath(a.salida)


def ventana_visible(pid):
    vistas = []
    win32gui.EnumWindows(lambda h, _: vistas.append(h) if win32gui.IsWindowVisible(h)
                         and win32process.GetWindowThreadProcessId(h)[1] == pid else None, None)
    return bool(vistas)


def conectar():
    """Devuelve (SolidWorks, si lo arrancó este script). Frena si es una sesión del usuario."""
    try:
        pythoncom.GetActiveObject("SldWorks.Application")
        estaba = True
    except pythoncom.com_error:
        estaba = False
    sw = como("ISldWorks", w32.Dispatch("SldWorks.Application"))
    if estaba and (sw.Visible or ventana_visible(sw.GetProcessID()) or sw.GetDocumentCount()):
        sys.exit("[ERROR] Hay un SolidWorks en uso (visible o con documentos): no se toca. Cerrarlo y repetir.")
    if not estaba:
        sw.Visible = False
        sw.UserControl = False
    return sw, not estaba


def main():
    carpeta = leer_argumentos()
    ruta = os.path.join(carpeta, PIEZA)
    registro = os.path.join(carpeta, f"log_{os.path.splitext(PIEZA)[0]}.txt")
    if os.path.exists(ruta) or os.path.exists(registro):
        sys.exit(f"[ERROR] Ya existe la pieza o el registro en {carpeta}: no se sobrescribe.")
    sw, propio = conectar()
    os.makedirs(carpeta, exist_ok=True)
    doc, pregunta = None, None
    try:
        anotar("OK", f"SolidWorks {sw.RevisionNumber()}, idioma {sw.GetCurrentLanguage()}")
        pregunta = sw.GetUserPreferenceToggle(COTA_PREGUNTA)
        sw.SetUserPreferenceToggle(COTA_PREGUNTA, False)
        doc = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(PLANTILLA_PIEZA), 0, 0, 0))
        exigir(doc is not None, "Pieza nueva desde la plantilla por defecto")
        t0 = time.perf_counter()
        doc.FeatureManager.EnableFeatureTree = False
        try:
            modelar(sw, doc, ruta)
        finally:
            doc.FeatureManager.EnableFeatureTree = True
        LOG.append(f"Modelado: {time.perf_counter() - t0:.2f} s")
        for c in list(RISA)[::-1]:
            doc.ShowConfiguration2(c)
            doc.ForceRebuild3(False)
            ocultar(doc)
        filas = verificar(doc)
        doc.ShowConfiguration2(next(iter(RISA)))
        doc.ForceRebuild3(False)
        ok, err, avisos = doc.Save3(1, 0, 0)
        controlar(ok and err == 0, f"Guardado final (error {err}, aviso {avisos})")
        sw.CloseDoc(doc.GetTitle())
        # Reapertura: lo guardado tiene que dar lo mismo que lo creado
        r = sw.OpenDoc6(ruta, 1, 1 | 2, "", 0, 0)                 # silencioso + solo lectura
        doc = como("IModelDoc2", r[0])
        controlar(doc is not None and r[1] == 0, f"Reabierta en solo lectura (error {r[1]}, aviso {r[2]})")
        otra = verificar(doc)
        controlar(all(abs(a[2] - b[2]) < 1e-3 and abs(a[3] - b[3]) < 1e-6 for a, b in zip(filas, otra)),
                  "Reabierta: mismos largos y masas")
        LOG.append("\nConfig | RISA mm | largo mm | masa kg | kg/m | kg/m teórico | Weight | caja envolvente")
        LOG.extend(f"{f[0]} | {f[1]:g} | {f[2]:.3f} | {f[3]:.4f} | {f[4]:.4f} | {f[5]:.4f} | {f[6]} | {f[7]}" for f in otra)
        print("\n".join(LOG[-len(otra) - 1:]))
    except Exception as e:                                        # queda en el registro y se frena
        import traceback
        anotar("ERROR", f"{type(e).__name__}: {e}")
        LOG.append(traceback.format_exc())
        print(LOG[-1])
    finally:
        try:
            if doc is not None:
                sw.CloseDoc(doc.GetTitle())
            if pregunta is not None:
                sw.SetUserPreferenceToggle(COTA_PREGUNTA, pregunta)
            if propio and sw.GetDocumentCount() == 0:             # una sesión que ya estaba queda abierta
                sw.ExitApp()
        except pythoncom.com_error as e:
            anotar("ERROR", f"SolidWorks dejó de responder al cerrar: {e}")
        LOG.append(f"\nResumen: {CUENTA}")
        print(LOG[-1])
        with open(registro, "x", encoding="utf-8-sig") as f:
            f.write("\n".join(LOG) + "\n")
    sys.exit(1 if CUENTA["ERROR"] else 0)


if __name__ == "__main__":
    main()
