"""Flechas del puente y de la punta del redler, tal cual las da RISA (normas §6.8), en las 7 posiciones de V19_V2
(20 deslizantes liberados) y en V19_V2_Fijo (los 22 apoyos fijos, posición RUEDA DER – CENTRO IZQUIERDO).
Combinaciones: de diseño (LC 8–68, casos I–III con ν) y de servicio (LC 94 S1 = L1+L4+excavación normal, 95 S3 = L1+L4,
96 S4 = L2+L5+excavación anormal A vacío; todas con factor 1, bloque 6 del reporte).
Nudos del puente: extremos de las barras de los grupos "1_…" salvo "1_Union Cinta Puente". Punta del redler: N423 (grupo
RIGID LREDLER). Desplazamiento vertical dy [mm] del 2.º bloque de 9 columnas (README de datos-risa, S-033).
Uso: python deflexiones.py [RUTA_V19_V2_Fijo.txt] -> deflexiones.json"""
import csv, glob, json, lzma, sys
from pathlib import Path
H = Path(__file__).resolve().parent
D = H.parents[2] / 'datos-risa' / 'V19_V2'
L_PUENTE = 20626.0                      # luz entre ejes de rieles (F. Allegri, 10/12)
GR = {'diseño (LC 8–68, ×ν)': range(8, 69), 'servicio (LC 94–96)': range(94, 97)}

def leer(op):
    mem, b9, cur = {}, [], []
    for l in op():
        c = l.count(',')
        if c == 10 and ",'M" in l:
            r = next(csv.reader([l.strip()], quotechar="'"))
            if r[1].startswith('M'): mem[r[1]] = (r[2], r[3], r[6])
        elif c == 8:
            r = next(csv.reader([l.strip()], quotechar="'"))
            if r[0] == '1' and cur: b9.append(cur); cur = []
            cur.append(r)
    b9.append(cur)
    puente = {n for i, j, g in mem.values() if g.startswith('1_') and g != '1_Union Cinta Puente' for n in (i, j)}
    dy = {(r[2], int(r[1])): float(r[4]) for r in b9[1]}
    out = {}
    for nom, rg in GR.items():
        p = min(((v, n, lc) for (n, lc), v in dy.items() if lc in rg and n in puente), default=None)
        t = min(((v, n, lc) for (n, lc), v in dy.items() if lc in rg and n == 'N423'), default=None)
        out[nom] = dict(puente=p, L_sobre_f=round(L_PUENTE/abs(p[0])) if p else None, punta_redler=t)
    return out

res = {}
for f in sorted(D.glob('Scrapper_V19_Integrado_*_35.txt.xz')):
    res['V2 ' + f.name[len('Scrapper_V19_Integrado_'):-len('_35.txt.xz')]] = leer(lambda f=f: lzma.open(f, 'rt', errors='replace'))
if len(sys.argv) > 1:
    res['Fijo RUEDA DER - CENTRO IZQUIERDO'] = leer(lambda: open(sys.argv[1], encoding='latin-1'))
(H / 'deflexiones.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
for k, v in res.items():
    print(k, json.dumps(v, ensure_ascii=False))
