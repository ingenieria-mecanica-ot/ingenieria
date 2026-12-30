"""Rearma una cinta importada: piezas nativas sin vínculo, conjuntos sin «Fijar» y relaciones contra planos y origen.

python rearmar.py <STEP de la cinta> <ensamble local de hoy> <nombres-propuestos.csv> <carpeta nueva> [arbol | controlar]
El STEP dice dónde va cada pieza; el sólido y la posición de control salen del ensamble de hoy, sin tocarlo. No corrige agujeros.
"arbol" imprime lo que armaría, sin SolidWorks; "controlar" solo compara lo ya armado.
"""
import collections
import csv
import json
import os
import re
import sys

import numpy as np

from arbol_step import Step, base, iguales
from armador import armar, como, controlar, cp, di, exigir, matriz, medidas
from nombres import REGLAS, SUB

sys.stdout.reconfigure(encoding="utf-8")
COD = "10.07"
ORIGEN, HOY, NOMBRES, SAL = (os.path.abspath(a) for a in sys.argv[1:5])
PASO = sys.argv[5] if len(sys.argv) > 5 else ""
assert SAL.lower().startswith("c:\\ingenieria\\"), "solo copia local"
SUB = {**SUB, "07": "Módulos"}
# conjuntos nuevos, de adentro hacia afuera: (nombre de hoy, grupo, nombre). El que se llama como su carpeta lleva el número de la carpeta.
CONJ = [(re.compile(p), g, n) for p, g, n in [
    (r"^Bast simple 2m con placas nodales$", "01", "Bastidor 2 m"), (r"^Bast simple 3m con placas nodales$", "01", "Bastidor 3 m"), (r"^Bast simple con placas nodales$", "01", "Bastidor 6 m"),
    (r"^AB 800 30deg - Estructura", "02", "Estructura 30°"), (r"^AB800 - .88,9 x .25 CTO$", "02", "Rodillo de carga"), (r"^ESTACION STD 30", "02", "Estación portante"), (r"^Rod Ret STD.*cto$", "03", "Rodillo de retorno"),
    (r"^SKF_SNL 520$", "C", "SKF SNL 520-617"), (r"^Tambor de mando eje 100 - CTO$", "04", "Tambor motriz"), (r"^Tambor tensor -  CTO$", "05", "Tambor tensor"),
    (r"^CabezalMotriz$", "04", "Cabezal motriz"), (r"^CabezalTensor$", "05", "Cabezal tensor"), (r"^M2m$", "07", "Módulo 2 m"), (r"^M3m$", "07", "Módulo 3 m"), (r"^M6m$", "07", "Módulo 6 m"), (r"^CT MOVIL - REAL$", "", "CT Móvil")]]


S = Step(ORIGEN)
ARCHIVO = {}                                                  # (grupo, nombre) -> archivo de la pieza, según la tabla de nombres
for fila in csv.reader(open(NOMBRES, encoding="utf-8-sig"), delimiter=";"):
    if fila[0].startswith(COD):
        f = fila[2]
        g, n = ("C", f.split("\\")[1][:-7]) if f.startswith("Comerciales") else (f[6:8], f.split("\\")[1][14:-7])
        ARCHIVO[(g, n)] = os.path.join(os.path.dirname(SAL) if g == "C" else SAL, f)      # los comprados son de las dos cintas


def pieza_nueva(nombre: str) -> str:
    return ARCHIVO[next((g, n) for g, p, n in REGLAS if p.search(base(nombre)))]


def conj(pd: str):
    return next(((i, g, n) for i, (p, g, n) in enumerate(CONJ) if p.search(base(S.nombre(pd)).strip() if "SKF_SNL" not in S.nombre(pd) else "SKF_SNL 520")), None)


def hijos(pd: str, T=np.eye(4)) -> list:
    """Hijos con los niveles sin función propia ya aplanados: [(archivo nuevo, matriz)]."""
    r = []
    for h, t in S.hijos[pd]:
        r += [(pieza_nueva(S.nombre(h)), T @ t)] if S.pieza(h) else [(VARIANTE[h], T @ t)] if h in VARIANTE else hijos(h, T @ t)
    return r


def mismos(a: list, b: list) -> bool:
    """Mismos archivos en los mismos lugares, a menos de 0,03 mm: el redondeo del STEP."""
    b = list(b)
    for r, t in a:
        i = next((i for i, (q, u) in enumerate(b) if q == r and np.abs(u - t).max() < 0.03), None)
        if i is None:
            return False
        b.pop(i)
    return not b


# conjuntos por número de orden: los iguales son un solo archivo; la variante real lleva su módulo en el nombre
VARIANTE, ARMAR, numero = {}, [], collections.Counter(g for g, _ in ARCHIVO)
for i, (_, g, n) in enumerate(CONJ):
    distintos = []
    for pd in [p for p in S.hijos if (conj(p) or (None,))[0] == i]:
        H = hijos(pd)
        d = next((d for d in distintos if mismos(H, d[1])), None)
        if d is None:
            exigir(len(distintos) < 2, f"{n}: más de dos variantes")
            m = " - módulo 6 m" if distintos else ""      # la única variante: trae otro rodamiento y otra bulonería
            carpeta = os.path.join(os.path.dirname(SAL), "Comerciales") if g == "C" else os.path.join(SAL, f"{COD}.{g} - {SUB[g]}" if g else "")
            if g == "C":
                archivo = f"{n}{m}"
            elif not g or (n == SUB[g] and not distintos):
                archivo = f"{COD}{'.' + g if g else ''} - {n}{m}"
            else:
                numero[g] += 1
                archivo = f"{COD}.{g}.{numero[g]:02d} - {n}{m}"
            d = (os.path.join(carpeta, archivo + ".SLDASM"), H)
            distintos.append(d)
            ARMAR.append(d)
        VARIANTE[pd] = d[0]
RAIZ = ARMAR[-1][0]


def hojas(H: list, T=np.eye(4)) -> list:
    de = dict(ARMAR)
    return [x for r, t in H for x in (hojas(de[r], T @ t) if r in de else [(r, T @ t)])]


def piezas(sw) -> tuple:
    """Guarda cada pieza nativa una vez y devuelve sus medidas y la posición de todas las de hoy."""
    d, err, _ = sw.OpenDoc6(HOY, 2, 3, "", 0, 0)
    exigir(d, f"no abre {HOY} ({err})")
    como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)
    med, hoy = {}, []
    ocultos = {c.Name2 for c in (como("IComponent2", x) for x in como("IAssemblyDoc", d).GetComponents(False)) if c.IsHidden(False)}
    for c in (como("IComponent2", x) for x in como("IAssemblyDoc", d).GetComponents(False)):
        if not c.GetPathName().lower().endswith("prt"):
            continue
        ruta = pieza_nueva(c.Name2.split("/")[-1])
        cuerpos = c.GetBodies3(0, None)[0]
        hoy.append((ruta, matriz(como("IMathTransform", c.Transform2).ArrayData).tolist(), not any("/".join(c.Name2.split("/")[:i + 1]) in ocultos for i in range(c.Name2.count("/") + 1)), medidas(cuerpos)))
        if ruta in med:
            continue
        med[ruta] = {"hoy": hoy[-1][3]}
        p = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
        p.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
        for i, b in enumerate(cuerpos):
            f = como("IPartDoc", p).CreateFeatureFromBody3(como("IBody2", como("IBody2", b).Copy()), False, 0)
            exigir(f, f"cuerpo de {ruta}")
            como("IFeature", f).Name = "Sólido del fabricante" + (f" {i + 1}" if i else "")
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        cp.guardar(p, ruta)
        med[ruta]["nueva"] = medidas(como("IPartDoc", p).GetBodies2(0, False))
        sw.CloseDoc(p.GetTitle())
    exigir(set(med) == set(ARCHIVO.values()), f"piezas contra la tabla {set(ARCHIVO.values()) ^ set(med)}")
    sw.CloseAllDocuments(True)
    return med, hoy


def arbol() -> None:
    grupos = collections.defaultdict(list)
    for pd in S.reps:
        if S.pieza(pd):
            grupos[pieza_nueva(S.nombre(pd))].append(S.pieza(pd))
    malas = [r for r, v in grupos.items() if any(iguales(v[0], x) != "iguales" for x in v[1:])]
    di("piezas", len(grupos), "| con copias que no son iguales", malas, "| hojas", len(hojas(ARMAR[-1][1])))
    for r, H in ARMAR:
        print(os.path.relpath(r, SAL), "|", len(H), dict(collections.Counter(os.path.basename(h[0])[:-7] for h in H)) if len(sys.argv) > 6 else "")


if __name__ == "__main__":
    arbol()
    if PASO == "arbol":
        sys.exit()
    J = os.path.join(os.path.dirname(SAL), os.path.basename(SAL) + "-medidas.json")
    sw, propio = cp.conectar()
    try:
        if PASO == "controlar":
            med, hoy = json.load(open(J, encoding="utf-8"))
        else:
            if os.path.exists(J):                             # reanuda: conserva lo ya guardado
                med, hoy = json.load(open(J, encoding="utf-8"))
            else:
                exigir(not os.path.exists(SAL), "la carpeta de salida ya existe")
                med, hoy = piezas(sw)
                json.dump((med, hoy), open(J, "w", encoding="utf-8"), ensure_ascii=False)
            di("piezas nativas", len(med), "| piezas de hoy", len(hoy))
            for r, H in (x for x in ARMAR if not os.path.exists(x[0])):
                di("conjunto", os.path.basename(r), "| hijos", len(H), "| relaciones", armar(sw, r, H))
        n = controlar(sw, ARMAR, os.path.dirname(SAL), med, hoy)
        di("Resumen", "OK" if not n else f"{n} fallas")
    finally:
        sw.CloseAllDocuments(True)
        if propio:
            sw.ExitApp()
