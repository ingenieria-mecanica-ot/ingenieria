"""Material real entre las arandelas de cada KBP dentro del medio puente: anillo bajo la arandela cortado con las piezas vecinas. No guarda. python bul_apriete.py <raíz>"""
import math, os, re, sys
import numpy as np
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
R8 = cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_R8
sw, propio = cp.conectar()
try:
    m = como("IModelDoc2", sw.OpenDoc6(os.path.join(sys.argv[1], "10.03.01", "10.03.01 - Medio Scrapper.SLDASM"), 2, 3, "", 0, 0)[0]); asm = como("IAssemblyDoc", m)
    asm.ResolveAllLightWeightComponents(False)
    mod = como("IModeler", sw.GetModeler())
    comps = [como("IComponent2", c) for c in asm.GetComponents(False)]
    piezas, kbp = [], {}
    for c in comps:
        if c.GetSuppression2() == 0 or not c.Transform2: continue
        n = os.path.basename(c.GetPathName())
        if n.startswith("KBP"): kbp.setdefault((n[:-7], re.sub(r"-\d+$", "", c.Name2.split("/")[-2]) if "/" in c.Name2 else "medio puente"), []).append(c)
        elif not n.lower().startswith("iso 741") and not n.upper().endswith("SLDASM"):
            t = como("IMathTransform", c.Transform2); T = np.array(t.ArrayData); 
            cu = [como("IBody2", b) for b in c.GetBodies3(0, None)[0] or ()]
            if not cu: continue
            bx = np.array([b.GetBodyBox() for b in cu]); lo, hi = bx[:, :3].min(0), bx[:, 3:].max(0)
            q = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ T[:9].reshape(3, 3) + T[9:12]
            piezas.append((c.Name2, t, cu, q.min(0), q.max(0)))
    print("piezas", len(piezas), {k: len(v) for k, v in kbp.items()}, flush=True)
    for (n, padre), cs in kbp.items():
        res = {}
        for c in cs[:6]:
            t = como("IMathTransform", c.Transform2); inv = como("IMathTransform", t.Inverse()); T = np.array(t.ArrayData)
            z = sorted(como("IMathTransform", h.Transform2).ArrayData for h in map(lambda h: como("IComponent2", h), c.GetChildren()) if "7416" in h.GetPathName())
            aro = []
            for h in map(lambda h: como("IComponent2", h), c.GetChildren()):
                if "7416" in h.GetPathName():
                    tt = como("IMathTransform", como("IMathTransform", h.Transform2).Multiply(inv)); b = como("IBody2", como("IBody2", h.GetBodies3(0, None)[0][0]).Copy()); b.ApplyTransform(tt)
                    aro.append(tuple(b.GetExtremePoint(0, 0, s)[3] * 1000 for s in (-1, 1)))
            aro.sort(); z0, z1 = max(aro[0]), min(aro[1]); ri, re_ = (0.012, 0.017) if "M20" in n else (0.0078, 0.0105)
            det, cero = [], 1e-9
            for nom, tp, cu, lo, hi in piezas:
                o = T[9:12]
                if (o + 0.13 < lo).any() or (o - 0.13 > hi).any(): continue
                for b in cu:
                    b = como("IBody2", b.Copy()); b.ApplyTransform(como("IMathTransform", tp.Multiply(inv)))
                    ext = como("IBody2", mod.CreateBodyFromCyl(cp.VARIANT(R8, [0., 0., (z0 - 6) / 1000, 0., 0., 1., re_, (z1 - z0 + 12) / 1000])))
                    s = b.Operations2(15901, ext)
                    for x in (s[0] if isinstance(s, tuple) else s) or ():
                        x = como("IBody2", x); v = x.GetMassProperties(1.0)[3]
                        nuc = como("IBody2", mod.CreateBodyFromCyl(cp.VARIANT(R8, [0., 0., (z0 - 6) / 1000, 0., 0., 1., ri, (z1 - z0 + 12) / 1000])))
                        a, bb = (x.GetExtremePoint(0, 0, q)[3] * 1000 for q in (-1, 1))
                        if v > cero: det.append((round(a, 2), round(bb, 2), re.sub(r"-\d+$", "", nom.split("/")[-1]), round(v / (math.pi * re_ ** 2 * max(bb - a, 1e-6) / 1000), 2)))
            res.setdefault((round(z0, 2), round(z1, 2), tuple(sorted(det))), []).append(c.Name2)
        print("\n==", n, "en", padre, "| medidos", min(6, len(cs)), "de", len(cs))
        for (z0, z1, det), quien in res.items():
            print("  arandelas de", z0, "a", z1, "=", round(z1 - z0, 2), "mm |", len(quien), "iguales, p. ej.", quien[0])
            for d in det: print("      ", d[0], "a", d[1], "=", round(d[1] - d[0], 2), "mm", d[2], "| llena", d[3], flush=True)
finally:
    if propio: sw.ExitApp()
