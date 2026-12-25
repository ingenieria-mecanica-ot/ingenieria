"""Tubos de NS-10a: eje, inicio sobre el eje (desde X=119) y ranura. Ejes IDEA."""
import sys, numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_VERTEX, TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
r=STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); e=TopExp_Explorer(r.OneShape(),TopAbs_SOLID)
cx,cy=750,975
T=lambda p:np.array([-p.Z(),cx-p.X(),p.Y()-cy])
D={'DBA':[.807,.5906,0],'DPA':[.7247,0,-.6891],'DVA':[0,.6097,-.7926],'T':[0,1,0],'C':[0,0,-1]}
while e.More():
    s=e.Current(); e.Next(); g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); V=g.Mass(); c=T(g.CentreOfMass())
    v=[]; q=TopExp_Explorer(s,TopAbs_VERTEX)
    while q.More(): v.append(T(BRep_Tool.Pnt_s(TopoDS.Vertex_s(q.Current())))); q.Next()
    v=np.array(v); f=TopExp_Explorer(s,TopAbs_FACE); H=[]
    while f.More():
        F=TopoDS.Face_s(f.Current()); f.Next(); a=BRepAdaptor_Surface(F)
        if a.GetType()==GeomAbs_Plane:
            n=a.Plane().Axis().Direction(); gg=GProp_GProps(); BRepGProp.SurfaceProperties_s(F,gg); H.append((gg.Mass(),np.array([-n.Z(),-n.X(),n.Y()]),T(gg.CentreOfMass())))
    if V<150000 or len(H)<10: continue
    for k,d in D.items():
        d=np.array(d)/np.linalg.norm(d)
        lat=[h for h in H if abs(h[1]@d)<2e-3]
        if sum(h[0] for h in lat)<.9*sum(h[0] for h in H) or abs(np.linalg.eigh(np.cov(v.T))[1][:,-1]@d)<.99: continue
        o=np.array([119.,0,0]); w=c-o; perp=w-(w@d)*d
        st=v@d-o@d; print(k,'V',round(V),'eje pasa a',perp.round(1),'de (119,0,0); vertices sobre eje',sorted(set(st.round(1)))[:14])
