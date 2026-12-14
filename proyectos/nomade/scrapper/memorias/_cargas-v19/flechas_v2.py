"""Flechas del puente y de la punta del redler, RISA V19_V2 (7 posiciones, CP 35 kN), tal como las reporta RISA.
Puente: nudos de los cordones (z = ±750, |x| <= 10313) a y = 250 (inferior) e y = 2200 (superior).
Punta del redler: nudos a z = 3510,1 (N423/N462 según la corrida).
LC 8–68: casos I–III con ν incluido (máximo de la combinación, no de servicio). LC 94–96: servicio sin mayorar (S1, S3, S4).
Salida: flechas_v2.json. Uso: python flechas_v2.py"""
import sys, lzma, glob, csv, os, json, tempfile
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from v19_parse import parse
L = 20626  # luz entre ruedas [mm] (Fede, 10/12)
res = {}
for f in sorted(glob.glob(str(HERE.parents[1] / 'datos-risa' / 'V19_V2' / '*.xz'))):
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as t:
        t.write(lzma.open(f).read()); tmp = t.name
    D = {k: v[1] for k, v in parse(tmp)['D'].items()}
    N = {}
    for i, l in enumerate(open(tmp, errors='replace')):
        if i > 3000: break
        p = next(csv.reader([l], quotechar="'"))
        if len(p) == 7:
            try: N[p[1]] = tuple(float(x) for x in p[2:5])
            except ValueError: pass
    os.unlink(tmp)
    pos = os.path.basename(f).split('Integrado_')[1].replace('_35.txt.xz', '')
    grupos = {f'puente y{y}': {n for n, c in N.items() if abs(abs(c[2]) - 750) < 1 and abs(c[0]) <= 10313.5 and abs(c[1] - y) < 1} for y in (250, 2200)}
    grupos['punta redler'] = {n for n, c in N.items() if abs(c[2] - 3510.1) < 1}
    r = {}
    for g, ns in grupos.items():
        assert ns, (pos, g)
        for name, lcs in (('I-III (×ν)', range(8, 69)), ('servicio', range(94, 97))):
            v, lc, n = min((v, lc, n) for (lc, n), v in D.items() if lc in lcs and n in ns)
            r[f'{g} {name}'] = dict(Dy_mm=round(v, 2), LC=lc, nudo=n, x=N[n][0], L_sobre=round(L / abs(v)))
    res[pos] = r
json.dump(res, open(HERE / 'flechas_v2.json', 'w'), ensure_ascii=False, indent=1)
for pos, r in res.items():
    print(pos, {k: (v['Dy_mm'], v['LC']) for k, v in r.items()})
