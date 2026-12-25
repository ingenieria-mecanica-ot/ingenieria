"""Punta de cada barra de un STEP de nudo: distancia del nudo al vertice mas cercano sobre el eje de la barra (mm).
El nudo se busca como el punto por donde pasan los ejes de las barras. Junta esas puntas con las chapas de contornos.py en un .json.
Uso: python3 puntas_cad.py <archivo.STEP> <contornos.json> <salida.json> [x y z del nudo]"""
import json, sys
import numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_VERTEX, TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

r = STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); B = []
while e.More():
    s = e.Current(); e.Next(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); V = g.Mass()
    if V < 1e5: continue
    v = []; q = TopExp_Explorer(s, TopAbs_VERTEX)
    while q.More(): p = BRep_Tool.Pnt_s(TopoDS.Vertex_s(q.Current())); v.append((p.X(), p.Y(), p.Z())); q.Next()
    H = []; f = TopExp_Explorer(s, TopAbs_FACE)
    while f.More():
        F = TopoDS.Face_s(f.Current()); f.Next(); a = BRepAdaptor_Surface(F)
        if a.GetType() == GeomAbs_Plane:
            n = a.Plane().Axis().Direction(); gg = GProp_GProps(); BRepGProp.SurfaceProperties_s(F, gg); H.append((gg.Mass(), np.array([n.X(), n.Y(), n.Z()])))
    if len(H) < 6: continue
    v = np.array(v); A = sorted(H, key=lambda h: -h[0]); a = A[0][1]                                  # cara mayor y su perpendicular mas grande
    b = next((n for m, n in A if abs(n @ a) < .02), None)
    if b is None: continue
    d = np.cross(a, b); U = np.column_stack([d, a, b]) / 1.0; U[:, 0] /= np.linalg.norm(d)
    d = U[:, 0]                                                    # eje: perpendicular a las caras laterales
    m = np.ptp(v @ U, axis=0); lat = v @ U[:, 1:]
    if m[0] < 1.2 * m[1:].max() or m[1:].min() < 30: continue
    B.append((d, v, m, U[:, 1:] @ ((lat.max(0) + lat.min(0)) / 2), V))
if len(sys.argv) > 4: N = np.array(list(map(float, sys.argv[4:7])))
else:
    K = [np.eye(3) - np.outer(b[0], b[0]) for b in B]; N = np.linalg.lstsq(sum(K), sum(k @ b[3] for k, b in zip(K, B)), rcond=None)[0]
print('nudo', N.round(1)); BB = []
for d, v, m, c, V in B:
    t = (v - N) @ d
    if abs(t.max()) < abs(t.min()): d, t = -d, -t
    u = c - N; u = u - (u @ d) * d
    print('  eje', d.round(3), 'seccion', m[1:].round(1), 'punta', round(t.min(), 1), 'fin', round(t.max(), 1), 'desvio del eje', u.round(1))
    BB.append(dict(eje=d.round(5).tolist(), seccion=m[1:].round(1).tolist(), punta=round(float(t.min()), 1), fin=round(float(t.max()), 1), desvio=u.round(1).tolist()))
T = (6.35, 9.525, 12.7, 15.875, 19.05, 31.75)
ch = [dict(t=round(q['t'], 2), normal=np.round(q['normal'], 4).tolist(), v=(np.array(q['contorno']) - N).round(2).tolist()) for q in json.load(open(sys.argv[2])) if min(abs(q['t'] - x) for x in T) < .06]
json.dump(dict(step=sys.argv[1].split('/')[-1], nudo=N.round(2).tolist(), barras=BB, chapas=ch), open(sys.argv[3], 'w')); print(len(ch), 'chapas')
