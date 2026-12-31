"""Piezas que tocan la carpa por caja (carpa-cruces.json), medidas con su malla real: negativo = pasa la cara interior."""
import carpa_luz as c
from recorridos import *
for s, L in json.load(open(PA + 'carpa-cruces.json')).items():
    if 'Arco' in s: continue
    for i, _ in L:
        m = malla(i); print(s[:24], '|', nom(i)[-60:], '|', c.luz(m, 100.0) if m is not None else 'sin malla', '| caja', LO[i].round().tolist(), HI[i].round().tolist(), flush=True)
