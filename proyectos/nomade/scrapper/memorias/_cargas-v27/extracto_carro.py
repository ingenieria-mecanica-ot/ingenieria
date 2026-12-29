"""Esfuerzos de las barras del pivote del carro dentro del puente (V27, 7 posiciones), tal como salen del reporte -> .pkl
Uso: extracto_carro.py <V18 Articulada .r3d> <carpeta con los .r3d> <carpeta con los .txt.xz> <salida.pkl>
{posición: N (coordenadas de los nudos, mm), M (barra: nudo I, nudo J, sección), S (barra: [combinación, sección 1 a 5, 6 esfuerzos]),
 E ((n.º de combinación, barra, 'I'|'J'): 6 esfuerzos), LC (n.º en el orden de S), nombres (n.º: nombre), barras (carro solo: puente)}"""
import sys, pickle, lzma, csv
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
A = Path(__file__).resolve().parent; sys.path[:0] = [str(A.parent / '_cargas-v26'), str(A.parent / 'puente/lib')]
import numpy as np, v26_final as v, risa
CARRO = ('M14', 'M16', 'TP1', 'RPD', 'RPI', 'M131', 'M132', 'M129', 'M130')
red = lambda q, d=0.: (round(q[0] + d, 1), round(q[1], 1), round(q[2], 1))
combos = lambda r: {i + 1: l.split('"')[1].strip() for i, l in enumerate(r.bloque('LOAD_COMBINATIONS')[1])}

def nombres(C, r):
    """pareja de cada barra del carro por sus dos puntas; exige las puntas I y J en el mismo orden"""
    pt = [(q[2], q[3], q[1]) for q in C.nodos()]; CB = {x['m']: x for x in v.barras(C)}; P = r.nodos(); B = v.barras(r)
    dx = v.corrido(r, [pt[k] for x in CB.values() for k in (x['a'], x['b'])])[0]
    E = {(red(P[x['a']][1:]), red(P[x['b']][1:])): x for x in B}
    par = max(({m: E.get((red(pt[CB[m]['a']], s), red(pt[CB[m]['b']], s))) for m in CARRO} for s in (dx, -dx)), key=lambda p: sum(y is not None for y in p.values()))
    assert all(par.values()), par
    for m, y in par.items(): assert y['sh'] == CB[m]['sh'] or m in ('RPD', 'RPI', 'M131', 'M132'), (m, y['sh'], CB[m]['sh'])
    return par, P

def una(a):
    c, f, x = a; C, r = v.R3D(Path(c)), v.R3D(f); par, P = nombres(C, r); b = {m: y['m'] for m, y in par.items()}; q = set(b.values())
    d = risa._parse(x); lc = combos(r); assert set(d['LC']) <= set(lc)
    S = {m: d['S'][m] for m in q}; E = {k: w for k, w in d['E'].items() if k[1] in q}
    assert not any(np.isnan(s).any() for s in S.values()) and len(E) == 2 * len(q) * len(d['LC'])
    M = {y['m']: (P[y['a']][0], P[y['b']][0], y['sh']) for y in par.values()}
    return f.name.split(' - V27')[0], dict(N={n: tuple(next(p[1:] for p in P if p[0] == n)) for z in M.values() for n in z[:2]}, M=M, S=S, E=E, LC=d['LC'], nombres={l: lc[l] for l in d['LC']}, barras=b)

if __name__ == '__main__':
    c, m, t, o = sys.argv[1:]; T = [(c, f, Path(t) / f.name.replace('.r3d', '.txt.xz')) for f in sorted(Path(m).glob('*.r3d'))]; assert len(T) == 7
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(una, T))
    pickle.dump(R, open(o, 'wb'))
    for p, d in R.items(): print(p, len(d['LC']), d['barras'], 'TP1 axial', max(round(abs(w[0]), 1) for k, w in d['E'].items() if k[1] == d['barras']['TP1']))
