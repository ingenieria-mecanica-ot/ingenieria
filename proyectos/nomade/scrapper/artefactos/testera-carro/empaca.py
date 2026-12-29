"""Mallas del visor: python3 empaca.py <mallas-motriz.json> <mallas-conducida.json> <carpeta brep V8> <kl2.brep>. Escribe lib/mallas.js."""
import sys, json, base64, glob, re
from pathlib import Path
import numpy as np, cadquery as cq
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / 'memorias/testera-carro/rev-1'))
import testera as t
def pk(v, f, kg=0):                                     # x global, z desde el eje de la testera, en décimas de mm
    v = np.asarray(v, float).reshape(-1, 3) - [0, 0, t.Z0]; f = np.asarray(f)
    q, i = np.unique(np.round(v * 10).astype('<i2'), axis=0, return_inverse=True); f = i.reshape(-1)[f].reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return dict(v=base64.b64encode(q.tobytes()).decode(), f=base64.b64encode(f.astype('<u4').tobytes()).decode(), kg=kg)
def dec(v, f, n):                                       # reduce mallas grandes a unos n triángulos
    import vtk; from vtk.util.numpy_support import numpy_to_vtk as a, vtk_to_numpy as b, numpy_to_vtkIdTypeArray as c
    v = np.asarray(v, float).reshape(-1, 3); f = np.asarray(f).reshape(-1, 3)
    q, i = np.unique(v.round(2), axis=0, return_inverse=True); f = i.reshape(-1)[f]
    if len(f) <= n: return q.ravel(), f.ravel()
    p = vtk.vtkPolyData(); t_ = vtk.vtkPoints(); t_.SetData(a(q, deep=1)); p.SetPoints(t_); k = vtk.vtkCellArray()
    k.SetCells(len(f), c(np.c_[np.full(len(f), 3), f].astype(np.int64).ravel(), deep=1)); p.SetPolys(k)
    d = vtk.vtkQuadricDecimation(); d.SetInputData(p); d.SetTargetReduction(1 - n / len(f)); d.Update(); o = d.GetOutput()
    return b(o.GetPoints().GetData()).ravel(), b(o.GetPolys().GetData()).reshape(-1, 4)[:, 1:].ravel()
def ma(s, tol, ang=.4):
    p, f = s.tessellate(tol, ang); return [c for a in p for c in (a.x, a.y, a.z)], [i for a in f for i in a]
A, B = (json.loads(Path(p).read_text()) for p in sys.argv[1:3]); O = {k: pk(*dec(v['v'], v['t'], 9000), v['kg']) if k.startswith('Rodam') else pk(v['v'], v['t'], v['kg']) for k, v in A.items()}
for k in ('Eje', 'Base del larguero', 'Fondo', 'Diafragmas', 'Tapa exterior', 'Anillo Seeger exterior', 'Alma exterior', 'Pared lateral exterior'): O[k + ' (conducida)'] = pk(B[k]['v'], B[k]['t'], B[k]['kg'])
K = t.kl2(sys.argv[4]); O['KL2'] = pk(*dec(*ma(K[0], 1.5, .7), 30000), 108); O['KL2 girado'] = pk(*dec(*ma(K[1], 1.5, .7), 30000), 108)
G = {}
for p in sorted(glob.glob(sys.argv[3] + '/*.brep')):
    n = Path(p).name; g = 'Motorreductor F2T3 (hoy)' if 'LENTAX' in n else 'Rueda Demag DRS 200 (hoy)' if 'DRS' in n else 'Garra antivuelco (hoy)' if re.search('TT(8|12|15)-', n) else 'Bridas (hoy)' if 'UT' in n else None if 'TE' in n else 'Testera (hoy)'
    if not g: continue
    s = cq.Shape.importBrep(p); b = s.BoundingBox()
    if n and abs((b.zmin + b.zmax) / 2) > 1e4: s = s.scale(1 / 25.4)
    v, f = ma(s, 1.5, .6); a = G.setdefault(g, [[], []]); o = len(a[0]) // 3; a[0] += v; a[1] += [i + o for i in f]
for g, (v, f) in G.items(): m = np.array(v).reshape(-1, 3); print(g, m.min(0).round(), m.max(0).round()); O[g] = pk(*dec(v, f, 40000))
(H / 'lib/mallas.js').write_text('window.MALLAS=' + json.dumps(O)); print(len(O), (H / 'lib/mallas.js').stat().st_size)
