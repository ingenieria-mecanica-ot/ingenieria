"""Cambia en una copia del puente las dos cintas por la 10.07 y la 10.08: mismo lugar, mismas vistas, sin «Fijar», y las relaciones contra sus planos generales.

python puente_cintas.py <copia del puente> <carpeta con 10.07, 10.08 y Comerciales> <medidas de la 10.07 .json>
Guarda solo el ensamble general de la copia y la vista «Retorno oculto» de la 10.07.
"""
import collections
import hashlib
import json
import os
import sys

import numpy as np
import pythoncom
from win32com.client import VARIANT

from armador import arreglo, como, cp, di, exigir, matriz, planos_de
from ucp_regenerar_util import foto, movidos, resolver

sys.stdout.reconfigure(encoding="utf-8")
PUENTE, NUEVO, MEDIDAS = (os.path.abspath(a) for a in sys.argv[1:4])
assert all(x.lower().startswith("c:\\ingenieria\\") for x in (PUENTE, NUEVO)), "solo copia local"
MAESTRO = os.path.join(PUENTE, "10.03 - Scrapper.SLDASM")
CINTAS = {"CT MOVIL - REAL-1": os.path.join(NUEVO, "10.07 - CT Móvil", "10.07 - CT Móvil.SLDASM"), "FLB - REV K - CT Colectora-1": os.path.join(NUEVO, "10.08 - CT Colectora", "10.08 - CT Colectora.SLDASM")}
MOVIL, COLECTORA = CINTAS
VISTA = "Retorno oculto"
# relación nueva: (nombre, cinta, plano de la cinta 0 frontal 1 superior 2 lateral, relación de hoy que da la cara del puente, o plano de la otra cinta)
RELACIONES = [("CT Colectora - altura sobre durmientes", COLECTORA, 1, "Coincident38"), ("CT Colectora - a lo largo del puente", COLECTORA, 0, "Distance1"), ("CT Colectora - a lo largo de la vía", COLECTORA, 2, "Coincident40"),
              ("CT Móvil - lateral contra el apoyo fijo", MOVIL, 0, "Coincident36"), ("CT Móvil - altura sobre el calce", MOVIL, 1, "Coincident37"), ("CT Móvil - punta contra la CT Colectora", MOVIL, 2, 0)]


def relaciones(m) -> dict:
    r, f = {}, como("IFeature", m.FirstFeature())
    while f:
        if f.GetTypeName2() == "MateGroup":
            s = como("IFeature", f.GetFirstSubFeature())
            while s:
                r[s.Name] = s
                s = como("IFeature", s.GetNextSubFeature())
        f = como("IFeature", f.GetNextFeature())
    return r


def piezas(ens, raices) -> list:
    return [c for c in (como("IComponent2", x) for x in ens.GetComponents(False)) if c.Name2.split("/")[0] in raices and c.GetPathName().lower().endswith("prt") and c.GetSuppression2()]


def lugar(c) -> tuple:
    return tuple((np.round(matriz(como("IMathTransform", c.Transform2).ArrayData)[:3], 2) + 0.0).ravel())


def ocultar_retorno(sw) -> None:
    """La cinta de hoy trae 208 piezas ocultas, algunas por su conjunto; la nueva las guarda en una vista aparte y deja todo visible en la principal."""
    ruta = CINTAS[MOVIL]
    m = como("IModelDoc2", sw.OpenDoc6(ruta, 2, 1, "", 0, 0)[0])
    ens, cfg = como("IAssemblyDoc", m), como("IConfiguration", m.GetActiveConfiguration())
    exigir(not resolver(ens), "livianos")
    principal = next(v for v in cfg.GetDisplayStates() if v != VISTA)
    if VISTA not in cfg.GetDisplayStates():
        exigir(cfg.CreateDisplayState(VISTA), "vista nueva")
    exigir(cfg.ApplyDisplayState(VISTA), "vista")
    faltan = collections.defaultdict(list)
    for r, t, visible, _ in json.load(open(MEDIDAS, encoding="utf-8"))[1]:
        if not visible:
            faltan[os.path.basename(r).lower()].append(np.array(t))
    total, n, cambios = sum(map(len, faltan.values())), 0, 0
    todas = [como("IComponent2", x) for x in ens.GetComponents(False)]
    for c in todas:
        L = faltan.get(os.path.basename(c.GetPathName()).lower())
        if L:
            t = matriz(como("IMathTransform", c.Transform2).ArrayData)
            i = next((i for i, u in enumerate(L) if np.abs(u - t).max() < 0.01), None)
            if i is not None:
                L.pop(i)
                n += 1
                if c.Visible:
                    c.Visible = 0
                    cambios += 1
    exigir(n == total == sum(c.IsHidden(False) for c in todas), f"ocultas {n} de {total}")
    cfg.ApplyDisplayState(principal)
    di("vista", VISTA, "| ocultas", n, "| en la principal", sum(c.IsHidden(False) for c in todas), "| guardado", m.Save3(1, 0, 0) if cambios else "sin cambios")
    sw.CloseAllDocuments(True)


def es_movil(nombre: str) -> bool:
    return nombre.startswith(("CT MOVIL", "10.07 "))


def distintas(a, b) -> int:
    """Piezas que no tienen par de la misma cinta en el mismo lugar, a menos de 0,02 mm."""
    x, y = list((a - b).elements()), list((b - a).elements())
    n = 0
    for k, p in x:
        i = next((i for i, (q, u) in enumerate(y) if q == k and np.abs(np.subtract(u, p)).max() < 0.02), None)
        if i is None:
            n += 1
        else:
            y.pop(i)
    return n + len(y)


def vistas(m, ens, raices) -> dict:
    """Por cada vista guardada: qué piezas de las cintas se ven, por el lugar que ocupan."""
    cfg, r = como("IConfiguration", m.GetActiveConfiguration()), {}
    activa = cfg.GetDisplayStates()[0]
    P = [(c.Name2, (es_movil(c.Name2), lugar(c))) for c in piezas(ens, raices)]
    suyos = [c for c in (como("IComponent2", x) for x in ens.GetComponents(False)) if c.Name2.split("/")[0] in raices]
    for v in sorted(cfg.GetDisplayStates()):
        exigir(cfg.ApplyDisplayState(v), f"vista {v}")
        ocultos = {c.Name2 for c in suyos if c.IsHidden(True)}
        partes = lambda n: ("/".join(n.split("/")[:i + 1]) for i in range(n.count("/") + 1))      # se ve si también se ven los conjuntos que la contienen
        r[v] = collections.Counter(p for n, p in P if ocultos.isdisjoint(partes(n)))
    cfg.ApplyDisplayState(activa)
    return r


sw, propio = cp.conectar()
try:
    ocultar_retorno(sw)
    d, err, av = sw.OpenDoc6(MAESTRO, 2, 1, "", 0, 0)
    m, ens = como("IModelDoc2", d), como("IAssemblyDoc", d)
    exigir(err == 0 and not resolver(ens), f"abrir el puente ({err})")
    cfg = como("IConfiguration", m.GetActiveConfiguration())
    activa = cfg.GetDisplayStates()[0]
    antes, previas = foto(m), relaciones(m)
    viejas = {c.Name2: c for c in (como("IComponent2", x) for x in ens.GetComponents(True)) if c.Name2 in CINTAS}
    exigir(set(viejas) == set(CINTAS), f"cintas en el puente {set(viejas)}")
    T = {k: matriz(como("IMathTransform", c.Transform2).ArrayData) for k, c in viejas.items()}
    ve, vistas_hoy = {}, vistas(m, ens, CINTAS)
    for v in cfg.GetDisplayStates():
        cfg.ApplyDisplayState(v)
        ve[v] = {k: c.Visible for k, c in viejas.items()}
    cfg.ApplyDisplayState(activa)
    di("puente abierto, avisos", m.Extension.GetWhatsWrongCount(), "| vistas", {v: sum(x.values()) for v, x in vistas_hoy.items()})
    caras = {}
    for _, _, _, de in RELACIONES:
        if isinstance(de, str):
            k = como("IMate2", previas[de].GetSpecificFeature2())
            caras[de] = next(e.Reference for e in (como("IMateEntity2", k.MateEntity(i)) for i in range(2)) if como("IComponent2", e.ReferenceComponent).Name2.split("/")[0] not in CINTAS)
    cs = ens.AddComponents3(cp.textos(list(CINTAS.values())), VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x for k in CINTAS for x in arreglo(T[k])]), cp.textos(["", ""]))
    N = dict(zip(CINTAS, (como("IComponent2", c) for c in cs)))
    for c in N.values():
        c.Select4(False, None, False)
        ens.UnfixComponent()
    titulo = os.path.splitext(os.path.basename(MAESTRO))[0]
    pl = {k: planos_de(como("IModelDoc2", c.GetModelDoc2())) for k, c in N.items()}

    def plano(k: str, i: int, sumar: bool) -> bool:
        return m.Extension.SelectByID2(f"{pl[k][i]}@{N[k].Name2}@{titulo}", "PLANE", 0, 0, 0, sumar, 1, None, 0)

    for nombre, k, i, de in RELACIONES:
        n = matriz(como("IMathTransform", N[k].Transform2).ArrayData)[:3, {0: 2, 1: 1, 2: 0}[i]]
        o = T[k][:3, 3]
        if isinstance(de, str):
            e = next(e for e in (como("IMateEntity2", como("IMate2", previas[de].GetSpecificFeature2()).MateEntity(j)) for j in range(2)) if como("IComponent2", e.ReferenceComponent).Name2.split("/")[0] not in CINTAS)
            p = np.array(e.EntityParams[:3]) * 1000
        else:
            p = T[COLECTORA][:3, 3]
        valor, hecha = abs(float((p - o) @ n)), False
        for alin, inv in ((a, b) for a in (0, 1) for b in (False, True)):
            m.ClearSelection2(True)
            ok = plano(k, i, False) and (como("IEntity", caras[de]).Select2(True, 1) if isinstance(de, str) else plano(COLECTORA, de, True))
            exigir(ok, f"{nombre}: selección")
            conocidas = set(relaciones(m))
            tipo = 0 if valor < 1e-4 else 5
            x, est = ens.AddMate5(tipo, alin, inv, valor / 1000, valor / 1000, valor / 1000, 0, 0, 0, 0, 0, False, False, 0, 0)
            if x is not None and est == 1:
                if np.abs(matriz(como("IMathTransform", N[k].Transform2).ArrayData) - T[k]).max() < 2e-3:
                    nueva = [f for q, f in relaciones(m).items() if q not in conocidas]
                    exigir(len(nueva) == 1, f"{nombre}: {len(nueva)} relaciones nuevas")
                    nueva[0].Name, hecha = nombre, True
                    di("relación", nombre, "|", "coincidente" if tipo == 0 else f"distancia {valor:.3f} mm")
                    break
                m.EditUndo2(1)
        exigir(hecha, f"{nombre}: no queda en su lugar")
    for v in ve:
        exigir(cfg.ApplyDisplayState(v), v)
        for k, c in N.items():
            c.Visible = ve[v][k] if any(q == (k == MOVIL) for q, _ in vistas_hoy[v]) else 0      # sin ninguna pieza a la vista, se oculta entera
            if k == MOVIL:
                c.ReferencedDisplayState2 = VISTA
    cfg.ApplyDisplayState(activa)
    m.ClearSelection2(True)
    for c in viejas.values():
        c.Select4(True, None, False)
    exigir(m.Extension.DeleteSelection2(0), "quitar las cintas de hoy")
    m.ForceRebuild3(False)
    exigir(not resolver(ens), "livianos después del cambio")
    quedan = {c.Name2: c for c in (como("IComponent2", x) for x in ens.GetComponents(True))}
    exigir(not set(CINTAS) & set(quedan), "siguen las cintas de hoy")
    resto = lambda F: {k: v for k, v in F.items() if k.split("/")[0] not in {*CINTAS, *(c.Name2 for c in N.values())}}
    mov = movidos(resto(antes), resto(foto(m)))
    malos = m.Extension.GetWhatsWrongCount()
    for k, c in N.items():
        di(k, "->", c.Name2, "| corrimiento", float(np.abs(matriz(como("IMathTransform", c.Transform2).ArrayData) - T[k]).max()), "| grados", c.GetConstrainedStatus(), "| fijo", c.IsFixed())
    di("resto del puente que cambia", len(mov), mov[:3], "| avisos", malos)
    docs = {}
    for x in [*(c.GetModelDoc2() for c in (como("IComponent2", y) for y in ens.GetComponents(False)) if c.GetSuppression2()), *sw.GetDocuments()]:
        if x is not None:                                     # sin documento cargado no hay nada que se pueda guardar
            q = como("IModelDoc2", x)
            docs[q.GetPathName().lower()] = q
    ajenos = [q for r, q in docs.items() if r and q.GetSaveFlag() and not r.startswith(PUENTE.lower())]
    for q in ajenos:                                          # nada de fuera de la copia del puente se guarda
        q.SetReadOnlyState(True)
    exigir(all(q.IsOpenedReadOnly() for q in ajenos), "hay documentos externos que se podrían guardar")
    di("documentos", len(docs), "| externos con cambios, en solo lectura", len(ajenos))
    exigir(not mov and not malos, "no se guarda")
    di("guardado", m.Save3(1, 0, 0))
    nombres = {c.Name2 for c in N.values()}
    sw.CloseAllDocuments(True)

    # reabre y compara
    d, err, av = sw.OpenDoc6(MAESTRO, 2, 3, "", 0, 0)
    m, ens = como("IModelDoc2", d), como("IAssemblyDoc", d)
    exigir(not resolver(ens), "livianos")
    top = [como("IComponent2", x) for x in ens.GetComponents(True)]
    hoy = vistas(m, ens, nombres)
    rutas = {c.GetPathName().lower() for c in (como("IComponent2", x) for x in ens.GetComponents(False))}
    viejos = sorted(r for r in rutas if "sur t" in r or "ct movil flb" in r)
    # en mapas de red o locales, todo lo que no sea biblioteca Toolbox tiene que salir de las dos carpetas de la copia
    fuera = sorted(r for r in rutas if not r.startswith((PUENTE.lower(), NUEVO.lower(), "c:\\solidworks data")))
    sha = lambda r: hashlib.sha256(open(r, "rb").read()).hexdigest()
    copia = {f.lower(): os.path.join(q, f) for q, _, F in os.walk(PUENTE) for f in F}
    otros = [r for r in fuera if os.path.basename(r) not in copia or sha(r) != sha(copia[os.path.basename(r)])]
    pares = {v: (sum(vistas_hoy[v].values()), sum(hoy[v].values()), distintas(vistas_hoy[v], hoy[v])) for v in vistas_hoy}
    n = 0
    for ok, t in ((err == 0, f"abre sin error ({err}, aviso {av})"), (m.Extension.GetWhatsWrongCount() == 0, "0 avisos en el árbol"), (not any(c.IsFixed() for c in top), "0 fijos en el maestro"), (all(c.GetConstrainedStatus() == 3 for c in top if c.Name2 in nombres), "cintas totalmente ubicadas"),
                  (not viejos, f"nada de las cintas de hoy {viejos[:2]}"), (not otros, f"lo que abre de otra carpeta ({len(fuera)}) es idéntico al de la copia {otros}"), (len({x[0] for x in pares.values()}) > 1, "control: el conteo distingue las vistas"), (all(x[2] == 0 for x in pares.values()), f"piezas de cinta visibles por vista (hoy, nueva, distintas) {pares}")):
        di("OK   " if ok else "FALLA", t)
        n += not ok
    di("Resumen", "OK" if not n else f"{n} fallas", "| componentes", len(ens.GetComponents(False)))
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
