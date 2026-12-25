"""Cargas de la union central superior (S, modelo de IDEA «UP S») o inferior (I, «UP I») desde las 14 corridas RISA V23.

Ejes de IDEA en el nudo: X a lo largo del puente, Y hacia la otra viga del puente, Z arriba. Para z = -750 es
(X, Y, Z) = (-x, z, y) de RISA; para z = +750, (x, -z, y). Lado A = X > 0.
Signos: IDEA toma (n, vy, vz, mx, my, mz) como la fuerza y el momento, en los ejes de la barra, que el resto de la
barra aplica sobre la union (n > 0 traccion). Comprobado con casos de prueba en IDEA 26.1.2 el 24 dic 2026.
Las fuerzas de cada barra se aplican en el nudo del CAD (X = +-119 mm); el nudo de RISA esta en +-63 mm.
RA y RB son la rueda del carro cuando la corrida la apoya justo en el nudo (barra rigida articulada de RISA).
Seleccion: por cada barra y componente, las combinaciones con el maximo y el minimo; cada caso lleva los esfuerzos
de UNA combinacion y UNA posicion del carro (sin envolventes).
Uso: python3 cargas_ups.py <carpeta memorias/puente/lib> <salida.json> [S|I]"""
import json, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import nudo as ND, risa

DIAG = set(ND.ALMA); ND.ALMA = set(); ND.AXIL = set()      # aca se leen completas; D-107 se aplica abajo
ALTO, CORDON, SUBE = {'S': (2200, '1_Larguero HEB', -1), 'I': (250, '1_Larguero C120', 1)}[(sys.argv[3:] or 'S')[0]]


def rol(dir_, s):
    """dir_ = direccion saliente en ejes de IDEA."""
    x, y, z = dir_
    if s.startswith(CORDON): return 'L'
    if z * SUBE > 0.99: return 'C'
    if y > 0.99: return 'T'
    if abs(x) < 0.01: return 'DV'
    if abs(z) < 0.01: return 'DB'
    if abs(y) < 0.01: return 'DP'
    raise ValueError(dir_)


def main():
    casos = []; peor = 0
    for pos in risa.AMBAS:
        d = risa.corrida(pos)
        for z in (-750, 750):
            Q = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]]) if z < 0 else np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
            B = {}
            for n, p in d['N'].items():
                if abs(abs(p[0]) - 63) < 1 and abs(p[1] - ALTO) < 1 and abs(p[2] - z) < 1:
                    lado = 'A' if (Q @ np.array(p))[0] > 0 else 'B'
                    for b in ND.barras_en(d, n):
                        u = Q @ b['dir']
                        if b['set'].startswith(CORDON) and b['L'] < 64: continue
                        k = ('R' if b['set'].startswith('RIGID') else rol(u, b['set'])) + lado
                        assert k not in B, (pos, z, k)
                        B[k] = b
            assert len([k for k in B if k[0] != 'R']) == 12, (pos, z, sorted(B))
            for lc in d['LC']:
                if risa.caso(lc) is None: continue
                c = {}; F = {'A': np.zeros(3), 'B': np.zeros(3)}
                for k, b in B.items():
                    _, f, m = ND.extremo(d, lc, b)
                    c[k] = (Q @ f * 1e3, Q @ m * 1e3, b['set'] in DIAG or k[:2] in ('DV', 'DB', 'DP')); F[k[-1]] += c[k][0]
                for k in ('RA', 'RB'): c.setdefault(k, (np.zeros(3), np.zeros(3), False))
                peor = max(peor, abs(F['A'] + F['B']).max())
                casos.append(dict(pos=pos, z=z, lc=lc, c=c))
    print(len(casos), 'casos; residuo de equilibrio de las dos mitades:', round(peor), 'N')
    roles = sorted(casos[0]['c'])
    arr = np.array([[np.concatenate(k['c'][r][:2]) for r in roles] for k in casos])          # caso, barra, (F, M) global
    sel = {}
    for i, r in enumerate(roles):
        for j in range(6):
            if not np.ptp(arr[:, i, j]): continue
            for q in (arr[:, i, j].argmax(), arr[:, i, j].argmin()): sel.setdefault(int(q), []).append(f'{r}.{"FM"[j > 2]}{"XYZ"[j % 3]}')
    # solo_M: caso elegido unicamente por un momento de extremo de diagonal; sobra en el juego sin esos momentos (D-107)
    diag = {r for r in roles if casos[0]['c'][r][2]}
    out = [dict(solo_M=all(x[3:5] == '.M' and x[:3] in diag for x in m), nombre=f"LC{casos[q]['lc']} {casos[q]['pos']} z{casos[q]['z']:+d}", motivo=m, pos=casos[q]['pos'], lc=casos[q]['lc'], z=casos[q]['z'],
                barras={r: dict(F=[round(float(x), 1) for x in v[0]], M=[round(float(x), 2) for x in v[1]], diagonal=bool(v[2])) for r, v in casos[q]['c'].items()})
           for q, m in sorted(sel.items())]
    json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
    print(len(out), 'casos elegidos;', sum(o['solo_M'] for o in out), 'solo por momentos de diagonales'); t = arr[:, :, 0]
    for i, r in enumerate(roles): print(r, 'F', [f'{arr[:, i, j].min()/1e3:.1f}/{arr[:, i, j].max()/1e3:.1f}' for j in range(3)], 'M', [f'{arr[:, i, j].min()/1e3:.2f}/{arr[:, i, j].max()/1e3:.2f}' for j in range(3, 6)])


main()
