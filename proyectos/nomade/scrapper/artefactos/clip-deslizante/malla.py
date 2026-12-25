import json, sys
from leer import cargar, solidos, bb
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
o,_=cargar(sys.argv[1]); out=[]
cast=getattr(TopoDS,'Face_s',None) or getattr(TopoDS,'Face',None)
for n,sh in o:
  for s in solidos(sh):
    b=bb(s); BRepMesh_IncrementalMesh(s,.4,False,.35,False); T=[]
    e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=cast(e.Current()) if cast else e.Current(); l=TopLoc_Location(); t=BRep_Tool.Triangulation_s(f,l); tr=l.Transformation()
        N=[t.Node(i+1).Transformed(tr) for i in range(t.NbNodes())]
        for i in range(1,t.NbTriangles()+1):
            q=t.Triangle(i); I=[q.Value(1),q.Value(2),q.Value(3)]
            if f.Orientation()==TopAbs_REVERSED: I=I[::-1]
            # x hacia la punta del ala, y sobre el asiento, z a lo largo del puente (giro propio: x y z invertidos)
            for k in I: p=N[k-1]; T+= [round(530.5-p.X(),2), round(p.Y()-1218.65,2), round(-(p.Z()+2169),2)]
        e.Next()
    d=[b[i+3]-b[i] for i in range(3)]; near=lambda *v: all(abs(x-y)<.6 for x,y in zip(d,v))
    k='grapa' if near(80,12.7,64) or near(63.5,19.1,80) else 'bulon' if (abs(d[0]-39.2)<.5 or near(40,4,40)) else 'asiento' if near(150,6.35,200) else 'fijo'
    out.append([k,T])
json.dump(out,open('malla.json','w')); print([(k,len(t)//9) for k,t in out])
