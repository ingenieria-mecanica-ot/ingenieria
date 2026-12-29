"""lib/mallas-v8.js del visor del carro, desde las mallas del STEP «10.04 - Carro Redler - Pistones V8 2».
Une las piezas por grupo, reduce por celdas las de terceros y guarda posiciones en décimas de mm (Int16).
Uso: python3 mallas_v8.py <m8.json>   (protos: v, f en base64; inst: n, p, m 3x4)"""
import json, base64, re, sys
from pathlib import Path
import numpy as np
D = json.load(open(sys.argv[1])); G = {}
def grupo(n, p):
    if 'Cilindro' in n: return ('Camisa' if 'Camisa' in n else 'Vastago'), 0
    m = re.search(r' - (EN\d+|EP1|G6)_', n)
    if m and m[1] != 'EN1': return m[1], 0
    if m: return 'EN1', 0
    if '10.04.05' in p: return 'agarres', 0
    if '10.04.01.01' in n: return 'tubos', 0
    if p.startswith('10.04.01') or '10.04.01' in n: return 'chapas', 0
    if '10.04.02' in p: return 'testera', 8
    if '10.04.03' in p: return 'contrapeso', 0
    if '10.04.04' in p: return 'tolva', 0
    return 'redler', 10
fuera = re.compile(r'Circlip|SKF 6205|DSL|SKF 22|Arandela|Tuerca')
for i in D['inst']:
    if fuera.search(i['n']): continue
    g, c = grupo(i['n'], i['p']); q = D['protos'][i['n']]
    v = np.frombuffer(base64.b64decode(q['v']), '<f4').reshape(-1, 3).astype(float); f = np.frombuffer(base64.b64decode(q['f']), '<u4').reshape(-1, 3).astype(int)
    if c == 0: c = .05
    elif 'Lentax' in i['n'] or 'LENTAX' in i['n']: c = 14
    k, inv = np.unique(np.round(v / c), axis=0, return_inverse=True); inv = inv.reshape(-1)
    w = np.zeros((len(k), 3)); np.add.at(w, inv, v); w /= np.bincount(inv)[:, None]; f = inv[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; f = np.unique(f, axis=0) if c > 1 else f
    M = np.array(i['m'], float).reshape(3, 4); w = w @ M[:, :3].T + M[:, 3]
    a = G.setdefault(g, [[], [], 0]); a[0].append(w); a[1].append(f + a[2]); a[2] += len(w)
b = lambda a: base64.b64encode(a.tobytes()).decode(); o = {}
for g, (v, f, n) in sorted(G.items()):
    v = np.concatenate(v); f = np.concatenate(f); assert abs(v).max() < 6500, (g, abs(v).max())
    o[g] = dict(v=b(np.round(v * 5).astype('<i2')), f=b(f.astype('<u4'))); print(g, len(f), 'tri')
s = 'window.CARRO=' + json.dumps(o, separators=(',', ':')) + ';'
(Path(__file__).parent / 'lib').mkdir(exist_ok=True); (Path(__file__).parent / 'lib/mallas-v8.js').write_text(s); print(round(len(s) / 1e6, 2), 'MB')
