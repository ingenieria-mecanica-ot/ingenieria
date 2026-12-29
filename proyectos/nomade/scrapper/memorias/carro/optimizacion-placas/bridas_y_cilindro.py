"""Bridas BR1-G, bases BR1-UT, placas del cilindro EN7/EN11 y fondo del canasto CP2 con otros espesores. Esfuerzos: RISA V18, rígida y articulada, con los momentos de extremo de todas las barras.
La lista de resultados de RISA se arma con carro/v18_desde_v17.py y los reportes de /mnt/project-files/scrapper/carro/v18 (pickle {'R': ..., 'A': ...}). Uso: python3 bridas_y_cilindro.py <v18.pkl>"""
import sys, json, pickle; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'lib'))
import bridas as b, pivotes as P, calc_nudos as C, numpy as np
VS = pickle.load(open(sys.argv[1], 'rb')); G = json.loads((C.AQ.parent / 'datos/uniones.json').read_text()); F = {}
for q, D in VS.items():
    M = C.Modelo(D, G); M.diag = set()                                   # nada de momentos en cero: D-107 es solo del puente
    F.update({(q, uc, m, lc): dict(b.fuerzas(M, uc, m, n, c, lc), cs=C.caso(lc)) for uc, L in b.U.items() for m, n, c in L for lc in D['LC'] if C.caso(lc)})
T0 = dict(b.TUT)
for tp, dt in ((15.88, 0), (12.7, 6.35)):
    b.TP = tp; b.TUT = {k: v - dt for k, v in T0.items()}
    for uc in b.U:
        o = {}
        for (q, u, m, lc), f in F.items():
            if u == uc:
                for k, v in b.verificar(uc, f).items():
                    if k[0] != '_' and float(v) > o.get(k, (0,))[0]: o[k] = (float(v), q, m, lc)
        print('BR1-G', tp, uc, 'base', round(b.TUT[uc], 2)); [print('   ', k[:52], round(v[0], 2), *v[1:]) for k, v in sorted(o.items(), key=lambda x: -x[1][0])[:5]]
        for k in ('flexión de la placa en la esquina del tubo', 'aplastamiento y desgarro en la placa', 'barrido de la rosca en la base'): print('   >', k, round(o[k][0], 2))
N = max(abs(float(D['S'][v][i, 0, 0])) for D in VS.values() for v in ('M131', 'M132') for i, l in enumerate(D['LC']) if C.caso(l)); print('cilindro', N, 'kN')
for t in (15.88, 12.7):
    print(t, 'EN7', {n[:22]: round(float(u), 2) for n, u in P.oreja(N, 28, 29, [(t, 21.5)], 21.5).items()})
    print(t, 'EN11 con EN13', {n[:22]: round(float(u), 2) for n, u in P.oreja(N, 28, 29, [(t, 14.5), (9.53, 14.5)], 14.5).items()})
# CP2, fondo del canasto: todo el peso de las losas por los dos bordes largos, brazo 20 mm (luz medida en el STEP V8: 10 mm)
q = 1.5 * 35.2e3 / 2 / 1100
for t in (6.35, 4.76): print('CP2', t, 'flexión', round(q * 22.7 / (.9 * 235 * t ** 2 / 4), 2))
# Fatiga (AISC 360-22, apéndice 3) con las 10 posiciones del caso I sin el factor 1.5: placa en el pie del filete del tubo (flexión, categoría C) y rosca del bulón (categoría G, sin descontar el pretensado).
# Palanca: con t mayor que el espesor que resiste en simple curvatura la fuerza de palanca es nula (Manual AISC, parte 9); a 12.7 la flexión da 0.49 en simple curvatura.
import fatiga as FT
for tp in (15.88, 12.7):
    top = {}
    for q, D in VS.items():
        for uc, L in b.U.items():
            for m, n, c in L:
                T = np.array([b.bulones(F[(q, uc, m, lc)])[:, 0] for lc in D['LC'] if C.caso(lc) and (str(D['LC'].index(lc) + 1), lc) and (q, uc, m, lc) in F and F[(q, uc, m, lc)]['cs'] == 'I'][:10]) / 1.5
                assert len(T) == 10
                for k in range(4):
                    for nom, s, cat in (('placa, pie del filete', T[:, k] * 1e3 * 6 / (2 * tp ** 2), 'C'), ('rosca del bulón', np.maximum(T[:, k], 0) * 1e3 / b.AS, 'G')):
                        u = float(FT.evaluar(s.reshape(1, 10, 1), cat)['U'])
                        if u > top.get(nom, (0,))[0]: top[nom] = (round(u, 2), q, uc, m)
    print('fatiga', tp, top)
# Mismo caso I ÷ 1.5: garganta del filete tubo–placa (F), tubo en el pie del filete (E, tensión nominal con las cuatro esquinas) y pie de las diagonales con cartela (casos 4.1 y 8.2).
b.TP = 12.7; st = C.B.SEC['80X80X6.35'] if '80X80X6.35' in C.B.SEC else C.B.SEC[C.B.SHAPE['2_Refuerzo 80x80 Redler']]
P0, w0 = b.V.lineas([((-40, -40, 0), (40, -40, 0)), ((40, -40, 0), (40, 40, 0)), ((40, 40, 0), (-40, 40, 0)), ((-40, 40, 0), (-40, -40, 0))])
cc = (P0 * w0[:, None]).sum(0) / w0.sum(); rr = P0 - cc; In = sum(q * (np.dot(z, z) * np.eye(3) - np.outer(z, z)) for z, q in zip(rr, w0)); top = {}
for q, D in VS.items():
    for uc, L in b.U.items():
        for m, n, c in L:
            fs = [F[(q, uc, m, lc)] for lc in D['LC'] if F.get((q, uc, m, lc), {}).get('cs') == 'I'][:10]; assert len(fs) == 10; o = {}
            for f in fs:
                if uc == 'UC-03':
                    for k, z in b.pie_fat(f).items(): o.setdefault((k, z[0]), []).append([z[2]])
                    continue
                F3 = np.array([f['Vx'], f['Vy'], f['N']]) * 1e3; M3 = np.array([f['Mx'], f['My'], f['T']]) * 1e6
                o.setdefault(('garganta tubo-placa', 'F'), []).append((F3 / w0.sum() + np.cross(np.linalg.solve(In, M3), rr)) / 1.5 / (.707 * b.HF))
                o.setdefault(('tubo, pie del filete', 'E'), []).append([(f['N'] * 1e3 / st['A'] + i * f['Mx'] * 1e6 / st['Sy'] + j * f['My'] * 1e6 / st['Sz']) / 1.5 for i in (1, -1) for j in (1, -1)])
            for (k, cat), s in o.items():
                s = np.array(s); u = float(FT.evaluar(s[None], cat)['U'])
                if u > top.get(k, (0,))[0]: top[k] = (round(u, 2), q, uc, m)
print('fatiga de los cordones, placa 12.7', top); assert max(v[0] for v in top.values()) <= .8
