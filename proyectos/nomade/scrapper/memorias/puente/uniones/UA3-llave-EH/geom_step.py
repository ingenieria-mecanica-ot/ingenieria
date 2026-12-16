"""Geometría de la llave inferior E/H medida en el STEP: agujeros (caras cilíndricas) de las chapas E y H
y caja de los sólidos vecinos (columnas 80×80). Uso: python3 geom_step.py <scrapper.step>  ->  geom_step.json"""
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
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib


def nombre(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ''


def main(f):
    doc = TDocStd_Document(TCollection_ExtendedString('d'))
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(f); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out = []

    def walk(lab, loc):
        if st.IsReference_s(lab):
            ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab))); return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc)
            return
        sh = st.GetShape_s(lab).Moved(loc)
        b = Bnd_Box(); BRepBndLib.Add_s(sh, b); x0, y0, z0, x1, y1, z1 = b.Get()
        # ventana de la llave inferior: |z| < 250, y entre -500 y -100, |x| entre 650 y 850
        if not (z1 > -250 and z0 < 250 and y1 > -500 and y0 < -100 and x1 > 650 and x0 < 850 or
                z1 > -250 and z0 < 250 and y1 > -500 and y0 < -100 and x0 < -650 and x1 > -850):
            return
        hol = []
        fe = TopExp_Explorer(sh, TopAbs_FACE)
        while fe.More():
            fa = TopoDS.Face_s(fe.Current()); fe.Next()
            s = BRepAdaptor_Surface(fa)
            if s.GetType() == GeomAbs_Cylinder:
                c = s.Cylinder(); p = c.Location(); d = c.Axis().Direction()
                hol.append(dict(r=round(c.Radius(), 3), p=[round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2)],
                                d=[round(d.X(), 3), round(d.Y(), 3), round(d.Z(), 3)]))
        out.append(dict(pieza=nombre(lab), caja=[round(v, 2) for v in (x0, y0, z0, x1, y1, z1)], cil=hol))

    seq = TDF_LabelSequence(); st.GetFreeShapes(seq)
    for i in range(1, seq.Length() + 1):
        walk(seq.Value(i), TopLoc_Location())
    Path(__file__).with_name('geom_step.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1])
