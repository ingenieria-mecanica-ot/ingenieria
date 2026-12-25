"""Solidos de un STEP de union: volumen y caja en ejes de IDEA del nudo. python3 caja.py f.step cx cy"""
import sys
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
r=STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); e=TopExp_Explorer(r.OneShape(),TopAbs_SOLID)
cx,cy=map(float,sys.argv[2:4]); L=[]
while e.More():
    s=e.Current(); e.Next(); b=Bnd_Box(); BRepBndLib.AddOptimal_s(s,b,False,False); x0,y0,z0,x1,y1,z1=b.Get(); g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g)
    L.append(((-z1,-z0),(cx-x1,cx-x0),(y0-cy,y1-cy),g.Mass()))
for X,Y,Z,v in sorted(L,key=lambda q:-q[3]):
    if v>25000: print(' '.join(f'[{a:7.1f},{b:7.1f}]' for a,b in(X,Y,Z)),'V',round(v))
