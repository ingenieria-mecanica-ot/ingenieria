"""Pasa los reportes de RISA V26 (.txt.xz, vigentes por D-154) a V26_*.pkl con el lector de la V23 y los compara con la V24.
Uso: python leer_v26.py <carpeta RISA\\V26> <salida pkl> <carpeta con V24_*.pkl.xz>"""
import glob, lzma, os, pickle, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'memorias/puente/lib'))
import risa
src, out, v24 = sys.argv[1:4]
sys.stdout.reconfigure(encoding='utf-8')

for f in sorted(glob.glob(f'{src}/V26_Tensores/*.txt.xz') + glob.glob(f'{src}/V26_Piston/*.txt.xz')):
    pos, var = re.match(r'(.+) - V26 (\w+)\.txt', os.path.basename(f)).groups(); g = f'V26_{var}_{pos}.pkl.xz'
    if os.path.exists(f'{out}/{g}'): continue
    d = risa._parse(f); a = pickle.load(lzma.open(f'{v24}/{g.replace("V26", "V24")}'))
    mov = [n for n in a['N'] if n not in d['N'] or max(abs(np.subtract(a['N'][n], d['N'][n]))) > 1e-4]
    pickle.dump(d, lzma.open(f'{out}/{g}.tmp', 'wb', preset=2)); os.replace(f'{out}/{g}.tmp', f'{out}/{g}')
    r = {b: np.nanmax(abs(d['S'][b]), (0, 1)) / np.maximum(np.nanmax(abs(a['S'][b]), (0, 1)), 1e-9) for b in a['S'] if b in d['S']}
    print(g, 'LC iguales', a['LC'] == d['LC'], '| barras', len(a['S']), len(d['S']), '| nudos', len(a['N']), len(d['N']), 'movidos', len(mov), mov[:12],
          '| extremos', len(d['E']), len(a['E']), '| axial max V26/V24, mediana', round(float(np.median([x[0] for x in r.values()])), 3), flush=True)
print('FIN')
