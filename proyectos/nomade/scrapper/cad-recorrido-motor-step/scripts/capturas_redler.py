"""Captura de costado del carro en una configuración, con encuadre fijo. No guarda el modelo. python capturas_redler.py <raíz> <configuración> <salida.bmp>"""
import os
import sys

import crear_perfil as cp
from crear_perfil import como, exigir

sys.stdout.reconfigure(encoding="utf-8")
raiz, cfg, salida = sys.argv[1:4]
sw, propio = cp.conectar()
try:
    d, err, _ = sw.OpenDoc6(os.path.join(raiz, "10.04 - Carro Redler.SLDASM"), 2, 3, cfg, 0, 0)
    asm = como("IModelDoc2", d)
    exigir(err == 0 and asm.ConfigurationManager.ActiveConfiguration.Name == cfg, f"Abre en {cfg}")
    asm.ShowNamedView2("*Right", 4)
    asm.ViewZoomTo2(0, -3.1, 4.3, 0, 3.3, -2.3)               # mismo encuadre en las tres
    asm.SaveBMP(salida, 1500, 1500)
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
