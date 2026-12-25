"""Rearma la CT Colectora (nativa): cada pieza conserva sus operaciones, con nombre nuevo y sin vínculos a otros archivos; conjuntos sin «Fijar».

python rearmar_nativa.py <ensamble local de hoy> <nombres-propuestos.csv> <carpeta nueva> [medir | arbol | controlar]
Los agujeros hechos a nivel de ensamble no están en el archivo de la pieza: donde una pieza cambia según su lugar, cada forma es un archivo con el sólido tal como está armado.
Comprados y Toolbox: sólido sin vínculo a la biblioteca, compartido con la otra cinta si mide igual. "medir" lee la cinta de hoy y para.
"""
import collections
import csv
import json
import os
import re
import shutil
import sys

import numpy as np

from armador import armar, como, controlar, cp, di, exigir, matriz, resolver
from nombres import REGLAS, SUB, base

sys.stdout.reconfigure(encoding="utf-8")
COD = "10.08"
HOY, NOMBRES, SAL = (os.path.abspath(a) for a in sys.argv[1:4])
PASO = sys.argv[4] if len(sys.argv) > 4 else ""
assert SAL.lower().startswith("c:\\ingenieria\\") and not HOY.lower().startswith("g:"), "solo copia local"
RAIZ = os.path.dirname(SAL)
SUB = {**SUB, "08": "Módulos"}
J, JM = (os.path.join(RAIZ, f"{COD}-{x}.json") for x in ("lectura", "medidas"))
CONJ = [(re.compile(p), g, n) for p, g, n in [
    (r"^Bast simple 2m con placas nodales$", "01", "Bastidor 2 m"), (r"^Bast simple con placas nodales$", "01", "Bastidor 6 m"),
    (r"^AB 800 30deg - Estructura", "02", "Estructura 30°"), (r"^AB800 - .88,9 x .25 CTO$", "02", "Rodillo de carga"), (r"^ESTACION STD 30", "02", "Estación portante"), (r"^Rod Ret STD.*cto$", "03", "Rodillo de retorno"),
    (r"^SKF_SNL 520", "C", "SKF SNL 520-617"), (r"^Tambor de mando eje 100 - CTO$", "04", "Tambor motriz"), (r"^Tambor tensor -  CTO$", "05", "Tambor tensor"),
    (r"^cab Mando bast simple cto$", "04", "Cabezal motriz"), (r"^cab tensor bast simple cto$", "05", "Cabezal tensor"), (r"^Bast simple 2m con estaciones$", "08", "Módulo 2 m"), (r"^Bast simple con estaciones$", "08", "Módulo 6 m")]]


def firma(cuerpos) -> list:
    """[cuerpos, caras, volumen, área, centro, inercia]: distingue también un agujero corrido con las mismas caras."""
    v = [(b.GetFaceCount(), b.GetMassProperties(1.0)) for b in (como("IBody2", x) for x in cuerpos or ())]
    M = np.array([m for _, m in v]) if v else np.zeros((1, 12))
    vol = M[:, 3].sum()
    return [len(v), sum(n for n, _ in v), vol * 1e9, M[:, 4].sum() * 1e6, *((M[:, :3] * M[:, 3:4]).sum(0) / vol * 1000 if vol else [0] * 3), *(np.sort(M[:, 6:9], 0).sum(0) * 1e12)]


def igual(a, b) -> bool:
    if list(a[:2]) != list(b[:2]):
        return False
    a, b = np.array(a[2:]), np.array(b[2:])
    return bool(np.all(np.abs(a[:2] - b[:2]) <= 1e-6 * np.abs(b[:2])) and np.abs(a[2:5] - b[2:5]).max() < 1e-3 and np.all(np.abs(a[5:] - b[5:]) <= 1e-5 * np.abs(b[5:]).max()))


def abrir(sw, ruta: str, modo: int = 3):
    d, err, _ = sw.OpenDoc6(ruta, 1 if ruta.lower().endswith("prt") else 2, modo, "", 0, 0)
    exigir(d, f"no abre {ruta} ({err})")
    return como("IModelDoc2", d)


def cargar(sw):
    a = como("IAssemblyDoc", abrir(sw, HOY))
    exigir(not resolver(a), "quedan componentes livianos")
    return [c for c in (como("IComponent2", x) for x in a.GetComponents(False)) if c.GetSuppression2()]


def leer(sw) -> list:
    r = []
    for c in cargar(sw):
        pieza = c.GetPathName().lower().endswith("prt")
        r.append({"n": c.Name2, "ruta": c.GetPathName(), "cfg": c.ReferencedConfiguration, "t": matriz(como("IMathTransform", c.Transform2).ArrayData).tolist(), "oculta": c.Visible == 0, "firma": firma(c.GetBodies3(0, None)[0]) if pieza else None})
    sw.CloseAllDocuments(True)
    return r


ARCHIVO, numero = {}, collections.Counter()
for fila in csv.reader(open(NOMBRES, encoding="utf-8-sig"), delimiter=";"):
    if fila[0].startswith(COD):
        f = fila[2]
        g, n = ("C", f.split("\\")[1][:-7]) if f.startswith("Comerciales") else (f[6:8], f.split("\\")[1][14:-7])
        ARCHIVO[(g, n)] = os.path.join(RAIZ if g == "C" else SAL, f)
        numero[g] += 1


def clave(ruta: str):
    return next((g, n) for g, p, n in REGLAS if p.search(base(os.path.basename(ruta)[:-7])))


def variante(ruta: str, i: int, total: int) -> str:
    return ruta if total == 1 else f"{ruta[:-7]} - {i + 1:02d}{ruta[-7:]}"


def formas(L: list) -> tuple:
    """Una entrada por archivo nuevo. L queda con "nueva" en cada pieza."""
    F = {}
    for c in (c for c in L if c["firma"]):
        v = F.setdefault((clave(c["ruta"]), ), [])
        k = next((k for k in v if (k["ruta"].lower(), k["cfg"]) == (c["ruta"].lower(), c["cfg"]) and igual(c["firma"], k["firma"])), None)
        if k is None:
            k = {"ruta": c["ruta"], "cfg": c["cfg"], "firma": c["firma"], "n": 0, "ej": c["n"]}
            v.append(k)
        k["n"] += 1
        c["k"] = k
    R = []
    for (k,), v in F.items():
        # el mismo archivo con otra configuración no es otra pieza: solo cuenta como forma nueva si cambia el mismo par archivo-configuración
        por_cfg = collections.Counter((x["ruta"].lower(), x["cfg"]) for x in v)
        rutas = {x["ruta"].lower() for x in v}
        exigir(len(rutas) == 1, f"{k}: dos archivos de hoy para un nombre nuevo {rutas}")
        cambia = max(por_cfg.values()) > 1
        v.sort(key=lambda x: -x["n"])
        for i, x in enumerate(v):
            x["nueva"] = variante(ARCHIVO[k], i, len(v)) if cambia else ARCHIVO[k]
            x["solido"] = cambia or k[0] == "C"
            exigir(not x["solido"] or cambia or len(v) == 1, f"{k}: comprado con dos configuraciones")
            R.append(x)
    return R


def mismos(a: list, b: list) -> bool:
    b = list(b)
    for r, t, *resto in a:
        i = next((i for i, (q, u, *otro) in enumerate(b) if q == r and otro == resto and np.abs(np.array(u) - t).max() < 0.01), None)
        if i is None:
            return False
        b.pop(i)
    return not b


def armado(L: list) -> list:
    hijos_de = collections.defaultdict(list)
    for c in L:
        c["T"] = np.array(c["t"])
        hijos_de[c["n"].rpartition("/")[0]].append(c)
    CUAL, ARMAR = {}, []

    def tipo(c):
        return next((i for i, (p, _, _) in enumerate(CONJ) if p.search(base(os.path.basename(c["ruta"])[:-7]))), None)

    def hijos(nombre: str, inv: np.ndarray) -> list:
        r = []
        for h in hijos_de[nombre]:
            if h["firma"]:
                r.append((h["k"]["nueva"], inv @ h["T"], "" if h["k"]["solido"] else h["cfg"], not h["oculta"]))
            elif h["n"] in CUAL:
                r.append((CUAL[h["n"]], inv @ h["T"], "", not h["oculta"]))
            else:
                exigir(not h["oculta"], f"{h['n']}: conjunto sin función propia y oculto")
                r += hijos(h["n"], inv)
        return r
    for i, (_, g, n) in enumerate(CONJ):
        distintos = []
        for c in [c for c in L if not c["firma"] and tipo(c) == i]:
            H = hijos(c["n"], np.linalg.inv(c["T"]))
            d = next((d for d in distintos if mismos(H, d[0])), None)
            if d is None:
                d = (H, [])
                distintos.append(d)
            d[1].append(c["n"])
        distintos.sort(key=lambda d: -len(d[1]))
        propia = len(distintos) == 1 and g != "C" and n == SUB[g]
        if not propia and g != "C":
            numero[g] += 1
        cod = "" if g == "C" else f"{COD}.{g} - " if propia else f"{COD}.{g}.{numero[g]:02d} - "
        carpeta = os.path.join(RAIZ, "Comerciales") if g == "C" else os.path.join(SAL, f"{COD}.{g} - {SUB[g]}")
        for j, (H, quienes) in enumerate(distintos):
            propio = " - CT Colectora" if g == "C" and any(" - CT Colectora." in h[0] for h in H) else ""
            r = variante(os.path.join(carpeta, f"{cod}{n}{propio}.SLDASM"), j, len(distintos))
            ARMAR.append((r, H))
            CUAL.update({q: r for q in quienes})
    ARMAR.append((os.path.join(SAL, f"{COD} - CT Colectora.SLDASM"), hijos("", np.eye(4))))
    return ARMAR


def medir_nuevo(sw, x: dict) -> tuple:
    """Medidas del archivo nuevo y cuántos vínculos externos vivos le quedan (estado 0 = cortado; la ruta vieja queda solo como texto)."""
    m = abrir(sw, x["nueva"])
    if x["cfg"] in m.GetConfigurationNames():
        m.ShowConfiguration2(x["cfg"])
    else:
        x["solido"] = True                                    # ya se guardó como sólido: no tiene las configuraciones de hoy
    f = firma(como("IPartDoc", m).GetBodies2(0, False))
    vivos = [e for e in m.ListExternalFileReferences2(*[None] * 7)[4] or () if e != 0]
    sw.CloseAllDocuments(True)
    return f, len(vivos)


def solidos(sw, faltan: dict) -> None:
    for c in cargar(sw) if faltan else ():
        x = faltan.get(c.Name2)
        if x is None:
            continue
        p = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
        p.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
        for i, b in enumerate(c.GetBodies3(0, None)[0]):
            f = como("IPartDoc", p).CreateFeatureFromBody3(como("IBody2", como("IBody2", b).Copy()), False, 0)
            exigir(f, f"cuerpo de {x['nueva']}")
            como("IFeature", f).Name = "Sólido del fabricante" + (f" {i + 1}" if i else "")
        os.makedirs(os.path.dirname(x["nueva"]), exist_ok=True)
        cp.guardar(p, x["nueva"])
        sw.CloseDoc(p.GetTitle())
    sw.CloseAllDocuments(True)


def piezas(sw, R: list) -> None:
    for x in R:                                               # comprado que ya existe por la otra cinta: se usa si mide igual en sus ejes
        if x["solido"] and os.path.exists(x["nueva"]) and not igual(medir_nuevo(sw, x)[0], x["firma"]):
            x["nueva"] = x["nueva"][:-7] + " - CT Colectora.SLDPRT"
            di("comprado distinto en las dos cintas", os.path.basename(x["nueva"]))
    for r, ruta in {x["nueva"]: x["ruta"] for x in R if not x["solido"]}.items():
        if os.path.exists(r):
            continue
        os.makedirs(os.path.dirname(r), exist_ok=True)
        shutil.copyfile(ruta, r)
        os.chmod(r, 0o666)
        m = abrir(sw, r, 1)
        m.Extension.BreakAllExternalFileReferences2(False)
        m.Save3(1, 0, 0)                                      # si no quedó bien lo ve la medición de abajo, que reabre el archivo
        sw.CloseAllDocuments(True)
    for x in (x for x in R if not x["solido"]):
        x["medida"], x["vivos"] = medir_nuevo(sw, x)
        if not igual(x["medida"], x["firma"]):                # sus agujeros están hechos en el ensamble, no en el archivo de la pieza
            di("con agujeros de ensamble, va el sólido armado:", os.path.basename(x["nueva"]), x["medida"][:2], "->", x["firma"][:2])
            x["solido"] = True
            os.remove(x["nueva"])
    solidos(sw, {x["ej"]: x for x in R if x["solido"] and not os.path.exists(x["nueva"])})
    for x in (x for x in R if x["solido"]):
        x["medida"], x["vivos"] = medir_nuevo(sw, x)
    malas = [(os.path.basename(x["nueva"]), x["cfg"], x["vivos"], x["firma"][:5], x["medida"][:5]) for x in R if x["vivos"] or not igual(x["medida"], x["firma"])]
    for m in malas:
        di("FALLA pieza", *m)
    exigir(not malas, f"{len(malas)} piezas no salen iguales")
    di("piezas", len(R), "| con sus operaciones", sum(not x["solido"] for x in R), "| sólidos", sum(x["solido"] for x in R))


def main() -> None:
    sw, propio = cp.conectar()
    try:
        if not os.path.exists(J):
            json.dump(leer(sw), open(J, "w", encoding="utf-8"), ensure_ascii=False)
        L = json.load(open(J, encoding="utf-8"))
        R = formas(L)
        di("componentes", len(L), "| piezas", sum(x["n"] for x in R), "| formas", len(R), "| sólidos", sum(x["solido"] for x in R))
        for k, n in collections.Counter(x["nueva"] for x in R).items():
            if " - 0" in os.path.basename(k)[-12:] or n > 1:
                print("   ", os.path.basename(k), [(x["cfg"], x["n"], x["firma"][:2], round(x["firma"][2])) for x in R if x["nueva"] == k])
        if PASO != "medir":
            if PASO != "arbol":
                piezas(sw, R)
            ARMAR = armado(L)
            for r, H in ARMAR:
                print(os.path.relpath(r, RAIZ), "|", len(H), "| ocultos", sum(not h[3] for h in H))
            if PASO not in ("arbol", "controlar"):
                for r, H in (x for x in ARMAR if not os.path.exists(x[0])):
                    di("conjunto", os.path.basename(r), "| hijos", len(H), "| relaciones", armar(sw, r, H))
            if PASO != "arbol":
                hoy = [(c["k"]["nueva"], c["t"], not c["oculta"], c["firma"][:3]) for c in L if c["firma"]]
                med = {}
                for x in R:                                   # una pieza con dos configuraciones trae dos medidas
                    med.setdefault(x["nueva"], {"hoy": x["firma"][:3], "nueva": x["medida"][:3], "otras": []})["otras"].append(x["medida"][:3])
                n = controlar(sw, ARMAR, RAIZ, med, hoy)
                di("Resumen", "OK" if not n else f"{n} fallas")
    finally:
        sw.CloseAllDocuments(True)
        if propio:
            sw.ExitApp()


if __name__ == "__main__":
    main()
