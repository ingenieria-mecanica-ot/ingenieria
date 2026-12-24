"""Relaciones suprimidas en original y copia, y medidas del apriete por conjunto. No guarda. python bul_medir.py <original> <copia>"""
import glob, os, sys
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
def relaciones(m):
    r, f = [], como("IFeature", m.FirstFeature())
    while f:
        if f.GetTypeName2() == "MateGroup":
            s = como("IFeature", f.GetFirstSubFeature())
            while s:
                r.append((s.Name, s.GetTypeName2(), s.IsSuppressed2(1, None)[0])); s = como("IFeature", s.GetNextSubFeature())
        f = como("IFeature", f.GetNextFeature())
    return r
sw, propio = cp.conectar()
try:
    for a in sorted(glob.glob(os.path.join(sys.argv[2], "KB*.SLDASM"))):
        n, rel = os.path.basename(a), []
        for raiz in sys.argv[1:3]:
            m = como("IModelDoc2", sw.OpenDoc6(os.path.join(raiz, n), 2, 3, "", 0, 0)[0]); asm = como("IAssemblyDoc", m)
            asm.ResolveAllLightWeightComponents(False)
            rel.append(relaciones(m)); g = {}
            for c in asm.GetComponents(True):
                c = como("IComponent2", c); t = como("IMathTransform", c.Transform2)
                z = []
                for b in c.GetBodies3(0, None)[0]:
                    b = como("IBody2", como("IBody2", b).Copy()); b.ApplyTransform(t)
                    z += [b.GetExtremePoint(0, 0, s)[3] * 1000 for s in (-1, 1)]
                k = "bulon" if "7412" in c.GetPathName() else "tuerca" if "7414" in c.GetPathName() else "arandela" if "7416" in c.GetPathName() else "otro"
                g.setdefault(k, []).append((round(min(z), 2), round(max(z), 2)))
            sw.CloseAllDocuments(True)
        print(n, "| suprimidas original", [x[0] for x in rel[0] if x[2]], "copia", [x[0] for x in rel[1] if x[2]], "| iguales", rel[0] == rel[1])
        ar = sorted(g.get("arandela", [])); b = g.get("bulon", [(0, 0)])[0]
        if "tuerca" in g:
            t = g["tuerca"][0]
            print("    paquete", round(ar[1][0] - ar[0][1], 2), "| arandelas", ar, "| bulón", b, "| tuerca", t, "| asoma", round(b[1] - t[1], 2), flush=True)
        else: print("    arandela", ar, "| bulón", b, "| pasa la arandela", round(b[1] - ar[0][1], 2) if ar else None, flush=True)
finally:
    if propio: sw.ExitApp()
