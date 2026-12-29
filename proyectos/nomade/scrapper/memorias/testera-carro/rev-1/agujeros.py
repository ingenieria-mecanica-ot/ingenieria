"""Control de los agujeros para bulón de la testera, medidos en el 3D: distancia del centro al borde más cercano y a otro agujero.
Mínimos: borde 22 para M16 (AISC 360-22, tabla J3.4M); para M12, M10 y M8, que la tabla no trae, 1.5 d como guía, y lo menor se verifica en calculo.py. Entre centros, 2 2/3 d (J3.3). Uso: python3 agujeros.py <brep V8>"""
import sys, math
import testera as t
BULON = {18.: 16, 14.: 16, 13.5: 12, 10.2: 12, 9.: 8, 6.8: 8, 8.5: 10}
def mide(s):
    out = {}
    for f in s.Faces():
        if f.geomType() != 'PLANE': continue
        E = f.Edges(); C = [e for e in E if e.geomType() == 'CIRCLE' and e.IsClosed() and round(2 * e.radius(), 1) in BULON]
        for e in C:
            c = e.arcCenter(); D = round(2 * e.radius(), 1); v = __import__('cadquery').Vertex.makeVertex(*c.toTuple())
            b = min((v.distance(q) for q in E if q is not e and q not in C), default=9e9); p = min((c.sub(q.arcCenter()).Length for q in C if q is not e), default=9e9)
            k = D; o = out.setdefault(k, [9e9, 9e9]); o[0] = min(o[0], b); o[1] = min(o[1], p)
    return out
if __name__ == '__main__':
    vistos = set()
    for m in (True, False):
        for k, s in t.testera(m, sys.argv[1]).items():
            if k.endswith('·2') or k.startswith(('Bulones', 'Tornillo', 'Rodam')): continue
            for D, (b, p) in sorted(mide(s).items()):
                d = BULON[D]; r = (k, D, round(b, 1), round(p, 1))
                if r in vistos: continue
                vistos.add(r); mb = 22 if d == 16 else 1.5 * d
                print(f'{k:32} Ø{D:<5} M{d:<3} borde {b:6.1f} (mín {mb:4.1f}){"  " if b >= mb - .05 else " <"} entre centros {p if p < 9e8 else 0:6.1f} (mín {8 * d / 3:4.1f}){"" if p >= 8 * d / 3 else " <"}')
