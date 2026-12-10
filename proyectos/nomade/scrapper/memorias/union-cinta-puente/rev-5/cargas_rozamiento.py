"""Cargas de rozamiento cinta–puente (ISO 5049-1 §3.2.5, μ = 0,25, caso II; D-70) para cargar en RISA como el BLC 41,
para CADA una de las 7 posiciones de V19_V2. Mismo criterio que rev-4/rozamiento_risa_RUEDA-DER.csv y
risa_*_N+Ft.xlsx (la corrida V19_Roz de RUEDA DER – CENTRO IZQUIERDO):
  F = μ·(N + |F_t|) por poste deslizante, con N = máximo de la fuerza vertical poste→cinta y |F_t| = máximo de la transversal
  en las combinaciones de servicio de la misma posición (LC 94 S1, 95 S3, 96 S4; factor 1). N < 0 (levantamiento) cuenta 0.
  Par de fuerzas a cada lado de la liberación: carga nodal −F en X en el nudo J del poste (cinta) y carga puntual +F en X en
  la barra del poste, en su extremo J. Los 2 fijos (M306, M308) no llevan carga.
Salida (planillas para pegar en RISA-3D, punto decimal): rozamiento_<posición>_nodal.xlsx y rozamiento_<posición>_barras.xlsx
Uso: python cargas_rozamiento.py"""
import csv, gzip, json, lzma
from pathlib import Path
import openpyxl
H = Path(__file__).resolve().parent
D = H.parents[2] / 'datos-risa' / 'V19_V2'
IF = json.load(gzip.open(H.parent / 'rev-4' / 'iface_v2.json.gz', 'rt'))
FIX, MU, SERV = {'M306', 'M308'}, 0.25, ('94', '95', '96')
OUT = H / 'rozamiento_por_posicion'; OUT.mkdir(exist_ok=True)
resumen = {}
for f in sorted(D.glob('Scrapper_V19_Integrado_*_35.txt.xz')):
    run = f.name[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    mem, nod = {}, {}
    for l in lzma.open(f, 'rt', errors='replace'):
        c = l.count(',')
        if c == 10 and ",'M" in l:
            r = next(csv.reader([l.strip()], quotechar="'"))
            if r[1].startswith('M'): mem[r[1]] = (r[2], r[3])
        elif c == 6 and ",'N" in l:
            r = next(csv.reader([l.strip()], quotechar="'"))
            try: nod[r[1]] = tuple(map(float, r[2:5]))
            except ValueError: pass
    filas = []
    for p in sorted(IF[run], key=lambda p: (nod[mem[p][1]][2], nod[mem[p][1]][0])):
        if p in FIX: continue
        N = max(max(IF[run][p][lc][1], 0.0) for lc in SERV)
        Ft = max(abs(IF[run][p][lc][2]) for lc in SERV)
        F = round(MU*(N + Ft), 3)
        i, j = mem[p]; L = sum((nod[j][k] - nod[i][k])**2 for k in range(3))**0.5
        filas.append((p, j, F, round(L, 2)))
    pos = run[:-3].replace(' - ', '_').replace(' ', '-')
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Nodal Loads'
    ws.append(['Node Label', 'L, D, M', 'Direction', 'Magnitude [kN]', 'Inactive'])
    for p, j, F, L in filas: ws.append([j, 'L', 'X', -F, None])
    wb.save(OUT / f'rozamiento_{pos}_nodal.xlsx')
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Member Point Loads'
    ws.append(['Member Label', 'Direction', 'Magnitude [kN]', 'Location [mm]'])
    for p, j, F, L in filas: ws.append([p, 'X', F, L])
    wb.save(OUT / f'rozamiento_{pos}_barras.xlsx')
    resumen[run] = dict(postes=len(filas), suma_kN=round(sum(x[2] for x in filas), 2), max_kN=max(x[2] for x in filas))
(OUT / 'resumen.json').write_text(json.dumps(resumen, indent=1, ensure_ascii=False), encoding='utf-8')
print(json.dumps(resumen, ensure_ascii=False))
