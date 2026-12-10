"""Comparación RISA V19_V2 (20 deslizantes liberados, código 2176) contra V19_V2_Fijo (los 22 apoyos fijos), posición
RUEDA DER – CENTRO IZQUIERDO, contrapeso 35 kN. Corrida de F. Allegri del 10/12 (Drive: 10.03-Scrapper/RISA/Reportes/V19_V2_Fijo).
Esfuerzos tal cual del reporte (sin modelos propios, normas §6.8). LC 8–68 (casos I–III, ×ν).
Uso: python comparacion_fijos.py RUTA_V19_V2_Fijo.txt -> comparacion_fijos.json
Bloques del reporte (README de datos-risa, S-033): 2.º bloque de 9 columnas = desplazamientos de nudos (dx, dy, dz [mm]);
1.er bloque de 10 columnas = esfuerzos por sección (N, Vy, Vz, T, My, Mz) con barra y LC vacíos en las secciones 2–5;
bloque de 15 columnas = code check (UC)."""
import csv, gzip, json, lzma, sys, collections
from pathlib import Path
H = Path(__file__).resolve().parent
V2 = H.parents[2] / 'datos-risa' / 'V19_V2' / 'Scrapper_V19_Integrado_RUEDA DER - CENTRO IZQUIERDO_35.txt.xz'
PF = json.load(gzip.open(H.parent / 'rev-4' / 'postes_v2.json.gz', 'rt'))
POSTS = set(PF['CENTRADO_35']); FIX = {'M306', 'M308'}
LC = range(8, 69)

def leer(op):
    b9, cur, sec, uc = [], [], {}, collections.defaultdict(float)
    lc = m = None; en10 = 0
    for l in op():
        n = l.count(',') + 1
        if n not in (9, 10, 15): continue
        r = next(csv.reader([l.strip()], quotechar="'"))
        if n == 9:
            if r[0] == '1' and cur: b9.append(cur); cur = []
            cur.append(r)
        elif n == 10 and en10 < 2:
            if r[0] == '1': en10 += 1
            if en10 > 1: continue
            if r[1]: lc = int(r[1])
            if r[2]: m = r[2]
            if m in POSTS and r[3] == '5': sec[(m, lc)] = [float(x) for x in r[4:10]]
        elif n == 15:
            try:
                if int(r[1]) in LC: uc[r[2]] = max(uc[r[2]], float(r[4]))
            except ValueError: pass
    b9.append(cur)
    dy = {(r[2], int(r[1])): float(r[4]) for r in b9[1]}
    return dy, sec, uc

A = leer(lambda: lzma.open(V2, 'rt', errors='replace'))
B = leer(lambda: open(sys.argv[1], encoding='latin-1'))
out = {}
wa = min(((v, n, lc) for (n, lc), v in A[0].items() if lc in LC)); wb = min(((v, n, lc) for (n, lc), v in B[0].items() if lc in LC))
out['flecha_max'] = dict(liberados=wa, fijos=wb)
lab = ['N', 'Vy', 'Vz', 'T', 'My', 'Mz']
for g, ps in (('deslizantes', POSTS - FIX), ('fijos', FIX)):
    out['punta_' + g] = {l: [max(abs(s[(p, lc)][i]) for p in ps for lc in LC if (p, lc) in s) for s in (A[1], B[1])] for i, l in enumerate(lab)}
ch = sorted(((B[2][m] - A[2].get(m, 0), m, A[2].get(m, 0), B[2][m]) for m in B[2]), reverse=True)
out['uc_suben'] = [(m, a, b) for _, m, a, b in ch[:12]]
out['uc_bajan'] = [(m, a, b) for _, m, a, b in ch[-8:]]
(H / 'comparacion_fijos.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out))
