"""Crea las cuatro configuraciones del recorrido como copia de Pistones y guarda. Las relaciones se activan después, en otra sesión (recorrido.py)."""
import os
import sys

import crear_perfil as cp
from crear_perfil import como, controlar, exigir

sys.stdout.reconfigure(encoding="utf-8")
sw, propio = cp.conectar()
try:
    d, err, _ = sw.OpenDoc6(os.path.join(os.path.abspath(sys.argv[1]), "10.04 - Carro Redler.SLDASM"), 2, 1, "", 0, 0)
    asm = como("IModelDoc2", d)
    asm.ShowConfiguration2("Pistones")
    como("IAssemblyDoc", asm).ResolveAllLightWeightComponents(False)
    asm.ForceRebuild3(False)
    for g in ("Recorrido", "Recorrido mínimo", "Recorrido actual", "Recorrido máximo"):
        if g not in asm.GetConfigurationNames():
            asm.ShowConfiguration2("Pistones")
            exigir(asm.ConfigurationManager.AddConfiguration(g, "Redler movido por el largo del cilindro, 520 a 723 mm entre ojos", "", 0, "", "") is not None, f"Configuración {g}")
            asm.ForceRebuild3(False)
    asm.ShowConfiguration2("Pistones")
    ok, err, av = asm.Save3(1, 0, 0)
    controlar(ok and err == 0, f"Guardado {list(asm.GetConfigurationNames())}")
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
