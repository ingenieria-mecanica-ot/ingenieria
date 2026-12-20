"""RISA finales: puente (V22) y carro solo (V14) con los pesos reales de pesos_finales.json.

Uso: python v22_finales.py <carpeta_V19> <Redler_V12 - Tensores.r3d> <Redler_V12 - Piston.r3d> <salida> [Tensores|Piston]
Parte de v21_desde_v19 sin el peso de testera (carro V12, ruedas liberadas como en V19, sin nudos sueltos y con
las longitudes sin arriostrar) y suma en BLC 1 «PP carro estructura», como cargas nodales verticales:
  - testera: lo que falta respecto del tubo de RISA, mitad en cada rueda de ese lado;
  - tolva: un cuarto en los nudos de M14 y M16 más cercanos a sus orejas (x = ±612,5; y = 3000);
  - estructura: lo que falta respecto de las barras, repartido por el peso que cada barra le deja a sus nudos.
En el puente, además, el HEB120 pasa a un material nuevo F-24 con Fy 235 y Fu 360 MPa (D-26 y D-94); mismo E, así
que los esfuerzos no cambian. Los tubos siguen con el material del modelo.
No agrega la inercia de estas masas (BLC 15 a 20). No cambia la posición del contrapeso.
"""
import collections
import json
import os
import sys
from multiprocessing import Pool

import v20_cargar_lb as lb
import v20_desde_v19 as v
import v20_limpiar_nudos as ln
import v21_desde_v19 as v21

G = 9.80665e-3
AREA = {'50X50X3.2': 599.04, '80X80X6.35': 1870.71, '80X80X4.75': 1429.75, '160X160X4.8': 2979.84}   # mm², RISA
TESTERA = '2_Viga Ruedas Redler'


def pesos(t, dx, var, D):
    """{índice de nudo: kN hacia abajo} y resumen en kg."""
    N, M = v.nudos(t), v.barras(t)
    hr = v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]
    Q, tub, barras = collections.Counter(), [0., 0.], collections.Counter()
    for m in M:
        if m['tipo'] != '1':
            continue
        s = v.q(hr[m['set']])
        nom, per = s[0].strip('" '), s[2].strip('" ')
        if not nom.startswith('2_'):
            continue
        a, b = N[m['a'] - 1], N[m['b'] - 1]
        kg = AREA[per] * sum((x - y) ** 2 for x, y in zip(a[1:4], b[1:4])) ** .5 * 7.849047e-6
        if nom == TESTERA:
            tub[a[3] < 0] += kg
        else:
            barras[m['a']] += kg / 2
            barras[m['b']] += kg / 2
    est = sum(barras.values())
    falta = D['estructura_cad'][var] - est
    assert 0 <= falta < 150 and all(50 < x < 70 for x in tub), (falta, tub)
    for n, kg in barras.items():
        Q[n] += falta * kg / est * G
    for (_, zpos), (k, _) in v21.rigidos_rueda(t, dx).items():
        Q[M[k]['a']] += (D['testera_z_mas' if zpos else 'testera_z_menos'] - tub[not zpos]) / 2 * G
    for x in (-612.5, 612.5):
        c = [(i, n[3]) for i, n in enumerate(N, 1) if abs(n[1] - dx - x) < .1 and abs(n[2] - 3000) < .1 and abs(n[3]) < 751 and i in barras]
        for z in (210, -20):
            Q[min(c, key=lambda p: abs(p[1] - z))[0]] += D['tolva'] / 4 * G
    tot = falta + D['tolva'] + D['testera_z_mas'] + D['testera_z_menos'] - sum(tub)
    assert abs(sum(Q.values()) - tot * G) < 1e-9 and min(Q.values()) > 0
    return Q, 'barras %.0f kg, falta estructura %.0f, tolva %.0f, testeras %.0f: total %.0f kg en %d nudos' % (
        est, falta, D['tolva'], D['testera_z_mas'] + D['testera_z_menos'] - sum(tub), tot, len(Q))


def cargar(t, Q):
    B, NL = v.bloque(t, 'BASIC_LOAD_CASES')[3], v.bloque(t, 'NODE_LOADS')[3]
    i = B[0].rindex('"') + 1
    assert v.q(B[0])[0].strip('" ') == 'PP carro estructura' and B[0][i:].split()[0] == '0'
    assert NL[0].split()[1:3] == ['89', '-45.000000']
    cola = NL[0].split(' ', 3)[3]
    B[0] = B[0][:i] + B[0][i:].replace('0', str(len(Q)), 1)
    t = v.poner(t, 'BASIC_LOAD_CASES', B)
    return v.poner(t, 'NODE_LOADS', ['%d 89 %.6f %s' % (n, -q, cola) for n, q in sorted(Q.items())] + NL)


def control(a, b, Q):
    """Solo se agregan len(Q) cargas en BLC 1 y la suma es la pedida."""
    la, lb_ = v.bloque(a, 'NODE_LOADS')[3], v.bloque(b, 'NODE_LOADS')[3]
    ba, bb = v.bloque(a, 'BASIC_LOAD_CASES')[3], v.bloque(b, 'BASIC_LOAD_CASES')[3]
    cnt = lambda l: int(l[l.rindex('"') + 1:].split()[0])
    assert lb_[len(Q):] == la and ba[1:] == bb[1:] and cnt(bb[0]) == len(Q) and sum(map(cnt, bb)) == len(lb_)
    assert v.poner(v.poner(b, 'NODE_LOADS', la), 'BASIC_LOAD_CASES', ba) == a
    assert abs(sum(float(l.split()[2]) for l in lb_[:len(Q)]) + sum(Q.values())) < 1e-4


def corregir_material(t):
    """IRAM-IAS U 500-2592: en el modelo, Ry = 310 y Fu = 551,58 (el Fu cargado en la columna de Ry). Pasa a
    Ry = el del A500 Gr.B de la misma lista y Fu = 310 (D-119). Fy 220 no cambia."""
    MA = v.bloque(t, '.HR_STEEL_MATERIAL')[3]
    a500 = [l for l in MA if v.q(l)[0].strip('" ') == 'A500 Gr.B'][0].split('"')[2].split()
    k = [i for i, l in enumerate(MA) if v.q(l)[0].strip('" ') == 'IRAM-IAS U 500-2592']
    assert len(k) == 1 and MA[k[0]].count(' 220.000000 -1 310.000000 551.580583 ') == 1, MA
    MA[k[0]] = MA[k[0]].replace(' -1 310.000000 551.580583 ', ' -1 %s 310.000000 ' % a500[7])
    return v.poner(t, '.HR_STEEL_MATERIAL', MA)


def acero_heb(t):
    """Material «F-24 HEB120» al final de la lista; lo toman el set del HEB120 y sus barras."""
    MA = v.bloque(t, '.HR_STEEL_MATERIAL')[3]
    x = MA[-1][len(v.q(MA[-1])[0]):].split()
    assert 'IRAM-IAS U 500-2592' in MA[-1] and len(x) == 10 and float(x[5]) == 220
    x[5:] = ['235.000000', '-1', '1.100000', '360.000000', '1.100000;']
    viejo, nuevo = str(len(MA) - 1), str(len(MA))
    t = v.poner(t, '.HR_STEEL_MATERIAL', MA + [v.con_label(MA[-1], 'F-24 HEB120').split('"')[0] + '"%-32s" ' % 'F-24 HEB120' + ' '.join(x)])
    HR = v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]
    k = [i for i, l in enumerate(HR) if v.q(l)[0].strip('" ') == lb.HEB]
    assert len(k) == 1
    c = HR[k[0]].rindex('"') + 1
    y = HR[k[0]][c:].split(' ')
    assert y[:4] == ['', '1', '1', viejo], y[:5]
    y[3] = nuevo
    HR[k[0]] = HR[k[0]][:c] + ' '.join(y)
    t = v.poner(t, '.HR_STEEL_SECTION_SETS', HR)
    L = v.bloque(t, '.MEMBERS_MAIN_DATA')[3]
    n = 0
    for i, m in enumerate(v.barras(t)):
        if m['tipo'] == '1' and m['set'] == k[0]:
            l = m['line']
            c = len(l) - len(l.split('"', 6)[6])
            z = l[c:].split(' ')
            q = [j for j, w in enumerate(z) if w][8]
            assert z[q] == viejo
            z[q] = nuevo
            L[i] = l[:c] + ' '.join(z)
            n += 1
    assert n == 28, n
    return v.poner(t, '.MEMBERS_MAIN_DATA', L)


def uno(a):
    base, f12, var, extra, pos, dx, dest, D = a
    if pos is None:
        t, dx = v.leer(f12), 0
    else:
        t, info = v.armar(os.path.join(base, pos + '.r3d'), f12, dx, extra)
        v.control(t, f12, dx, info)
        t = v21.vincular_ruedas(t, v.leer(os.path.join(base, pos + '.r3d')), dx)
        t, _ = ln.limpiar(t)
        t2, cambios = lb.cargar(t)
        lb.control(t, t2, cambios)
        t = acero_heb(t2)
    t = corregir_material(t)
    Q, res = pesos(t, dx, var, D)
    t2 = cargar(t, Q)
    control(t, t2, Q)
    assert not os.path.exists(dest), 'ya existe: ' + dest
    v.escribir(dest, t2)
    return '%s %s: %s' % (var, pos or 'CARRO SOLO', res)


if __name__ == '__main__':
    base, fT, fP, sal = sys.argv[1:5]
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pesos_finales.json'), encoding='utf-8'))
    J = []
    for var, f12, extra in (('Tensores', fT, 'Tensor'), ('Piston', fP, 'Piston')):
        if len(sys.argv) > 5 and sys.argv[5] != var:
            continue
        d = os.path.join(sal, 'V22_' + var)
        os.makedirs(d, exist_ok=True)
        J.append((base, f12, var, extra, None, 0, os.path.join(sal, 'Redler_V14 - %s.r3d' % var), D))
        J += [(base, f12, var, extra, p, dx, os.path.join(d, '%s - V22 %s.r3d' % (p, var)), D) for p, dx in v.POS.items()]
    with Pool(6) as P:
        print('\n'.join(P.map(uno, J, 1)))
