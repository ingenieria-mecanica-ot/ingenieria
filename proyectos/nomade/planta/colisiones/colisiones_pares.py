"""Pares de piezas de sistemas distintos cuyas cajas se solapan, desde colisiones-piezas.json. Imprime el resumen por par de sistemas."""
import json, collections, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
PA = 'C:/ingenieria/planta-20261230/'
P = json.load(open(PA + 'colisiones-piezas.json', encoding='utf-8'))
B = np.array([p['b'] for p in P]); lo, hi = np.minimum(B[:, :3], B[:, 3:]), np.maximum(B[:, :3], B[:, 3:])
S = np.array([p['s'] for p in P]); sis = sorted(set(S)); C = []
for a in range(len(sis)):
    ia = np.where(S == sis[a])[0]
    for b in range(a + 1, len(sis)):
        ib = np.where(S == sis[b])[0]; n = 0; m = 0.0
        for i in ia:                                    # solape de cajas en los tres ejes (contacto = 0 no cuenta)
            d = np.minimum(hi[i], hi[ib]) - np.maximum(lo[i], lo[ib]); k = d.min(axis=1)
            for j in np.where(k > 0.01)[0]:
                C.append((int(i), int(ib[j]), round(float(k[j]), 1))); n += 1; m = max(m, k[j])
        if n: print(f'{sis[a][:34]:34} | {sis[b][:34]:34} pares {n:5}  solape de caja hasta {m:.0f} mm')
json.dump(C, open(PA + 'colisiones-pares.json', 'w')); print('piezas', len(P), 'pares', len(C))
