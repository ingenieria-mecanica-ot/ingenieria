"""V21 del puente: modelos integrados V19_Roz con el carro V12 (Tensores y Pistón), listos para correr.

Uso: python v21_desde_v19.py <carpeta_V19> <Redler_V12 - Tensores.r3d> <Redler_V12 - Piston.r3d> <salida> [--sin-lb]
  carpeta_V19: los 7 .r3d integrados V19_Roz con nombre = posición (CENTRADO.r3d, ...).
  salida: <salida>/V21_Tensores y <salida>/V21_Piston (no pisa archivos existentes).

Por cada posición: (1) v20_desde_v19 reemplaza carro y redler por la V12; (2) v20_limpiar_nudos saca los
nudos sueltos; (3) v20_cargar_lb carga las longitudes sin arriostrar aprobadas por Fede el 18 dic 2026.
Los controles con assert de los tres scripts se mantienen.
"""
import csv
import os
import sys
from multiprocessing import Pool

import v20_cargar_lb as lb
import v20_desde_v19 as v
import v20_limpiar_nudos as ln


def uno(a):
    base, f12, var, extra, pos, dx, dest, con_lb = a
    t, info = v.armar(os.path.join(base, pos + '.r3d'), f12, dx, extra)
    v.control(t, f12, dx, info)
    t, sacados = ln.limpiar(t)
    n = 0
    if con_lb:
        t2, cambios = lb.cargar(t)
        lb.control(t, t2, cambios)
        t, n = t2, len(cambios)
    assert not os.path.exists(dest), 'ya existe: ' + dest
    v.escribir(dest, t)
    return var, pos, info['labs'], '%s %s: %d nudos (sacados %d), %d barras, Lb en %d' % (
        var, pos, len(v.nudos(t)), len(sacados), len(v.barras(t)), n)


if __name__ == '__main__':
    base, fT, fP, sal = sys.argv[1:5]
    J = []
    for var, f12, extra in (('Tensores', fT, 'Tensor'), ('Piston', fP, 'Piston')):
        d = os.path.join(sal, 'V21_' + var)
        os.makedirs(d, exist_ok=True)
        J += [(base, f12, var, extra, p, dx, os.path.join(d, '%s - V21 %s.r3d' % (p, var)), '--sin-lb' not in sys.argv)
              for p, dx in v.POS.items()]
    with Pool(6) as P:
        R = P.map(uno, J, 1)
    for var in ('Tensores', 'Piston'):
        labs = {p: l for x, p, l, _ in R if x == var}
        with open(os.path.join(sal, 'V21_' + var, 'barras_V12_a_V21.csv'), 'w', encoding='utf-8', newline='') as g:
            w = csv.writer(g, delimiter=';')
            w.writerow(['V12'] + list(v.POS))
            w.writerows([m] + [labs[p][m] for p in v.POS] for m in labs['CENTRADO'])
    print('\n'.join(r[3] for r in R))
