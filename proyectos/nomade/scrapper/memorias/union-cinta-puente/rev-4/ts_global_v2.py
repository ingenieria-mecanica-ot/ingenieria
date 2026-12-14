"""Esfuerzos globales de la transversal 80×80×6,35 (TS) bajo cada poste de la unión cinta–puente.

Fuente: reportes RISA V19_V2 (7 corridas, contrapeso 35 kN; datos-risa/V19_V2, .xz), tal como salen (D-46, normas §6.8). El pie de cada poste cae a 195 mm
del extremo de su transversal (nudo intermedio, físico de RISA): ninguna de las 5 estaciones del bloque 8/12
cae ahí. Por eso se usa el bloque 9 (máximos y mínimos de cada esfuerzo a lo largo de la barra, con su
posición; RISA muestrea cada L/8 = 187,5 mm): es una cota superior de lo que hay bajo el poste, sin reconstruir nada.
Columnas del bloque 9: índice, LC, barra, max|min, y para N, Vy, Vz, T, My, Mz: valor [kN, kN·m] y posición [mm].
RISA deja vacíos LC y barra en la fila "min": se completan con la fila anterior (README de V19).
Signo RISA: compresión positiva. Tensión de esquina (tracción +): -N/A ± |My|/S ± |Mz|/S (cota: máximos de
cada componente, aunque estén en distintas posiciones). Torsión: Bredt, τ = T / (2·Am·t).
Uso: python ts_global_v2.py  -> ts_global_v2.json; con DATOS=V19_Roz -> ts_global_v2_roz.json (Rev. 4: copia de rev-3/ts_global.py, solo cambia la fuente)
"""
import csv, glob, json, lzma, os
SET = os.environ.get('DATOS', 'V19_V2')          # V19_Roz: con el rozamiento cinta–puente (BLC 41, LC 97–132), 10/12
SUF = '' if SET == 'V19_V2' else '_roz'
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'datos-risa', SET))
rd = lambda l: next(csv.reader([l], quotechar="'"))
A, S = 1870.71, 1.704e6 / 40            # RISA, bloque 3: 80X80X6.35 (A [mm²], I [mm⁴] / c)
t = 6.35; Am = (80 - t) ** 2            # Bredt: área encerrada por la línea media (esquinas vivas: cota)
GRUPOS = {'I': range(8, 18), 'I-III': list(range(8, 69)) + (list(range(97, 133)) if SUF else [])}   # LC 97–132: caso II con −1,33·BLC 41
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*_35.txt.xz')):
    run = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-7]
    mem, nod = {}, {}
    with lzma.open(f, 'rt', errors='replace') as h:
        for l in h:
            c = l.count(',')
            if c == 10 and ",'M" in l:
                r = rd(l); mem[r[1]] = (r[2], r[3], r[6])
            elif c == 6 and ",'N" in l:
                r = rd(l)
                try: nod[r[1]] = tuple(map(float, r[2:5]))
                except ValueError: pass
    posts = [m for m, v in mem.items() if v[2] == '1_Union Cinta Puente']
    host = {}                                  # poste -> barra horizontal que pasa por su pie
    for p in posts:
        P = nod[mem[p][0]]
        for m, (i, j, g) in mem.items():
            if m == p or g == '1_Union Cinta Puente': continue
            a, b = nod[i], nod[j]
            L = sum((b[k] - a[k]) ** 2 for k in range(3)) ** .5
            s = sum((P[k] - a[k]) * (b[k] - a[k]) for k in range(3)) / L
            d = sum((a[k] + s * (b[k] - a[k]) / L - P[k]) ** 2 for k in range(3)) ** .5
            if 1e-3 < s < L - 1e-3 and d < 1: host[p] = (m, g, round(s, 1), round(L, 1))
    assert len(host) == len(posts) == 22, (run, len(host))
    want = {v[0] for v in host.values()}
    ext = {}
    lc = m = None
    with lzma.open(f, 'rt', errors='replace') as h:
        for l in h:
            if l.count(',') == 15:
                r = rd(l)
                if r[3] not in ('max', 'min'): continue
                if r[1]: lc, m = int(r[1]), r[2]
                if m in want: ext[(lc, m, r[3])] = [float(x) for x in r[4:16:2]]
    for p, (m, g, s, L) in host.items():
        for gr, rg in GRUPOS.items():
            smax, smin, tau = -1e9, 1e9, 0.0
            for k in rg:
                mx, mn = ext[(k, m, 'max')], ext[(k, m, 'min')]
                My = max(abs(mx[4]), abs(mn[4])) * 1e6; Mz = max(abs(mx[5]), abs(mn[5])) * 1e6
                T = max(abs(mx[3]), abs(mn[3])) * 1e6
                smax = max(smax, -mn[0] * 1e3 / A + (My + Mz) / S)
                smin = min(smin, -mx[0] * 1e3 / A - (My + Mz) / S)
                tau = max(tau, T / (2 * Am * t))
            o = out.setdefault(f'{p}|{gr}', dict(barra=m, grupo=g, x_pie=s, L=L, smax=-1e9, smin=1e9, tau=0, run_smax='', run_smin='', run_tau=''))
            if smax > o['smax']: o['smax'], o['run_smax'] = round(smax, 2), run
            if smin < o['smin']: o['smin'], o['run_smin'] = round(smin, 2), run
            if tau > o['tau']: o['tau'], o['run_tau'] = round(tau, 2), run
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'ts_global_v2{SUF}.json'), 'w'), indent=1)
for gr in GRUPOS:
    print(f'--- grupo {gr} (MPa, cargas ×ν de RISA)')
    for k, o in out.items():
        if k.endswith('|' + gr):
            print(k.split('|')[0], o['barra'], o['grupo'][2:], 'x', o['x_pie'], 'σ+ %.1f σ- %.1f τ %.1f' % (o['smax'], o['smin'], o['tau']), o['run_smin'])
