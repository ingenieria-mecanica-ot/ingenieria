"""Agujeros (caras cilíndricas) de BS-G y BS-UT y chaflanes, en coordenadas globales del STEP."""
import sys, json
sys.path.insert(0, '/home/user/ingenieria/proyectos/nomade/scrapper/memorias/puente/lib')
import step_chapas as SC
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
doc = TDocStd_Document(TCollection_ExtendedString('d'))
r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
out = []
def walk(lab, loc, path):
    comps = TDF_LabelSequence(); 
    if st.IsAssembly_s(lab):
        st.GetComponents_s(lab, comps)
        for i in range(1, comps.Length()+1):
            c = comps.Value(i); ref = TDF_Label(); st.GetReferredShape_s(c, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(c)), path)
    else:
        n = SC.nombre(lab)
        if ('BS - G_' in n or 'BS - UT' in n or n.endswith('BS - G')) and 'BSR' not in n:
            sh = st.GetShape_s(lab).Moved(loc)
            b = Bnd_Box(); BRepBndLib.Add_s(sh, b); c = b.CornerMin(); C = b.CornerMax()
            if c.X() < 0 and c.Z() < 0:
                ex = TopExp_Explorer(sh, TopAbs_FACE); cyl = []
                while ex.More():
                    f = TopoDS.Face_s(ex.Current()); s = BRepAdaptor_Surface(f)
                    if s.GetType() == GeomAbs_Cylinder:
                        cy = s.Cylinder(); p = cy.Location(); a = cy.Axis().Direction()
                        cyl.append((round(cy.Radius(), 2), round(p.X(), 1), round(p.Z(), 1), (round(a.X(), 2), round(a.Y(), 2), round(a.Z(), 2))))
                    ex.Next()
                out.append(dict(n=n, bb=[c.X(), c.Y(), c.Z(), C.X(), C.Y(), C.Z()], cyl=sorted(set(cyl))))
top = TDF_LabelSequence(); st.GetFreeShapes(top)
for i in range(1, top.Length()+1):
    walk(top.Value(i), TopLoc_Location(), '')
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(out))
