# -*- coding: utf-8 -*-
"""Tubo cuadrado entre perfiles que pasan, cada punta con el suyo y su ángulo; una configuración por barra (ARB-12, ARB-15).

python crear_perfil.py --codigo C50 --lado 50 --espesor 3.2 --lado-pasa 80 --risa C50-01=1000 C50-02=1500 --salida carpeta
python crear_perfil.py --codigo C50 --lado 50 --espesor 3.2 --lado-pasa 80 --csv barras.csv --salida carpeta

El CSV lleva una fila por barra, con ";" (o con coma, si los decimales van con punto):
configuración; medida de RISA; lado que pasa en A; ángulo en A; lado que pasa en B; ángulo en B
Medidas en mm y ángulos en grados, entre la barra y el perfil que pasa. Lado vacío: punta libre, termina en
el nudo. Ángulo vacío: 90. Con solo dos columnas, las dos puntas usan --lado-pasa y --angulo.

No hay variable de largo: el largo real sale del croquis maestro (RIS-4), con el perfil que pasa en cada
nudo (PER-5) y la luz para soldar (PER-6). Por configuración cambian la medida de RISA, los dos ángulos y
qué relación de cada punta está viva.

Variables: Lado, Espesor, Luz y una LadoPasaNN por tamaño que pasa, más "Weight in Kg" (COD-4).
Límites: perfiles que pasan cuadrados y centrados en el nudo; puntas cortadas a 90° (PER-11); cada unión en
el plano de una cara del tubo; un ángulo mayor que 90 se modela como su suplemento, que da el mismo largo.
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
from collections import namedtuple

import pythoncom
import win32com.client as w32
import win32gui
import win32net
import win32process
from win32com.client import VARIANT, gencache

# Datos de la pieza: los carga leer_argumentos()
LADO = ESP = LUZ = 0.0                  # mm
Barra = namedtuple("Barra", "risa pasa_a angulo_a pasa_b angulo_b")    # mm y grados; pasa None: punta libre
BARRAS = {}                             # configuración -> Barra
PASAN = []                              # lados de los perfiles que pasan, de menor a mayor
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
SIN_ACTIVAR = 128                       # swConfigOption_DontActivate
COINCIDENTE = 9                         # swConstraintType_COINCIDENT
PUNTO, LINEA = 2, 3                     # swSketchRelationEntityType_Point y _Line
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
        if dim.FullName.split("@")[1] == op.Name:                 # la operación también devuelve las cotas de su croquis
            dim.Name = nombres(dim.SystemValue * 1000)
            puestos.append(dim.Name)
        d = op.GetNextDisplayDimension(d)
    return puestos


def ecuacion(doc, texto):
    em = doc.GetEquationMgr()
    # Add3 falla si la pieza tiene una sola configuración
    n = (em.Add3(em.GetCount(), texto, True, TODAS, None) if doc.GetConfigurationCount() > 1
         else em.Add2(em.GetCount(), texto, True))
    exigir(n >= 0, f"Ecuación {texto}")


def recorte(pasa, angulo):
    """Del nudo a la punta del tubo, en mm: la esquina más cercana queda a LUZ del perfil que pasa."""
    if pasa is None:                                              # punta libre: termina en el nudo
        return 0.0
    a = math.radians(angulo)
    return (pasa / 2 + LUZ + LADO / 2 * math.cos(a)) / math.sin(a)


def largo_teorico(b):
    return b.risa - recorte(b.pasa_a, b.angulo_a) - recorte(b.pasa_b, b.angulo_b)


def a_escuadra(b):
    """El croquis se dibuja y se eligen los perfiles a 90°; los ángulos se cargan después."""
    return b._replace(angulo_a=90.0, angulo_b=90.0)


def variable(lado):
    """ARB-6: una variable por tamaño existente. Si pasa un perfil igual a la barra, es la misma: Lado."""
    return "Lado" if lado == LADO else f"LadoPasa{lado:g}".replace(".", "_")


def firma(relacion):
    """Identifica una relación por lo que une; el orden de GetRelations no es el de creación."""
    partes = []
    for tipo, x in zip(relacion.GetEntitiesType() or (), relacion.GetEntities() or ()):
        if x is not None and tipo in (PUNTO, LINEA):
            obj = como("ISketchPoint" if tipo == PUNTO else "ISketchSegment", x)
            partes.append((tipo, tuple(obj.GetID())))
    return relacion.GetRelationType(), tuple(sorted(partes))


def elegir(doc, firmas, b):
    """En la configuración activa, deja viva una sola relación por punta: la del perfil que llega."""
    vivas = {firmas["A", b.pasa_a], firmas["B", b.pasa_b]}
    como("IFeature", como("IPartDoc", doc).FeatureByName("Croquis maestro")).Select2(False, 0)
    doc.EditSketch()
    try:
        gestor = como("ISketchRelationManager", croquis_activo(doc).RelationManager)
        todas = {firma(r): r for r in (como("ISketchRelation", r) for r in gestor.GetRelations(0))}
        propias = {f: todas[f] for f in firmas.values()}
        for quitar in (True, False):                              # primero suprimir: nunca hay dos vivas por punta
            for f, r in propias.items():
                if (f not in vivas) == quitar and r.Suppressed != quitar:
                    r.Suppressed = quitar
    finally:
        doc.SketchManager.InsertSketch(True)


def croquis_maestro(doc, plano):
    """ARB-4: la línea entre nudos y, en cada nudo, los perfiles que pueden pasar. Las puntas salen por relaciones.

    En cada nudo hay un cuadrado centrado por cada tamaño. De la esquina del tubo que toca primero sale un
    tramo de largo Luz, a escuadra de las caras. Ese tramo tiene una relación con la cara de cada tamaño, y la
    punta tiene otra con el nudo (punta libre): en cada configuración vive una sola por punta.
    """
    ext, sm = doc.Extension, doc.SketchManager
    b = a_escuadra(next(iter(BARRAS.values())))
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
        dim = como("IDimension", d.GetDimension2(0))
        dim.Name = nombre
        return dim

    def mas(p, k, d):
        return p[0] + k * d[0], p[1] + k * d[1]

    sm.AddToDB = True
    try:
        eje = linea((0, 0), (b.risa, 0))
        nudos = extremos(eje)
        relacion("sgHORIZONTAL2D", eje)
        nudos[0].Select4(False, None)
        ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
        doc.SketchAddConstraints("sgCOINCIDENT")

        caras, luces, testas, guias = {}, [], [], []
        for i, (s, angulo) in enumerate(((1, b.angulo_a), (-1, b.angulo_b))):
            a = math.radians(angulo)                               # s: hacia dónde mira la barra
            t, n = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))    # a lo largo de la cara y normal
            centro, primera = (i * b.risa, 0), None
            for lado in PASAN:
                h = lado / 2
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
                if primera is None:
                    primera = lados[0]
                else:
                    relacion("sgPARALLEL", primera, lados[0])
                caras[i, lado] = lados[0]
                if i:
                    relacion("sgSAMELENGTH", caras[0, lado], lados[0])

            # Se dibuja lejos de los cuadrados: SolidWorks fusiona los puntos que nacen en el mismo lugar.
            v = (centro[0] + s * (PASAN[-1] + LADO), 0)
            c = (v[0], s * LADO / 2)
            testa, luz = linea(v, c), linea(c, mas(c, -s * LUZ, n))
            relacion("sgPERPENDICULAR", testa, eje)
            relacion("sgCOINCIDENT", extremos(testa)[0], eje)
            relacion("sgMERGEPOINTS", extremos(testa)[1], extremos(luz)[0])
            relacion("sgPERPENDICULAR", luz, primera)
            # El ángulo va por tres puntos, con uno del lado de la testa: entre dos líneas también
            # valdría el suplemento, y SolidWorks puede tomar la esquina lejana.
            guia = linea(centro, (centro[0] + s * LADO / 2 / math.tan(a), c[1]))
            relacion("sgCOINCIDENT", extremos(guia)[0], nudos[i])
            relacion("sgPARALLEL", guia, primera)
            relacion("sgHORIZONTALPOINTS2D", extremos(guia)[1], extremos(testa)[1])
            testas.append(testa)
            luces.append(luz)
            guias.append(guia)
        relacion("sgSAMELENGTH", *luces)
        relacion("sgSAMELENGTH", *testas)
    finally:
        sm.AddToDB = False
    h = PASAN[-1]
    cota("RISA", b.risa / 2, -2 * h, eje)
    for k, lado in enumerate(PASAN):
        cota(f"Pasa{lado:g}".replace(".", "_"), h * (2 + k / 2), h * 2, caras[0, lado])
    cota("Luz", PASAN[-1] + LADO, h * 2, luces[0])
    cota("MedioLado", h * 1.2, LADO / 4, testas[0])
    for i, (nombre, signo) in enumerate((("AnguloA", 1), ("AnguloB", -1))):
        valor = math.degrees(cota(nombre, i * b.risa + signo * h / 2, signo * h / 6,
                                  nudos[i], nudos[1 - i], extremos(guias[i])[1]).SystemValue)
        exigir(abs(valor - 90) < 1e-6, f"{nombre} medido en el nudo: {valor:.3f}°")

    # Se crean y se suprimen de a una: dos vivas en la misma punta se contradicen.
    gestor = como("ISketchRelationManager", croquis_activo(doc).RelationManager)
    firmas = {}
    for i, punta in enumerate("AB"):
        opciones = [(lado, (extremos(luces[i])[1], caras[i, lado])) for lado in PASAN]
        opciones.append((None, (extremos(testas[i])[0], nudos[i])))
        for lado, cosas in opciones:
            r = como("ISketchRelation", gestor.AddRelation(
                VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [x._oleobj_ for x in cosas]), COINCIDENTE))
            exigir(r is not None, f"Punta {punta}: relación con {'el nudo' if lado is None else f'el perfil de {lado:g}'}")
            firmas[punta, lado] = firma(r)
            r.Suppressed = True
    exigir(len(set(firmas.values())) == len(firmas), "Relaciones de punta identificadas sin repetir")
    puntas = [tuple(extremos(testa)[0].GetID()) for testa in testas]
    cerrar_croquis(doc, "Croquis maestro")
    return firmas, puntas


def vertice(maestro, ident):
    """El punto del croquis maestro con ese identificador. Por posición no sirve: una punta libre coincide con el nudo."""
    return next(p for p in puntos(como("ISketch", maestro.GetSpecificFeature2())) if tuple(p.GetID()) == ident)


def modelar(sw, doc, ruta):
    ext, sm = doc.Extension, doc.SketchManager
    parte = como("IPartDoc", doc)
    exigir(ext.SetUserPreferenceInteger(UNIDADES, 0, MMGS)
           and ext.GetUserPreferenceInteger(UNIDADES, 0) == MMGS, "COD-6: documento en MMGS")

    cfgs = list(BARRAS)
    doc.ConfigurationManager.ActiveConfiguration.Name = cfgs[0]     # COD-8: se llaman como el código

    # La ecuación del peso nombra al archivo: se guarda antes de crearla.
    guardar(doc, ruta)

    # ARB-6: variables generales al inicio
    ecuacion(doc, f'"Lado" = {LADO}mm')
    ecuacion(doc, f'"Espesor" = {ESP}mm')
    ecuacion(doc, f'"Luz" = {LUZ}mm')
    for lado in PASAN:
        if lado != LADO:
            ecuacion(doc, f'"{variable(lado)}" = {lado}mm')

    planos = [f for f in operaciones(doc) if f.GetTypeName2() == "RefPlane"][:3]   # Front, Top, Right

    firmas, puntas = croquis_maestro(doc, planos[2])
    ecuacion(doc, '"Luz@Croquis maestro" = "Luz"')
    ecuacion(doc, '"MedioLado@Croquis maestro" = "Lado" / 2')
    for lado in PASAN:
        ecuacion(doc, f'"{f"Pasa{lado:g}".replace(".", "_")}@Croquis maestro" = "{variable(lado)}"')

    # Qué perfil llega a cada punta es una supresión de relaciones, que se edita en la configuración activa.
    # Una configuración nueva copia a la activa: se edita una vez por par de perfiles, no una vez por barra.
    t0 = time.perf_counter()
    grupos = {}
    for c, b in BARRAS.items():
        grupos.setdefault((b.pasa_a, b.pasa_b), []).append(c)
    for primera, *otras in grupos.values():
        if primera != cfgs[0]:
            doc.ConfigurationManager.AddConfiguration2(primera, "", "", SIN_ACTIVAR, "", "", False)
            doc.ShowConfiguration2(primera)
        elegir(doc, firmas, BARRAS[primera])
        for c in otras:
            doc.ConfigurationManager.AddConfiguration2(c, "", "", SIN_ACTIVAR, "", "", False)
    doc.ShowConfiguration2(cfgs[0])
    exigir(set(doc.GetConfigurationNames()) == set(cfgs), f"ARB-12: configuraciones {', '.join(cfgs)}")
    for c in cfgs:
        parte.SetMaterialPropertyName2(c, MAT_BASE, MAT_FISICO)
        puesto = parte.GetMaterialPropertyName2(c, "")
        exigir(MAT_FISICO in puesto, f"{c}: material {MAT_FISICO}")
    LOG.append(f"Crear {len(cfgs)} configuraciones con {len(grupos)} pares de perfiles: {time.perf_counter() - t0:.2f} s")

    # Lo pedido antes de cambiar de configuración queda viejo
    maestro = como("IFeature", parte.FeatureByName("Croquis maestro"))
    planos = [f for f in operaciones(doc) if f.GetTypeName2() == "RefPlane"][:3]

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
    for punta, ident, marca in zip("AB", puntas, (32, 1)):
        datos = como("ISelectData", como("ISelectionMgr", doc.SelectionManager).CreateSelectData())
        datos.Mark = marca
        exigir(vertice(maestro, ident).Select4(True, datos), f"Punta {punta} del tubo")
    ext_op = como("IFeature", doc.FeatureManager.FeatureExtrusion3(
        True, False, False, HASTA_VERTICE, 0, 0, 0, False, False, False, False, 0, 0,
        False, False, False, False, True, False, True, DESDE_VERTICE, 0, False))
    exigir(ext_op is not None, "ARB-15: extrusión de punta a punta")
    ext_op.Name = "Perfil"

    # La medida de RISA y los ángulos son lo único que cambia por configuración; se ponen sin activarlas.
    # Van después de elegir los perfiles: editar el croquis en una configuración pisa estos valores.
    for cota, valor in (("RISA", lambda b: b.risa / 1000), ("AnguloA", lambda b: math.radians(b.angulo_a)),
                        ("AnguloB", lambda b: math.radians(b.angulo_b))):
        medida = como("IDimension", doc.Parameter(f"{cota}@Croquis maestro"))
        for c, b in BARRAS.items():
            exigir(medida.SetSystemValue3(valor(b), ELEGIDAS, textos([c])) == 0, f"{c}: {cota}")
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
    for c, barra in BARRAS.items():
        risa, largo, inicio = barra.risa, largo_teorico(barra), recorte(barra.pasa_a, barra.angulo_a)
        doc.ShowConfiguration2(c)
        controlar(doc.ForceRebuild3(False) and ext.GetWhatsWrongCount() == 0,
                  f"{c}: reconstrucción sin errores ni avisos")
        cuerpos = parte.GetBodies2(0, False) or ()
        controlar(len(cuerpos) == 1, f"{c}: un solo cuerpo")
        b = como("IBody2", cuerpos[0])
        zmax, zmin = b.GetExtremePoint(0, 0, 1)[3] * 1000, b.GetExtremePoint(0, 0, -1)[3] * 1000
        medido = zmax - zmin
        controlar(abs(medido - largo) < 1e-3, f"{c}: largo medido {medido:.3f} mm (RISA {risa:g}, esperado {largo:.3f})")
        controlar(abs(zmin - inicio) < 1e-3, f"{c}: empieza a {zmin:.3f} mm del primer nudo")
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
    controlar(variables == ["Lado", "Espesor", "Luz", *(variable(x) for x in PASAN if x != LADO), "Weight in Kg"],
              f"ARB-6: {len(variables)} variables ({', '.join(variables)}) y {len(ecs) - len(variables)} cotas atadas")
    return filas


def numero(texto):
    return float(texto.strip().replace(",", "."))


def leer_argumentos():
    global LADO, ESP, LUZ, PASAN, PIEZA, NOMBRE, OPERACION, DIBUJO
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--codigo", required=True, help="código del perfil, por ejemplo C50")
    p.add_argument("--lado", required=True, type=numero, help="mm")
    p.add_argument("--espesor", required=True, type=numero, help="mm")
    p.add_argument("--lado-pasa", type=numero, help="lado del perfil que pasa, si el CSV no lo trae, mm")
    p.add_argument("--luz", type=numero, default=1.0, help="luz para soldar, mm (PER-6: 1)")
    p.add_argument("--angulo", type=numero, default=90.0, help="lo mismo para el ángulo, en grados")
    p.add_argument("--operacion", default="", help='propiedad Operación Manuf, por ejemplo "Corte láser"')
    p.add_argument("--dibujo", default="", help="propiedad DrawnBy; por defecto, el usuario de Windows")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--risa", nargs="+", metavar="CONFIG=MM")
    g.add_argument("--csv")
    p.add_argument("--salida", required=True, help="carpeta; se crea si no existe")
    a = p.parse_args()
    if a.csv:
        with open(a.csv, encoding="utf-8-sig") as f:
            filas = [l.strip().split(";" if ";" in l else ",") for l in f if l.strip()]
    else:
        filas = [x.split("=", 1) for x in a.risa]
    if not (a.espesor > 0 and a.lado > 4 * a.espesor):
        p.error("con radio externo 2e (PER-2), el lado tiene que ser mayor que 4 espesores")
    if not a.luz > 0:
        p.error("--luz tiene que ser positiva")
    LADO, ESP, LUZ = a.lado, a.espesor, a.luz
    for i, fila in enumerate(filas):
        try:
            c, risa = fila[0].strip(), numero(fila[1])
        except (IndexError, ValueError):
            if a.csv and i == 0:                                  # encabezado
                continue
            p.error(f"fila sin configuración y medida: {fila}")
        if len(fila) == 2 and a.lado_pasa is None:
            p.error(f"{c}: falta --lado-pasa")
        if len(fila) not in (2, 6):
            p.error(f"{c}: la fila tiene {len(fila)} columnas; van 2 o 6")
        if c in BARRAS:
            p.error(f"configuración repetida: {c}")
        if not c.startswith(a.codigo + "-"):
            p.error(f"COD-8: la configuración {c} no empieza con {a.codigo}-")
        puntas = [a.lado_pasa, a.angulo] * 2
        if len(fila) == 6:
            try:
                puntas = [numero(x) if x.strip() else None for x in fila[2:]]
            except ValueError:
                p.error(f"{c}: lado o ángulo no numérico: {fila[2:]}")
        for k in (0, 2):
            pasa, angulo = puntas[k], 90.0 if puntas[k + 1] is None or puntas[k] is None else puntas[k + 1]
            if not 0 < angulo < 180:
                p.error(f"{c}: el ángulo tiene que estar entre 0 y 180: {angulo:g}")
            if pasa is not None and not LADO <= pasa < math.inf:
                p.error(f"{c}: PER-5: pasa el perfil más grande; {pasa:g} es menor que {LADO:g} o no es válido")
            puntas[k + 1] = min(angulo, 180 - angulo)
        BARRAS[c] = Barra(risa, *puntas)
        if not (math.isfinite(risa) and largo_teorico(BARRAS[c]) > 0):
            p.error(f"{c}: la medida de RISA ({risa:g}) no alcanza para los recortes")
    if not BARRAS:
        p.error("no hay ninguna barra")
    PASAN = sorted({x for b in BARRAS.values() for x in (b.pasa_a, b.pasa_b) if x is not None})
    if not PASAN:
        p.error("ninguna barra llega a un perfil que pasa")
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
        for c in list(BARRAS)[::-1]:
            doc.ShowConfiguration2(c)
            doc.ForceRebuild3(False)
            ocultar(doc)
        filas = verificar(doc)
        doc.ShowConfiguration2(next(iter(BARRAS)))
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
