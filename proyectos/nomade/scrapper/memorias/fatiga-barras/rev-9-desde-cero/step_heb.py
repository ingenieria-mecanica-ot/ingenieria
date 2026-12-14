"""Piezas soldadas sobre el riel HEB 120 del puente, medidas en el STEP de referencia (D-37).

Lee cad/10.03 - Scrapper.STEP(.xz) con OpenCascade (cadquery-ocp), recorre el ensamble con
sus ubicaciones y, para cada sólido que toca el HEB (distancia <= TOL), informa la pieza, su
caja envolvente y su posición a lo largo del HEB medida desde el extremo del HEB.
Salida: step_heb.json (lo usa calc.py) y un resumen por pantalla.
Uso: python step_heb.py [ruta al .STEP]
"""
import json, lzma, os, sys, tempfile
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopLoc import TopLoc_Location
from OCP.IFSelect import IFSelect_RetDone

TOL = 2.0  # mm: regla de taller, todo lo que está a <= 2 mm se suelda (CLAUDE.md del subproyecto)
AQUI = os.path.dirname(os.path.abspath(__file__))
STEP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '../../../cad/10.03 - Scrapper.STEP.xz')


def leer(path):
    if path.endswith('.xz'):
        tmp = os.path.join(tempfile.gettempdir(), 'scrapper.step')
        if not os.path.exists(tmp):
            open(tmp, 'wb').write(lzma.open(path).read())
        path = tmp
    doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    XCAFApp_Application.GetApplication_s().InitDocument(doc)
    r = STEPCAFControl_Reader(); r.SetNameMode(True)
    assert r.ReadFile(path) == IFSelect_RetDone, 'no se pudo leer el STEP'
    assert r.Transfer(doc), 'no se pudo transferir el STEP'
    leer.doc = doc  # el documento tiene que seguir vivo mientras se usa la herramienta de formas
    return XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())


def nombre(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else '?'


def hojas(st, lab, loc, ruta, out):
    """Sólidos de las piezas (hojas) con su ubicación acumulada."""
    if st.IsReference_s(lab):
        ref = lab.__class__(); st.GetReferredShape_s(lab, ref)
        hojas(st, ref, loc.Multiplied(st.GetLocation_s(lab)), ruta + [nombre(lab)], out); return
    if st.IsAssembly_s(lab):
        ch = TDF_LabelSequence(); st.GetComponents_s(lab, ch)
        for i in range(1, ch.Length() + 1):
            hojas(st, ch.Value(i), loc, ruta, out)
        return
    out.append((ruta + [nombre(lab)], st.GetShape_s(lab).Moved(loc)))


def caja(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b, False)
    return [round(v, 1) for v in b.Get()]


def main():
    st = leer(STEP)
    top = TDF_LabelSequence(); st.GetFreeShapes(top)
    piezas = []
    for i in range(1, top.Length() + 1):
        hojas(st, top.Value(i), TopLoc_Location(), [], piezas)
    hebs = [(r, s) for r, s in piezas if 'HEB120' in r[-1]]
    assert hebs, 'no hay HEB en el STEP'
    res = []
    for k, (rh, sh) in enumerate(hebs):
        bh = caja(sh)
        eje = max(range(3), key=lambda j: bh[j + 3] - bh[j])  # eje longitudinal del HEB
        x0 = bh[eje]
        toca = []
        for r, s in piezas:
            if s is sh or 'HEB120' in r[-1]:
                continue
            b = caja(s)
            if any(b[j] > bh[j + 3] + TOL or b[j + 3] < bh[j] - TOL for j in range(3)):
                continue
            d = BRepExtrema_DistShapeShape(sh, s)
            if d.IsDone() and d.Value() <= TOL:
                toca.append(dict(pieza=r[-1], ruta=' / '.join(r[:-1]), dist=round(d.Value(), 2),
                                 desde=round(b[eje] - x0, 1), hasta=round(b[eje + 3] - x0, 1), caja=b))
        toca.sort(key=lambda t: t['desde'])
        res.append(dict(heb=' / '.join(rh), caja=bh, eje='xyz'[eje], largo=round(bh[eje + 3] - x0, 1), piezas=toca))
    json.dump(res, open(os.path.join(AQUI, 'step_heb.json'), 'w'), indent=1, ensure_ascii=False)
    for h in res:
        print(f"HEB {h['heb']}  largo {h['largo']} mm  eje {h['eje']}  piezas que tocan: {len(h['piezas'])}")
        for t in h['piezas']:
            print(f"   {t['desde']:8.1f} a {t['hasta']:8.1f}  {t['pieza']}  (d={t['dist']})")


if __name__ == '__main__':
    main()
