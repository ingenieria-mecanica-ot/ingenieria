"""Geometría de los nudos del carro (NC-01 a NC-19) medida en los STEP, cruzada con las barras de RISA V15.
Uso: python3 geo.py <carpeta con los STEP NC-xx> <P.pkl RISA V15> <salida.json>
Ejes: X, Y, Z de RISA = Z, X, Y + 2300 del STEP."""
import sys, glob, os, json, pickle
import numpy as np
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / 'puente' / 'lib')]
from step_vista import *
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.BRepTools import BRepTools_WireExplorer, BRepTools
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Line
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_VERTEX, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps


def g(p): return np.array([p[2], p[0], p[1] + 2300.0])


def leer(f):
    doc = TDocStd_Document(TCollection_ExtendedString('d')); r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(f); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); q = TDF_LabelSequence(); st.GetFreeShapes(q); out = []
    for i in range(1, q.Length() + 1):
        e = TopExp_Explorer(st.GetShape_s(q.Value(i)), TopAbs_SOLID)
        while e.More(): out.append(TopoDS.Solid_s(e.Current())); e.Next()
    return out


def caras(s):
    e = TopExp_Explorer(s, TopAbs_FACE); o = []
    while e.More():
        f = TopoDS.Face_s(e.Current()); e.Next(); a = BRepAdaptor_Surface(f)
        if a.GetType() != GeomAbs_Plane: continue
        P = a.Plane(); n = P.Axis().Direction(); n = np.array([n.Z(), n.X(), n.Y()])
        if f.Orientation() == TopAbs_REVERSED: n = -n
        if not P.Position().Direct(): n = -n
        gp = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, gp); c = gp.CentreOfMass()
        o.append(dict(f=f, n=n, A=gp.Mass(), c=g((c.X(), c.Y(), c.Z()))))
    return o


def vertices(s):
    e = TopExp_Explorer(s, TopAbs_VERTEX); o = []
    while e.More(): p = BRep_Tool.Pnt_s(TopoDS.Vertex_s(e.Current())); o.append(g((p.X(), p.Y(), p.Z()))); e.Next()
    return np.array(o)


def contorno(f):
    w = BRepTools.OuterWire_s(f); x = BRepTools_WireExplorer(w, f); o = []
    while x.More():
        p = BRep_Tool.Pnt_s(x.CurrentVertex()); o.append(g((p.X(), p.Y(), p.Z())))
        c = BRepAdaptor_Curve(x.Current())
        if c.GetType() != GeomAbs_Line:
            m = c.Value((c.FirstParameter() + c.LastParameter()) / 2); o.append(g((m.X(), m.Y(), m.Z())))
        x.Next()
    return np.array(o)


def clasificar(s):
    """tubo: eje, centro, ancho y extremos; chapa: contorno, espesor y normal"""
    C = caras(s); V = vertices(s); C.sort(key=lambda c: -c['A'])
    n = C[0]['n']; h = V @ n; t = h.max() - h.min()
    if t < 34:                                                            # chapa
        top = [c for c in C if abs(abs(c['n'] @ n) - 1) < 1e-4]
        return dict(k='chapa', t=round(float(t), 2), n=n, c=n * (h.max() + h.min()) / 2, P=contorno(top[0]['f']), A=top[0]['A'])
    # tubo: el eje es normal a las caras laterales
    N = []
    for c in C:
        if all(abs(abs(c['n'] @ m) - 1) > 1e-4 for m in N): N.append(c['n'])
    for m in N[1:]:
        if abs(m @ n) < 1e-3:
            a = np.cross(n, m); a /= np.linalg.norm(a)
            b1 = np.ptp(V @ n); b2 = np.ptp(V @ m)
            if abs(b1 - b2) < 1.5 and any(abs(b1 - B) < .8 for B in (50, 80)): break
    else: return dict(k='otro', dim=[float(np.ptp(V @ x)) for x in np.eye(3)], c=V.mean(0))
    c0 = n * (np.max(V @ n) + np.min(V @ n)) / 2 + m * (np.max(V @ m) + np.min(V @ m)) / 2
    # espesor: distancia entre cara exterior e interior paralelas
    d = sorted({round(float(c['c'] @ n), 2) for c in C if abs(abs(c['n'] @ n) - 1) < 1e-4})
    return dict(k='tubo', B=round(float(b1)), a=a, c=c0, s=(float((V @ a).min()), float((V @ a).max())), n=n, m=m, t=round(min(np.diff(d)), 2) if len(d) > 1 else None)


def barra_de(T, D, nodo):
    """barras de RISA sobre el eje del tubo (paralelas y a menos de 25 mm)"""
    o = []
    for k, (i, j, s) in D['M'].items():
        if 'RIGID' in s or i not in D['N'] or j not in D['N']: continue
        A, B = (np.array(D['N'][x]) * D['u'] for x in (i, j)); u = B - A; L = np.linalg.norm(u); u /= L
        if abs(u @ T['a']) < .995: continue
        d = (T['c'] - A) - ((T['c'] - A) @ u) * u; mid = T['c'] - (T['c'] @ T['a']) * T['a'] + sum(T['s']) / 2 * T['a']
        d = (mid - A) - ((mid - A) @ u) * u
        s0, s1 = sorted(float(x @ T['a']) for x in (A, B))
        sol = min(s1, T['s'][1]) - max(s0, T['s'][0])
        if np.linalg.norm(d) < 45 and sol > 20: o.append((k, round(float(np.linalg.norm(d)), 1), round(sol), s[2:]))
    return o


def contactos(ch, tubos):
    """largo de cada lado de la chapa apoyado en la cara de cada tubo, y penetración en el tubo ranurado"""
    P = ch['P'] - np.outer(ch['P'] @ ch['n'], ch['n']) + ch['c']; out = []; cen = P.mean(0)
    for it, T in enumerate(tubos):
        if abs(T['a'] @ ch['n']) > .02 and abs(abs(T['a'] @ ch['n']) - 1) > .02: continue
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]; L = np.linalg.norm(q - p)
            if L < 6: continue
            S = p + np.outer(np.linspace(0, 1, 201), q - p); r = S - T['c']
            dn, dm, s = abs(r @ T['n']), abs(r @ T['m']), S @ T['a']
            d = np.maximum(dn, dm) - T['B'] / 2; on = (abs(d) < 1.8) & (s > T['s'][0] - 1) & (s < T['s'][1] + 1)
            if on.mean() * L > 8:
                k = np.where(on)[0]; out.append(dict(tubo=it, L=round(float(on.mean() * L), 1), p=S[k[0]].round(2).tolist(), q=S[k[-1]].round(2).tolist()))
    return out


if __name__ == '__main__':
    D = pickle.load(open(sys.argv[2], 'rb')); mx = max(abs(v) for p in D['N'].values() for v in p); D['u'] = 1000.0 if mx < 50 else 1.0
    R = {}
    for f in sorted(glob.glob(sys.argv[1] + '/*.STEP')):
        nc = os.path.basename(f)[:5]; S = [clasificar(s) for s in leer(f)]
        T = [x for x in S if x['k'] == 'tubo']; H = [x for x in S if x['k'] == 'chapa']; O = [x for x in S if x['k'] == 'otro']
        for x in T: x['barras'] = barra_de(x, D, None)
        for h in H: h['cont'] = contactos(h, T)
        cv = lambda o: {k: (v.round(4).tolist() if isinstance(v, np.ndarray) else v) for k, v in o.items()}
        R[nc] = dict(titulo=os.path.basename(f)[8:-5], tubos=[cv(x) for x in T], chapas=[cv(x) for x in H], otros=[cv(x) for x in O])
    json.dump(R, open(sys.argv[3], 'w'), indent=0, default=float)
