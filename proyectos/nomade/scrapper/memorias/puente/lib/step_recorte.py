import sys,pickle
sys.path.insert(0,'lib')
from step_vista import *
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
f=sys.argv[1];C=[float(x) for x in sys.argv[2:5]];R=float(sys.argv[5])
doc=TDocStd_Document(TCollection_ExtendedString('d'))
r=STEPCAFControl_Reader();r.SetNameMode(True);print(r.ReadFile(f));r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());out=[]
def walk(lab,loc):
    if st.IsReference_s(lab):
        ref=TDF_Label();st.GetReferredShape_s(lab,ref);return walk(ref,loc.Multiplied(st.GetLocation_s(lab)))
    if st.IsAssembly_s(lab):
        q=TDF_LabelSequence();st.GetComponents_s(lab,q)
        for i in range(1,q.Length()+1): walk(q.Value(i),loc)
        return
    sh=st.GetShape_s(lab).Moved(loc);b=Bnd_Box();BRepBndLib.Add_s(sh,b)
    if b.IsVoid(): return
    v=b.Get()
    if all(v[i]<C[i]+R and v[i+3]>C[i]-R for i in range(3)): out.append((nombre(lab),sh,v))
q=TDF_LabelSequence();st.GetFreeShapes(q)
for i in range(1,q.Length()+1): walk(q.Value(i),TopLoc_Location())
bb=BRep_Builder();c=TopoDS_Compound();bb.MakeCompound(c)
for n,s,v in out: bb.Add(c,s);print(n,[round(x) for x in v])
BRepTools.Write_s(c,'/tmp/nodo.brep');pickle.dump([n for n,_,_ in out],open('/tmp/nodo_n.pkl','wb'))
