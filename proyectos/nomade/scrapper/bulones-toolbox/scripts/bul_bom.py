"""Lista de materiales y captura de los conjuntos de bulonería, en un plano temporal que no se guarda. python bul_bom.py <carpeta> <salida>"""
import glob, os, sys
import crear_perfil as cp
from crear_perfil import como
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
PLANT = r"G:\Unidades compartidas\Ingeniería\Recursos\REC-Plantillas\BOM_Template_Desoculto.sldbomtbt"
os.makedirs(sys.argv[2], exist_ok=True)
sw, propio = cp.conectar()
try:
    dwt = sw.GetUserPreferenceStringValue(10)
    print("plantilla de plano", dwt, os.path.exists(dwt))
    for a in sorted(glob.glob(os.path.join(sys.argv[1], "KB*.SLDASM"))):
        n = os.path.splitext(os.path.basename(a))[0]
        m = como("IModelDoc2", sw.OpenDoc6(a, 2, 3, "", 0, 0)[0]); como("IAssemblyDoc", m).ResolveAllLightWeightComponents(False)
        cfg = m.GetConfigurationNames()[0]
        m.ShowNamedView2("*Isometric", 7); m.ViewZoomtofit2(); m.ClearSelection2(True)
        b = os.path.join(os.path.abspath(sys.argv[2]), n); m.SaveBMP(b + ".bmp", 1400, 900)
        Image.open(b + ".bmp").save(b + ".png"); os.remove(b + ".bmp")
        d = como("IModelDoc2", sw.NewDocument(dwt, 12, 0.297, 0.21)); dr = como("IDrawingDoc", d)
        v = como("IView", dr.CreateDrawViewFromModelView3(a, "*Isometric", 0.1, 0.09, 0))
        t = v.InsertBomTable4(False, 0.02, 0.2, 1, 1, cfg, PLANT, False, 0, False)
        t = como("ITableAnnotation", t)
        print("\n==", n, "| configuración", cfg)
        for f in range(t.RowCount): print("   ", " | ".join(t.DisplayedText2(f, c, True) or "" for c in range(t.ColumnCount)), flush=True)
        n_col = t.ColumnCount                                 # se fija antes: baja al ocultar columnas
        for c in reversed(range(n_col)):
            if c not in (0, 1, 2, 6, n_col - 1): t.SetColumnHidden(c, True)   # solo en el plano temporal, para que la captura sea legible
        d.ForceRebuild3(False); d.ViewZoomtofit2(); d.ClearSelection2(True); d.SaveBMP(b + ".bmp", 1800, 1270)
        Image.open(b + ".bmp").save(b + " - BOM.png"); os.remove(b + ".bmp")
        sw.CloseAllDocuments(True)
finally:
    if propio: sw.ExitApp()
