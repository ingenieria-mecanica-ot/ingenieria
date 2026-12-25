"""Tabla de nudos y listas para pasar a G: STEP nuevos, STEP viejos con su reemplazo y archivos de CAD que cambian. Solo lee G:."""
import csv
import glob
import os
import re

R = r"C:\ingenieria\piloto-solidworks\REVISAR"
S = R + r"\4 - Para pasar a G"


def guardar(nombre, filas):
    with open(nombre, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, delimiter=";").writerows(filas)
    print(os.path.basename(nombre), len(filas) - 1)


hoy = list(csv.reader(open(S + r"\step-en-G-hoy.csv", encoding="utf-8-sig"), delimiter=";"))[1:]
reemplazo = {"10.03 - Scrapper - Estructural": "10.03 - Scrapper - Estructural Puente", "10.03 - Scrapper - Puente": "mismo nombre", "10.03 - Scrapper - Sin Vias - Sin CT Colectora": "10.03 - Scrapper - Puente + CT Movil + Sin Vias",
             "10.03 - Scrapper": "10.03 - Scrapper - Completo", "Testera Puente + Via + Durmiente": "10.03 - Scrapper - Testera + Vias + Durmiente"}
guardar(S + r"\viejos-a-borrar.csv", [["carpeta", "archivo", "MB", "fecha", "lo reemplaza"]] + [f + [reemplazo[f[1][:-5]]] for f in hoy if f[0].endswith("Conjuntos")])
guardar(S + r"\viejos-que-quedan.csv", [["carpeta", "archivo", "MB", "fecha"]] + [f for f in hoy if not f[0].endswith("Conjuntos")])
guardar(S + r"\nuevos.csv", [["destino", "archivo", "MB"]] + [[d, os.path.basename(p), round(os.path.getsize(p) / 1e6, 2)] for c, d in
        ((S + r"\Conjuntos", r"10.03-Scrapper\V_Actual\Archivos Exportados\STEP\Conjuntos"), (R + r"\3 - STEP de nudos\Puente", r"10.03-Scrapper\V_Actual\Archivos Exportados\STEP\Nudos"),
         (R + r"\3 - STEP de nudos\Carro", r"10.04-Carro Redler\V_Actual\Archivos Exportados\STEP\Nudos")) for p in sorted(glob.glob(c + r"\*.STEP"))])
T = [["tipo", "se repite", "x", "y", "z", "archivo"]]
for l in open("../_control/tabla_carro.txt", encoding="utf-8"):
    m = re.match(r"(\S+) (\d+) \[([^\]]*)\]", l)
    if m:
        a = [os.path.basename(p) for p in glob.glob(R + rf"\3 - STEP de nudos\Carro\{m[1]} - *.STEP")]
        T.append([m[1], m[2], *[v.strip().replace(".0", "") for v in m[3].split(",")], a[0] if a else "FALTA"])
guardar(R + r"\3 - STEP de nudos\tipos del carro.csv", T)
print("faltan:", [t[0] for t in T if t[-1] == "FALTA"], "nudos:", sum(int(t[1]) for t in T[1:] if t[0].startswith("NC")))
