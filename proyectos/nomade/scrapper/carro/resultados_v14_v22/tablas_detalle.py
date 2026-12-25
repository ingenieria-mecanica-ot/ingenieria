"""Barras más cargadas, HEB120 del riel por combinación y ruedas del carro sobre el riel, desde los .pkl de leer_a_pkl.py.
Uso: python tablas_detalle.py <carpeta con los .pkl> <salida>
kN, kN·m, mm; N > 0 compresión. Los esfuerzos traen el ν de la combinación. UC es el control AISC de RISA, no la ISO 5049-1.

Ruedas: se lee el extremo J del rígido vertical de 100 mm que une cada rueda con el HEB120 (Y 2200), tal como lo reporta
RISA. V = axial del rígido (positivo aprieta el riel, negativo despega); H_long = a lo largo del riel (X); H_trans = a
través (Z). Los signos son los de la reacción sobre el carro; sobre el riel actúan al revés.
"""
import math
import os
import pickle  # solo lee los .pkl que genera leer_a_pkl.py en esta misma PC
import sys
from tablas_puente import POS, guardar, f3

PEDIDAS = ['M489', 'M490', 'M428', 'M429', 'M431', 'M112']
NU = lambda n: 1.5 if n.startswith('I-') else 1.33 if n.startswith('II-') else 1.2 if n.startswith('III-') else 1.0
TIPO = lambda n: 'S' if n[0] == 'S' else 'VU' if n.startswith('VU') else 'MONT' if n.startswith('MONT') else 'I-II-III'
MODELOS = [(m, p) for m in ('V19', 'V22_Tensores', 'V22_Piston') for p in POS] + [('V14_Tensores', ''), ('V14_Piston', '')]
abrir = lambda pk, m, p: pickle.load(open(os.path.join(pk, f'{m}_{p}.pkl' if p else f'{m}.pkl'), 'rb'))


def ficha(R, m, esf):
    """Datos de la barra y sus esfuerzos en la sección x del uso máximo: N en la estación de RISA más cercana; My y Mz,
    el máximo o mínimo de la barra si RISA lo ubica en x (M_en = 'x'), o si no el de la estación (M_en = 'estacion')."""
    N, c, (a, b, s) = R['nodos'], R['cc'][m], R['barras'][m]
    L = math.dist(N[a], N[b])
    e = min(range(1, 6), key=lambda k: abs((k - 1) * L / 4 - c['x']))
    x = esf[c['lc'], m, e]
    M = [x[4], x[5]]
    hay = [abs(c['x'] - (e - 1) * L / 4) < 1] * 2
    for q in R['maxmin'].get((c['lc'], m), []):
        for k in (0, 1):
            if abs(q[2 * k + 1] - c['x']) < 1:
                M[k], hay[k] = q[2 * k], True
    d = R['dis'].get(m)
    # en la planilla de RISA, vacío en Lb = largo de la barra y vacío en K = 1,0
    lb = [d['Lbyy'] or '%.0f' % d['L'], d['Lbzz'] or '%.0f' % d['L'], d['Lcomp_top'] or 'largo', d['Lcomp_bot'] or 'largo', d['Kyy'] or '1', d['Kzz'] or '1'] if d else ['sin dato'] * 6
    return ([m, s, c['perfil'], R['material'][s], '%.0f' % L, a, *('%.1f' % q for q in N[a]), b, *('%.1f' % q for q in N[b]), f3(c['uc']), R['lc'][c['lc']][0], c['ec'], '%.0f' % c['x'],
             f3(x[0]), f3(M[0]), f3(M[1]), 'x' if all(hay) else 'estacion'] + [f3(c['pnc']), f3(c['pnt']), f3(c['mny']), f3(c['mnz'])] + lb)


def ruedas(R, dx):
    """rígido de cada rueda: {nombre: barra}, con J en el riel."""
    N, out = R['nodos'], {}
    for m, (a, b, s) in R['barras'].items():
        p, q = N[a], N[b]
        if s.startswith('RIGID') and abs(p[1] - 2300) < .1 and abs(q[1] - 2200) < .1 and abs(abs(q[0] - dx) - 1250) < .1 and abs(abs(q[2]) - 750) < .1 and math.dist(p, q) < 100.1:
            out['X%+d Z%+d' % (math.copysign(1250, q[0] - dx), math.copysign(750, q[2]))] = m
    assert len(out) == 4, out
    return dict(sorted(out.items()))


def main(pk, sal):
    top, ped, heb, hebm, rd, rr = [], [], [], [], [], []
    peor = {}
    for mod, pos in MODELOS:
        R = abrir(pk, mod, pos)
        LC = {k: v[0] for k, v in R['lc'].items()}
        res = sorted({r[0] for r in R['reac']})
        esf = {(l, m, s): x for l, m, s, *x in R['esf']}
        cc = R['cc']
        orden = sorted(cc, key=lambda m: -cc[m]['uc'])
        top += [[mod, pos, k] + ficha(R, m, esf) for k, m in enumerate(orden[:10], 1)]
        if pos:   # en el carro solo los rótulos son otros
            ped += [[mod, pos, orden.index(m) + 1] + ficha(R, m, esf) for m in PEDIDAS if m in cc]
            hb = [m for m in cc if cc[m]['perfil'] == 'HEB120']
            assert len(hb) == 28, (mod, pos, len(hb))
            for m in hb:   # el uso por combinación tiene que dar el de la envolvente
                assert abs(max(R['uclc'][l, m][0] for l in res) - cc[m]['uc']) < .0011, (mod, pos, m)
            for l in res:
                u, m = max((R['uclc'][l, m][0], m) for m in hb)
                x = R['uclc'][l, m]
                heb.append([mod, pos, l, LC[l], NU(LC[l]), f3(u), m, '%.0f' % x[1], x[3]])
            hebm += [[mod, pos] + ficha(R, m, esf) for m in sorted(hb, key=lambda m: -cc[m]['uc'])]
        dx = POS.get(pos, 0)
        ext = {(l, m): x for l, m, e, *x in R['ext'] if e == 'J'}
        reac = {(l, n): x for l, n, *x in R['reac']}
        for w, m in ruedas(R, dx).items():
            F = [(l, *ext[l, m][:3]) for l in res]
            assert max(abs(v) for l in res for v in ext[l, m][3:]) < .01, (mod, pos, w, 'la rueda toma momento')
            if not pos:   # carro solo: la misma fuerza figura como reacción de apoyo
                n = R['barras'][m][1]
                for l, v, h, t in F:
                    r = reac[l, n]
                    peor['V'] = max(peor.get('V', 0), abs(v - r[1])); peor['H'] = max(peor.get('H', 0), abs(h - r[0]), abs(t - r[2]))
                    if abs(r[0]) > 3: assert h * r[0] > 0
                    if abs(r[2]) > 3: assert t * r[2] > 0
            n = R['barras'][m][1]
            for l, v, h, t in F:
                rr.append([mod, pos, w, n, '%.0f' % R['nodos'][n][0], '%.0f' % R['nodos'][n][2], l, LC[l], NU(LC[l]), f3(v), f3(h), f3(t)])
            for g in ('I-II-III', 'S', 'VU', 'MONT'):
                G = [f for f in F if TIPO(LC[f[0]]) == g]
                if not G:
                    continue
                a, b = max(G, key=lambda f: f[1]), min(G, key=lambda f: f[1])
                c, d, e = max(G, key=lambda f: abs(f[2])), max(G, key=lambda f: abs(f[3])), max(G, key=lambda f: math.hypot(f[2], f[3]))
                rd.append([mod, pos, w, n, g, f3(a[1]), LC[a[0]], f3(a[1] / NU(LC[a[0]])), f3(b[1]), LC[b[0]], f3(c[2]), LC[c[0]], f3(d[3]), LC[d[0]], f3(math.hypot(e[2], e[3])), LC[e[0]], f3(e[1])])
    print('rígido de rueda contra reacción, carro solo: diferencia máx V %.3f kN, H %.3f kN' % (peor['V'], peor['H']))
    F = 'barra;set;perfil;material;L_mm;nudo_I;XI;YI;ZI;nudo_J;XJ;YJ;ZJ;UC;LC;ec;x_UC_mm;N;My;Mz;M_en;Pnc;Pnt;Mny;Mnz;Lb_yy;Lb_zz;Lcomp_top;Lcomp_bot;K_yy;K_zz'.split(';')
    guardar(sal, 'barras_1_diez_mas_cargadas.csv', ['modelo', 'posicion', 'orden'] + F, top)
    guardar(sal, 'barras_2_pedidas.csv', ['modelo', 'posicion', 'orden'] + F, ped)
    guardar(sal, 'riel_1_HEB120_uso_por_combinacion.csv', 'modelo;posicion;LC;nombre;nu;UC_max;barra;x_mm;ec'.split(';'), heb)
    guardar(sal, 'riel_2_HEB120_por_barra.csv', ['modelo', 'posicion'] + F, hebm)
    guardar(sal, 'riel_3_ruedas_extremos.csv', 'modelo;posicion;rueda;nudo;grupo;V_max;LC_Vmax;V_max_sin_nu;V_min;LC_Vmin;H_long_max;LC_Hlong;H_trans_max;LC_Htrans;H_resultante_max;LC_Hres;V_con_Hres'.split(';'), rd)
    guardar(sal, 'riel_4_ruedas_todas.csv', 'modelo;posicion;rueda;nudo;X;Z;LC;nombre;nu;V;H_long;H_trans'.split(';'), rr)


if __name__ == '__main__':
    main(*sys.argv[1:3])
