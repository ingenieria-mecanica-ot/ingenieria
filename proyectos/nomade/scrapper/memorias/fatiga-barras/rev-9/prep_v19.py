"""Prepara la caché de las 14 corridas V19 (datos-risa/V19/*.txt.xz) para esta memoria. Se corre una vez:
    V19_DIR=/ruta/cache python3 prep_v19.py
Genera en V19_DIR: sec_<pos>.npy y barras.txt (estaciones, con _cargas-v19/v19_sec.py), geo.pkl (nudos y barras)
y geoE_<pos>.pkl (nudos, barras, fuerzas de extremo I/J de LC 8-68 y code check AISC de RISA de cada corrida)."""
import csv, glob, lzma, os, pickle, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
AQUI = Path(__file__).resolve().parent
DATOS = AQUI.parents[2] / 'datos-risa' / 'V19'
W = Path(os.environ.get('V19_DIR', '/tmp/v19')); (W / 'txt').mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(AQUI.parents[1] / '_cargas-v19'))

def descomprimir(f):
    out = W / 'txt' / Path(f).name[:-3]
    if not out.exists():
        with lzma.open(f) as a, open(out, 'wb') as b:
            while (c := a.read(1 << 24)): b.write(c)
    return str(out)

def secciones(f):
    import v19_sec
    src = open(v19_sec.__file__).read().replace('/home/claude/risa/v19', str(W)).replace("if __name__ == '__main__':", 'if False:')
    g = {}; exec(compile(src, 'v19_sec', 'exec'), g); g['run'](f)

def extremos(f):
    key = Path(f).name.replace('Scrapper_V19_Integrado_', '').replace('.txt', '')
    NOD, MEM, E, UC = {}, {}, {}, {}; lc = m = None
    with open(f, encoding='latin-1') as h:
        for i, l in enumerate(h):
            p = l.rstrip('\n').split(',')
            if i < 1500:
                r = next(csv.reader([l], quotechar="'"))
                if len(r) == 7 and r[1].startswith('N'): NOD[r[1]] = np.array(list(map(float, r[2:5])))
                elif len(r) == 11 and r[1].startswith('M') and r[2].startswith('N'): MEM[r[1]] = dict(I=r[2], J=r[3], set=r[6])
                continue
            if len(p) == 10 and p[3] in ('I', 'J'):
                if p[1] != "''": lc = int(p[1]); m = p[2].strip("'")
                if lc <= 68: E[(lc, m, p[3])] = np.array(list(map(float, p[4:10])))
            elif len(p) == 15:                 # code check AISC 360 de RISA: (LC, barra) -> (UC, UC corte, ecuación)
                r = next(csv.reader([l], quotechar="'"))
                if r[1].isdigit():
                    try: UC[(int(r[1]), r[2])] = (float(r[4]), float(r[6]), r[14])
                    except ValueError: pass
    pickle.dump(dict(NOD=NOD, MEM=MEM, E=E, UC=UC), open(W / f'geoE_{key}.pkl', 'wb'))
    if 'IZQUIERDA-CENTRO_40' in key:   # geo.pkl para v19lib (nudos y barras; el set de cada barra no cambia entre corridas)
        pickle.dump(({n: tuple(v) for n, v in NOD.items()}, MEM), open(W / 'geo.pkl', 'wb'))
    return key, len(NOD), len(MEM), len(E)

if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        txt = list(ex.map(descomprimir, sorted(glob.glob(str(DATOS / '*.txt.xz')))))
        if not os.environ.get('SOLO_EXTREMOS'): list(ex.map(secciones, txt))
        for r in ex.map(extremos, txt): print(r)
