"""Geometría medida del empalme del riel (UA-4, chapas BPJ-R y BPJ-P) en el STEP del puente (cad/10.03, 7 dic 2026).
Uso: python3 step_bpj.py <scrapper.step>  ->  geometria.json (en esta carpeta)
Ejes del STEP: z = largo del puente (junta en z = 0), x = transversal (riel en x = ±750), y = vertical.
Lee, para el lado x > 0 (el otro es simétrico): caja de cada sólido y cilindros (radio, eje) de chapas, riel y bulones."""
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
            r2 = TDF_Label(); st.GetReferredShape_s(lab, r2)
            walk(r2, loc.Multiplied(st.GetLocation_s(lab)), nombre(lab) or padre); return
        if st.IsAssembly_s(lab):
            ch = TDF_LabelSequence(); st.GetComponents_s(lab, ch)
            for i in range(1, ch.Length() + 1):
                walk(ch.Value(i), loc, padre)
            return
        sh = st.GetShape_s(lab).Moved(loc)
        b = Bnd_Box(); BRepBndLib.Add_s(sh, b); x0, y0, z0, x1, y1, z1 = b.Get()
        n = nombre(lab) or padre
        if not (x0 > 650 and y1 > 930 and y0 < 1100 and z0 < 260 and z1 > -260):
            return
        if not any(k in n for k in ('BPJ', 'HEB120', 'Riel', 'bolt')):
            return
        cyl = []
        e = TopExp_Explorer(sh, TopAbs_FACE)
        while e.More():
            fc = TopoDS.Face_s(e.Current()); s = BRepAdaptor_Surface(fc)
            if s.GetType() == GeomAbs_Cylinder:
                c = s.Cylinder(); p = c.Location(); d = c.Axis().Direction()
                fb = Bnd_Box(); BRepBndLib.Add_s(fc, fb)
                cyl.append(dict(r=round(c.Radius(), 3), p=[round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2)],
                                d=[round(d.X(), 3), round(d.Y(), 3), round(d.Z(), 3)], caja=[round(v, 2) for v in fb.Get()]))
            e.Next()
        out.append(dict(pieza=n, caja=[round(v, 2) for v in (x0, y0, z0, x1, y1, z1)], cilindros=cyl))

    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), '')
    json.dump(out, open(AQUI / 'geometria.json', 'w'), indent=1, ensure_ascii=False)
    print(len(out), 'sólidos')


if __name__ == '__main__':
    main(sys.argv[1])
