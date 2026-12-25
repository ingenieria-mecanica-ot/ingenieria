"""Envolvente del esfuerzo axial de los cordones del puente a lo largo de x, tal cual RISA V19_V2 (7 corridas, LC 8-96, ya x nu).
Uso conceptual (idea para futuras iteraciones). Positivo = compresión (convención RISA)."""
import lzma, glob, os, collections, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'datos-risa', 'V19_V2')
SEC = ("'1_Larguero HEB120'", "'1_Larguero C120'")
env = collections.defaultdict(lambda: [1e9, -1e9])
for f in sorted(glob.glob(os.path.join(D, 'Scrapper_V19_Integrado_*_35.txt.xz'))):
    if 'Roz' in f: continue
    L = lzma.open(f, 'rt', errors='replace').read().split('\n')
    mem = {}
    for l in L:
        g = l.split(',')
        if l.count(',') == 10 and g[1].startswith("'M") and g[6] in SEC:
            mem[g[1].strip("'")] = (g[2].strip("'"), g[3].strip("'"), g[6].strip("'"))
    need = {n for m in mem.values() for n in m[:2]}; nod = {}
    for l in L:
        r = l.split(',')
        if len(r) == 7 and r[0].isdigit() and r[1].strip("'") in need and r[1].strip("'") not in nod:
            nod[r[1].strip("'")] = np.array([float(x) for x in r[2:5]])
    lc = m = None
    for l in L:
        r = l.split(',')
        if len(r) == 10 and r[3] in ('1', '2', '3', '4', '5') and "'NC'" not in l:
            if r[1] not in ("''", ''):
                try: lc, m = int(r[1]), r[2].strip("'")
                except ValueError: continue
            if m in mem and 8 <= lc <= 96:
                i, j, s = mem[m]; x = round((nod[i] + (nod[j] - nod[i]) * (int(r[3]) - 1) / 4)[0])
                e = env[(s, x)]; N = float(r[4]); e[0] = min(e[0], N); e[1] = max(e[1], N)
for (s, x), (a, b) in sorted(env.items()):
    if x >= 0: print(f'{s:20s} x={x:6d} Nmin={a:8.1f} Nmax={b:8.1f}')
