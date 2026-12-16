"""Medición en el STEP 10.03 (7 dic 2026): caras cilíndricas (agujeros) y cajas de las piezas cerca de la llave ES/HS.
Uso: python3 step_agujeros.py <scrapper.step> <salida.pkl>. Los valores medidos están copiados en calc.py (GEOMETRÍA)."""
import sys, pickle, numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopoDS import TopoDS
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def nombre(lab):
    a = TDataStd_Name(); return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ''
doc = TDocStd_Document(TCollection_ExtendedString('d'))
r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
out = []
def walk(lab, loc, pn):
    if st.IsReference_s(lab):
        ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
        walk(ref, loc.Multiplied(st.GetLocation_s(lab)), nombre(lab) or pn); return
    if st.IsAssembly_s(lab):
        seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
        for i in range(1, seq.Length()+1): walk(seq.Value(i), loc, pn)
        return
    sh = st.GetShape_s(lab).Moved(loc)
    ex = TopExp_Explorer(sh, TopAbs_SOLID)
    while ex.More():
        so = ex.Current(); ex.Next()
        b = Bnd_Box(); BRepBndLib.Add_s(so, b); bb = b.Get()
        lo, hi = np.array(bb[:3]), np.array(bb[3:])
        # región: lateral x 600..900, y 0..1100, z -400..400
        if hi[0] < 600 or lo[0] > 900 or hi[1] < 0 or lo[1] > 1100 or hi[2] < -400 or lo[2] > 400: continue
        cyl = []
        fe = TopExp_Explorer(so, TopAbs_FACE)
        while fe.More():
            fa = TopoDS.Face_s(fe.Current()); fe.Next()
            s = BRepAdaptor_Surface(fa)
            if s.GetType() == GeomAbs_Cylinder:
                c = s.Cylinder(); p = c.Location(); dd = c.Axis().Direction()
                cyl.append((c.Radius(), p.X(), p.Y(), p.Z(), dd.X(), dd.Y(), dd.Z()))
        out.append((nombre(lab) or pn, lo, hi, cyl))
roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
for i in range(1, roots.Length()+1): walk(roots.Value(i), TopLoc_Location(), '')
pickle.dump(out, open(sys.argv[2], 'wb'))
print(len(out))
