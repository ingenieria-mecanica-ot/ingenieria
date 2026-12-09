"""Fuerzas de sección de RISA V19 (5 estaciones) -> v19/sec_<pos>.npy  float32 [barra, LC-8, estación, (N,Vy,Vz,T,My,Mz)].
Orden de barras: v19/barras.txt (orden de aparición). Convención RISA: N>0 compresión; kN, kN·m."""
import csv, os, sys, numpy as np

def run(src):
    key = os.path.basename(src).replace('Scrapper_V19_Integrado_', '').replace('.txt', '')
    with open(src, errors='replace') as f:
        L = f.read().split('\n')
    # inicio del bloque de fuerzas de sección: primera fila "1,8,'M1',1," (el layout cambia entre corridas)
    a = next(i for i, l in enumerate(L) if l.startswith("1,8,'M1',1,"))
    order, idx, rows = [], {}, []
    lc = m = None
    for l in L[a:]:
        p = l.split(',')
        if len(p) != 10 or p[3] in ('I', 'J', 'max', 'min'):
            break
        r = next(csv.reader([l], quotechar="'"))
        if r[1] != '':
            lc, m = int(r[1]), r[2]
            if m not in idx:
                idx[m] = len(order); order.append(m)
        rows.append((idx[m], lc - 8, int(r[3]) - 1, *map(float, r[4:10])))
    R = np.array(rows, dtype=np.float64)
    S = np.full((len(order), 89, 5, 6), np.nan, np.float32)
    S[R[:, 0].astype(int), R[:, 1].astype(int), R[:, 2].astype(int)] = R[:, 3:]
    assert not np.isnan(S).any(), key
    np.save(f'/home/claude/risa/v19/sec_{key}.npy', S)
    open('/home/claude/risa/v19/barras.txt', 'w').write('\n'.join(order))
    print(key, S.shape)

if __name__ == '__main__':
    run(sys.argv[1])
