"""Cargas del puente integrado RISA V28 Pistón (7 posiciones del carro), con el lector y el formato de ../_cargas-v26/extraer_v26.py.
Uso: python3 extraer_v28.py <carpeta V28_Piston con los .txt.xz>"""
import glob, json, lzma, os, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{H}/../_cargas-v26')
from extraer_v26 import leer

if __name__ == '__main__':
    fs = sorted(glob.glob(os.path.join(sys.argv[1], '*.txt.xz')))
    assert len(fs) == 7, len(fs)
    with Pool(4) as p: res = p.map(leer, fs, chunksize=1)
    for i, nom in ((1, 'carro'), (2, 'puente')): json.dump({r[0]: r[i] for r in res}, open(f'{H}/{nom}.json', 'w'), ensure_ascii=False)
    json.dump({r[0]: r[3] for r in res}, lzma.open(f'{H}/heb.json.xz', 'wt'), ensure_ascii=False)
    for r in res:
        assert all(r[1]['E'].get(m) for m in ('M508', 'M509', 'M510', 'M511')) and len(r[2]['R']) == 4, r[0]
        print(r[0], len(r[1]['E']['M508']), len(r[2]['R']), len(r[3]))
