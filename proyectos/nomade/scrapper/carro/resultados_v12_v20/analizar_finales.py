"""Análisis de las corridas finales del puente apenas están los .txt de RISA. N > 0 compresión; kN, kN·m, mm.

Uso: python analizar_finales.py <carpeta con '<POS> - V22 <var>.txt'> <salida.csv> [prefijo=V22]
Controla primero que las ruedas rueden (el error del V20) y después lista, por posición, el HEB120 más cargado con
sus términos de AISC H1-1, la flecha y las reacciones. El uso es el control AISC de RISA, no la ISO 5049-1.
"""
import csv, os, re, sys
from multiprocessing import Pool
from lector import leer

POS = {'CENTRADO': 0, 'DERECHA-CENTRO': 3363, 'DERECHA': 7013, 'IZQUIERDA-CENTRO': -5413, 'IZQUIERDA': -9063,
       'RUEDA DER - CENTRO IZQUIERDO': -1313, 'RUEDA IZQ - CENTRO DERECHO': 1313}
TEN = ('I-', 'II-', 'III-')


def uno(a):
    f, pos, var = a
    R = leer(f)
    N, B, LC = R['nodos'], R['barras'], {k: x[0] for k, x in R['lc'].items()}
    dx = POS[pos]
    cap = {}
    for l in open(f, encoding='latin-1'):
        if l.count(',') == 15:
            c = l.strip().replace("'", '').split(',')
            cap[c[1]] = [float(x) for x in c[10:15]]
    # 1 las ruedas ruedan: en el rígido sobre cada rueda no puede haber momento, ni fuerza en X en el lado +X
    ext = {(l, m, e): x for l, m, e, *x in R['ext']}
    peor = [0, 0]
    ruedas = 0
    for m, (i, j, s) in B.items():
        p, q = N[i], N[j]
        if s.startswith('RIGID') and abs(q[1] - 2200) < .1 and abs(p[1] - 2300) < 1 and abs(abs(q[0] - dx) - 1250) < 1 and abs(abs(q[2]) - 750) < .1:
            ruedas += 1
            for l in LC:
                x = ext.get((l, m, 'J'))
                if x:
                    assert all(y == y for y in x), (f, m, 'NC en el vínculo de rueda')
                    peor[0] = max(peor[0], *(abs(y) for y in x[3:6]))
                    if q[0] > dx:
                        peor[1] = max(peor[1], abs(x[1]))
    assert ruedas == 4, (f, ruedas)
    rueda = 'OK' if peor[0] < .01 and peor[1] < .01 else 'RUEDAS FIJAS: M %.1f kNm, Fx %.1f kN' % tuple(peor)
    # 2 HEB120 más cargado y sus términos
    h = max((m for m in R['cc'] if R['cc'][m]['perfil'] == 'HEB120'), key=lambda m: R['cc'][m]['uc'])
    c = R['cc'][h]
    L = sum((x - y) ** 2 for x, y in zip(N[B[h][0]], N[B[h][1]])) ** .5
    sec = {s: x for l, m, s, *x in R['esf'] if m == h and l == c['lc']}
    assert all(y == y for x in sec.values() for y in x), (f, h, 'NC en el HEB más cargado')
    s = min(sec, key=lambda s: abs((s - 1) * L / 4 - c['x']))
    n, _, _, _, my, mz = sec[s]
    assert len(sec) == 5 and max(abs(x[0]) for x in sec.values()) > 1, (f, h, 'esfuerzos del HEB vacíos o en cero')
    nmax = max(x[0] for x in sec.values())
    pnc, pnt, mny, mnz, cb = cap[h]
    ax = nmax / pnc if nmax > 0 else 0
    puente = [m for m in R['cc'] if B[m][2][:2] in ('1_', '3_')]
    w = max(puente, key=lambda m: R['cc'][m]['uc'])
    nb = {x for m in B if B[m][2][:2] in ('1_', '3_') for x in B[m][:2]}
    fl = min((r[3], LC[r[0]]) for r in R['desp'] if r[1] in nb and LC[r[0]].startswith('S'))
    ry = [(r[3], LC[r[0]]) for r in R['reac']]
    return [var, pos, rueda, h, '%.3f' % c['uc'], LC[c['lc']], c['lc'], c['ec'], '%.0f' % c['x'], '%.1f' % nmax, '%.2f' % mz, '%.2f' % my, '%.1f' % pnc,
            '%.2f' % mnz, '%.3f' % ax, '%.3f' % (c['uc'] - ax), w, B[w][2], '%.3f' % R['cc'][w]['uc'], LC[R['cc'][w]['lc']],
            '%.1f' % -fl[0], fl[1], '%.1f' % max(ry)[0], max(ry)[1], '%.1f' % min(ry)[0], min(ry)[1]]


if __name__ == '__main__':
    d, sal = sys.argv[1:3]
    pre = sys.argv[3] if len(sys.argv) > 3 else 'V22'
    J = []
    for r, _, ff in os.walk(d):
        for f in ff:
            m = re.match(r'(.+) - %s (Tensores|Piston)\.txt$' % pre, f)
            if m and m[1] in POS:
                J.append((os.path.join(r, f), m[1], m[2]))
    with Pool(4) as P:
        R = sorted(P.map(uno, J, 1), key=lambda r: -float(r[4]))
    with open(sal, 'w', newline='', encoding='utf-8') as g:
        w = csv.writer(g, delimiter=';')
        w.writerow('opcion;posicion;ruedas;HEB;uso_HEB;combinacion;LC;ecuacion;x_mm;N_kN;Mz_seccion_cercana;My;Pnc;Mnz;termino_axial;termino_flexion;peor_barra_puente;familia;uso;LC_peor;flecha_servicio;LC_fl;Ry_max;LC_Rmax;Ry_min;LC_Rmin'.split(';'))
        w.writerows(R)
    print(len(R), 'corridas')
    for r in R:
        print(*r[:7], '| N', r[9], 'axial', r[14], 'flexion', r[15], '| puente', r[16], r[18], '| flecha', r[20], '| Ry', r[22], r[24])
