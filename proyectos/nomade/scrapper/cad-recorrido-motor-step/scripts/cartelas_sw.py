"""Modela en SolidWorks las cartelas y nervios de cartelas_v8.py: una pieza por código.

python cartelas_sw.py carpeta_salida [codigo ...]

Origen en el nudo de RISA (cartelas) o en el pie, en el plano medio de la cartela (nervios).
X hacia la barra horizontal, Y hacia la vertical, espesor centrado en Z.
El croquis va atado al eje de la barra que llega y a los perfiles de apoyo: la punta y la cara salen por relaciones.
"""
import datetime
import os
import sys

import cartelas_v8 as cv
import crear_perfil as cp
import datos_v8 as dv
import grabado
from crear_perfil import SW, VARIANT, anotar, como, controlar, ecuacion, exigir, pythoncom  # noqa: F401


class Croquis:
    """Croquis en Front, en milímetros, con las relaciones y cotas puestas una por una."""

    def __init__(self, doc, plano):
        self.doc, self.sm = doc, doc.SketchManager
        plano.Select2(False, 0)
        self.sm.InsertSketch(True)
        self.sm.AddToDB = True
        self.cotas = {}

    def linea(self, p, q, aux=False):
        s = como("ISketchSegment", self.sm.CreateLine(p[0] / 1000, p[1] / 1000, 0, q[0] / 1000, q[1] / 1000, 0))
        s.ConstructionGeometry = aux
        return s

    def arco(self, p, q):
        """De p (arriba) a q (a la derecha), en sentido horario, con centro en (p.x, q.y)."""
        return como("ISketchSegment", self.sm.CreateArc(p[0] / 1000, q[1] / 1000, 0, p[0] / 1000, p[1] / 1000, 0, q[0] / 1000, q[1] / 1000, 0, -1))

    def ini(self, s):
        return como("ISketchPoint", como("ISketchArc" if s.GetType() == 1 else "ISketchLine", s).GetStartPoint2())

    def fin(self, s):
        return como("ISketchPoint", como("ISketchArc" if s.GetType() == 1 else "ISketchLine", s).GetEndPoint2())

    def sel(self, *cosas):
        self.doc.ClearSelection2(True)
        for x in cosas:
            if x == "O":
                self.doc.Extension.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
            else:
                x.Select4(True, None)

    def rel(self, tipo, *cosas):
        self.sel(*cosas)
        self.doc.SketchAddConstraints(tipo)

    def contorno(self, c, arco=None):
        """Polígono cerrado; arco: índice del lado que es un cuarto de vuelta con centro hacia adentro del rincón."""
        ls = [self.arco(c[k], c[k + 1]) if k == arco else self.linea(c[k], c[(k + 1) % len(c)]) for k in range(len(c))]
        for k in range(len(c)):
            self.rel("sgMERGEPOINTS", self.fin(ls[k]), self.ini(ls[(k + 1) % len(c)]))
        return ls

    def cota(self, nombre, valor, pos, *cosas, metodo="AddDimension2"):
        """Mide lo dibujado y controla que dé el valor pedido."""
        self.sm.AddToDB = False
        self.sel(*cosas)
        d = como("IDisplayDimension", getattr(self.doc, metodo)(pos[0] / 1000, pos[1] / 1000, 0))
        exigir(d is not None, f"Cota {nombre}")
        m = como("IDimension", d.GetDimension2(0))
        m.Name = nombre
        exigir(abs(m.SystemValue * 1000 - valor) < 1e-3, f"{nombre} = {m.SystemValue * 1000:.3f} (esperado {valor:.3f})")

    def cerrar(self, nombre):
        st = cp.croquis_activo(self.doc).GetConstrainedStatus()
        exigir(st == cp.DEFINIDO, f"{nombre}: totalmente definido (estado {st})")
        return cp.cerrar_croquis(self.doc, nombre)


H, V = "AddHorizontalDimension2", "AddVerticalDimension2"


def cartela(k, g):
    """Contorno común: P1-P2 es la cara de la barra que llega; lo demás depende del tipo."""
    c, L = g["c"], (g["dz"] ** 2 + g["dy"] ** 2) ** .5
    e, n = (g["dz"] / L, g["dy"] / L), (g["dy"] / L, -g["dz"] / L)       # eje, y normal hacia el apoyo horizontal
    if g["tipo"] == "muesca":
        c = [*c[:7], c[-1]]
    ls = k.contorno(c, arco=6 if g["tipo"] == "muesca" else None)
    i1, i2 = c.index(g["P1"]), c.index(g["P2"])
    cara = ls[min(i1, i2)]
    p1, p2 = (k.ini(ls[i]) for i in (i1, i2))
    eje = k.linea((0, 0), (g["dz"], g["dy"]), True)
    k.rel("sgCOINCIDENT", k.ini(eje), "O")
    k.rel("sgSYMMETRIC", p1, p2, eje)                                    # CAR-2: a = b
    s = 1 if g["manda"] == "h" else -1                                   # borde de la barra que toca primero, desde la punta
    q = tuple(g["t"] * e[i] + s * g["lado"] / 2 * n[i] for i in (0, 1))
    largo = dv.SOLAPE
    borde = k.linea(q, (q[0] + largo * e[0], q[1] + largo * e[1]), True)
    k.rel("sgPARALLEL", borde, eje)
    k.rel("sgCOINCIDENT", k.fin(borde), cara)

    def largo_h(i):
        k.rel("sgHORIZONTAL2D", ls[i])

    def largo_v(i):
        k.rel("sgVERTICAL2D", ls[i])
    if g["tipo"] == "muesca":
        for i in (0, 3, 5):
            largo_h(i)
        for i in (1, 4, 7):
            largo_v(i)
        k.rel("sgTANGENT", ls[5], ls[6])
        k.rel("sgTANGENT", ls[6], ls[7])
        h1, h2 = g["horiz"] / 2, g["vert"] / 2
        apoyo = ls[0] if g["manda"] == "h" else ls[4]
        cotas = [("MedioApoyoH", h1, (-20, h1 / 2), ("O", k.ini(ls[0])), V), ("MedioApoyoV", h2, (h2 / 2, -20), ("O", k.ini(ls[4])), H),
                 ("MuescaH", cv.MUESCA, (h2 + 12, h1 - 12), (k.ini(ls[5]), k.ini(ls[0])), H), ("MuescaV", cv.MUESCA, (h2 - 12, h1 + 12), (k.ini(ls[5]), k.ini(ls[0])), V),
                 ("RadioMuesca", cv.RADIO, (h2 + 8, h1 + 8), (ls[6],), "AddDimension2")]
    elif g["tipo"] == "columna":                                         # las dos caras de apoyo están en el mismo plano, x = MedioApoyoV
        for i in (0, 3):
            largo_h(i)
        for i in (1, 4, 7):
            largo_v(i)
        k.rel("sgVERTICALPOINTS2D", k.ini(ls[0]), k.ini(ls[4]))
        k.rel("sgPERPENDICULAR", ls[5], ls[6])
        k.rel("sgSAMELENGTH", ls[5], ls[6])
        apoyo = ls[4]
        cotas = [("MedioApoyoV", c[0][0], (20, -45), ("O", k.ini(ls[0])), H), ("Sube", -c[0][1], (-20, -15), ("O", k.ini(ls[0])), V),
                 ("EntalleArriba", c[7][1], (-35, 15), ("O", k.ini(ls[7])), V), ("EntalleAbajo", c[5][1], (-50, 25), ("O", k.ini(ls[5])), V)]
    elif g["tipo"] == "esquina":
        for i in (0, 3):
            largo_h(i)
        for i in (1, 4):
            largo_v(i)
        h1, h2 = g["horiz"] / 2, g["vert"] / 2
        apoyo = ls[0] if g["manda"] == "h" else ls[4]
        cotas = [("MedioApoyoH", h1, (-20, h1 / 2), ("O", k.ini(ls[0])), V), ("MedioApoyoV", h2, (h2 / 2, -20), ("O", k.ini(ls[4])), H),
                 ("ChaflanH", cv.CHAFLAN, (h2 + 5, h1 - 8), (k.fin(ls[5]), k.ini(ls[5])), H), ("ChaflanV", cv.CHAFLAN, (h2 - 8, h1 + 5), (k.fin(ls[5]), k.ini(ls[5])), V)]
    elif g["tipo"] == "simetrica":
        for i in (0, 3):
            largo_h(i)
        for i in (1, 5):
            largo_v(i)
        k.rel("sgPARALLEL", ls[4], eje)
        k.rel("sgHORIZONTALPOINTS2D", k.fin(ls[4]), p1)
        apoyo = ls[0]
        cotas = [("MedioApoyoH", c[0][1], (-40, 20), ("O", k.ini(ls[0])), V), ("Atras", -c[0][0], (-8, -20), ("O", k.ini(ls[0])), H)]
    elif g["tipo"] == "pie":                                             # apoya en la placa de la brida
        largo_h(0)
        for i in (1, 5):
            largo_v(i)
        k.rel("sgSAMELENGTH", ls[1], ls[5])
        apoyo, h = ls[0], c[0][1]
        cotas = [("CaraBrida", h, (-20, h / 2), ("O", k.ini(ls[0])), V), ("Afuera", c[0][0], (c[0][0] / 2, h - 30), ("O", k.ini(ls[0])), H),
                 ("Base", 2 * cv.MEDIA_BASE, (cv.CORTE, h - 15), (ls[0],), "AddDimension2"), ("Salida", cv.SALIDA, (c[1][0] + 12, h + 7), (ls[1],), "AddDimension2")]
    else:                                                                # alargada: apoya en el vertical y sigue sobre el travesaño
        for i in (3, 6):
            largo_h(i)
        for i in (2, 7):
            largo_v(i)
        k.rel("sgVERTICALPOINTS2D", k.ini(ls[0]), k.ini(ls[2]))
        k.rel("sgPERPENDICULAR", ls[0], ls[1])
        k.rel("sgSAMELENGTH", ls[0], ls[1])
        k.rel("sgPARALLEL", ls[5], eje)
        k.rel("sgCOLLINEAR", ls[2], ls[7])
        apoyo = ls[2]
        cotas = [("MedioApoyoV", c[0][0], (12, -40), ("O", k.ini(ls[2])), H), ("EntalleArriba", c[0][1], (-20, 7), ("O", k.ini(ls[0])), V),
                 ("EntalleAbajo", c[2][1], (-35, 17), ("O", k.ini(ls[2])), V), ("Sube", -c[7][1], (-20, -7), ("O", k.ini(ls[7])), V)]
    P, Q = g["P1"], g["P2"]
    cotas += [("RisaZ", g["dz"], (g["dz"] / 2, g["dy"] + 60), ("O", k.fin(eje)), H), ("RisaY", g["dy"], (g["dz"] + 60, g["dy"] / 2), ("O", k.fin(eje)), V),
              ("AnchoCara", 2 * (g["lado"] / 2 + g["sobra"]), ((P[0] + Q[0]) / 2 + 40 * e[0], (P[1] + Q[1]) / 2 + 40 * e[1]), (p1, p2), "AddDimension2"),
              ("Solape", largo, (q[0] + 27 * e[0] + 9 * n[0] * s, q[1] + 27 * e[1] + 9 * n[1] * s), (borde,), "AddDimension2"),
              ("MedioLado", g["lado"] / 2, (q[0] - 8 * e[0], q[1] - 8 * e[1]), (k.ini(borde), eje), "AddDimension2"),
              ("LuzCartela", dv.LUZ_CARTELA, (q[0] + 12, q[1] - 10) if s > 0 else (q[0] - 10, q[1] + 12), (k.ini(borde), apoyo), "AddDimension2")]
    for nombre, valor, pos, cosas, metodo in cotas:
        k.cota(nombre, valor, pos, *cosas, metodo=metodo)


def nervio(k, g):
    c, m = g["c"], g["m"]
    ls = k.contorno(c)
    for i in (0, 3):
        k.rel("sgHORIZONTAL2D", ls[i])
    for i in (1, 4):
        k.rel("sgVERTICAL2D", ls[i])
    k.rel("sgHORIZONTALPOINTS2D", k.ini(ls[0]), "O")
    for nombre, valor, pos, cosas, metodo in (
            ("MedioEspesor", m, (m / 2, g["alto"] + 8), ("O", k.ini(ls[4])), H), ("Ancho", g["ancho"], (g["ancho"] / 2, -12), ("O", k.fin(ls[0])), H),
            ("Alto", g["alto"], (-15, g["alto"] / 2), ("O", k.ini(ls[4])), V), ("SalidaPerfil", g["sa"], (g["ancho"] + 10, g["sa"] / 2), (ls[1],), V),
            ("SalidaCartela", g["sh"], (m + g["sh"] / 2, g["alto"] + 14), (ls[3],), H),
            ("ChaflanH", cv.CHAFLAN, (m + 5, -5), (k.ini(ls[5]), k.fin(ls[5])), H), ("ChaflanV", cv.CHAFLAN, (-6, 5), (k.ini(ls[5]), k.fin(ls[5])), V)):
        k.cota(nombre, valor, pos, *cosas, metodo=metodo)


def letra(g):
    """Inicio de la guía del texto y alto de letra: paralelo a la cara de apoyo horizontal (GRA-4)."""
    if g["tipo"] == "nervio":
        return (g["m"] + 2.025, 12.0), 6.0
    x, y = (g["c"][0] if g["tipo"] != "alargada" else (g["c"][2][0], g["c"][2][1] + 30))
    return (x + 20, y + 15), 12.0


def modelar(sw, cod, g, ruta):
    e = g.get("e", cv.E)
    doc = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
    ext, parte = doc.Extension, como("IPartDoc", doc)
    exigir(ext.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS), f"{cod}: MMGS")
    doc.ConfigurationManager.ActiveConfiguration.Name = cod
    cp.guardar(doc, ruta)
    ecuacion(doc, f'"Espesor" = {e}mm')
    planos = [f for f in cp.operaciones(doc) if f.GetTypeName2() == "RefPlane"][:3]
    k = Croquis(doc, planos[0])
    (nervio if g["tipo"] == "nervio" else cartela)(k, g)
    op = k.cerrar("Contorno")
    if g["tipo"] == "nervio" and g["m"] == e / 2:
        ecuacion(doc, '"MedioEspesor@Contorno" = "Espesor" / 2')
    op.Select2(False, 0)
    x = como("IFeature", doc.FeatureManager.FeatureExtrusion3(True, False, False, 6, 0, e / 1000, 0, False, False, False, False, 0, 0,
                                                              False, False, False, False, True, False, True, 0, 0, False))   # 6 = plano medio
    exigir(x is not None, f"{cod}: extrusión a plano medio")
    x.Name = "Placa"
    cp.nombrar_cotas(x, lambda v: "Espesor")
    ecuacion(doc, '"Espesor@Placa" = "Espesor"')
    parte.SetMaterialPropertyName2(cod, cp.MAT_BASE, cp.MAT_FISICO)
    (px, py), alto = letra(g)
    z = e / 2

    def cara():
        return ext.SelectByRay(px / 1000, py / 1000, .05, 0, 0, -1, .0005, 2, False, 0, 0)

    def atar(s, ini):
        doc.ClearSelection2(True)
        s.Select4(False, None)
        doc.SketchAddConstraints("sgHORIZONTAL2D")
        largo = 10.0 if g["tipo"] == "nervio" else 40.0
        for nombre, valor, cosas, metodo in (("Largo guia", largo, (s,), "AddDimension2"), ("GuiaX", px, (ini, "O"), H), ("GuiaY", py, (ini, "O"), V)):
            doc.ClearSelection2(True)
            for y in cosas:
                if y == "O":
                    ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
                else:
                    y.Select4(True, None)
            d = como("IDisplayDimension", getattr(doc, metodo)((px + 5) / 1000, (py - 5) / 1000, z / 1000))
            exigir(d is not None, f"{cod}: cota {nombre}")
            m = como("IDimension", d.GetDimension2(0))
            m.Name = nombre
            exigir(abs(m.SystemValue * 1000 - abs(valor)) < 1e-3, f"{cod}: {nombre}")
        exigir(cp.croquis_activo(doc).GetConstrainedStatus() == cp.DEFINIDO, f"{cod}: guía del grabado definida")
    fin = px + (10 if g["tipo"] == "nervio" else 40)
    grabado.grabar(doc, cara, alto, ((px, py, z), (fin, py, z)), atar)
    caja, estado = doc.FeatureManager.InsertGlobalBoundingBox(1, False, False, 0)
    exigir(caja is not None and estado == 0, f"{cod}: caja envolvente")
    archivo = os.path.basename(ruta)
    ecuacion(doc, f'"Weight in Kg" = "SW-Mass@{archivo}" / 1000')
    esp = f"{round(e, 2):g}".replace(".", ",")
    props = {"Description": f"{'Nervio' if g['tipo'] == 'nervio' else 'Cartela'} {esp}", "Perfil": f"Chapa {esp}", "Material": "F-24",
             "Weight": f'"Weight in Kg@{cod}@{archivo}" kg', "Revision": "0", "DrawnDate": datetime.date.today().strftime("%d/%m/%Y"),
             "Project": "", "SubAssembly": "", "Quant": "", "QuantxSubassembly": "", "QuantxProject": "", "Operación Manuf": "Corte láser",
             "DrawnBy": cp.DIBUJO, "CheckedBy": "", "CheckedDate": ""}
    cpm = ext.CustomPropertyManager(cod)
    for n, v in props.items():
        cpm.Add3(n, cp.TEXTO, v, cp.REEMPLAZAR)
    exigir(ext.ForceRebuildAll(), f"{cod}: reconstrucción")
    cp.ocultar(doc)
    doc.ViewZoomtofit2()
    exigir(doc.Save3(1, 0, 0)[0], f"{cod}: guardada")
    sw.CloseDoc(doc.GetTitle())


def verificar(sw, cod, g, ruta):
    """Reabre la pieza y la mide contra cartelas_v8.py."""
    doc = como("IModelDoc2", sw.OpenDoc6(ruta, 1, 1, "", 0, 0)[0])
    ext = doc.Extension
    controlar(doc.ForceRebuild3(False) and ext.GetWhatsWrongCount() == 0, f"{cod}: reabre sin errores ni avisos")
    cu = como("IPartDoc", doc).GetBodies2(0, False) or ()
    controlar(len(cu) == 1, f"{cod}: un cuerpo")
    b = como("IBody2", cu[0])
    c, e = g["c"], g.get("e", cv.E)
    caja = [b.GetExtremePoint(*d)[1 + i // 2] * 1000 for i, d in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))]
    teo = [max(p[0] for p in c), min(p[0] for p in c), max(p[1] for p in c), min(p[1] for p in c), e / 2, -e / 2]
    controlar(all(abs(x - y) < 1e-3 for x, y in zip(caja, teo)), f"{cod}: caja {[round(x, 2) for x in caja]}")
    mp = como("IMassProperty2", ext.CreateMassProperty2())
    neto = cv.area(c) * e * 1e-9 * mp.Density
    texto = [como("ISketchText", x).Text for f in cp.operaciones(doc) for h in cp.con_hijas(f) if h.Name == "Croquis Grabado"
             for x in (como("ISketch", h.GetSpecificFeature2()).GetSketchTextSegments() or ())][:1]
    controlar(0 < 1 - mp.Mass / neto < .02 and texto == [cod], f"{cod}: masa {mp.Mass:.4f} kg, sin grabar {neto:.4f}; grabado {texto}")
    peso = ext.CustomPropertyManager(cod).Get6("Weight", False)[2]
    controlar(peso.endswith(" kg") and abs(float(peso[:-3].replace(",", ".")) - mp.Mass) < .01, f"{cod}: Weight = {peso}")
    vis = [h.Name for f in cp.operaciones(doc) for h in cp.con_hijas(f) if h.GetTypeName2() in ("RefPlane", "ProfileFeature") and h.Visible != cp.OCULTO]
    controlar(not vis, f"{cod}: planos y croquis ocultos {vis or ''}")
    sw.CloseDoc(doc.GetTitle())


def main():
    carpeta = os.path.abspath(sys.argv[1])
    cods = sys.argv[2:] or list(cv.G)
    rutas = {k: os.path.join(carpeta, f"10.04.01.02 - {k}.SLDPRT") for k in cods}
    if any(os.path.exists(r) for r in rutas.values()):
        sys.exit("[ERROR] Ya existe: " + ", ".join(k for k, r in rutas.items() if os.path.exists(r)))
    os.makedirs(carpeta, exist_ok=True)
    try:
        cp.DIBUJO = cp.win32net.NetUserGetInfo(None, cp.getpass.getuser(), 2)["full_name"] or cp.getpass.getuser()
    except cp.win32net.error:
        cp.DIBUJO = cp.getpass.getuser()
    sw, propio = cp.conectar()
    grabado.SESION["sw"] = sw
    pregunta = sw.GetUserPreferenceToggle(cp.COTA_PREGUNTA)
    try:
        sw.SetUserPreferenceToggle(cp.COTA_PREGUNTA, False)
        for k in cods:
            try:
                modelar(sw, k, cv.G[k], rutas[k])
                verificar(sw, k, cv.G[k], rutas[k])
            except Exception as x:                                        # sigue con las demás y lo informa
                anotar("ERROR", f"{k}: {type(x).__name__} {x}")
                sw.CloseAllDocuments(True)
    finally:
        sw.SetUserPreferenceToggle(cp.COTA_PREGUNTA, pregunta)
        if propio:
            sw.CloseAllDocuments(True)
            sw.ExitApp()
    print("Resumen:", cp.CUENTA)


if __name__ == "__main__":
    main()
