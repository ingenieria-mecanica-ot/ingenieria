"""Compara la fuerza de cada cordon con la exacta por equilibrio y simetria. Uso: python leer.py <r_malla.json> [...]
Cargas en el centro de la cara superior de la chapa (0, 60, 150); momentos de los cordones respecto de ese punto."""
import json, sys
import numpy as np
c = np.array([0, 60., 150]); N = ('Fx', 'Fy', 'Fz', 'Mx', 'My', 'Mz')
for f in sys.argv[1:]:
    d = json.load(open(f)); assert d['orden'] == ['CHAPA']; I = {}
    for k in ('w_p', 'w_n'):
        q = np.array(d['IF'][k + '>RIEL']); q[3:] -= np.cross(c, q[:3].T).T; I[k] = q      # fuerza del cordon sobre el tubo, 6 componentes por carga unitaria
    s = I['w_p'] + I['w_n']; print(f"\n{f}\n  suma de los dos cordones / carga: " + ' '.join(f'{N[i]} {s[i, i]:.5f}' for i in range(6)))
    for n, i in (('Fy', 1), ('Fz', 2), ('Mx', 3)): print(f'  {n}: cordon p {I["w_p"][i, i]:.5f}, cordon n {I["w_n"][i, i]:.5f} (exacto 0,5)', end='')
    print(f"\n  empuje entre cordones: {I['w_p'][0, 1]:+.4f} y {I['w_n'][0, 1]:+.4f} por cada 1 de Fy; {I['w_p'][0, 3]*1e3:+.4f} por cada 1000 de Mx")
    print('  fuera de la diagonal de la suma, max:', f'{np.abs(s - np.diag(np.diag(s)))[:3, :3].max():.1e}')
