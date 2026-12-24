"""Lee conjuntos de bulonería: componentes, configuración, fijos, relaciones, caja y propiedades. No guarda. python bul_leer.py <carpeta> [piezas]"""
import glob, os, sys
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
B = r"C:\SOLIDWORKS Data\browser\ISO" + "\\"
sw, propio = cp.conectar()
def props(doc, cfg):
    m = doc.Extension.CustomPropertyManager(cfg)
    return {n: m.Get6(n, False)[2] for n in (m.GetNames() or ())}
try:
    if "piezas" in sys.argv:
        for p in glob.glob(B + r"**\ISO 741*.SLDPRT", recursive=True):
            d, e, a = sw.OpenDoc6(p, 1, 3, "", 0, 0); d = como("IModelDoc2", d)
            print("\n##", os.path.basename(p), "err", e, "av", a, "tipo Toolbox", d.Extension.ToolboxPartType, "general", props(d, ""))
            for c in d.GetConfigurationNames():
                k = como("IConfiguration", d.GetConfigurationByName(c))
                print("  ", repr(c), "| BOM usa", k.BOMPartNoSource, repr(k.AlternateName), "| desc", repr(k.Description), "|", props(d, c))
            sw.CloseAllDocuments(True)
    for a in sorted(glob.glob(os.path.join(sys.argv[1], "KB*.SLDASM"))):
        d, e, av = sw.OpenDoc6(a, 2, 1, "", 0, 0)
        m, asm = como("IModelDoc2", d), como("IAssemblyDoc", d)
        asm.ResolveAllLightWeightComponents(False)
        print("\n==", os.path.basename(a), "err", e, "av", av, "malos", m.Extension.GetWhatsWrongCount(), "cfgs", m.GetConfigurationNames(), "general", props(m, ""))
        for c in m.GetConfigurationNames(): print("   cfg", c, props(m, c))
        for c in asm.GetComponents(True):
            c = como("IComponent2", c); t = como("IMathTransform", c.Transform2).ArrayData
            print("  ", c.Name2, "|", os.path.basename(c.GetPathName()), "|", c.ReferencedConfiguration, "| fijo", c.IsFixed(), "| estado", c.GetConstrainedStatus(), "| pos mm", [round(x * 1000, 3) for x in t[9:12]], "R", [round(x, 3) for x in t[:9]], "| rel", len(c.GetMates() or ()))
        sw.CloseAllDocuments(True)
finally:
    if propio: sw.ExitApp()
