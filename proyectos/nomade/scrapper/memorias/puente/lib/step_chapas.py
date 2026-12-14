"""Contorno de cada chapa del STEP: cara plana mayor, vértices de su contorno exterior (coordenadas globales del STEP),
normal y espesor. Uso: python3 step_chapas.py <scrapper.step>  ->  step_chapas.json
Chapas: piezas de 10.03.01.02 (G1–G9, R-ALA, R-AL) y 10.03.01.03 (bridas, llaves, juntas)."""
import json, sys
from pathlib import Path
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools, BRepTools_WireExplorer
from OCP.BRep import BRep_Tool

AQUI = Path(__file__).resolve().parent


def nombre(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ''


def main(f):
    doc = TDocStd_Document(TCollection_ExtendedString('d'))
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(f); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out = []

    def walk(lab, loc, padre):
        if st.IsReference_s(lab):
            ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab)), padre); return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc, nombre(lab))
            return
        nom = nombre(lab)
        if not ('10.03.01.02' in nom or '10.03.01.03' in nom):
            return
        sh = st.GetShape_s(lab).Moved(loc)
        best = None
        fe = TopExp_Explorer(sh, TopAbs_FACE)
        while fe.More():
            fa = TopoDS.Face_s(fe.Current()); fe.Next()
            s = BRepAdaptor_Surface(fa)
            if s.GetType() != GeomAbs_Plane:
                continue
            g = GProp_GProps(); BRepGProp.SurfaceProperties_s(fa, g)
            if best is None or g.Mass() > best[0]:
                best = (g.Mass(), fa, s.Plane())
        if best is None:
            return
        A, fa, pl = best
        w = BRepTools.OuterWire_s(fa)
        ex = BRepTools_WireExplorer(w, fa)
        pts = []
        while ex.More():
            p = BRep_Tool.Pnt_s(ex.CurrentVertex()); pts.append([p.X(), p.Y(), p.Z()]); ex.Next()
        n = pl.Axis().Direction()
        g = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g)
        out.append(dict(pieza=nom, area=A, vol=g.Mass(), t=g.Mass() / A, normal=[n.X(), n.Y(), n.Z()], contorno=pts))

    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), '')
    json.dump(out, open(AQUI / 'step_chapas.json', 'w'))
    print(len(out), 'chapas')


if __name__ == '__main__':
    main(sys.argv[1])
