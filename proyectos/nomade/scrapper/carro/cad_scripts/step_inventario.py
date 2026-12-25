import sys, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.OCP.collections import Sequence_TDF_Label as Seq
from OCP.TDF import TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TCollection import TCollection_ExtendedString
from OCP.TopLoc import TopLoc_Location
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
doc=TDocStd_Document(TCollection_ExtendedString('d'))
r=STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
def nm(l):
    n=TDataStd_Name()
    return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else ''
out=[]; props={}
def walk(l,loc,path):
    name=nm(l)
    if st.IsAssembly_s(l):
        c=Seq(); st.GetComponents_s(l,c)
        for i in range(1,c.Length()+1):
            cl=c.Value(i); ref=TDF_Label(); st.GetReferredShape_s(cl,ref)
            walk(ref,loc.Multiplied(st.GetLocation_s(cl)),path+[name])
    else:
        s=st.GetShape_s(l).Moved(loc); b=Bnd_Box(); BRepBndLib.Add_s(s,b,False)
        m,M=b.CornerMin(),b.CornerMax()
        if name not in props:
            g=GProp_GProps(); BRepGProp.VolumeProperties_s(st.GetShape_s(l),g); props[name]=g.Mass()
        out.append(dict(n=name,p='/'.join(path[1:]),bb=[round(v,1) for v in (m.X(),m.Y(),m.Z(),M.X(),M.Y(),M.Z())],vol=round(props[name])))
labs=Seq(); st.GetFreeShapes(labs)
for i in range(1,labs.Length()+1): walk(labs.Value(i),TopLoc_Location(),[])
json.dump(out,open(sys.argv[2],'w'))
print(len(out))
