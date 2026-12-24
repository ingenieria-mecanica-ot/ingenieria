"""Nombre y descripción para la lista de materiales en las 6 piezas ISO 741x, sin renombrar archivos ni configuraciones. Trabaja en una copia.
python bul_corregir.py <carpeta con las piezas copiadas> [leer]"""
import glob, os, re, sys
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
raiz = os.path.abspath(sys.argv[1])
assert not raiz.lower().startswith(("g:", "c:\\solidworks data")), "solo en copia"
TEXTO = {"7412": "Bulón Estructural {} ISO 7412 (DIN 6914)", "7414": "Tuerca {} ISO 7414 (DIN 6915)", "7416": "Arandela Estructural ISO 7416 (DIN 6916)"}

def cfgs(d): return [(n, como("IConfiguration", d.GetConfigurationByName(n))) for n in d.GetConfigurationNames()]
def prop(d, c): return d.Extension.CustomPropertyManager(c).Get6("Description", False)[2]
def datos(d): return {n: (k.BOMPartNoSource, k.AlternateName, k.UseDescriptionInBOM, k.Description, prop(d, n)) for n, k in cfgs(d)}
def forma(d):
    r = {}
    for n, _ in cfgs(d):
        d.ShowConfiguration2(n)
        b = [como("IBody2", x) for x in como("IPartDoc", d).GetBodies2(0, False) or ()]
        r[n] = (len(b), sum(x.GetFaceCount() for x in b), round(sum(x.GetMassProperties(1.0)[3] for x in b) * 1e9, 3), [round(v * 1000, 4) for x in b for v in x.GetBodyBox()])
    return r

sw, propio = cp.conectar()
fallas = 0
try:
    for a in sorted(glob.glob(raiz + r"\**\ISO 741*.SLDPRT", recursive=True)):
        d = como("IModelDoc2", sw.OpenDoc6(a, 1, 1, "", 0, 0)[0])
        activa = como("IConfiguration", d.GetActiveConfiguration()).Name
        d0 = datos(d); print("\n==", os.path.basename(a), "| activa", activa)
        if "leer" in sys.argv:
            for n, x in d0.items(): print("   ", repr(n), x)
            sw.CloseAllDocuments(True); continue
        f0 = forma(d)
        for n, k in cfgs(d):
            if n == "PreviewCfg": continue
            nombre = re.sub(r"\s*-\s*", " - ", n)                       # «ISO 7414  -M20» se muestra «ISO 7414 - M20»
            k.AlternateName, k.UseAlternateNameInBOM, k.BOMPartNoSource = nombre, True, 8
            k.Description, k.UseDescriptionInBOM = nombre, True
            t = TEXTO[n[4:8]].format(re.search(r"M\d+", n)[0])
            if not prop(d, n): d.Extension.CustomPropertyManager(n).Add3("Description", 30, t, 2)
        d.ShowConfiguration2(activa)
        ok, err, av = d.Save3(1, 0, 0); sw.CloseAllDocuments(True)
        d = como("IModelDoc2", sw.OpenDoc6(a, 1, 3, "", 0, 0)[0]); d1, f1 = datos(d), forma(d)
        bien = ok and not err and f0 == f1 and list(d0) == list(d1) and d.Extension.ToolboxPartType == 1 and all(x[0] == 8 and x[1] == x[3] and x[2] and x[4] for n, x in d1.items() if n != "PreviewCfg")
        fallas += not bien
        for n in d1: print("   ", repr(n), d0[n], "->", d1[n])
        print("  OK" if bien else "  FALLA", "| guardado", ok, err, "| geometría igual", f0 == f1, flush=True)
        sw.CloseAllDocuments(True)
finally:
    if propio: sw.ExitApp()
print(fallas, "fallas")
