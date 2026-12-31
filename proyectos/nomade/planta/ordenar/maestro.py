"""Ensamble maestro 10.00: origen en el centro de la carpa, a nivel de piso; X a lo largo de los 40 m, Y hacia arriba, Z a lo ancho de los 30 m.
Un croquis en planta con la carpa y dos ejes por sistema; cada sistema se ubica con tres relaciones: dos contra sus ejes del croquis y una de altura. Sin Fix."""
import json
import os

import numpy as np
import pythoncom
from win32com.client import VARIANT

import crear_perfil as cp
from armador import arreglo, matriz, planos_de
from crear_perfil import como

LARGO, ANCHO = 40000.0, 30000.0
PLANO_DE_EJE = {0: 2, 1: 1, 2: 0}                    # eje X, Y, Z de la pieza -> plano lateral, superior, frontal


def croquis(doc, S: list):
    """S: [(nombre, x, z)] en mm. Devuelve {nombre: (línea a lo largo de X, línea a lo largo de Z)}. En el plano superior la segunda coordenada del croquis es -Z."""
    pl, sm, ext = planos_de(doc), doc.SketchManager, doc.Extension
    doc.ClearSelection2(True)
    assert ext.SelectByID2(pl[1], "PLANE", 0, 0, 0, False, 0, None, 0)
    sm.InsertSketch(True)
    sm.AddToDB = True
    seg = lambda *p: como("ISketchSegment", sm.CreateLine(p[0] / 1000, p[1] / 1000, 0, p[2] / 1000, p[3] / 1000, 0))
    a, b = LARGO / 2, ANCHO / 2
    R = [seg(-a, -b, a, -b), seg(a, -b, a, b), seg(a, b, -a, b), seg(-a, b, -a, -b)]
    E = {n: (seg(x, -z, x + 3000, -z), seg(x, -z, x, -z + 3000)) for n, x, z in S}
    for v in E.values():
        for s in v:
            s.ConstructionGeometry = True
    sm.AddToDB = False
    linea = lambda s: como("ISketchLine", s)

    def rel(tipo, *cosas):
        doc.ClearSelection2(True)
        for c in cosas:
            if c is None:
                assert ext.SelectByID2("", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
            else:
                c.Select4(True, None)
        doc.SketchAddConstraints(tipo)

    def cota(nombre, x, y, *cosas):
        doc.ClearSelection2(True)
        for c in cosas:
            if c is None:
                assert ext.SelectByID2("", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
            else:
                assert c.Select4(True, None)
        d = doc.AddDimension2(x / 1000, 0, -y / 1000)
        assert d, nombre
        como("IDisplayDimension", d).GetDimension2(0).Name = nombre
    ini = lambda s: como("ISketchPoint", linea(s).GetStartPoint2())
    for i, s in enumerate(R):
        rel("sgHORIZONTAL2D" if i % 2 == 0 else "sgVERTICAL2D", s)
        rel("sgMERGEPOINTS", como("ISketchPoint", linea(R[i - 1]).GetEndPoint2()), ini(s))
    cota("Carpa largo", 0, -b - 3000, R[0])
    cota("Carpa ancho", a + 3000, 0, R[1])
    cota("Carpa medio largo", -a / 2, -b - 1500, None, R[3])
    cota("Carpa medio ancho", -a - 3000, -b / 2, None, R[0])
    for n, x, z in S:
        h, v = E[n]
        rel("sgHORIZONTAL2D", h)
        rel("sgVERTICAL2D", v)
        rel("sgMERGEPOINTS", ini(h), ini(v))
        cota(f"{n} - eje X", x + 1500, -z - 600, h)
        cota(f"{n} - eje Z", x - 600, -z + 1500, v)
        for eje, valor, l in (("X", x, v), ("Z", z, h)):
            if abs(valor) < 1e-3:
                rel("sgCOINCIDENT", None, l)
            else:
                cota(f"{n} - {eje}", x / 2 if eje == "X" else x + 800, -z + 800 if eje == "X" else -z / 2, None, l)
    s = como("ISketch", doc.GetActiveSketch2())
    estado, nombres = s.GetConstrainedStatus(), {n: (h.GetName(), v.GetName()) for n, (h, v) in E.items()}
    sm.InsertSketch(True)
    f = [x for x in cp.operaciones(doc) if x.GetTypeName2() == "ProfileFeature"][-1]
    f.Name = "Croquis maestro de planta"
    assert estado == 3, f"el croquis maestro no queda definido ({estado})"
    return nombres


def linea_de(doc, croq, nombre) -> bool:
    """Selecciona un segmento del croquis del conjunto, con marca 1 para la relación."""
    f = next(f for f in cp.operaciones(doc) if f.Name == croq)
    g = next(x for x in (como("ISketchSegment", y) for y in como("ISketch", f.GetSpecificFeature2()).GetSketchSegments()) if x.GetName() == nombre)
    d = como("ISelectData", como("ISelectionMgr", doc.SelectionManager).CreateSelectData())
    d.Mark = 1
    return bool(g.Select4(True, d))


def ubicar(doc, c, T, lineas=None, croq="Croquis maestro de planta"):
    """Tres relaciones: el plano de la pieza normal a Z contiene el eje X del croquis, el normal a X contiene el eje Z, y la altura contra el plano superior.
    Sin lineas, las tres son contra los planos del conjunto."""
    ext, a, tit = doc.Extension, como("IAssemblyDoc", doc), os.path.splitext(doc.GetTitle())[0]
    c.SetSuppression2(2)
    suyos, pl = planos_de(como("IModelDoc2", c.GetModelDoc2())), planos_de(doc)
    c.Select4(False, None, False)
    a.UnfixComponent()
    for k in (2, 0, 1):                                      # normal a Z, a X, a Y del conjunto
        i = int(np.abs(T[k, :3]).argmax())
        assert abs(abs(T[k, i]) - 1) < 1e-6, (c.Name2, "girado fuera de 90°")
        d = abs(T[k, 3]) / 1000 if k == 1 or not lineas else 0.0
        tipo = 5 if d > 1e-7 else 0
        for alin in (0, 1):
            for inv in (False, True):
                doc.ClearSelection2(True)
                ok = ext.SelectByID2(f"{suyos[PLANO_DE_EJE[i]]}@{c.Name2}@{tit}", "PLANE", 0, 0, 0, True, 1, None, 0)
                ok = ok and (ext.SelectByID2(pl[PLANO_DE_EJE[k]], "PLANE", 0, 0, 0, True, 1, None, 0) if k == 1 or not lineas else linea_de(doc, croq, lineas[0 if k == 2 else 1]))
                assert ok, (c.Name2, k)
                m, err = a.AddMate5(tipo, alin, inv, d, d, d, 0, 0, 0, 0, 0, False, False, 0, 0)
                if m is not None and err == 1 and np.abs(matriz(como("IMathTransform", c.Transform2).ArrayData) - T).max() < 1e-2:
                    break
                if m is not None:
                    doc.EditUndo2(1)
            else:
                continue
            break
        else:
            raise RuntimeError(f"{c.Name2}: no queda en su lugar en el eje {k}")


def maestro(sw, ruta: str, S: list):
    """S: [(nombre, archivo, configuración, matriz 4x4 en mm)]"""
    doc = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(9), 0, 0, 0))
    doc.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    cp.guardar(doc, ruta)
    L = croquis(doc, [(n, T[0, 3], T[2, 3]) for n, _, _, T in S])
    cp.guardar(doc, ruta)
    a = como("IAssemblyDoc", doc)
    for r in {f for _, f, _, _ in S}:
        assert sw.OpenDoc6(r, 1 if r.lower().endswith("prt") else 2, 1, "", 0, 0)[0], r
    sw.ActivateDoc3(doc.GetTitle(), False, 0, 0)
    cs = a.AddComponents3(cp.textos([f for _, f, _, _ in S]), VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x for s in S for x in arreglo(s[3])]), cp.textos([g for _, _, g, _ in S]))
    cs = [como("IComponent2", c) for c in cs or ()]
    assert len(cs) == len(S)
    for c, (n, f, g, T) in zip(cs, S):
        if g and c.ReferencedConfiguration != g:
            c.ReferencedConfiguration = g
        ubicar(doc, c, T, L[n])
    doc.ForceRebuild3(False)
    malos = [(c.Name2, c.IsFixed(), c.GetConstrainedStatus(), c.ReferencedConfiguration) for c in cs]
    cp.guardar(doc, ruta)
    return malos, doc.Extension.GetWhatsWrongCount()


def ampliar(doc, S: list, rect=None, croq="Croquis maestro de planta"):
    """Suma ejes de sistemas S: [(nombre, x, z)] y un rectángulo auxiliar centrado rect=(nombre, largo, ancho) al croquis maestro que ya existe."""
    f = next(x for x in cp.operaciones(doc) if x.Name == croq)
    sm, ext, L = doc.SketchManager, doc.Extension, {}
    doc.ClearSelection2(True)
    f.Select2(False, 0)
    doc.EditSketch()
    sm.AddToDB = True
    seg = lambda *p: como("ISketchSegment", sm.CreateLine(p[0] / 1000, p[1] / 1000, 0, p[2] / 1000, p[3] / 1000, 0))
    R = []
    if rect:
        a, b = rect[1] / 2, rect[2] / 2
        R = [seg(-a, -b, a, -b), seg(a, -b, a, b), seg(a, b, -a, b), seg(-a, b, -a, -b)]
    E = {n: (seg(x, -z, x + 3000, -z), seg(x, -z, x, -z + 3000)) for n, x, z in S}
    sm.AddToDB = False
    for s in R + [s for v in E.values() for s in v]:
        s.ConstructionGeometry = True

    def elegir(cosas):
        doc.ClearSelection2(True)
        for c in cosas:
            assert ext.SelectByID2("", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0) if c is None else c.Select4(True, None)

    def rel(tipo, *cosas):
        elegir(cosas)
        doc.SketchAddConstraints(tipo)

    def cota(nombre, x, y, *cosas):
        elegir(cosas)
        d = doc.AddDimension2(x / 1000, 0, -y / 1000)
        assert d, nombre
        como("IDisplayDimension", d).GetDimension2(0).Name = nombre
    ini, fin = (lambda s: como("ISketchPoint", como("ISketchLine", s).GetStartPoint2())), (lambda s: como("ISketchPoint", como("ISketchLine", s).GetEndPoint2()))
    for i, s in enumerate(R):
        rel("sgHORIZONTAL2D" if i % 2 == 0 else "sgVERTICAL2D", s)
        rel("sgMERGEPOINTS", fin(R[i - 1]), ini(s))
    if R:
        n = rect[0]
        cota(f"{n} largo", 0, -b - 3000, R[0])
        cota(f"{n} ancho", a + 3000, 0, R[1])
        cota(f"{n} medio largo", -a / 2, -b - 1500, None, R[3])
        cota(f"{n} medio ancho", -a - 3000, -b / 2, None, R[0])
    for n, x, z in S:
        h, v = E[n]
        rel("sgHORIZONTAL2D", h)
        rel("sgVERTICAL2D", v)
        rel("sgMERGEPOINTS", ini(h), ini(v))
        cota(f"{n} - eje X", x + 1500, -z - 600, h)
        cota(f"{n} - eje Z", x - 600, -z + 1500, v)
        cota(f"{n} - X", x / 2, -z + 800, None, v)
        cota(f"{n} - Z", x + 800, -z / 2, None, h)
        L[n] = (h.GetName(), v.GetName())
    estado = como("ISketch", doc.GetActiveSketch2()).GetConstrainedStatus()
    sm.InsertSketch(True)
    assert estado == 3, f"el croquis maestro no queda definido ({estado})"
    return L
