"""Resumen de colisiones-solidos.json: por par de sistemas, volumen, y los pares de piezas con intersección real."""
import json, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
PA = 'C:/ingenieria/planta-20261230/'
P = json.load(open(PA + 'colisiones-piezas.json', encoding='utf-8')); R = json.load(open(PA + 'colisiones-solidos.json'))
G = collections.defaultdict(list)
for k, (v, c, f) in R.items():
    i, j = map(int, k.split('-'))
    a, b = sorted((i, j), key=lambda x: P[x]['s'])
    if v is None or v > 1: G[P[a]['s'][:22], P[b]['s'][:22]].append((v, c, a, b, f))
n = lambda i: '/'.join(x[-44:] for x in P[i]['r'].split('/')[1:][-2:]) or P[i]['s']
filtro = sys.argv[1] if len(sys.argv) > 1 else None
for (a, b), L in sorted(G.items()):
    L.sort(key=lambda x: -(x[0] or 0)); print(f'## {a} | {b}: {len(L)} pares, {sum(x[0] or 0 for x in L)/1000:.0f} cm3')
    for v, c, i, j, f in (L if filtro and filtro in a + b else L[:0] if filtro else L[:3]):
        print('  ', round((v or 0) / 1000, 1), 'cm3', [round(c[k + 3] - c[k], 1) for k in range(3)] if c else f, 'en', [round(c[k]) for k in range(3)] if c else '', n(i), '×', n(j))
