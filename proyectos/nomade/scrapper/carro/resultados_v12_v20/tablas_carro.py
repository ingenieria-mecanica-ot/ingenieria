"""Tablas del carro solo, V12 (Tensores y Pistón), desde los .txt de RISA. N > 0 compresión; kN, kN·m, mm.
Uso: python tablas_carro.py <Redler_V12 - Tensores.txt> <Redler_V12 - Piston.txt> <salida>"""
import csv, os, pickle, sys
from lector import leer

REG = {'Tensores': ['M104', 'M105', 'M131', 'M132'], 'Piston': ['M131', 'M132']}
NU = lambda n: 1.5 if n.startswith('I-') else 1.33 if n.startswith('II-') else 1.2 if n.startswith('III-') else 1.0
TENSION = lambda n: n.startswith(('I-', 'II-', 'III-'))
f2 = lambda x, d=3: ('%.*f' % (d, x)).replace('-0.' + '0' * d, '0.' + '0' * d) if x is not None else ''


def guardar(sal, nom, cab, filas):
    with open(os.path.join(sal, nom), 'w', newline='', encoding='utf-8') as g:
        w = csv.writer(g, delimiter=';'); w.writerow(cab); w.writerows(filas)
    print(nom, len(filas), 'filas')


def enganches(R):
    """Nudo de la estructura donde engancha cada pieza de regulación: se sigue el rígido desde PT/PA/PV."""
    N, B = R['nodos'], R['barras']; out = {}
    for n in N:
        if n[:2] not in ('PT', 'PA', 'PV'):
            continue
        for m, (a, b, s) in B.items():
            if s == 'RIGID' and m[:1] == 'R' and n in (a, b):
                out[n] = (b if a == n else a, m)
    return out


def en_nudo(R, n):
    """Barras no rígidas que terminan en el nudo o pasan por él."""
    N, B = R['nodos'], R['barras']; p = N[n]; out = []
    for m, (a, b, s) in B.items():
        if s == 'RIGID':
            continue
        if n in (a, b):
            out.append((m, 'I' if n == a else 'J')); continue
        A, d = N[a], [y - x for x, y in zip(N[a], N[b])]
        L2 = sum(x * x for x in d); w = [y - x for x, y in zip(A, p)]; t = sum(x * y for x, y in zip(w, d)) / L2
        if 0 < t < 1 and sum((x - t * y) ** 2 for x, y in zip(w, d)) < 1:
            out.append((m, 'pasa'))
    return out


def tablas(v, R, sal):
    N, B, LC = R['nodos'], R['barras'], {k: x[0] for k, x in R['lc'].items()}
    esf, ext = {}, {}
    for l, m, s, *x in R['esf']:
        esf.setdefault(m, []).append((l, s, x))
    for l, m, s, *x in R['ext']:
        ext[l, m, s] = x
    # 1 usos y axiales por barra
    filas = []
    for m, (a, b, s) in B.items():
        c = R['cc'].get(m); L = sum((x - y) ** 2 for x, y in zip(N[a], N[b])) ** .5
        e = [(x[0], l) for l, _, x in esf[m] if TENSION(LC[l])]
        t, k = min(e), max(e)
        filas.append([m, R['sets'].get(s, 'rigido'), s, '%.0f' % L] + ([f2(c['uc']), LC[c['lc']], c['ec'], f2(c['ucv']), LC[c['lcv']]] if c else [''] * 5)
                     + [f2(-min(t[0], 0)), LC[t[1]] if t[0] < 0 else '', f2(max(k[0], 0)), LC[k[1]] if k[0] > 0 else ''])
    filas.sort(key=lambda r: -float(r[4] or -1))
    guardar(sal, f'carro_1_usos_{v}.csv', 'barra;perfil;set;L_mm;UC_max;LC_UC;ec;UC_corte;LC_corte;traccion_max_kN;LC_tr;compresion_max_kN;LC_co'.split(';'), filas)
    # 2 axiales de la regulación en todas las LC
    res = sorted({r[0] for r in R['desp']}); filas = []
    ax = {m: {l: [x[0] for q, _, x in esf[m] if q == l] for l in res} for m in REG[v]}
    for l in res:
        filas.append([l, LC[l], NU(LC[l])] + [f2(y) for m in REG[v] for y in (min(ax[m][l]), max(ax[m][l]))])
    guardar(sal, f'carro_2_axial_regulacion_{v}.csv', ['LC', 'nombre', 'nu'] + [f'{m}_{q}' for m in REG[v] for q in ('min', 'max')], filas)
    for m in REG[v]:
        comp = [(max(y), LC[l]) for l, y in ax[m].items() if max(y) > 0]; tr = min((min(y), LC[l]) for l, y in ax[m].items())
        co = max((max(y), LC[l]) for l, y in ax[m].items())
        print('  ', v, m, 'traccion max %.2f (%s)' % (-tr[0], tr[1]), '| mas comprimido %.2f (%s)' % co, '| LC en compresion', len(comp), sorted({n.split('-')[0] for _, n in comp}),
              '| MONT', [f2(ax[m][l][0], 2) for l in res if LC[l].startswith('MONT')], 'S', [f2(ax[m][l][0], 2) for l in res if LC[l][0] == 'S'])
    # 3 esfuerzos de extremo
    grupo = {m: 'pivote (rigido)' for m in ('M111', 'M113')}; eng = enganches(R)
    for n, (q, r) in eng.items():
        pos = 'inferior' if n[:2] == 'PV' else 'superior'
        for m, _ in en_nudo(R, q):
            grupo[m] = (grupo[m] + ' + ' if m in grupo else '') + f'llega a enganche {pos} {n} (nudo {q})'
    for m, (a, b, s) in B.items():
        if s == '2_Viga Ruedas Redler':
            grupo[m] = 'testera'
    tes = [m for m in B if B[m][2] == '2_Viga Ruedas Redler']
    for m, (a, b, s) in B.items():
        if s.startswith('2_Columna') and m not in tes and min(N[a][1], N[b][1]) <= 2301:
            grupo[m] = (grupo[m] + ' + ' if m in grupo else '') + 'pie de columna sobre la testera'
    filas = []
    for m, g in grupo.items():
        if m in R['cc']:
            l, crit = R['cc'][m]['lc'], 'UC max'
        else:                                     # rígidos: sin code check, rige la resultante en I
            l = max((l for l in res if TENSION(LC[l])), key=lambda l: sum(x * x for x in ext[l, m, 'I'][:3])); crit = 'resultante max'
        for e, n in zip('IJ', B[m][:2]):
            x = ext[l, m, e]
            filas.append([g, m, B[m][2], crit, f2(R['cc'][m]['uc']) if m in R['cc'] else '', LC[l], NU(LC[l]), e, n, *('%.1f' % c for c in N[n]), *(f2(y) for y in x)])
    guardar(sal, f'carro_3_extremos_{v}.csv', 'grupo;barra;set;criterio;UC;LC;nu;extremo;nudo;X;Y;Z;N;Vy;Vz;T;My;Mz'.split(';'), filas)
    # 4 punta del redler
    pt = sorted(N, key=lambda n: -N[n][2])[:2]; D = {(r[0], r[1]): r[2:] for r in R['desp']}
    assert all(N[n][1] == min(p[1] for q, p in N.items() if p[2] > 2500) for n in pt)
    filas = [[n, *('%.1f' % c for c in N[n]), l, LC[l], NU(LC[l]), *(f2(x) for x in D[l, n][:3])] for n in pt for l in res]
    guardar(sal, f'carro_4_punta_{v}.csv', 'nudo;X;Y;Z;LC;nombre;nu;dX_mm;dY_mm;dZ_mm'.split(';'), filas)
    for g in ('S', 'MONT', ('I-', 'II-', 'III-')):
        k = min(((D[l, n][1], LC[l], n) for n in pt for l in res if LC[l].startswith(g)))
        print('  ', v, 'punta', g, 'descenso max %.2f mm (%s, %s)' % (-k[0], k[1], k[2]), [(LC[l], f2(D[l, pt[0]][1], 2), f2(D[l, pt[1]][1], 2)) for l in res if LC[l].startswith(g)] if g in ('S', 'MONT') else '')
    # 5 ruedas
    filas = [[l, LC[l], NU(LC[l]), n, '%.0f' % N[n][0], '%.0f' % N[n][2], *(f2(x) for x in r[:3]), 'DESPEGA' if r[1] < 0 else ''] for l, n, *r in R['reac']]
    guardar(sal, f'carro_5_ruedas_{v}.csv', 'LC;nombre;nu;nudo;X;Z;Rx_kN;Ry_kN;Rz_kN;nota'.split(';'), filas)
    for n in sorted({r[1] for r in R['reac']}):
        y = [(r[3], LC[r[0]]) for r in R['reac'] if r[1] == n]
        print('  ', v, 'rueda', n, [round(c) for c in N[n]], 'Ry min %.2f (%s) max %.2f (%s)' % (*min(y), *max(y)), 'despega en', [q for c, q in y if c < 0])


if __name__ == '__main__':
    os.makedirs(sys.argv[3], exist_ok=True)
    for v, f in zip(('Tensores', 'Piston'), sys.argv[1:3]):
        tablas(v, pickle.load(open(f, 'rb')) if f.endswith('.pkl') else leer(f), sys.argv[3])
