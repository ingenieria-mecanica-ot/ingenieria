"""Extremos de barra y reacciones de rueda del carro solo, de los reportes de RISA. Pistones: V18 Articulada; tensores: V16, su corrida propia (D-156).
Uso: python3 exportar_v18.py <Redler_V18 Articulada - Piston.txt> <Redler_V16 - Tensores.txt>. Mismo formato que datos-v15; kN y kN·m."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / 'datos-v15'))
import comparar_v15 as c
for v, ruta in zip(('Piston', 'Tensores'), sys.argv[1:3]):
    r = c.leer(ruta); n = r['combos']; E = r['extremos nodo']
    ruedas = {k[1] for k in r['reac']}; assert ruedas == {'N1', 'N2', 'N73', 'N74'}, ruedas
    c.guardar(str(H / f'reacciones-{v}.csv'), ['rueda', 'comb', 'X', 'Y', 'Z'], [[w, n[l], *x] for (l, w), x in r['reac'].items()])
    c.guardar(str(H / f'extremos-{v}.csv'), ['barra', 'extremo', 'nudo', 'comb', *c.COMP], [[m, e, E[m][e == 'J'], n[l], *x] for (l, m, e), x in r['ext'].items() if m in c.EXTREMOS])
