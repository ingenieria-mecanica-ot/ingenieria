"""Tesela un STEP de SolidWorks (XCAF) por prototipo y guarda instancias con su matriz.
Uso: python mesh.py in.STEP out.json defl
Salida: {protos:{nombre:{v:b64 float32 mm, f:b64 uint32}}, inst:[{n,p,m:[12]}]}"""
import sys, json, base64, numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.OCP.collections import Sequence_TDF_Label as Seq
from OCP.TDF import TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TCollection import TCollection_ExtendedString
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
doc=TDocStd_Document(TCollection_ExtendedString('d'))
r=STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); D=float(sys.argv[3])
def nm(l):
    n=TDataStd_Name(); return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else ''
protos={}; inst=[]
def tess(sh,DD=None):
    DD=DD or D; BRepTools.Clean_s(sh); BRepMesh_IncrementalMesh(sh, DD, False, 0.6 if DD==D else 1.2, True); V=[]; F=[]; n0=0
    e=TopExp_Explorer(sh, TopAbs_FACE)
    while e.More():
        fc=TopoDS.Face(e.Current()) if not hasattr(TopoDS,"Face_s") else TopoDS.Face_s(e.Current()); loc=TopLoc_Location(); t=(BRep_Tool.Triangulation_s if hasattr(BRep_Tool,"Triangulation_s") else BRep_Tool.Triangulation)(fc, loc)
        if t is not None:
            tr=loc.Transformation(); rev=fc.Orientation()==TopAbs_REVERSED
            for i in range(1,t.NbNodes()+1):
                p=t.Node(i).Transformed(tr); V.append((p.X(),p.Y(),p.Z()))
            for i in range(1,t.NbTriangles()+1):
                a,b,c=t.Triangle(i).Get(); F.append((a-1+n0,c-1+n0,b-1+n0) if rev else (a-1+n0,b-1+n0,c-1+n0))
            n0=len(V)
        e.Next()
    if len(F)>12000 and DD==D: return tess(sh,D*6)
    V=np.round(np.array(V)*2); assert np.abs(V).max()<32767
    return {'v':base64.b64encode(V.astype('<i2').tobytes()).decode(),'f':base64.b64encode(np.array(F,'<u2' if len(V)<65536 else '<u4').tobytes()).decode(),'nt':len(F),'w':2 if len(V)<65536 else 4}
def walk(l,loc,path):
    name=nm(l)
    if st.IsAssembly_s(l):
        c=Seq(); st.GetComponents_s(l,c)
        for i in range(1,c.Length()+1):
            cl=c.Value(i); ref=TDF_Label(); st.GetReferredShape_s(cl,ref)
            walk(ref,loc.Multiplied(st.GetLocation_s(cl)),path+[name])
    else:
        if len(sys.argv)>4:
            z0,z1,y0=map(float,sys.argv[4].split(','))
            if any(k in name for k in ('KBP','KBR','circlip','Circlip','washer','Washer','nut','screw','bolt')): return
            b=Bnd_Box(); BRepBndLib.Add_s(st.GetShape_s(l).Moved(loc),b,False); m,M=b.CornerMin(),b.CornerMax()
            if M.Z()<z0 or m.Z()>z1 or M.Y()<y0: return
        if name not in protos: protos[name]=tess(st.GetShape_s(l))
        T=loc.Transformation(); m=[T.Value(i,j) for i in (1,2,3) for j in (1,2,3,4)]
        inst.append({'n':name,'p':'/'.join(path[1:]),'m':[round(x,4) for x in m]})
labs=Seq(); st.GetFreeShapes(labs)
for i in range(1,labs.Length()+1): walk(labs.Value(i),TopLoc_Location(),[])
json.dump({'protos':protos,'inst':inst},open(sys.argv[2],'w'))
print('protos',len(protos),'inst',len(inst),'tri',sum(p['nt'] for p in protos.values()))
