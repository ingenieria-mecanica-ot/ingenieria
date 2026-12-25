"""V21 del puente: modelos integrados V19_Roz con el carro V12 (Tensores y Pistón), listos para correr.

Uso: python v21_desde_v19.py <carpeta_V19> <Redler_V12 - Tensores.r3d> <Redler_V12 - Piston.r3d> <salida> [--sin-lb] [--sin-peso]
  carpeta_V19: los 7 .r3d integrados V19_Roz con nombre = posición (CENTRADO.r3d, ...).
  salida: <salida>/V21_Tensores y <salida>/V21_Piston (no pisa archivos existentes).

Por cada posición: (1) v20_desde_v19 reemplaza carro y redler por la V12; (2) se repone el vínculo rueda-riel
de la V19 (liberaciones del rígido de cada rueda), que el reemplazo del carro pierde: sin eso el carro queda
empotrado en el riel y trabaja como puntal; (3) v20_limpiar_nudos saca los nudos sueltos; (4) v20_cargar_lb carga las longitudes sin arriostrar aprobadas por Fede el 18 dic 2026;
(5) se suma en BLC 1 «PP carro estructura» el peso de las testeras que las barras no tienen (PESO_TESTERA).
Los controles con assert de los tres scripts se mantienen.
"""
import csv
import os
import sys
from multiprocessing import Pool

import v20_cargar_lb as lb
import v20_desde_v19 as v
import v20_limpiar_nudos as ln


# SUPUESTO (a verificar): volumen de los sólidos del STEP «10.04 - Carro Redler - Tensores» × 7,85, menos el tubo
# 160x160x4,8 de 2,5 m que ya pesa en RISA (58,5 kg). z = +750: 604 kg (chapas 274, motorreductor 202, DRS 114,
# ejes 15); z = -750: 375 kg (chapas 246, DRS 114, ejes 15). El motorreductor va como sólido macizo, no de catálogo.
# No incluye canasto, orejas ni cartelas (unos 194 kg) ni la inercia de estas masas (BLC 15 a 20).
PESO_TESTERA = {True: 2.67, False: 1.55}        # kN por rueda: z = +750 / z = -750


def rigidos_rueda(t, dx):
    """{(lado X, lado Z): (índice de barra, línea)} del rígido vertical sobre cada rueda; J está en la rueda."""
    N, out = v.nudos(t), {}
    for k, m in enumerate(v.barras(t)):
        a, b = N[m['a'] - 1][1:4], N[m['b'] - 1][1:4]
        if (m['tipo'] == '0' and abs(b[1] - 2200) < .1 and abs(b[1] - a[1] + 100) < 1 and abs(a[0] - b[0]) < .1
                and abs(a[2] - b[2]) < .1 and abs(abs(b[0] - dx) - 1250) < 1 and abs(abs(b[2]) - 750) < .1):
            out[b[0] > dx, b[2] > 0] = (k, m['line'])
    assert len(out) == 4, out
    return out


def liberaciones(l):
    return v.resto(l)[9]


def vincular_ruedas(t, t19, dx):
    """Copia de la V19 las liberaciones del extremo J (rueda): 3584 = Mx, My, Mz; 3712 = además corte y (X global)."""
    viejos, nuevos = rigidos_rueda(t19, dx), rigidos_rueda(t, dx)
    main = v.bloque(t, '.MEMBERS_MAIN_DATA')[3]
    for lado, (k, l) in nuevos.items():
        cod = liberaciones(viejos[lado][1])
        assert cod == ('3712' if lado[0] else '3584') and liberaciones(l) == '0', (lado, cod, liberaciones(l))
        i = len(l) - len(l.split('"', 6)[6])
        c = l[i:].split(' ')
        pos = [n for n, x in enumerate(c) if x][9]
        assert c[pos] == '0'
        c[pos] = cod
        main[k] = l[:i] + ' '.join(c)
    return v.poner(t, '.MEMBERS_MAIN_DATA', main)


def cargar_testera(t, dx):
    """4 cargas verticales en los nudos del tubo de la testera sobre cada rueda (y = 2300), en BLC 1."""
    B, M = v.bloque(t, 'BASIC_LOAD_CASES')[3], v.barras(t)
    NL = v.bloque(t, 'NODE_LOADS')[3]
    i = B[0].rindex('"') + 1                       # tras el nombre: cantidad de cargas nodales del caso
    assert v.q(B[0])[0].strip('" ') == 'PP carro estructura' and B[0][i:].split()[0] == '0'
    assert NL[0].split()[1:3] == ['89', '-45.000000']       # 89 = Y; primera carga de BLC 2 (peso del redler)
    cola = NL[0].split(' ', 3)[3]
    nuevas = ['%d 89 %.6f %s' % (M[k]['a'], -PESO_TESTERA[z], cola) for (x, z), (k, _) in sorted(rigidos_rueda(t, dx).items())]
    B[0] = B[0][:i] + B[0][i:].replace('0', '4', 1)
    t = v.poner(t, 'BASIC_LOAD_CASES', B)
    return v.poner(t, 'NODE_LOADS', nuevas + NL)


def uno(a):
    base, f12, var, extra, pos, dx, dest, con_lb, con_peso = a
    t, info = v.armar(os.path.join(base, pos + '.r3d'), f12, dx, extra)
    v.control(t, f12, dx, info)
    t = vincular_ruedas(t, v.leer(os.path.join(base, pos + '.r3d')), dx)
    t, sacados = ln.limpiar(t)
    n = 0
    if con_lb:
        t2, cambios = lb.cargar(t)
        lb.control(t, t2, cambios)
        t, n = t2, len(cambios)
    if con_peso:
        t = cargar_testera(t, dx)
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
        J += [(base, f12, var, extra, p, dx, os.path.join(d, '%s - V21 %s.r3d' % (p, var)), '--sin-lb' not in sys.argv,
               '--sin-peso' not in sys.argv)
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
