"""Esfuerzos de los 22 postes de la unión cinta–puente, tal como los reporta RISA V19 (bloque 8: esfuerzos por sección).

Columnas del bloque 8: índice, LC, barra, sección, N, Vy, Vz, T, My, Mz [kN, kN·m] (RISA: compresión positiva, ejes locales).
Estaciones a L/4 = 73,2 mm. Estación 1 = pie (eje del TS); 2 = 73,2 del eje = 33,2 sobre la cara del TS (cubre la soldadura poste–TS, a 0 de la cara, junto con la 1); 4 = 3L/4 = 219,5 mm del eje del TS = 179,5 mm sobre su cara: nivel del asiento (178,0).
Estación 5 = extremo J (nudo superior de RISA, 252,7 sobre la cara del TS; en el CAD ahí ya no hay poste): se toma max(4; 5) como cota.
No se interpola entre estaciones (D-46, normas §6.8). Sin rozamiento (decisión de Fede, 9 dic).
Uso: V19_TXT=<carpeta .txt> python3 postes_fuerzas.py -> postes_fuerzas.json.gz  {run: {poste: {est: {LC: [6]}}}} (estaciones 1 a 5)
"""
import glob, json, os
D = os.environ.get('V19_TXT', '.')
HERE = os.path.dirname(os.path.abspath(__file__))
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt')):
    run = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-4]
    mem = set()
    with open(f, errors='replace') as h:
        for l in h:
            if l.count(',') == 10 and "'1_Union Cinta Puente'" in l and ",'M" in l:
                mem.add(l.split(',')[1].strip("'"))
    o = out[run] = {p: {e: {} for e in '12345'} for p in mem}
    lc = m = None
    with open(f, errors='replace') as h:
        for l in h:
            if l.count(',') != 9: continue
            r = l.rstrip('\n').split(',')
            if r[3] not in ('1', '2', '3', '4', '5') or "'NC'" in l: continue  # bloque 8 (I/J: bloque 10; 'NC': bloque 13)
            if r[1] not in ("''", ''): lc, m = int(r[1]), r[2].strip("'")
            if m in mem and 8 <= lc <= 96:
                o[m][r[3]][str(lc)] = [float(x) for x in r[4:10]]
n = {k: sum(len(v[e]) for v in d.values() for e in v) for k, d in out.items()}
assert all(x == 22 * 5 * 89 for x in n.values()), n
import gzip
json.dump(out, gzip.open(os.path.join(HERE, 'postes_fuerzas.json.gz'), 'wt'))
print('ok', len(out), 'corridas')
