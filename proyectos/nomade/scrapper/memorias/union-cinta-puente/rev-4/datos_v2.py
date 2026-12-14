"""Datos de RISA V19_V2 (contrapeso 35 kN, sin salientes 50×50; corridas del 9 dic) para la unión cinta–puente, Rev. 4.

Lee las exportaciones comprimidas de datos-risa/V19_V2/ (7, Drive Reportes/V19_V2) o, con DATOS=V19_Roz, de datos-risa/V19_Roz/
(Drive Reportes/V19_V2_Roz, con el rozamiento cinta–puente; salidas con sufijo _roz).
Tal cual las reporta RISA (D-46, normas §6.8): no se interpola ni se reconstruye nada.

Salidas (en esta carpeta):
  postes_v2.json.gz  {corrida: {poste: {est: {LC: [N, Vy, Vz, T, My, Mz]}}}}  bloque 8, kN y kN·m, 5 estaciones, LC 8–96
  iface_v2.json.gz   {corrida: {poste: {LC: [Fx, Fy, Fz]}}}  fuerza que el apoyo hace sobre la cinta, global (X longitudinal,
                     Y vertical, Z transversal) = fuerza de extremo J del poste pasada a ejes globales, con el signo
                     de rev-3/iface_fijo.py (−(−F_J)); en V2 no hay saliente.
  postes_v2_nudos.json  {poste: {"I": [x,y,z], "J": [x,y,z], "fijo": bool}}
Convención de ejes locales del poste (igual que _cargas-v19/run_all.py, verificada por equilibrio de nudos en la Rev. 2):
  x = J − I (hacia arriba); z = Z global; y = z × x = −X global.
Fijos: los postes sin liberación en el modelo V2 (M306 y M308, x = −10 313), leído del .r3d (datos-risa/V19_V2/modelo).
"""
import csv, glob, gzip, json, lzma, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.environ.get('DATOS', 'V19_V2')          # V19_Roz: corridas con el BLC 41 Rozamiento (10/12; LC 18–53 con +1,33 y 97–132 con −1,33)
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'datos-risa', SET))
SUF = '' if SET == 'V19_V2' else '_roz'
LCMAX = 96 if SET == 'V19_V2' else 132   # los reportes V19_Roz traen LC 8–132
FIX = {'M306', 'M308'}
post, iface, nudos = {}, {}, {}
for f in sorted(glob.glob(os.path.join(SRC, 'Scrapper_V19_Integrado_*_35.txt.xz'))):
    run = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    L = lzma.open(f, 'rt', errors='replace').read().split('\n')
    mem, nod = {}, {}
    for l in L:
        if l.count(',') == 10 and "'1_Union Cinta Puente'" in l:
            r = next(csv.reader([l], quotechar="'"))
            if r[1].startswith('M') and r[2].startswith('N'):
                mem[r[1]] = (r[2], r[3])
    need = {n for m in mem.values() for n in m}
    for l in L:
        r = l.split(',')
        if len(r) == 7 and r[0].isdigit() and r[1].strip("'") in need and r[1].strip("'") not in nod:
            nod[r[1].strip("'")] = np.array([float(x) for x in r[2:5]])
    assert len(mem) == 22 and len(nod) == 44, (run, len(mem), len(nod))
    P = post[run] = {p: {e: {} for e in '12345'} for p in mem}
    J = {}
    lc = m = None
    for l in L:
        r = l.split(',')
        if len(r) == 10 and r[3] in ('1', '2', '3', '4', '5', 'I', 'J') and "'NC'" not in l:
            if r[1] not in ("''", ''):
                lc, m = int(r[1]), r[2].strip("'")
            if m in mem and 8 <= lc <= LCMAX:
                v = [float(x) for x in r[4:10]]
                if r[3] == 'J': J[(m, lc)] = v
                elif r[3] in '12345': P[m][r[3]][str(lc)] = v
    o = iface[run] = {}
    for p, (i, j) in mem.items():
        x = nod[j] - nod[i]; x /= np.linalg.norm(x)
        z = np.array([0, 0, 1.]); y = np.cross(z, x)
        nudos[p] = {'I': nod[i].tolist(), 'J': nod[j].tolist(), 'fijo': p in FIX}
        o[p] = {}
        for lc in range(8, LCMAX + 1):
            v = J[(p, lc)]
            F = v[0]*x + v[1]*y + v[2]*z          # extremo J en ejes globales
            # signo de rev-3/iface_fijo.py (verificado por equilibrio en la Rev. 2): sobre la cinta = −(−F_J) = +F_J
            o[p][str(lc)] = [round(float(c), 4) for c in F]
n = {k: sum(len(v[e]) for v in d.values() for e in v) for k, d in post.items()}
assert all(x == 22*5*(LCMAX - 7) for x in n.values()), n
json.dump(post, gzip.open(os.path.join(HERE, f'postes_v2{SUF}.json.gz'), 'wt'))
json.dump(iface, gzip.open(os.path.join(HERE, f'iface_v2{SUF}.json.gz'), 'wt'))
json.dump(nudos, open(os.path.join(HERE, f'postes_v2{SUF}_nudos.json'), 'w'), indent=0)
print('ok', len(post), 'corridas', sorted(post))
