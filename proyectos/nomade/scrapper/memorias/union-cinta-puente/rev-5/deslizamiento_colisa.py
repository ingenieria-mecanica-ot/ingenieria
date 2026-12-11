"""Corrimiento longitudinal relativo cinta–poste en los 22 apoyos, leído de RISA V19_Roz (7 posiciones), para elegir el agujero
del bulón deslizante (CIRSOC 301-2018 J.3.2 y t.J.3.3: M20 -> corto 22x26, largo 22x50).
Corrimiento = dX del nudo de la cinta (extremo J liberado del poste) - (dX del pie del poste - rz del pie * h).
h = largo del poste en RISA (292,7; S-U18). La flexión propia del poste bajo el rozamiento no se suma (despreciable, se declara).
Desplazamientos medidos desde el estado sin carga. Servicio: LC 94-96. Todos: LC de RISA (los 8-132 van ×ν).
Uso: python deslizamiento_colisa.py -> deslizamiento_colisa.json"""
import lzma, glob, csv, os, sys, tempfile, json
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / '_cargas-v19'))
from v19_parse import parse
res = {}
for f in sorted(glob.glob(str(H.parents[2] / 'datos-risa' / 'V19_Roz' / '*.xz'))):
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as t:
        t.write(lzma.open(f).read()); tmp = t.name
    N, M = {}, {}
    for i, l in enumerate(open(tmp, errors='replace')):
        if i > 3000: break
        p = next(csv.reader([l], quotechar="'"))
        if len(p) == 7:
            try: N[p[1]] = tuple(float(x) for x in p[2:5])
            except ValueError: pass
        if len(p) >= 7 and p[6] == '1_Union Cinta Puente' and p[1].startswith('M'):
            M[p[1]] = (p[2], p[3])
    D = parse(tmp)['D']; os.unlink(tmp)
    pos = os.path.basename(f).split('Integrado_')[1].replace('_35.txt.xz', '')
    out = {}
    for m, (a, b) in M.items():
        top, bot = (a, b) if N[a][1] > N[b][1] else (b, a)
        h = N[top][1] - N[bot][1]
        sl = {lc: D[(lc, top)][0] - (D[(lc, bot)][0] - D[(lc, bot)][5]*h) for (lc, n) in D if n == top and (lc, bot) in D}
        sv = [sl[l] for l in (94, 95, 96) if l in sl]
        out[m] = dict(x=N[top][0], h=h, serv=[min(sv), max(sv)], todos=[min(sl.values()), max(sl.values())])
    res[pos] = out
json.dump(res, open(H / 'deslizamiento_colisa.json', 'w'), indent=1)
for m in sorted(res['CENTRADO'], key=lambda m: res['CENTRADO'][m]['x']):
    se = [v for p in res for v in res[p][m]['serv']]; to = [v for p in res for v in res[p][m]['todos']]
    print(f"{m:5s} x={res['CENTRADO'][m]['x']:8.0f}  servicio {min(se):6.2f} a {max(se):5.2f}  todos (×ν) {min(to):6.2f} a {max(to):5.2f} mm")
