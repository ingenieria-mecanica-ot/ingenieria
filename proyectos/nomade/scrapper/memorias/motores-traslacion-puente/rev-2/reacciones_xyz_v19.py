"""Reacciones de los 4 apoyos de la testera (nudos N1, N2, N392, N393) en las 7 corridas RISA V19_V2 (contrapeso 35 kN; DERECHA-CENTRO de V19_V2_Roz), las tres componentes globales.
Bloque 7 del reporte (reacciones por combinación), primera aparición. Columnas X, Y, Z [kN] (README de datos-risa/V19, S-033).
Y = vertical (carga de rueda); Z = dirección de traslación del puente (los nudos de cada testera están en z = +1900 y −1100).
Salida: reacciones_xyz_v19.json {pos: {lc: {nudo: [X, Y, Z]}}}"""
import lzma, csv, glob, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../datos-risa/V19_V2')
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt.xz')):
    pos = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    apoyos, R = [], {}
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for r in csv.reader(h, quotechar="'"):
            if len(r) == 8 and 'Reaction' in r[2:5]:
                apoyos.append(r[1])
            elif len(r) == 9 and r[2] in apoyos:
                R.setdefault(r[1], {}).setdefault(r[2], list(map(float, r[3:6])))
    assert sorted(apoyos) == ['N1', 'N2', 'N392', 'N393'], apoyos
    out[pos] = R
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reacciones_xyz_v19.json'), 'w'))
print(len(out), 'corridas')
