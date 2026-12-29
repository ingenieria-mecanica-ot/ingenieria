"""Tabla de cordones por nudo para los planos, desde los modelos de IDEA (geometría del CAD, regla D-146) y los solapes barra-chapa de las memorias.
Uso: python tabla_cordones.py <cord.json>    (cord.json sale de volcar.py en la PC)"""
import json, sys
R = json.load(open(sys.argv[1], encoding='utf-8')); f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
d, h, v = 'la diagonal', 'la cruz horizontal', 'la cruz vertical'
# modelo: (nudo, {chapa: barra que recibe}, {barra: (nombre, solape con su chapa en mm)})
NUDO = {
    'Nudo 2': ('NS-1, superior intermedio', dict(GUSS1=h, GUSS2=h, GUSS3=d, GUSS4=d, GUSS5=v), dict(DT1=(h, 53.6), DT2=(h, 53.6), DD=(d, 79.7), DI=(d, 79.7), DV=(v, 57.9))),
    'Nudo 1': ('NS-2, inferior intermedio', dict(GUSS1=d, GUSS2=d, GUSS3=h, GUSS4=h, GUSS5=v), dict(DIzq=(d, 79.7), DDer=(d, 79.7), DBDer=(h, 53.6), DBIzq=(h, 53.6), DV=(v, 57.9))),
    'Extremo superior con refuerzo': ('NS-7a, superior de cabecera con refuerzo', dict(GUSS2=h, GUSS4=d, GUSS5=v, RP='el refuerzo'), dict(DT2=(h, 63.5), DI=(d, 79.6), DV=(v, 79.8), R=('el refuerzo', 98.5))),
    'Extremo superior': ('NS-7b, superior de cabecera sin refuerzo', dict(GUSS2=h, GUSS4=d, GUSS5=v), dict(DT2=(h, 63.5), DI=(d, 79.6), DV=(v, 79.8))),
    'BLT + BS': ('NS-8, inferior de cabecera, contra la testera', dict(GUSS1=d, GUSS2='la cruz de piso', GUSS3=v, GUSS4='el saliente'), dict(D=(d, 92.2), DB=('la cruz de piso', 86.0), DV=(v, 82.0), S=('el saliente', 55.5))),
    'Union central superior': ('NS-10 superior, junto a la unión central', dict(GUSS1=d, GUSS2=d, GUSS3=h, GUSS4=h, GUSS5=v, GUSS6=v), dict(DPA=(d, 79.6), DPB=(d, 79.6), DBA=(h, 63.3), DBB=(h, 63.3), DVA=(v, 49.5), DVB=(v, 49.5))),
    'UP I': ('NS-10 inferior, junto a la unión central', dict(GUSS1=d, GUSS2=d, GUSS3=h, GUSS4=h, GUSS5=v, GUSS6=v), dict(DPA=(d, 79.6), DPB=(d, 79.6), DBA=(h, 53.6), DBB=(h, 53.6), DVA=(v, 63.5), DVB=(v, 63.5)))}
RIEL = ('Nudo 2', 'Extremo superior', 'Extremo superior con refuerzo', 'Union central superior')
PZ = {'Larguero HEB': 'el riel HEB 120', 'Larguero': 'el larguero', 'Columna': 'la columna', 'CA': 'la columna', 'CB': 'la columna', 'CT': 'la columna', 'Trasversal': 'la transversal', 'TA': 'la transversal', 'TB': 'la transversal',
      'LATA': 'la chapa lateral del riel', 'LATB': 'la chapa lateral del riel', 'STIFF1': 'el rigidizador del riel', 'RIGA': 'el rigidizador del riel', 'RIGB': 'el rigidizador del riel', 'Testera': 'la testera', 'BLT-G3 abajo': 'el nervio BLT-G3', 'BLT-G3 afuera': 'el nervio BLT-G3',
      **{f'NERVIO{i}': 'el nervio de la placa BS-G' for i in range(1, 5)}}
M = lambda s: s[0].upper() + s[1:]
def tabla(m):
    v = next(x for k, x in R.items() if k.startswith(m + ' - ')); tit, CH, BA = NUDO[m]; F = []
    pz = {**PZ, 'LA': 'el riel HEB 120' if m in RIEL else 'el larguero', 'LB': 'el riel HEB 120' if m in RIEL else 'el larguero', **{g: 'la chapa de ' + n for g, n in CH.items()}}
    pz.update({'SP1': 'la placa roscada BLT de 31.75 mm', 'SP2': 'la placa BLT-G', 'SP3': 'la placa roscada BS de 31.75 mm', 'SP4': 'la placa BS-G'} if m == 'BLT + BS' else {'SP1': 'la chapa lateral del riel'} if m in RIEL[:3] else {})
    fuera = set()
    for w in v['w']:
        a, b = (q[0] for q in w['p'])
        if a not in pz or b not in pz: fuera.add(f'{a}–{b}'); continue
        a, b = (b, a) if b in CH or b[:3] in ('NER', 'BLT') else (a, b); t = 'penetración parcial' if w['tipo'][:3] == 'PJP' else 'filete, los dos lados' if w['tipo'].startswith('Double') else 'filete, un lado'
        F.append((M(pz[a][3:]) + ' con ' + pz[b], f(w['g'] * 2 ** .5) if t[0] == 'f' else f'garganta {f(w["g"])}', f'{int(w["L"] + .5)}', t))
    for c in v['cut']:
        if not c[1]: continue
        n, q = c[1][0], c[2]
        if n in BA and q in CH: F.append((M(BA[n][0][3:]) + ' con su chapa', f(c[3]), f'{int(BA[n][1] + .5)}', 'cuatro filetes, dos por cara'))
        elif q in pz and n in pz: F.append((M(pz[n][3:]) + ' a tope contra ' + pz[q], f(c[3]), 'contorno', 'filete todo alrededor'))
    print(f'\n### {tit}\n| Unión | Cateto (mm) | Largo de cada cordón (mm) | Tipo |\n|---|---|---|---|'); [print('| ' + ' | '.join(x).replace(' de el ', ' del ') + ' |') for x in dict.fromkeys(F)]
    if fuera: print('\nNo incluye las chapas propias de la unión central: ' + ', '.join(sorted(fuera)) + '.')
print("""# Cordones del puente, por nudo

**A VERIFICAR.** Cateto igual al espesor de la pieza más delgada (D-146). Donde las dos piezas pasan 6.5 mm quedan 6 mm, u 8 mm si la memoria lo fija. Los largos salen del CAD.
- Los tubos de 50×50×4.75 llevan 4.75 mm. El resto, 6.35 mm, salvo lo indicado.
- Solape de cada barra con su chapa: el de las memorias de nudos (`datos.json`).
- «Garganta» es la garganta efectiva que usa el cálculo en penetración parcial, no la preparación del borde.""")
for m in NUDO:
    tabla(m)
    if m == 'Extremo superior con refuerzo': print('\nFalta sumar los nervios de la chapa del refuerzo (NS7-G6-N, D-130): no están en el modelo de IDEA.')
print("""
### NS-3 a NS-6 y NS-9, tubos soldados a tope
| Unión | Cateto (mm) | Largo de cada cordón (mm) | Tipo |
|---|---|---|---|
| NS-3: montante 50×50 contra el riel HEB 120 | 4.75 | contorno | filete todo alrededor |
| NS-4: diagonales 80×80 contra la diagonal que pasa | 6.35 | contorno | filete todo alrededor |
| NS-4: montante 50×50 contra las diagonales | 4.75 | contorno | filete todo alrededor |
| NS-5: cruz horizontal 50×50 | 4.75 | contorno | filete todo alrededor |
| NS-6: cruz transversal 50×50 | 4.75 | contorno | filete todo alrededor |
| NS-6: cruz vertical 80×80 | 6.35 | contorno | filete todo alrededor |
| NS-9: transversal contra la chapa lateral del riel | 6.35 | contorno | filete todo alrededor |
| NS-9: barra 50×50 contra el riel HEB 120 | 4.75 | contorno | filete todo alrededor |""")
