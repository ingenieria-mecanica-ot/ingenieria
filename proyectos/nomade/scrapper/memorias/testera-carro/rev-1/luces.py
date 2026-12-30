"""Luces entre el KL2 real de Lentax (los dos: el derecho y el girado 180°) y la testera. Uso: python3 luces.py <brep V8> <kl2.brep>"""
import sys, numpy as np, vtk
from scipy.spatial import cKDTree
from vtk.util.numpy_support import numpy_to_vtk as n2v
import testera as t
def malla(s, tol): V, F = s.tessellate(tol, .4); return np.array([p.toTuple() for p in V]), np.array(F)
def puntos(V, F, paso):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = np.maximum(1, (A / paso**2).astype(int)); i = np.repeat(np.arange(len(F)), n)
    g = np.random.default_rng(1); u = np.sqrt(g.random(len(i)))[:, None]; w = g.random(len(i))[:, None]; return np.vstack([V, (1 - u) * a[i] + u * (1 - w) * b[i] + u * w * c[i]])
def dist(V, F):
    p = vtk.vtkPolyData(); q = vtk.vtkPoints(); q.SetData(n2v(V, deep=1)); p.SetPoints(q); c = vtk.vtkCellArray()
    for f in F: c.InsertNextCell(3, [int(x) for x in f])
    p.SetPolys(c); d = vtk.vtkImplicitPolyDataDistance(); d.SetInput(p); return d
T = t.testera(True, sys.argv[1]); R = t.riel()
for lado, K in zip(('derecho', 'izquierdo'), t.kl2(sys.argv[2])):
    b = K.BoundingBox(); print(lado, f'x {b.xmin:.0f} a {b.xmax:.0f}; y {b.ymin:.0f} a {b.ymax:.0f}; z {b.zmin:.1f} a {b.zmax:.1f}'); P = puntos(*malla(K, .8), 4.)
    for k, v in {**T, **R}.items():
        if (k.endswith('·2') if lado == 'derecho' else (not k.endswith('·2') and k + ' ·2' in T)): continue
        q = v.BoundingBox(); m = 25; S = P[(P[:, 0] > q.xmin - m) & (P[:, 0] < q.xmax + m) & (P[:, 1] > q.ymin - m) & (P[:, 1] < q.ymax + m) & (P[:, 2] > q.zmin - m) & (P[:, 2] < q.zmax + m)]
        if not len(S): continue
        V, F = malla(v, .4); dd = cKDTree(puntos(V, F, 6)).query(S)[0]; S = S[dd < 30]
        if not len(S): continue
        S = S[np.argsort(cKDTree(puntos(V, F, 6)).query(S)[0])[:4000]]; f = dist(V, F); d = min(f.EvaluateFunction(p) for p in S)
        if d < 25: print(f'   {k}: {d:.1f}', 'CHOCA' if d < -.3 else '')
