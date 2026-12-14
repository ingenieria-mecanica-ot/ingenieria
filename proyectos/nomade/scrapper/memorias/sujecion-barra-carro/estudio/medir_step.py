"""Mide en el STEP 10.03 (7 dic) la barra □2¼″ (Riel 2.25in), el HEB 120 (Lateral HEB120) y los refuerzos del ala (R - AL*).
Uso: python3 -I medir_step.py <scrapper.step> salida.json"""
import sys, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_Label
from OCP.OCP.collections import Sequence_TDF_Label as TDF_LabelSequence

from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
def name(lab):
    n = TDataStd_Name(); return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else ''
OUT = []
CLAVES = ('Riel 2.25', 'HEB120', 'R - AL')
def walk(lab, loc, ruta):
    nm = name(lab)
    if st.IsReference_s(lab):
        ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
        walk(ref, loc.Multiplied(st.GetLocation_s(lab)), ruta + [nm]); return
    if st.IsAssembly_s(lab):
        ch = TDF_LabelSequence(); st.GetComponents_s(lab, ch)
        for i in range(1, ch.Length() + 1): walk(ch.Value(i), loc, ruta + [nm])
        return
    full = ' / '.join(x for x in ruta + [nm] if x)
    if not any(k in full for k in CLAVES): return
    sh = st.GetShape_s(lab).Moved(loc)
    ex = TopExp_Explorer(sh, TopAbs_SOLID)
    while ex.More():
        s = ex.Current(); b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False)
        g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
        OUT.append(dict(n=full[-90:], box=[round(v, 2) for v in (b.CornerMin().X(), b.CornerMin().Y(), b.CornerMin().Z(), b.CornerMax().X(), b.CornerMax().Y(), b.CornerMax().Z())], vol=round(g.Mass(), 0)))
        ex.Next()

top = TDF_LabelSequence(); st.GetFreeShapes(top)
for i in range(1, top.Length() + 1): walk(top.Value(i), TopLoc_Location(), [])
json.dump(OUT, open(sys.argv[2], 'w'), indent=0)
print(len(OUT))
