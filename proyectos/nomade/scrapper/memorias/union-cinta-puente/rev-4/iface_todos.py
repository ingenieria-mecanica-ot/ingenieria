"""Fuerza que cada apoyo FIJO (M306, M308) hace sobre la cinta, por LC, desde RISA V19 (bloque 10: fuerzas de extremo I/J,
ejes locales), igual que _cargas-v19/run_all.py: −(poste J + saliente en el nudo superior), en ejes globales
(X longitudinal, Y vertical, Z transversal). Convención de ejes verificada por equilibrio de nudos (run_all.py).
Versión para los 22 apoyos (rango de F_t de deslizantes y fijos).
Uso: V19_TXT=<carpeta .txt> python3 iface_fijo.py -> iface_todos.json {corrida: {poste: {LC: [Fx, Fy, Fz]}}}
"""
import glob, json, os, csv
import numpy as np
D = os.environ.get('V19_TXT', '.')
HERE = os.path.dirname(os.path.abspath(__file__))
Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
FIX = tuple(sorted(set(k.split('|')[0] for k in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rev-3', 'postes_risa.json'))))))
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt')):
    run = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-4]
    L = open(f, errors='replace').read().split('\n')
    mem, nod = {}, {}
    for l in L:
        r = next(csv.reader([l], quotechar="'")) if l else []
        if len(r) == 11 and r[1].startswith('M') and r[2].startswith('N'):
            mem[r[1]] = (r[2], r[3], r[6])
    need = {n for m in mem.values() for n in m[:2]}
    for l in L:
        r = l.split(',')
        if len(r) >= 5 and r[0].isdigit() and r[1].strip("'") in need and r[1].strip("'") not in nod:
            try: nod[r[1].strip("'")] = np.array([float(x) for x in r[2:5]])
            except ValueError: pass
    sal = {}
    for m, (i, j, s) in mem.items():
        if s == '1_Saliente C50': sal[i] = (m, 'I'); sal[j] = (m, 'J')
    def axes(m):
        x = nod[mem[m][1]] - nod[mem[m][0]]; x /= np.linalg.norm(x)
        if abs(abs(x @ Y) - 1) < 1e-6: z = Z if x @ Y > 0 else -Z
        else: z = np.cross(x, Y); z /= np.linalg.norm(z)
        return x, np.cross(z, x), z
    keep = {}
    for p in FIX:
        keep[p] = [(p, 'J')] + ([sal[mem[p][1]]] if mem[p][1] in sal else [])
    want = {m for v in keep.values() for m, _ in v}
    R = {}; lc = m = None
    for l in L:
        r = l.split(',')
        if len(r) == 10 and r[3] in ('I', 'J'):
            if r[1] not in ("''", ''): lc, m = int(r[1]), r[2].strip("'")
            if m in want and 8 <= lc <= 17: R[(lc, m, r[3])] = np.array([float(x) for x in r[4:7]])
    o = out[run] = {}
    for p in FIX:
        o[p] = {}
        for lc in range(8, 18):
            F = np.zeros(3)
            for mm, e in keep[p]:
                x, y, z = axes(mm); v = R[(lc, mm, e)]
                F += (1 if e == 'I' else -1) * (v[0]*x + v[1]*y + v[2]*z)
            o[p][str(lc)] = [round(float(c), 3) for c in -F]
json.dump(out, open(os.path.join(HERE, 'iface_todos.json'), 'w'), indent=0)
print('ok', len(out))
