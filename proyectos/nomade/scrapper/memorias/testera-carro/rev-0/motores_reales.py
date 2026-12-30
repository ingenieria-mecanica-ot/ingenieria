"""Monta el STEP real de Lentax (KL2 o F2T3, eje hueco con patas, motor 90) en el cabezal de cabezal_tapas.py y controla choques y luces.
Uso: python3 motores_reales.py <brep> <salida> kl2 <kl2.brep> <f2.brep>. Los brep salen del STEP importado; escala 25.4 (KL2) y 1000 (F2T3) a mm."""
import sys, pickle
import numpy as np, vtk
from pathlib import Path
from scipy.spatial import cKDTree
from vtk.util.numpy_support import numpy_to_vtk as n2v
import cabezal_tapas as t
from cabezal_tapas import cq, caja, cil, vy, X0, Z1, LE, sh
from OCP.gp import gp_Trsf

def lleva(ruta, k, M):
    s = cq.Shape.importBrep(ruta).scale(1 / k); T = gp_Trsf(); T.SetValues(*[float(a) for f in M for a in f])
    assert abs(np.linalg.det(np.array(M)[:, :3]) - 1) < 1e-9
    return s.moved(cq.Location(T))
ZK, ZF = Z1 + 105, Z1 + 220
REAL = {'KL2': lleva(sys.argv[4], 25.4, [(0, 1, 0, X0 - 1960.3), (0, 0, 1, 6020.3), (1, 0, 0, ZK - 18457.45)]),          # motor paralelo al riel, patas abajo (H1a)
        'F2T3': lleva(sys.argv[5], 1000., [(0, 0, -1, X0 - 160.3), (0, -1, 0, 0), (-1, 0, 0, ZF)])}                      # acostado, oreja a 278 mm del eje
def malla(s, tol=.4):
    V, F = s.tessellate(tol, .4); return np.array([p.toTuple() for p in V]), np.array(F)
def puntos(V, F, paso=2.5):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    n = np.maximum(1, (A / paso**2).astype(int)); i = np.repeat(np.arange(len(F)), n); g = np.random.default_rng(1); u = np.sqrt(g.random(len(i)))[:, None]; w = g.random(len(i))[:, None]
    return (1 - u) * a[i] + u * (1 - w) * b[i] + u * w * c[i]
def poly(V, F):
    p = vtk.vtkPolyData(); q = vtk.vtkPoints(); q.SetData(n2v(V, deep=1)); p.SetPoints(q); c = vtk.vtkCellArray()
    for f in F: c.InsertNextCell(3, [int(x) for x in f])
    p.SetPolys(c); return p
def firmada(P, V, F):
    """distancia con signo de cada punto a la pieza (negativa = adentro)"""
    f = vtk.vtkImplicitPolyDataDistance(); f.SetInput(poly(V, F)); return np.array([f.EvaluateFunction(p) for p in P])
if __name__ == '__main__':
    out = Path(sys.argv[2]); fijo = {}
    for k, v in sh.items():
        if k not in ('Reductor', 'Motor'):
            for i, q in enumerate(v): fijo[f'{k} {i}'] = malla(q)
    for n, s in REAL.items():
        b = s.BoundingBox(); print(f'== {n}: x {b.xmin - X0:.0f} a {b.xmax - X0:.0f} del eje; y {b.ymin:.0f} a {b.ymax:.0f}; sobresale de la pared {b.zmax - LE[1]:.0f} mm; luz a la pared {b.zmin - LE[1]:.1f}')
        VM, FM = malla(s); P = puntos(VM, FM)
        for k, (V, F) in fijo.items():
            if n == 'F2T3' and 'lanchuela' in k: continue
            if (V.max(0) < P.min(0) - 25).any() or (V.min(0) > P.max(0) + 25).any(): continue
            pn = P[((P > V.min(0) - 25) & (P < V.max(0) + 25)).all(1)]
            d = firmada(pn[cKDTree(puntos(V, F, 6)).query(pn)[0] < 32], V, F)
            if len(d) and d.min() < 25: print(f'   {k}: luz {d.min():.1f}', 'CHOCA' if d.min() < -.3 else '')
    pickle.dump({'fijo': fijo, **{n: malla(s, .8) for n, s in REAL.items()}}, open(out / 'reales.pkl', 'wb'))
