"""Tablas de RESULTADOS.md a partir de los tres comparar.py. Uso: python informe.py cmp_a.json cmp_b.json cmp_c.json > tablas.md"""
import json, sys
A, B, C = (json.load(open(f)) for f in sys.argv[1:4]); f2 = lambda v: f'{v:.2f}'.replace('.', ',')
NOM = {'G8': 'chapa de la diagonal', 'G5': 'chapa de la cruz horizontal', 'G3': 'chapa de la cruz vertical', 'G4': 'chapa de la cruz vertical'}
PIE = {'G8': ('el larguero', 'la columna'), 'G5': ('el larguero', 'la transversal'), 'G3': ('la transversal', 'la columna'), 'G4': ('la transversal', 'la columna')}
FIJ = {'TI.pared': 'Pared del larguero bajo la transversal', 'COL.pared': 'Pared del larguero bajo la columna', 'TI.filete': 'Cordón de la transversal con el larguero', 'COL.filete': 'Cordón de la columna con el larguero',
       'cordon_sup_G8': 'Pared del larguero bajo la chapa de la diagonal', 'cordon_lat_G5': 'Pared lateral del larguero bajo la chapa de la cruz horizontal', 'TI_lat_G5': 'Pared de la transversal bajo la chapa de la cruz horizontal',
       'TI_sup_G3': 'Pared de la transversal bajo la chapa de la cruz vertical', 'col_G8': 'Pared de la columna bajo la chapa de la diagonal', 'col_G3': 'Pared de la columna bajo la chapa de la cruz vertical'}


def nombre(k):
    if k in FIJ: return FIJ[k]
    g, q = k.split('.')[:2]; q = q.replace('~grupo', '')
    if q == 'whitmore': return f'{NOM[g].capitalize()}: sección en la punta de la barra'
    t, d = q.split('_'); d = 'su barra' if d == 'tubo' else PIE[g][d == 'col']
    return {'filete': 'Cordones', 'base': 'Metal base (chapa o pared, la menor) junto a los cordones', 'borde': 'Borde de la chapa'}[t] + f', {NOM[g]} con {d}'


peor = [0, '']; dif = []
for m in ('sin M', 'con M'):
    print(f"\n### Resistencia, {'diagonales y cruces sin momento (criterio de la memoria, D-107)' if m == 'sin M' else 'con los momentos de RISA en diagonales y cruces (control D-134)'}\n\n| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |\n|---|---|---|---|")
    M, F = C[m]['memoria'], C[m]['fea']; K = [k for k in M if '~' not in k]
    for k in sorted(K, key=lambda k: -M[k][0]):
        g = k + '~grupo'; a = F[g][0] if g in F else F[k][0]
        if max(M[k][0], F[k][0]) >= .1: print(f"| {nombre(k)} | {f2(M[k][0])} | {f2(a)} | {f2(F[k][0]) if g in F else '—'} |")
        if max(M[k][0], a) > .2 and abs(a - M[k][0]) > .1 * M[k][0]: dif.append((m, nombre(k), M[k][0], a))
    for k in F:
        if F[k][0] > .2: peor = max(peor, [abs(C[m]['fea'][k][0] / B[m]['fea'][k][0] - 1), f'{m} {k}'])
print('\n### Fatiga (AISC 360-22, Apéndice 3)\n\n| Lectura | Categoría | Sin momentos | Con momentos |\n|---|---|---|---|')
Fs, Fc = C['sin M']['fatiga'], C['con M']['fatiga']
for k in sorted(Fs, key=lambda k: -Fc[k][0]):
    for m in ('sin M', 'con M'):
        if C[m]['fatiga'][k][0] > .2: peor = max(peor, [abs(C[m]['fatiga'][k][0] / B[m]['fatiga'][k][0] - 1), f'fatiga {m} {k}'])
    if max(Fs[k][0], Fc[k][0]) >= .15:
        p, c = k.split('|'); g, *r = p.split('.'); r = '.'.join(r); d = 'su barra' if r.startswith('barra') else PIE[g][r.startswith('col')]
        t = 'Corte A, punta de la barra' if r == 'A' else f"garganta del cordón con {d}" + (', por grupo' if 'grupo' in r else ', cordón por separado') if 'garganta' in r else f"corte B junto al cordón con {d}" + (', con la flexión de la chapa' if 'flexion' in r else ', promedio en el espesor')
        print(f"| {NOM[g].capitalize()}: {t} | {c.replace('C2', 'C″')} | {f2(Fs[k][0])} | {f2(Fc[k][0])} |")
print('\nMayor uso leído:', *(f"{m}: {max((v[0], k) for k, v in C[m]['fea'].items())}" for m in ('sin M', 'con M')), '| fatiga', *(f"{m}: {max((v[0], k) for k, v in C[m]['fatiga'].items())}" for m in ('sin M', 'con M')))
print('Cambio máximo entre malla media y fina, usos > 0,2:', f'{100 * peor[0]:.1f} %', peor[1])
print('Difieren más de 10 % por grupo:', [(m, n, round(a, 2), round(b, 2)) for m, n, a, b in dif])
