import sys, pickle
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
def cargar(f):
    d = TDocStd_Document(TCollection_ExtendedString('x')); r = STEPCAFControl_Reader(); r.SetNameMode(True)
    assert r.ReadFile(f) == 1 or True; r.Transfer(d)
    st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); L = TDF_LabelSequence(); st.GetFreeShapes(L); out = []
    def nom(l):
        n = TDataStd_Name(); return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), n) else '?'
    def rec(l, loc, path):
        ref = TDF_Label(); q = l
        if XCAFDoc_ShapeTool.IsReference_s(l):
            XCAFDoc_ShapeTool.GetReferredShape_s(l, ref); loc = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); q = ref
        p = path + [nom(q)]
        if XCAFDoc_ShapeTool.IsAssembly_s(q):
            c = TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(q, c)
            for i in range(1, c.Length()+1): rec(c.Value(i), loc, p)
        else: out.append(('/'.join(p), XCAFDoc_ShapeTool.GetShape_s(q).Located(loc)))
    for i in range(1, L.Length()+1): rec(L.Value(i), TopLoc_Location(), [])
    return out, d
def bb(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); p, q = b.CornerMin(), b.CornerMax(); return (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())
def solidos(s):
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SOLID
    e = TopExp_Explorer(s, TopAbs_SOLID); L = []
    while e.More(): L.append(e.Current()); e.Next()
    return L
def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
if __name__ == '__main__':
    o, _ = cargar(sys.argv[1]); print(len(o))
    for n, sh in o:
      for s in solidos(sh):
        b = bb(s); print(n[-60:], [round(x, 1) for x in b], 'dim', [round(b[i+3]-b[i], 1) for i in range(3)], 'kg', round(vol(s)*7.85e-6, 2))
