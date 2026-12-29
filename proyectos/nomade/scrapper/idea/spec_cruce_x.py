"""NC-05: cruce en X de las diagonales M150 (pasa) y M151 (en dos mitades) de la cara del canasto. RISA no tiene nudo en el cruce: cada diagonal lleva su propio axil,
y el de M151 pasa de una mitad a la otra por los cordones y la pared de M150. Sin T, My ni Mz, como las demas diagonales. Uso: python spec_cruce_x.py <carpeta de salida>"""
import json, sys
from pathlib import Path
import numpy as np
from spec_carro import D, N, CN, W, accion, barras
sal = Path(sys.argv[1]); u = lambda m: (N[D['M'][m][1]] - N[D['M'][m][0]]) / np.linalg.norm(N[D['M'][m][1]] - N[D['M'][m][0]])
def cruce(a, b):
    A = np.c_[u(a), -u(b)]; p, q = N[D['M'][a][0]], N[D['M'][b][0]]; k = np.linalg.lstsq(A, q - p, rcond=None)[0]; x = p + k[0] * u(a)
    assert np.linalg.norm(x - q - k[1] * u(b)) < 1; return x
c = cruce('M150', 'M151'); a, b = u('M150'), u('M151'); n = [1.0, 0.0, 0.0]
g = dict(nc='NC-05', nudo='cruce', titulo='Cruce en X de las diagonales del canasto', miembros=[
    dict(barra='M150', m='M150', B=50, origen=[0., 0., 0.], x=list(a), y=n, continua=True, ends=[['Begin', 'M150', 'I'], ['End', 'M150', 'J']]),
    *(dict(barra=f'M151{s}', m='M151', B=50, origen=[0., 0., 0.], x=list(b * k), y=n, continua=False, contra='M150', ends=[['End', 'M151', e]], filete=W[50]) for s, k, e in (('a', -1, 'I'), ('b', 1, 'J')))], chapas=[])
def axil(lc, m):                                                         # traccion positiva: tira del nudo hacia el otro extremo
    v = []
    for nn in D['M'][m][:2]:
        q = next(q for q in barras(nn) if q['m'] == m); v.append(float(accion(lc, q)[:3] @ q['d']))
    assert abs(v[0] - v[1]) < 150, (lc, m, v); return sum(v) / 2          # la diferencia entre puntas es el peso propio

T = [(lc, axil(lc, 'M150'), axil(lc, 'M151')) for lc in D['LC'] if CN.caso(lc) is not None]
sel = {}
for f, mo in ((lambda t: t[1], 'M150.FX'), (lambda t: t[2], 'M151.FX'), (lambda t: t[2] - t[1], 'M151-M150'), (lambda t: t[2] + t[1], 'M151+M150')):
    for t in (max(T, key=f), min(T, key=f)): sel.setdefault(t, []).append(mo)
e = lambda q, x, v, d: dict(barra=q, extremo=x, F=[round(float(w), 1) for w in v * d], M=[0.0, 0.0, 0.0])      # ejes globales; traccion hacia afuera del cruce
L = [dict(nombre=f'LC{t[0]} cruce', lc=t[0], nudo='cruce', motivo=mo, barras=[e('M150', 'Begin', t[1], -a), e('M150', 'End', t[1], a), e('M151a', 'End', t[2], -b), e('M151b', 'End', t[2], b)]) for t, mo in sorted(sel.items())]
assert all(abs(np.sum([q['F'] for q in c['barras']], 0)).max() < .5 for c in L)
json.dump(g, open(sal / 'NC-05.json', 'w'), ensure_ascii=False, indent=0); json.dump(L, open(sal / 'cargas/NC-05.json', 'w'), ensure_ascii=False, indent=0)
print('cruce en', c.round(1), 'angulo', round(float(np.degrees(np.arccos(abs(a @ b)))), 1), 'casos', len(L), 'axil maximo (N)', max(max(abs(t[1]), abs(t[2])) for t in T))
