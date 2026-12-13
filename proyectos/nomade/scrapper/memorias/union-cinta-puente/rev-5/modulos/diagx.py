# Lee el STEP del scrapper, guarda (nombre, bbox) de cada sólido en JSON.
import sys, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TCollection import TCollection_ExtendedString
from OCP.OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.gp import gp_Pnt
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True)
assert r.ReadFile(sys.argv[1]) == 1
r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
out = []
def name(lab):
    n = TDataStd_Name()
    return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else ''
def walk(lab, loc, path):
    nm = name(lab)
    if st.IsReference_s(lab):
        ref = st.GetShape_s(lab); l2 = loc.Multiplied(st.GetLocation_s(lab))
        from OCP.TDF import TDF_Label
        rl = TDF_Label(); st.GetReferredShape_s(lab, rl); walk(rl, l2, path + [nm]); return
    if st.IsAssembly_s(lab):
        seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
        for i in range(1, seq.Length() + 1): walk(seq.Value(i), loc, path + [nm])
        return
    if 'Diagonal' not in nm: return
    sh = st.GetShape_s(lab).Moved(loc)
    ex = TopExp_Explorer(sh, TopAbs_SOLID); k = 0
    while ex.More():
        b = Bnd_Box(); BRepBndLib.Add_s(ex.Current(), b); p0, p1 = b.CornerMin(), b.CornerMax(); x0,y0,z0,x1,y1,z1 = p0.X(),p0.Y(),p0.Z(),p1.X(),p1.Y(),p1.Z()
        rec=['/'.join(p for p in path + [nm] if p), round(x0), round(x1), round(y0), round(y1), round(z0), round(z1)]
        for sx in (1,-1):
            bx = BRepPrimAPI_MakeBox(gp_Pnt(x0-10, 0, min(sx*437,sx*488)), gp_Pnt(x1+10, 600, max(sx*437,sx*488))).Shape()
            cm = BRepAlgoAPI_Common(ex.Current(), bx); cm.Build()
            b2 = Bnd_Box(); BRepBndLib.Add_s(cm.Shape(), b2)
            rec.append(None if b2.IsVoid() else [round(b2.CornerMin().X()), round(b2.CornerMax().X()), round(b2.CornerMin().Y()), round(b2.CornerMax().Y())])
        out.append(rec)
        k += 1; ex.Next()
roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
for i in range(1, roots.Length() + 1): walk(roots.Value(i), TopLoc_Location(), [])
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), 'sólidos')
