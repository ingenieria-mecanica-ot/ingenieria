"""Inventario de sólidos del STEP del puente (cad/10.03 - Scrapper.STEP, 7 dic 2026) con OCP (OpenCascade).
Para cada instancia de pieza: nombre, volumen, centroide, caja orientada (OBB: 3 medidas ordenadas y ejes).
Uso: python3 step_solidos.py <scrapper.step> [salida.json]  ->  step_solidos.json (en esta carpeta)
Ejes del STEP: z = largo del puente, x = transversal, y = vertical."""
import json, sys
from pathlib import Path
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_OBB
from OCP.BRepBndLib import BRepBndLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID

AQUI = Path(__file__).resolve().parent


def nombre(lab):
    a = TDataStd_Name()
    if lab.FindAttribute(TDataStd_Name.GetID_s(), a):
        return a.Get().ToExtString()
    return ''


def main(f):
    doc = TDocStd_Document(TCollection_ExtendedString('doc'))
    r = STEPCAFControl_Reader(); r.SetNameMode(True)
    assert r.ReadFile(f) == 1
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out = []

    def walk(lab, loc, ruta):
        if st.IsReference_s(lab):
            ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab)), ruta + [nombre(lab)])
            return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc, ruta)
            return
        sh = st.GetShape_s(lab).Moved(loc)
        ex = TopExp_Explorer(sh, TopAbs_SOLID)
        while ex.More():
            so = ex.Current(); ex.Next()
            g = GProp_GProps(); BRepGProp.VolumeProperties_s(so, g)
            c = g.CentreOfMass()
            ob = Bnd_OBB(); BRepBndLib.AddOBB_s(so, ob, True, True, False)
            ejes = [ob.XDirection(), ob.YDirection(), ob.ZDirection()]
            hs = [ob.XHSize(), ob.YHSize(), ob.ZHSize()]
            o = sorted(range(3), key=lambda k: hs[k])
            out.append(dict(pieza=nombre(lab), ruta='/'.join(ruta[-3:]), vol=g.Mass(), c=[c.X(), c.Y(), c.Z()],
                            dim=[2 * hs[k] for k in o], ejes=[[ejes[k].X(), ejes[k].Y(), ejes[k].Z()] for k in o],
                            oc=[ob.Center().X(), ob.Center().Y(), ob.Center().Z()]))

    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), [nombre(roots.Value(i))])
    json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else AQUI / 'step_solidos.json', 'w'))
    print(len(out), 'sólidos')


if __name__ == '__main__':
    main(sys.argv[1])
