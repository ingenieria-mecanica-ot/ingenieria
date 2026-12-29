"""Cargas de las ruedas del carro en la V27, con el lector y el formato de _cargas-v26/extraer_v26.py (solo carro.json).
Uso: carro_ruedas.py <carpeta con los .txt.xz de V27_Piston> <salida.json>"""
import sys, json
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_cargas-v26'))
from extraer_v26 import leer
if __name__ == '__main__':
    fs = sorted(map(str, Path(sys.argv[1]).glob('*.txt.xz'))); assert len(fs) == 7, len(fs)
    with Pool(4) as p: R = {r[0]: r[1] for r in p.map(leer, fs, chunksize=1)}
    assert all(set(c['E']) == {'M508', 'M509', 'M510', 'M511'} and all(len(e) == 125 and all(set(x) == {'I', 'J'} for x in e.values()) for e in c['E'].values()) for c in R.values())
    json.dump(R, open(sys.argv[2], 'w'), ensure_ascii=False)
    for k, c in R.items(): print(k, {w: m[0] for w, m in c['mem'].items()}, {w: c['coord'][w][0] for w in c['coord']}, 'V', *(f([x['I'][0] for e in c['E'].values() for x in e.values()]) for f in (min, max)))
