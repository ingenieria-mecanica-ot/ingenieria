"""Tabla de cordones por nudo para los planos, desde los modelos de IDEA (geometria del CAD, regla D-146) y los solapes barra-chapa de las memorias.
Uso: python tabla_cordones.py <cord.json> > CORDONES-PUENTE.md    (cord.json sale de volcar.py en la PC)"""
import json, sys
R = json.load(open(sys.argv[1], encoding='utf-8')); f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
NUDO = {  # modelo: (nudo, {chapa: nombre}, {barra: nombre}, {barra: solape con su chapa, mm})
    'Nudo 1': ('NS-2, inferior intermedio, sobre el larguero', {'GUSS1': 'Chapa de la diagonal', 'GUSS2': 'Chapa de la diagonal', 'GUSS3': 'Chapa de la cruz horizontal', 'GUSS4': 'Chapa de la cruz horizontal', 'GUSS5': 'Chapa de la cruz vertical'}, {'DIzq': 'Diagonal', 'DDer': 'Diagonal', 'DBDer': 'Cruz horizontal', 'DBIzq': 'Cruz horizontal', 'DV': 'Cruz vertical'}, {'DIzq': 79.7, 'DDer': 79.7, 'DBDer': 53.6, 'DBIzq': 53.6, 'DV': 57.9}),
    'Nudo 2': ('NS-1, superior intermedio, sobre el riel HEB 120', {'GUSS1': 'Chapa de la cruz horizontal', 'GUSS2': 'Chapa de la cruz horizontal', 'GUSS3': 'Chapa de la diagonal', 'GUSS4': 'Chapa de la diagonal', 'GUSS5': 'Chapa de la cruz vertical'}, {'DT1': 'Cruz horizontal', 'DT2': 'Cruz horizontal', 'DD': 'Diagonal', 'DI': 'Diagonal', 'DV': 'Cruz vertical'}, {'DT1': 53.6, 'DT2': 53.6, 'DD': 79.7, 'DI': 79.7, 'DV': 57.9}),
    'UP I': ('NS-10 inferior, junto a la unión central', {'GUSS1': 'Chapa de la diagonal', 'GUSS2': 'Chapa de la diagonal', 'GUSS3': 'Chapa de la cruz horizontal', 'GUSS4': 'Chapa de la cruz horizontal', 'GUSS5': 'Chapa de la cruz vertical', 'GUSS6': 'Chapa de la cruz vertical'}, {'DPA': 'Diagonal', 'DPB': 'Diagonal', 'DBA': 'Cruz horizontal', 'DBB': 'Cruz horizontal', 'DVA': 'Cruz vertical', 'DVB': 'Cruz vertical'}, {'DPA': 79.6, 'DPB': 79.6, 'DBA': 53.6, 'DBB': 53.6, 'DVA': 63.5, 'DVB': 63.5}),
    'Extremo superior con refuerzo': ('NS-7, superior de cabecera', {'GUSS2': 'Chapa de la cruz horizontal', 'GUSS4': 'Chapa de la diagonal', 'GUSS5': 'Chapa de la cruz vertical', 'RP': 'Chapa del refuerzo'}, {'DT2': 'Cruz horizontal', 'DI': 'Diagonal', 'DV': 'Cruz vertical', 'R': 'Refuerzo'}, {'DT2': 63.5, 'DI': 79.6, 'DV': 79.8, 'R': 98.5})}
PIE = {'Larguero HEB': 'el riel HEB', 'Larguero': 'el larguero', 'LA': 'el larguero', 'LB': 'el larguero', 'Columna': 'la columna', 'CA': 'la columna', 'CB': 'la columna', 'Trasversal': 'la transversal', 'TA': 'la transversal', 'TB': 'la transversal', 'SP1': 'la chapa lateral del riel', 'STIFF1': 'el rigidizador'}
for m, (tit, CH, BA, SOL) in NUDO.items():
    v = R[m + ' - V24.ideaCon']; F = {}
    for w in v['w']:
        a, b = (q[0] for q in w['p']); a, b = (a, b) if b in CH else (b, a); n = f'{CH.get(b, "Chapa lateral del riel" if b == "SP1" else "Rigidizador del riel" if b == "STIFF1" else b)} con {PIE.get(a, a)}'
        F.setdefault((n, f(w['g'] * 2 ** .5), 'dos lados' if w['tipo'].startswith('Double') else 'un lado', round(w['L'])), [0, w])[0] += 1
    print(f'\n### {tit}\n| Cordón | Cateto (mm) | Largo de cada cordón (mm) | Lados |\n|---|---|---|---|')
    for (n, c, l, L), _ in F.items(): print(f'| {n} | {c} | {L} | {l} |')
    H = {(BA[c[1][0]], c[3], SOL[c[1][0]]) for c in v['cut'] if c[1] and c[1][0] in BA}
    for n, c, s in sorted(H): print(f'| {n} con su chapa | {f(c)} | {s:.0f} | cuatro cordones, dos por cara |')
    for n, c, p in sorted({(PIE.get(c[1][0], c[1][0]), c[3], PIE.get(c[2], c[2])) for c in v['cut'] if c[1] and c[1][0] not in BA and c[2] in PIE and c[1][0] in PIE}): print(f'| {n[3:].capitalize()} contra {p} | {f(c)} | contorno | todo alrededor |')
