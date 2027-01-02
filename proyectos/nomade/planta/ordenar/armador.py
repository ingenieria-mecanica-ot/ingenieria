"""Piezas comunes para rearmar una cinta: conjuntos con relaciones contra planos y origen, sin «Fijar», y el control contra la cinta de hoy.

ARMAR es una lista [(archivo del conjunto, hijos)], de adentro hacia afuera; la cinta va última. Cada hijo es (archivo, matriz 4x4 en mm[, configuración, visible]).
"""
import collections
import itertools
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bulones-toolbox", "ucp"))
import pythoncom
from win32com.client import VARIANT

from ucp_medir import como, cp
from ucp_regenerar_util import foto, movidos, resolver

COINCIDE, PERPENDICULAR, PARALELO, DISTANCIA, ANGULO = 0, 2, 3, 5, 6
T0 = time.time()


def di(*a) -> None:
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


def exigir(ok, texto: str) -> None:
    if not ok:
        raise RuntimeError(texto)


def matriz(a) -> np.ndarray:
    m = np.eye(4)
    m[:3, :3] = np.array(a[:9]).reshape(3, 3).T
    m[:3, 3] = np.array(a[9:12]) * 1000
    return m


def arreglo(m: np.ndarray) -> list:
    return [*m[:3, :3].T.ravel(), *(m[:3, 3] / 1000), 1.0, 0.0, 0.0, 0.0]


def medidas(cuerpos) -> tuple:
    b = [como("IBody2", x) for x in cuerpos]
    return len(b), sum(x.GetFaceCount() for x in b), sum((x.GetMassProperties(1.0) or [0] * 4)[3] for x in b if x.GetType() == 0) * 1e9


def planos_de(doc) -> list:
    return [f.Name for f in cp.operaciones(doc) if f.GetTypeName2() == "RefPlane"][:3]


def orientacion(R: np.ndarray) -> list:
    """Relaciones mínimas de giro: (tipo, eje de la pieza, eje del conjunto, ángulo)."""
    pares = sorted(itertools.product(range(3), range(3)), key=lambda p: (abs(abs(R[p[1], p[0]]) - 1) > 1e-6, abs(R[p[1], p[0]]) > 1e-6, abs(R[p[1], p[0]])))
    N, r = np.zeros((0, 3)), []
    for i, k in pares:
        v = R[k, i]
        e = np.eye(3)
        fila = np.array([np.cross(R[:, i], e[q]) for q in range(3) if q != k]) if abs(abs(v) - 1) < 1e-6 else np.cross(R[:, i], e[k])[None]
        M = np.vstack([N, fila])
        if np.linalg.matrix_rank(M, tol=1e-3) > (np.linalg.matrix_rank(N, tol=1e-3) if len(N) else 0):
            N = M
            r.append((PARALELO if abs(abs(v) - 1) < 1e-6 else PERPENDICULAR if abs(v) < 1e-6 else ANGULO, i, k, math.acos(min(1, abs(v)))))
        if np.linalg.matrix_rank(N, tol=1e-3) == 3:
            return r
    raise RuntimeError("giro sin definir")


def armar(sw, ruta: str, H: list) -> int:
    try:
        return _armar(sw, ruta, H)
    except Exception:
        sw.CloseAllDocuments(True)
        if os.path.exists(ruta):
            os.remove(ruta)                                   # a medio armar: no debe contarse como hecho al reanudar
        raise


def _armar(sw, ruta: str, H: list) -> int:
    a = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(9), 0, 0, 0))
    ext, ens = a.Extension, como("IAssemblyDoc", a)
    ext.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    cp.guardar(a, ruta)
    suyos = {}
    for r in {h[0] for h in H}:
        d, err, _ = sw.OpenDoc6(r, 1 if r.endswith("PRT") else 2, 1, "", 0, 0)
        exigir(d, f"no abre {r} ({err})")
        suyos[r] = [*planos_de(como("IModelDoc2", d)), next(f.Name for f in cp.operaciones(como("IModelDoc2", d)) if f.GetTypeName2() == "OriginProfileFeature")]
    sw.ActivateDoc3(a.GetTitle(), False, 0, 0)
    pl, titulo = planos_de(a), os.path.splitext(os.path.basename(ruta))[0]
    cs = ens.AddComponents3(cp.textos([h[0] for h in H]), VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x for h in H for x in arreglo(h[1])]), cp.textos([h[2] if len(h) > 2 else "" for h in H]))
    cs = [como("IComponent2", c) for c in cs or ()]
    exigir(len(cs) == len(H), f"{len(cs)} de {len(H)} insertadas")
    a.FeatureManager.EnableFeatureTree = False
    como("IModelView", a.ActiveView).EnableGraphicsUpdate = False
    EJE = {0: 2, 1: 1, 2: 0}                                  # eje X, Y, Z -> plano lateral, superior, frontal
    n = 0
    try:
        for c in cs:
            c.Select4(False, None, False)
            ens.UnfixComponent()
        for c, h in zip(cs, H):
            if len(h) > 2 and h[2]:
                if c.ReferencedConfiguration != h[2]:
                    c.ReferencedConfiguration = h[2]
                exigir(c.ReferencedConfiguration == h[2], f"{c.Name2}: configuración {c.ReferencedConfiguration}")
        for c, (r, T, *_) in zip(cs, H):
            giro = 1.6e-3 if "\\Comerciales\\" in r else 1e-5    # los comerciales del original vienen inclinados hasta 0,09° (un circlip Ø25: 0,02 mm); quedan derechos
            def relacion(tipo, suyo, k, valor=0.0) -> None:
                """Prueba sentido y lado hasta que la pieza queda donde va: la distancia o el ángulo solos no lo dicen."""
                pruebas = []
                for alin, inv in itertools.product((2, 0, 1), (False, True)):
                    a.ClearSelection2(True)
                    ok = ext.SelectByID2(f"Point1@{suyos[r][3]}@{c.Name2}@{titulo}", "EXTSKETCHPOINT", 0, 0, 0, True, 1, None, 0) if suyo is None else ext.SelectByID2(f"{suyos[r][EJE[suyo]]}@{c.Name2}@{titulo}", "PLANE", 0, 0, 0, True, 1, None, 0)
                    ok = ok and ext.SelectByID2(pl[EJE[k]], "PLANE", 0, 0, 0, True, 1, None, 0)
                    exigir(ok, f"selección en {c.Name2}: {suyos[r]}, plano {pl[EJE[k]]}")
                    d, g = (valor / 1000, 0.0) if tipo == DISTANCIA else (0.0, valor)
                    m, err = ens.AddMate5(tipo, alin, inv, d, d, d, 0, 0, g, g, g, False, False, 0, 0)
                    if m is not None and err == 1:
                        dif = np.abs(matriz(como("IMathTransform", c.Transform2).ArrayData) - T)
                        if dif[:3, :3].max() < giro and (suyo is not None or dif[k, 3] < 1e-3):
                            return
                        pruebas.append((alin, inv, round(dif[:3, :3].max(), 6), round(dif[:3, 3].max(), 4)))
                        a.EditUndo2(1)
                raise RuntimeError(f"{c.Name2}: relación {tipo} con {pl[EJE[k]]} no lo deja en su lugar; (alineación, invertida, giro, mm) {pruebas}")
            for tipo, i, k, g in orientacion(T[:3, :3]):
                relacion(tipo, i, k, g)
                n += 1
            for k in range(3):
                v = T[k, 3]
                relacion(COINCIDE if abs(v) < 1e-4 else DISTANCIA, None, k, abs(v))
                n += 1
            dif = np.abs(matriz(como("IMathTransform", c.Transform2).ArrayData) - T).max()
            exigir(dif < 2e-3, f"{c.Name2}: queda a {dif:.4f} de su lugar")
    finally:
        a.FeatureManager.EnableFeatureTree = True
        como("IModelView", a.ActiveView).EnableGraphicsUpdate = True
    for c, h in zip(cs, H):
        if len(h) > 3 and not h[3]:
            c.Visible = 0
    a.ForceRebuild3(False)
    cp.guardar(a, ruta)
    sw.CloseAllDocuments(True)
    return n


def controlar(sw, ARMAR: list, raiz: str, med: dict, hoy: list) -> int:
    """Reabre la cinta nueva y la compara con las piezas de hoy: [(archivo nuevo, matriz, visible, medidas)]. Todo tiene que salir de la carpeta raiz."""
    fallas, RAIZ = [], ARMAR[-1][0]
    d, err, av = sw.OpenDoc6(RAIZ, 2, 3, "", 0, 0)
    m = como("IModelDoc2", d)
    exigir(not resolver(como("IAssemblyDoc", d)), "quedan componentes livianos")

    def puestas() -> list:
        return [(c.GetPathName(), matriz(como("IMathTransform", c.Transform2).ArrayData)) for c in (como("IComponent2", x) for x in como("IAssemblyDoc", d).GetComponents(False)) if c.GetPathName().lower().endswith("prt")]
    P = puestas()

    def peor(esperado: list, P: list) -> float:
        """Mayor diferencia entre cada pieza esperada y la más cercana del mismo archivo, uno a uno."""
        q, libres = 0.0, collections.defaultdict(list)
        for r, t in P:
            libres[r.lower()].append(t)
        for r, t in esperado:
            L = libres[r.lower()]
            if not L:
                return float("inf")
            A = np.abs(np.array(L) - t).max((1, 2))
            i = int(A.argmin())
            q = max(q, float(A[i]))
            L.pop(i)
        return q
    esp = [(r, np.array(t)) for r, t, _, _ in hoy]
    corr = [(r, t.copy()) for r, t in esp]
    corr[0][1][0, 3] += 0.5
    dif, ctrl = peor(esp, P), peor(corr, P)
    cargados = {c.GetPathName().lower(): como("IModelDoc2", c.GetModelDoc2()) for c in (como("IComponent2", x) for x in como("IAssemblyDoc", d).GetComponents(False))}
    malos = m.Extension.GetWhatsWrongCount() + sum(q.Extension.GetWhatsWrongCount() for q in cargados.values())
    esperados = {r.lower() for r, _ in ARMAR if r != RAIZ} | {r.lower() for r in med}
    fuera = sorted(set(cargados) ^ esperados)
    igual = lambda a, b: list(a[:2]) == list(b[:2]) and abs(a[2] - b[2]) <= 1e-6 * abs(b[2])
    vol = {os.path.basename(r): v for r, v in med.items() if not igual(v["nueva"], v["hoy"])}
    copias = [os.path.basename(r) for r, _, _, v in hoy if not any(igual(v, x) for x in [med[r]["nueva"], *med[r].get("otras", ())])]
    f0 = foto(m)
    m.ForceRebuild3(False)
    mov = movidos(f0, foto(m))
    sw.CloseAllDocuments(True)
    # fijos y grados libres solo se leen bien con cada conjunto abierto en su documento
    fijos = libres = total = 0
    for r, H in ARMAR:
        q, e, _ = sw.OpenDoc6(r, 2, 3, "", 0, 0)
        hijos1 = [como("IComponent2", c) for c in como("IAssemblyDoc", q).GetComponents(True)]
        exigir(e == 0 and len(hijos1) == len(H), f"{r}: error {e}, hijos {len(hijos1)}")
        fijos, libres, total = fijos + sum(bool(c.IsFixed()) for c in hijos1), libres + sum(c.GetConstrainedStatus() != 3 for c in hijos1), total + len(hijos1)
        if r == RAIZ:                                         # control positivo, sin guardar: fijar una y soltar otra tiene que verse
            como("IModelDoc2", q).ClearSelection2(True)
            hijos1[0].Select4(False, None, False)
            como("IAssemblyDoc", q).FixComponent()
            ve = bool(hijos1[0].IsFixed())
        sw.CloseAllDocuments(True)
    for ok, t in ((err == 0, f"abre sin error ({err}; aviso {av}, 32 = pide regenerar)"), (not mov, f"al regenerar no se mueve nada {mov[:3]}"), (len(P) == len(esp), f"piezas {len(P)} de {len(esp)}"), (dif < 0.01, f"posición contra hoy, mayor diferencia {dif:.5f} mm"),
                  (ctrl > 0.4, f"control: detecta una pieza corrida 0,5 mm ({ctrl:.3f})"), (not fijos, f"fijos {fijos} de {total}"), (ve, "control: detecta una pieza fijada"), (not libres, f"sin definir {libres} de {total}, en {len(ARMAR)} conjuntos"), (not malos, f"avisos {malos} en {len(cargados) + 1} archivos"), (not fuera and all(x.startswith(raiz.lower()) for x in cargados), f"archivos cargados: exactamente los {len(esperados) + 1} nuevos {fuera[:3]}"),
                  (not vol, f"cuerpos, caras y volumen iguales en {len(med)} piezas {vol or ''}"), (not copias, f"las {len(hoy)} piezas de hoy miden igual que la que las reemplaza {collections.Counter(copias) or ''}")):
        di("OK   " if ok else "FALLA", t)
        fallas += [] if ok else [t]
    sw.CloseAllDocuments(True)
    return len(fallas)
