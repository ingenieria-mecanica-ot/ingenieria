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

# ---- sección del HEB 120 (riel del carro): corte a z = -5000 y medidas del contorno
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line
from OCP.TopoDS import TopoDS
SOLHEB = []
def walk2(lab, loc):
    if st.IsReference_s(lab):
        ref = TDF_Label(); st.GetReferredShape_s(lab, ref); walk2(ref, loc.Multiplied(st.GetLocation_s(lab))); return
    if st.IsAssembly_s(lab):
        ch = TDF_LabelSequence(); st.GetComponents_s(lab, ch)
        for i in range(1, ch.Length() + 1): walk2(ch.Value(i), loc)
        return
    if 'HEB120' in name(lab): SOLHEB.append(st.GetShape_s(lab).Moved(loc))
for i in range(1, top.Length() + 1): walk2(top.Value(i), TopLoc_Location())
heb = [s for s in SOLHEB if True][0]
sec = BRepAlgoAPI_Section(heb, gp_Pln(gp_Pnt(0, 0, -5000), gp_Dir(0, 0, 1))); sec.Build()
ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE); xs, ys, radios = set(), set(), set()
while ex.More():
    c = BRepAdaptor_Curve(TopoDS.Edge(ex.Current()))
    if c.GetType() == GeomAbs_Circle: radios.add(round(c.Circle().Radius(), 2))
    elif c.GetType() == GeomAbs_Line:
        p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        if abs(p0.X() - p1.X()) < 1e-6: xs.add(round(p0.X(), 2))
        if abs(p0.Y() - p1.Y()) < 1e-6: ys.add(round(p0.Y(), 2))
    ex.Next()
print('x verticales', sorted(xs)); print('y horizontales', sorted(ys)); print('radios', sorted(radios))
