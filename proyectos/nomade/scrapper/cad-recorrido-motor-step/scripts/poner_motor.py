"""En la copia local del testero: cambia los dos bloques TS80 - Motorreductor por el motorreductor NMRV110, con relaciones a planos y sin FIX.

python poner_motor.py <carpeta de la Testera 80t>    Ubicación del plano SLS: brida apoyada en la placa de motor, eje de salida en el eje del bloque.
"""
from __future__ import annotations

import os
import shutil
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import como, controlar, exigir
from movil import matriz

sys.stdout.reconfigure(encoding="utf-8")
TITULO, SUB = "Testero motorizado 80 t SLS", "Motorreductor NMRV110"
CARA, BRIDA = 181.4, 131.0                                   # cara de la placa de motor; del eje del reductor a la cara de la brida FA
EJES = {"mano izquierda": (457.0, 1), "mano derecha": (2575.0, -1)}   # eje de salida a lo largo del testero; hacia dónde va el motor
ALTURA = -66.0


def main() -> None:
    carpeta = os.path.abspath(sys.argv[1])
    destino = os.path.join(carpeta, SUB)
    os.makedirs(destino, exist_ok=True)
    origen = r"C:\ingenieria\piloto-solidworks\motorreductor-puente\NMRV110"
    for f in os.listdir(origen):
        if f.endswith((".SLDPRT", ".SLDASM")):
            shutil.copy2(os.path.join(origen, f), destino)
    ruta = os.path.join(carpeta, TITULO + ".SLDASM")
    shutil.copy2(ruta, os.path.join(r"C:\ingenieria\carro-v8\_control", "testero-antes-motor.SLDASM"))
    sw, propio = cp.conectar()
    try:
        d, err, _ = sw.OpenDoc6(ruta, 2, 1, "", 0, 0)
        asm = como("IModelDoc2", d)
        ens, ext = como("IAssemblyDoc", asm), asm.Extension
        ens.ResolveAllLightWeightComponents(False)
        C = {como("IComponent2", c).Name2: como("IComponent2", c) for c in ens.GetComponents(True)}
        viejos = [n for n in C if n.startswith("TS80 - Motorreductor-")]
        exigir(len(viejos) == 2, f"Bloques encontrados: {viejos}")
        choques0 = contar_choques(ens)
        asm.ClearSelection2(True)
        for n in viejos:
            C[n].Select4(True, None, False)
        exigir(ext.DeleteSelection2(0), "Bloques sacados del testero")
        planos = [f.Name for f in cp.operaciones(asm) if f.GetTypeName2() == "RefPlane"][:3]
        nuevos = []
        for mano, (x, s) in EJES.items():
            arch = os.path.join(destino, f"Motorreductor puente - {mano}.SLDASM")
            sw.OpenDoc6(arch, 2, 1, "", 0, 0)
            sw.ActivateDoc3(os.path.basename(ruta), False, 1, 0)
            c = como("IComponent2", ens.AddComponent5(arch, 0, "", False, "", x / 1000, (CARA + BRIDA) / 1000, ALTURA / 1000))
            c.Select4(False, None, False)
            ens.UnfixComponent()
            # filas: ejes del motorreductor (motor, arriba, brida) en el testero
            ejes = np.array([[s, 0, 0], [0, 0, 1], [0, -s, 0]], float)
            t = [*ejes.ravel().tolist(), x / 1000, (CARA + BRIDA) / 1000, ALTURA / 1000, 1.0, 0.0, 0.0, 0.0]
            mu = como("IMathUtility", sw.GetMathUtility())
            c.Transform2 = mu.CreateTransform(cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_R8, t))
            meta = (ejes, np.array(t[9:12]) * 1000)
            pc = [f.Name for f in cp.operaciones(como("IModelDoc2", c.GetModelDoc2())) if f.GetTypeName2() == "RefPlane"][:3]
            # plano i de la plantilla: 0 frontal (normal z), 1 planta (y), 2 vista lateral (x)
            for ic, ia, dist in ((0, 1, CARA + BRIDA), (1, 0, abs(ALTURA)), (2, 2, x)):
                hecho = False
                for alin in (0, 1):
                    for inv in (False, True):
                        asm.ClearSelection2(True)
                        exigir(ext.SelectByID2(f"{pc[ic]}@{c.Name2}@{TITULO}", "PLANE", 0, 0, 0, False, 1, None, 0) and ext.SelectByID2(planos[ia], "PLANE", 0, 0, 0, True, 1, None, 0), f"{mano}: planos {ic}")
                        m, e = ens.AddMate5(5, alin, inv, dist / 1000, dist / 1000, dist / 1000, 0, 0, 0, 0, 0, False, False, 0, 0)
                        R, o = matriz(c)
                        if m is not None and e == 1 and abs(R - meta[0]).max() < 1e-6 and abs(o - meta[1]).max() < 1e-3:
                            hecho = True
                            break
                        if m is not None:
                            asm.EditUndo2(1)
                    if hecho:
                        break
                exigir(hecho, f"{mano}: distancia {dist} al plano {planos[ia]}, sin moverse")
            nuevos.append(c)
        asm.ForceRebuild3(False)
        ch = contar_choques(ens)
        for c in nuevos:
            controlar(c.GetConstrainedStatus() == 3 and not c.IsFixed(), f"{c.Name2}: definido, sin FIX, caja {[round(v * 1000, 1) for v in c.GetBox(False, False)]}")
        controlar(ext.GetWhatsWrongCount() == 0 and not ch, f"avisos {ext.GetWhatsWrongCount()}, choques antes {choques0}, ahora {ch}")
        asm.ShowNamedView2("*Isometric", 7)
        asm.ViewZoomtofit2()
        asm.SaveBMP(os.path.join(origen, "testero-con-motorreductor.bmp"), 1600, 1000)
        ok, err, av = asm.Save3(1, 0, 0)
        controlar(ok and err == 0, f"Guardado (error {err}, aviso {av})")
    finally:
        if propio:
            sw.CloseAllDocuments(True)
            sw.ExitApp()
    print("Resumen:", cp.CUENTA)


def contar_choques(ens) -> list:
    im = como("IInterferenceDetectionMgr", ens.InterferenceDetectionManager)
    im.TreatCoincidenceAsInterference = False
    r = [(round(como("IInterference", i).Volume * 1e9, 1), sorted(como("IComponent2", c).Name2 for c in como("IInterference", i).Components)) for i in im.GetInterferences() or ()]
    im.Done()
    return r


if __name__ == "__main__":
    main()
