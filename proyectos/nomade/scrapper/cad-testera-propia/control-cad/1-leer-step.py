import sys,pickle
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
S='/tmp/claude-0/-home-user/8caa998a-20c3-5338-bd70-8584c4638052/scratchpad/ctl/'
d=TDocStd_Document(TCollection_ExtendedString('x')); r=STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(S+'c.step'); r.Transfer(d)
T=XCAFDoc_DocumentTool.ShapeTool_s(d.Main())
def nom(l):
    a=TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
out=[]; vols={}
def baja(l,loc,cam):
    ref=TDF_Label(); q=l
    if XCAFDoc_ShapeTool.IsReference_s(l): XCAFDoc_ShapeTool.GetReferredShape_s(l,ref); q=ref; loc=loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l))
    n=nom(q) or nom(l)
    if XCAFDoc_ShapeTool.IsAssembly_s(q):
        s=TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(q,s)
        for i in range(1,s.Length()+1): baja(s.Value(i),loc,cam+[n])
        return
    k=q.Tag(); sh=XCAFDoc_ShapeTool.GetShape_s(q)
    if k not in vols:
        g=GProp_GProps(); BRepGProp.VolumeProperties_s(sh,g); c=g.CentreOfMass(); vols[k]=(g.Mass(),(c.X(),c.Y(),c.Z())); BRepTools.Write_s(sh,f'{S}p{k}.brep')
    t=loc.Transformation(); M=[[t.Value(i,j) for j in range(1,5)] for i in range(1,4)]; out.append((n,cam,k,vols[k][0],vols[k][1],M))
s=TDF_LabelSequence(); T.GetFreeShapes(s)
for i in range(1,s.Length()+1): baja(s.Value(i),TopLoc_Location(),[])
pickle.dump(out,open(S+'c.pkl','wb')); print(len(out),len(vols))
