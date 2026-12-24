"""STEP de nudos: copia en una pieza nueva los sólidos que caen en la caja de cada nudo, recortados por esa caja. No guarda el ensamble.

python nudos_step.py censo <ensamble> <configuración> <censo.json>
python nudos_step.py cortar <ensamble> <configuración> <nudos.json> <carpeta> [ID ...]
nudos.json: lista de {"id", "nombre", "min": [x, y, z], "max": [x, y, z], "fuera": expresión de componentes que no van (opcional)}; mm, ejes del ensamble.
Control: cada pieza del STEP y su volumen contra los sólidos copiados.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

import numpy as np

import crear_perfil as cp
from crear_perfil import como, controlar, exigir

sys.stdout.reconfigure(encoding="utf-8")
INTERSECCION = 15901                                          # swBodyOperationType_e.SWBODYINTERSECT
PEGADO = 3.0                                                  # mm: dos sólidos se tocan (deja pasar la luz de soldadura)


AJENOS = r"^CT |CT Colectora"                           # transportadores: no son parte de ningún nudo


def hojas(ens) -> list:
    """(nombre, componente, None, caja en mm) de cada pieza visible con cuerpo sólido, sin los transportadores.

    La caja se mide una vez por pieza y configuración y se lleva a su lugar: es algo mayor que la real en las barras inclinadas.
    """
    r, medidas = [], {}

    def baja(c) -> None:
        if c.GetSuppression2() == 0 or c.Visible != 1 or re.search(AJENOS, c.Name2):
            return
        hijos = c.GetChildren()
        for h in hijos or ():
            baja(como("IComponent2", h))
        if hijos:
            return
        k = (c.GetPathName(), c.ReferencedConfiguration)
        if k not in medidas:
            cu = [como("IBody2", x).GetBodyBox() for x in c.GetBodies3(0, None)[0] or ()]
            medidas[k] = (np.min([x[:3] for x in cu], 0), np.max([x[3:] for x in cu], 0)) if cu else None
        if medidas[k]:
            t = como("IMathTransform", c.Transform2).ArrayData
            R, o = np.array(t[:9]).reshape(3, 3), np.array(t[9:12])
            q = np.array([[medidas[k][i][0], medidas[k][j][1], medidas[k][m][2]] for i in (0, 1) for j in (0, 1) for m in (0, 1)]) @ R + o
            r.append((c.Name2, c, None, q.min(0) * 1000, q.max(0) * 1000))
    for c in ens.GetComponents(True):
        baja(como("IComponent2", c))
    return r


def codigo(nombre: str) -> str:
    return re.sub(r"-\d+$", "", nombre.split("/")[-1])


def cortar(sw, piezas: list, n: dict, carpeta: str) -> None:
    t0 = time.time()
    lo, hi = np.array(n["min"], float), np.array(n["max"], float)
    mod = como("IModeler", sw.GetModeler())
    doc = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
    exigir(doc is not None, f"{n['id']}: pieza nueva")
    parte = como("IPartDoc", doc)
    doc.FeatureManager.EnableFeatureTree = False
    c0 = (lo + hi) / 2000
    dim = (hi - lo) / 1000
    caja = [float(c0[0]), float(c0[1]), float(c0[2] - dim[2] / 2), 0.0, 0.0, 1.0, float(dim[0]), float(dim[1]), float(dim[2])]
    trozos = []
    for nombre, c, _, a, b in piezas:
        if (a > hi).any() or (b < lo).any() or re.search(n.get("fuera") or r"\A\Z", nombre):
            continue
        entera = (a >= lo).all() and (b <= hi).all()
        for x in c.GetBodies3(0, None)[0] or ():
            y = como("IBody2", como("IBody2", x).Copy())
            exigir(y.ApplyTransform(c.Transform2), f"{n['id']}: {nombre} en su lugar")
            partes = [y]
            if not entera:
                molde = como("IBody2", mod.CreateBodyFromBox3(cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_R8, caja)))
                r = y.Operations2(INTERSECCION, molde)
                partes = [como("IBody2", q) for q in (r[0] if isinstance(r, tuple) else r) or ()]
            for q in partes:
                v = q.GetMassProperties(1.0)[3] * 1e9
                k = np.array(q.GetBodyBox()) * 1000
                if v > 1:
                    trozos.append((nombre, q, v, k[:3], k[3:]))
    exigir(bool(trozos), f"{n['id']}: {len(trozos)} sólidos en la caja")
    # solo lo que está unido al nudo: se parte de la chapa o barra más cercana al centro y se sigue por contacto
    centro = np.array(n.get("centro") or c0 * 1000, float)
    lejos = [float(np.linalg.norm(np.maximum(0, np.maximum(t[3] - centro, centro - t[4])))) for t in trozos]
    dentro, cola = {int(np.argmin(lejos))}, [int(np.argmin(lejos))]
    while cola:
        i = cola.pop()
        for j, t in enumerate(trozos):
            if j not in dentro and (t[3] <= trozos[i][4] + PEGADO).all() and (t[4] >= trozos[i][3] - PEGADO).all():
                dentro.add(j)
                cola.append(j)
    sueltos = sorted({codigo(t[0]) for j, t in enumerate(trozos) if j not in dentro})
    usados, cuenta = [trozos[j] for j in sorted(dentro)], {}
    for nombre, q, v, *_ in usados:
        f = como("IFeature", parte.CreateFeatureFromBody3(q, False, 0))
        exigir(f is not None, f"{n['id']}: {nombre} copiado")
        k = codigo(nombre)
        cuenta[k] = cuenta.get(k, 0) + 1
        f.Name = f"{k} ({cuenta[k]})".replace("@", " ").replace("/", " ")
    doc.FeatureManager.EnableFeatureTree = True
    for x in parte.GetBodies2(0, False) or ():
        x = como("IBody2", x)
        f = como("IFeature", x.GetFeatures()[0])
        x.Name = f.Name
    doc.ShowNamedView2("*Isometric", 7)
    doc.ViewZoomtofit2()
    ruta = os.path.join(carpeta, f"{n['id']} - {n['nombre']}.STEP")
    doc.SaveBMP(os.path.splitext(ruta)[0] + ".bmp", 1400, 1000)
    doc.ClearSelection2(True)
    ok, err, av = doc.Extension.SaveAs3(ruta, 0, 1, None, None, 0, 0)
    total, medido = sum(t[2] for t in usados), sum(como("IBody2", x).GetMassProperties(1.0)[3] for x in parte.GetBodies2(0, False) or ()) * 1e9
    solidos = len(re.findall(r"MANIFOLD_SOLID_BREP\s*\(", open(ruta, encoding="latin-1").read())) if ok else 0
    controlar(ok and err == 0 and solidos == len(usados) and abs(total - medido) < 1e-4 * total,
              f"{n['id']} - {n['nombre']}: sólidos {len(usados)}, en el STEP {solidos}, volumen {medido / 1e3:.1f} de {total / 1e3:.1f} cm³, {os.path.getsize(ruta) / 1e6:.2f} MB, {time.time() - t0:.0f} s")
    print("    ", ", ".join(f"{k}×{v}" for k, v in sorted(cuenta.items())), "| afuera por no tocar el nudo:", sueltos, flush=True)
    sw.CloseDoc(doc.GetTitle())


def main() -> None:
    paso, ruta, cfg, datos = sys.argv[1:5]
    sw, propio = cp.conectar()
    try:
        sw.SetUserPreferenceIntegerValue(75, 214)             # swStepAP
        d, err, _ = sw.OpenDoc6(ruta, 2, 3, cfg, 0, 0)
        asm = como("IModelDoc2", d)
        exigir(asm is not None and err == 0, f"Abre {os.path.basename(ruta)}")
        ens = como("IAssemblyDoc", asm)
        ens.ResolveAllLightWeightComponents(False)
        piezas = hojas(ens)
        controlar(bool(piezas), f"{len(piezas)} piezas visibles")
        if paso == "censo":
            json.dump([(p[0], p[3].round(1).tolist(), p[4].round(1).tolist()) for p in piezas], open(datos, "w", encoding="utf-8"), ensure_ascii=False)
        else:
            carpeta = sys.argv[5]
            os.makedirs(carpeta, exist_ok=True)
            for n in json.load(open(datos, encoding="utf-8")):
                if len(sys.argv) < 7 or n["id"] in sys.argv[6:]:
                    cortar(sw, piezas, n, carpeta)
    finally:
        if propio:
            sw.CloseAllDocuments(True)
            sw.ExitApp()
    print("Resumen:", cp.CUENTA)


if __name__ == "__main__":
    main()
