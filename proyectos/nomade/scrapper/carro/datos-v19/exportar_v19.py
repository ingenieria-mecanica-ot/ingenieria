"""Extremos de barra y reacciones de rueda del carro solo, de los reportes de RISA. pistones: V19 Articulada.
Uso: python3 exportar_v19.py <Redler_V19 Articulada - Piston.txt>. Mismo formato que datos-v15; kN y kN·m."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / 'datos-v15'))
import comparar_v15 as c
for v, ruta in zip(('Piston',), sys.argv[1:2]):
    r = c.leer(ruta); n = r['combos']; E = r['extremos nodo']
    ruedas = {k[1] for k in r['reac']}; assert ruedas == {'N1', 'N2', 'N73', 'N74'}, ruedas
    c.guardar(str(H / f'reacciones-{v}.csv'), ['rueda', 'comb', 'X', 'Y', 'Z'], [[w, n[l], *x] for (l, w), x in r['reac'].items()])
    c.guardar(str(H / f'extremos-{v}.csv'), ['barra', 'extremo', 'nudo', 'comb', *c.COMP], [[m, e, E[m][e == 'J'], n[l], *x] for (l, m, e), x in r['ext'].items() if m in c.EXTREMOS])
