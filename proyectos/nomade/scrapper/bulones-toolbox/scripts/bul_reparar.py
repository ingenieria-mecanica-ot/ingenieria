"""Vuelve a elegir las piezas ISO 741x en los conjuntos que quedaron con la configuración genérica. Conserva relaciones, sin FIX. python bul_reparar.py <carpeta>"""
import os, re, sys
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
B = r"C:\SOLIDWORKS Data\browser\ISO" + "\\"
CASOS = ("KBP M12x110", "KBP M20x50", "KBP M20x60", "KBP M20x70", "KBR M20x45", "KBR M20x50")
raiz = os.path.abspath(sys.argv[1])
assert not raiz.lower().startswith("g:"), "solo en copia local"

def pieza(ruta, d, l):
    n = os.path.basename(ruta).lower()
    if n.startswith("hex structural bolt"): return B + rf"bolts and screws\hex bolts - structural\ISO 7412 - {d}.SLDPRT", f"ISO 7412 - {d} x {l}"
    if n.startswith("hex nut structural"): return B + rf"nuts\hex nuts - structural\ISO 7414 - {d}.SLDPRT", "ISO 7414  -M20" if d == "M20" else "ISO 7414 - M12"
    if n.startswith("plain washer"): return B + rf"washers\plain washers - hardened\ISO 7416 - {d}.SLDPRT", f"ISO 7416 - {d}"

def relaciones(m):
    r, f = [], como("IFeature", m.FirstFeature())
    while f:
        if f.GetTypeName2() == "MateGroup":
            s = como("IFeature", f.GetFirstSubFeature())
            while s:
                e = s.GetErrorCode2()
                r.append((s.Name, s.GetTypeName2(), e[0] if isinstance(e, tuple) else e, s.IsSuppressed2(1, None)[0]))
                s = como("IFeature", s.GetNextSubFeature())
        f = como("IFeature", f.GetNextFeature())
    return r

def pos(asm):
    r = {}
    for c in asm.GetComponents(True):
        c = como("IComponent2", c); n = os.path.basename(c.GetPathName()).lower()
        k = "bulón" if "bolt" in n or "7412" in n else "tuerca" if "nut" in n or "7414" in n else "arandela"
        z = round(como("IMathTransform", c.Transform2).ArrayData[11] * 1000, 3)
        r.setdefault(k, []).append((z, c.ReferencedConfiguration, c.IsFixed(), c.GetConstrainedStatus(), os.path.basename(c.GetPathName())))
    return {k: sorted(v) for k, v in r.items()}

sw, propio = cp.conectar()
fallas = 0
try:
    for caso in CASOS:
        d, l = re.search(r"(M\d+)x(\d+)", caso).groups()
        m = como("IModelDoc2", sw.OpenDoc6(os.path.join(raiz, caso + ".SLDASM"), 2, 1, "", 0, 0)[0]); asm = como("IAssemblyDoc", m)
        asm.ResolveAllLightWeightComponents(False)
        r0, p0 = relaciones(m), pos(asm)
        while True:
            c = next((x for x in (como("IComponent2", c) for c in asm.GetComponents(True)) if pieza(x.GetPathName(), d, l)), None)
            if c is None: break
            f, cfg = pieza(c.GetPathName(), d, l)
            m.ClearSelection2(True); c.Select4(False, None, False)
            if not asm.ReplaceComponents2(f, cfg, False, 1, True): print("FALLA al reemplazar", c.Name2); break
        m.ForceRebuild3(False)
        r1, p1 = relaciones(m), pos(asm)
        malos = m.Extension.GetWhatsWrongCount()
        ok, err, av = m.Save3(1, 0, 0)
        ar0, ar1 = [z[0] for z in p0["arandela"]], [z[0] for z in p1["arandela"]]
        bien = ok and not err and not malos and [x[:2] for x in r0] == [x[:2] for x in r1] and not any(x[2] or x[3] for x in r1) and ar0 == ar1 and all(z[1] != "PreviewCfg" and not z[2] and z[3] == 3 for v in p1.values() for z in v)
        fallas += not bien
        print("OK" if bien else "FALLA", caso, "| guardado", ok, err, "| malos", malos, "| relaciones", len(r0), len(r1), [x for x in r1 if x[2]], "| iguales", [x[:2] for x in r0] == [x[:2] for x in r1])
        print("    antes  ", {k: [z[0] for z in v] for k, v in p0.items()}); print("    después", p1, flush=True)
        sw.CloseAllDocuments(True)
finally:
    if propio: sw.ExitApp()
print(fallas, "fallas")
