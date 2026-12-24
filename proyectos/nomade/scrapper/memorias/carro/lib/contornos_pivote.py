"""Contornos de EN1, EN2 y EN3 en el plano X-Z de RISA, leídos del STEP del carro -> datos/contornos_pivote.json. Uso: contornos_pivote.py REGION.brep"""
import sys, json, numpy as np, figuras
from pathlib import Path
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepTools import BRepTools, BRepTools_WireExplorer
from OCP.TopoDS import TopoDS_Shape, TopoDS_Iterator, TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_WIRE, TopAbs_REVERSED
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line


def caras(s):
    e = TopExp_Explorer(s, TopAbs_FACE); m = (0, None)
    while e.More():
        f = TopoDS.Face_s(e.Current()); e.Next(); g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g); m = max(m, (g.Mass(), f), key=lambda q: q[0])
    f = m[1]; ext = BRepTools.OuterWire_s(f); e = TopExp_Explorer(f, TopAbs_WIRE); P, ag = [], []
    while e.More():
        w = TopoDS.Wire_s(e.Current()); e.Next(); x = BRepTools_WireExplorer(w, f); q, circ = [], []
        while x.More():
            k = x.Current(); c = BRepAdaptor_Curve(k); a, b = c.FirstParameter(), c.LastParameter(); r = c.GetType() == GeomAbs_Circle; N = 2 if c.GetType() == GeomAbs_Line else 40
            t = np.linspace(a, b, N); t = t[::-1] if k.Orientation() == TopAbs_REVERSED else t; q += [(c.Value(u).Z(), c.Value(u).Y() + 2300) for u in t[:-1]]
            if r: circ.append((c.Circle().Location().Z(), c.Circle().Location().Y() + 2300, c.Circle().Radius()))
            x.Next()
        if w.IsSame(ext): P = q
        else: ag.append(circ[0] if circ else q)
    return dict(P=np.round(P, 3).tolist(), ag=[np.round(a, 3).tolist() for a in ag])


if __name__ == '__main__':
    c = TopoDS_Shape(); BRepTools.Read_s(c, sys.argv[1], BRep_Builder()); it = TopoDS_Iterator(c); S = []
    while it.More():
        s = it.Value(); it.Next(); t = figuras.tri(s)
        if len(t): a = t.reshape(-1, 3); S.append((s, a.min(0), a.max(0)))
    pick = lambda y, z: next(s for s, lo, hi in S if abs(lo[1] - y) < 1 and abs(lo[2] - z) < 30 and hi[1] - lo[1] < 30)
    R = {k: caras(pick(*v)) for k, v in dict(EN1=(604.6, 2760), EN2=(625.4, 3075), EN3=(581, 3075)).items()}
    (Path(__file__).parents[1] / 'datos/contornos_pivote.json').write_text(json.dumps(R))
    for k, r in R.items(): q = np.array(r['P']); print(k, len(q), q.min(0), q.max(0), r['ag'], q[:: max(1, len(q) // 14)].tolist())
