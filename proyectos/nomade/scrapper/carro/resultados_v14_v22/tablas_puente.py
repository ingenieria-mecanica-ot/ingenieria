"""Tablas del puente V22 (carro V14, Tensores y Pistón) contra V19_Roz, 7 posiciones, desde los .txt de RISA.
Uso: python tablas_puente.py <carpeta con los .pkl de leer()> <salida>
Nombres: V19_<pos>.pkl, V22_Tensores_<pos>.pkl, V22_Piston_<pos>.pkl (los deja leer_a_pkl.py). kN, mm; N > 0 compresión."""
import collections
import csv
import os
import pickle  # solo lee los .pkl que genera lector.leer() en esta misma PC
import sys

POS = {'IZQUIERDA': -9063, 'IZQUIERDA-CENTRO': -5413, 'RUEDA DER - CENTRO IZQUIERDO': -1313, 'CENTRADO': 0,
       'RUEDA IZQ - CENTRO DERECHO': 1313, 'DERECHA-CENTRO': 3363, 'DERECHA': 7013}
MOD = ['V19', 'V22_Tensores', 'V22_Piston']
PUNTA = {'V19': (446.6, 3510.1), 'V22_Tensores': (82.7, 3322.7), 'V22_Piston': (82.7, 3322.7)}   # Y, Z de la punta del redler
f3 = lambda x: '%.3f' % x


def guardar(sal, nom, cab, filas):
    with open(os.path.join(sal, nom), 'w', newline='', encoding='utf-8') as g:
        w = csv.writer(g, delimiter=';'); w.writerow(cab); w.writerows(filas)
    print(nom, len(filas), 'filas')


def main(pk, sal):
    os.makedirs(sal, exist_ok=True)
    uc = {m: {} for m in MOD}           # modelo -> barra -> (uc, posición, LC, ec)
    ucv = {m: {} for m in MOD}
    fam, perf, lcs, eje = {}, {m: {} for m in MOD}, {}, {}
    fl, pt, re_, ax = [], [], [], []
    for mod in MOD:
        for pos, dx in POS.items():
            R = pickle.load(open(os.path.join(pk, f'{mod}_{pos}.pkl'), 'rb'))
            N, LC = R['nodos'], {k: x[0] for k, x in R['lc'].items()}
            res = sorted({r[0] for r in R['reac']})
            assert len(R['desp']) == len(N) * len(res), (mod, pos)
            assert lcs.setdefault('x', LC) == LC, (mod, pos, 'combinaciones distintas')
            puente = {m for m, b in R['barras'].items() if not b[2].startswith(('2_', 'RIGID', 'Tensor', 'Piston'))}
            for m in puente:
                fam.setdefault(m, R['barras'][m][2])
                xyz = sorted(N[n] for n in R['barras'][m][:2])
                assert all(abs(a - b) < 1 for p, q in zip(eje.setdefault(m, xyz), xyz) for a, b in zip(p, q)), (mod, pos, m, 'cambió de lugar')
                if m not in R['cc']:
                    continue
                c = R['cc'][m]
                assert fam[m] == R['barras'][m][2], (m, fam[m], R['barras'][m][2])
                perf[mod][m] = c['perfil']
                uc[mod][m] = max(uc[mod].get(m, (-1,)), (c['uc'], pos, LC[c['lc']], c['ec']))
                ucv[mod][m] = max(ucv[mod].get(m, (-1,)), (c['ucv'], pos, LC[c['lcv']]))
            # flechas: nudos del puente (extremos de sus barras)
            nb = {n for m in puente for n in R['barras'][m][:2]}
            for g, sel in (('servicio (S)', lambda n: n.startswith('S')), ('tension (I, II, III)', lambda n: n.startswith(('I-', 'II-', 'III-')))):
                d = [(r[3], LC[r[0]], r[1]) for r in R['desp'] if r[1] in nb and sel(LC[r[0]])]
                if d:
                    k = min(d); fl.append([mod, pos, g, f3(-k[0]), k[1], k[2], *('%.0f' % x for x in N[k[2]])])
            # punta del redler
            p = [n for n, q in N.items() if abs(abs(q[0] - dx) - 612.5) < 1 and abs(q[1] - PUNTA[mod][0]) < 1 and abs(q[2] - PUNTA[mod][1]) < 1]
            assert len(p) == 2 and max(q[2] for q in N.values()) == max(N[n][2] for n in p), (mod, pos, p)
            for g, sel in (('servicio (S)', lambda n: n.startswith('S')), ('tension (I, II, III)', lambda n: n.startswith(('I-', 'II-', 'III-')))):
                d = [(r[3], LC[r[0]], r[1]) for r in R['desp'] if r[1] in p and sel(LC[r[0]])]
                if d:
                    k = min(d); pt.append([mod, pos, g, f3(-k[0]), k[1], k[2]])
            # reacciones
            for n in sorted({r[1] for r in R['reac']}):
                y = [(r[3], LC[r[0]]) for r in R['reac'] if r[1] == n]
                h = [(abs(r[k]), r[k], LC[r[0]], 'XYZ'[k - 2]) for r in R['reac'] if r[1] == n for k in (2, 4)]
                h = {e: max(q for q in h if q[3] == e) for e in 'XZ'}
                re_.append([mod, pos, n, *('%.0f' % x for x in N[n]), f3(min(y)[0]), min(y)[1], f3(max(y)[0]), max(y)[1],
                            f3(h['X'][1]), h['X'][2], f3(h['Z'][1]), h['Z'][2]])
            # piezas de regulación dentro del integrado
            for m, b in R['barras'].items():
                if b[2].startswith(('Tensor', 'Piston')):
                    e = [(x[3], LC[x[0]]) for x in R['esf'] if x[1] == m and LC[x[0]].startswith(('I-', 'II-', 'III-', 'S', 'VU'))]
                    ax.append([mod, pos, m, b[2], f3(max(-min(e)[0], 0)), min(e)[1], f3(max(e)[0]), max(e)[1], sum(x[0] > 0 for x in e) // 5])
    # 1 por barra y por familia
    filas = []
    for m in sorted(fam, key=lambda m: (-max(uc[k].get(m, (0,))[0] for k in MOD), m)):
        if not any(m in uc[k] for k in MOD):
            continue
        fila = [m, fam[m]]
        for k in MOD:
            fila += [perf[k].get(m, ''), f3(uc[k][m][0]), uc[k][m][1], uc[k][m][2], uc[k][m][3], f3(ucv[k][m][0])] if m in uc[k] else [''] * 6
        filas.append(fila)
    guardar(sal, 'puente_1_usos_por_barra.csv', ['barra', 'familia'] + [f'{k}_{c}' for k in MOD for c in ('perfil', 'UC', 'posicion', 'LC', 'ec', 'UC_corte')], filas)
    filas = []
    for s in sorted(set(fam.values())):
        fila = [s]
        for k in MOD:
            q = [(uc[k][m], m) for m in fam if fam[m] == s and m in uc[k]]
            fila += [f3(max(q)[0][0]), max(q)[1], max(q)[0][1], max(q)[0][2], sum(x[0][0] > 1 for x in q)] if q else [''] * 5
        filas.append(fila)
    filas.sort(key=lambda r: -max(float(r[i] or 0) for i in (1, 6, 11)))
    guardar(sal, 'puente_2_usos_por_familia.csv', ['familia'] + [f'{k}_{c}' for k in MOD for c in ('UC', 'barra', 'posicion', 'LC', 'barras_UC>1')], filas)
    for r in filas:
        print('  ', r[0], '|', ' | '.join(' '.join(map(str, r[i:i + 5])) for i in (1, 6, 11)))
    guardar(sal, 'puente_3_flechas.csv', 'modelo;posicion;grupo;descenso_mm;LC;nudo;X;Y;Z'.split(';'), fl)
    guardar(sal, 'puente_4_punta_redler.csv', 'modelo;posicion;grupo;descenso_mm;LC;nudo'.split(';'), pt)
    for t, q in (('puente', fl), ('punta', pt)):
        for g in ('servicio (S)', 'tension (I, II, III)'):
            print('  ', t, g, {pos: ' / '.join('%.1f' % float(r[3]) for mod in MOD for r in q if r[:3] == [mod, pos, g]) for pos in POS})
    guardar(sal, 'puente_5_reacciones.csv', 'modelo;posicion;nudo;X;Y;Z;Ry_min;LC_min;Ry_max;LC_max;Rx_abs;LC_x;Rz_abs;LC_z'.split(';'), re_)
    for mod in MOD:
        r = [x for x in re_ if x[0] == mod]
        for j, g in ((8, max), (6, min)):
            k = g(r, key=lambda x: float(x[j])); print('  ', mod, 'Ry', 'max' if j == 8 else 'min', k[j], k[j + 1], k[1], k[2:6])
    guardar(sal, 'puente_6_axial_regulacion.csv', 'modelo;posicion;barra;set;traccion_max_kN;LC_tr;axial_mas_comprimido;LC_co;LC_en_compresion'.split(';'), ax)
    for mod in MOD[1:]:
        r = [x for x in ax if x[0] == mod]; k = max(r, key=lambda x: float(x[4])); c = max(r, key=lambda x: float(x[6]))
        print('  ', mod, 'traccion max', k[1:6], 'mas comprimido', c[1:3], c[6:])
    b = collections.Counter(len(uc[k]) for k in MOD); print('barras con code check por modelo', b)


if __name__ == '__main__':
    main(*sys.argv[1:3])
