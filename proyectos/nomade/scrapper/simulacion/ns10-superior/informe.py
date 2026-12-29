"""Tablas de RESULTADOS.md desde resultados/cmp_{a,b,c}_v26.json. Uso: python informe.py"""
import json
from pathlib import Path
R = Path(__file__).resolve().parent / 'resultados'; a, b, c = (json.load(open(R / f'cmp_{k}_v26.json')) for k in 'abc')
G = {'G9': 'chapa de la diagonal', 'G5': 'chapa de la cruz horizontal', 'G1': 'chapa de la cruz vertical'}
V, W = {'G9': 'el riel', 'G5': 'la chapa lateral del riel', 'G1': 'la transversal'}, {'G9': 'la columna', 'G5': 'la transversal', 'G1': 'la columna'}
E = {'TI.pared': 'Chapa lateral del riel bajo la transversal', 'TI.filete': 'Cordón de la transversal con la chapa lateral', 'COL.filete_perim': 'Cordón de la columna con el riel',
     'alma_G9': 'Alma del riel sobre la chapa de la diagonal', 'alma_COL': 'Alma del riel sobre la columna', 'rala_G5': 'Chapa lateral del riel bajo la chapa de la cruz horizontal, solo la fuerza', 'rala_G5.NM': 'Chapa lateral del riel bajo la chapa de la cruz horizontal, con el momento (D-153)',
     'TI_lat_G5': 'Pared de la transversal bajo la chapa de la cruz horizontal, solo la fuerza', 'TI_lat_G5.NM': 'Pared de la transversal bajo la chapa de la cruz horizontal, con el momento (D-153)', 'col_G9': 'Pared de la columna bajo la chapa de la diagonal, solo la fuerza ¹', 'col_G9.NM': 'Pared de la columna bajo la chapa de la diagonal, con el momento (D-153) ¹',
     'TI_inf_G1': 'Pared de la transversal bajo la chapa de la cruz vertical, solo la fuerza', 'TI_inf_G1.NM': 'Pared de la transversal bajo la chapa de la cruz vertical, con el momento (D-153)', 'col_G1': 'Pared de la columna bajo la chapa de la cruz vertical, solo la fuerza', 'col_G1.NM': 'Pared de la columna bajo la chapa de la cruz vertical, con el momento (D-153)'}
O = {'RALA_riel': 'chapa lateral con el riel', 'RP_alma': 'rigidizador con el alma del riel', 'RP_rala': 'rigidizador con la chapa lateral', 'RP_ala_s': 'rigidizador con el ala superior', 'RP_ala_i': 'rigidizador con el ala inferior'}
f = lambda x: '—' if x is None else f'{x:.2f}'


def nom(k):
    if k in E: return E[k]
    i, r = k.split('.')
    if i in O: return ('Cordón: ' if r == 'filete' else 'Metal base: ') + O[i]
    if r == 'whitmore': return 'Corte A, ' + G[i]
    t, d = r.split('_'); return dict(filete='Cordones', base='Metal base', borde='Borde')[t] + ': ' + G[i] + ' con ' + dict(tubo='su barra', viga=V[i], col=W[i])[d]


def tabla(m):
    M, F = c[m]['memoria'], c[m]['fea']; print(f'\n### {m}\n\n| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |\n|---|---|---|---|'); L = []
    for k in F:
        if '~' in k: continue
        g = F.get(k + '~grupo'); me = None if k.split('.')[0] in O else M[k][0]; L.append((-(g or F[k])[0], f'| {nom(k)} | {f(me)} | {f((g or F[k])[0]) if k.split(".")[0] not in O else "—"} | {f(F[k][0]) if g or k.split(".")[0] in O else "—"} |'))
    print('\n'.join(x for _, x in sorted(L)))


def fat():
    P = {'barra': 'su barra'}; S, X = c['sin M']['fatiga'], c['con M']['fatiga']; print('\n### Fatiga\n\n| Lectura | Categoría | Sin momentos | Con momentos |\n|---|---|---|---|')
    for k in sorted(X, key=lambda k: -max(X[k][0], S.get(k, [0])[0])):
        if max(X[k][0], S.get(k, [0])[0]) < .2: continue
        p, cat = k.split('|'); q = p.split('.'); i = q[0]; e = 'corte A' if q[1] == 'A' else ('garganta del cordón con ' if 'garganta' in q[2] else 'corte B junto al cordón con ') + dict(barra='su barra', viga=V[i], col=W[i])[q[1]]
        e += ', por grupo' if '~' in p else ', por separado' if 'garganta' in p else ', con la flexión de la chapa' if 'flexion' in p else ''
        print(f'| {G[i][0].upper() + G[i][1:]}: {e} | {cat.replace("C2", "C″")} | {f(S.get(k, [None])[0])} | {f(X[k][0])} |')


def conv():
    for m in ('sin M', 'con M'):
        for q in ('fea', 'fatiga'):
            r = max(((abs(c[m][q][k][0] / b[m][q][k][0] - 1), k, a[m][q][k][0], b[m][q][k][0], c[m][q][k][0]) for k in c[m][q] if max(c[m][q][k][0], b[m][q][k][0]) > .2)); print(m, q, 'peor cambio media-fina %.1f %%' % (100 * r[0]), r[1], *[round(x, 3) for x in r[2:]])


if __name__ == '__main__': tabla('sin M'); tabla('con M'); fat(); print(); conv(); print('reaccion', [x['reaccion_vs_RISA'] for x in (a, b, c)])
