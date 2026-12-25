"""Equilibrio de la lectura del FEA por carga unitaria. Uso: python equilibrio.py <r_malla.npz> <secciones.json>
1) reaccion del extremo fijo contra la carga; 2) cordones de cada pieza secundaria contra la carga de su barra (chapas: suma nula); 3) accion y reaccion en cada cordon."""
import json, sys
import numpy as np
z = np.load(sys.argv[1]); SEC = json.load(open(sys.argv[2])); ORD = [str(g) for g in z['orden']]; IF = dict(zip([str(k) for k in z['ifn']], z['IF'])); N = 6 * len(ORD)
P = np.zeros((6, N))
for a, g in enumerate(ORD): c = np.array(SEC[g]['centro']); P[:3, 6*a:6*a+3] = np.eye(3); P[3:, 6*a+3:6*a+6] = np.eye(3); P[3:, 6*a:6*a+3] = np.cross(c, np.eye(3)).T
esc = np.r_[[1.] * 3, [1000.] * 3][:, None] * np.where(np.arange(N) % 6 < 3, 1., .001)   # carga unitaria de 1 N con brazo de 1 m, o de 1 N.mm (momento sobre momento)
esc = np.where(np.arange(N)[None] % 6 < 3, np.r_[[1.] * 3, [1000.] * 3][:, None], np.r_[[1e-3] * 3, [1.] * 3][:, None])
print('reaccion: peor diferencia %.2f %%' % (100 * np.abs((P + z['R']) / esc).max()))
for p in sorted({k.split('>')[1] for k in IF}):
    if p == 'RIEL': continue
    S = sum(v for k, v in IF.items() if k.split('>')[1] == p).copy(); 
    if p in ORD: a = 6 * ORD.index(p); S[:, a:a+6] += P[:, a:a+6]
    d = np.abs(S / esc); print(f'{p:8s} peor {100 * d.max():.2f} % (carga {ORD[d.max(0).argmax() // 6]}, componente {d.max(0).argmax() % 6})')
w = {}
for k, v in IF.items(): w.setdefault(k.split('>')[0], []).append(v)
print('cordones: peor suma de las dos caras %.2f %%' % (100 * max(np.abs(sum(v) / esc).max() for v in w.values())), '| caras por cordon', sorted({len(v) for v in w.values()}))
