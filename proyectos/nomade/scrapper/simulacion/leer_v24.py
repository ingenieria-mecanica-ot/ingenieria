"""Pasa los reportes de RISA V24 (.txt.xz) a V24_*.pkl con el mismo lector de la V23 y compara las dos corridas.
Uso: python leer_v24.py <carpeta de V24 .txt.xz> <salida pkl> <carpeta de V23 .txt.xz>"""
import glob, lzma, os, pickle, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'memorias/puente/lib'))
import risa
src, out, v23 = sys.argv[1:4]


def uno(f):
    pos, var = re.match(r'(.+) - V24 (\w+)\.txt', os.path.basename(f)).groups()
    d = risa._parse(f); g = f'V24_{var}_{pos}.pkl'
    a = risa._parse(f'{v23}/{pos} - V23 {var}.txt.xz')
    # el .r3d V23 «CENTRADO Piston» quedó guardado con los ejes globales girados (z, x, y): mismo modelo y ejes locales
    if d['N'] != a['N']: d['N'] = {k: (y, z, x) for k, (x, y, z) in d['N'].items()}; print('coordenadas giradas:', g)
    pickle.dump(d, lzma.open(f'{out}/{g}.xz', 'wb', preset=2))
    assert a['LC'] == d['LC'] and a['N'] == d['N'] and set(a['S']) == set(d['S']), g
    assert {b: m[:2] for b, m in a['M'].items()} == {b: m[:2] for b, m in d['M'].items()}, g
    dif = {b for b in a['M'] if a['M'][b] != d['M'][b]}
    return g, dif, {b: (np.nanmax(abs(a['S'][b]), (0, 1)), np.nanmax(abs(d['S'][b]), (0, 1)), np.nanmax(abs(a['S'][b] - d['S'][b]), (0, 1)), a['M'][b][2]) for b in a['S']}


if __name__ == '__main__':
    with ProcessPoolExecutor(7) as e:
        R = list(e.map(uno, sorted(glob.glob(src + '/*.txt.xz'))))
    print(len(R), 'corridas; barras con otro perfil:', sorted(set.union(*(r[1] for r in R))))
    T = {}
    for _, _, q in R:
        for b, (x, y, d, s) in q.items():
            t = T.setdefault(b, [np.zeros(6), np.zeros(6), np.zeros(6), s])
            for i, v in enumerate((x, y, d)): t[i] = np.maximum(t[i], v)
    pickle.dump(T, open(f'{out}/comparacion.pkl', 'wb'))
    G = {}
    for b, (x, y, d, s) in T.items(): G.setdefault(s, []).append((d[0], b, x[0], y[0], max(d[4:]), max(x[4:]), max(y[4:])))
    for s, L in sorted(G.items(), key=lambda t: -max(t[1])[0]):
        m = max(L); k = max(L, key=lambda t: t[4])
        print(f'{s[:28]:28} dN {m[0]:6.2f} kN {m[1]} ({m[2]:.1f}->{m[3]:.1f})   dM {k[4]:.3f} kNm {k[1]} ({k[5]:.2f}->{k[6]:.2f})')
