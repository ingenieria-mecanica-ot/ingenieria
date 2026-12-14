r"""Reacciones verticales por rueda de la testera del puente, de las 7 corridas RISA V19_V2 (contrapeso 35 kN, Drive RISA\Reportes\V19_V2; DERECHA-CENTRO solo existe en V19_V2_Roz) (bloque 7: reacciones de nudos).
Salida: reacciones_v19.json  {pos: {nudo: {lc: Fy[kN]}}} y coordenadas de los nudos de apoyo.
Columna de la reacción vertical: Y global (README de datos-risa/V19, S-033). Nudos de apoyo: bloque 2."""
import lzma, csv, glob, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../datos-risa/V19_V2')
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt.xz')):
    pos = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    coord, apoyos, R = {}, [], {}
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for r in csv.reader(h, quotechar="'"):
            n = len(r)
            if n == 7 and r[1].startswith('N') and r[2] != '':
                try: coord[r[1]] = tuple(map(float, r[2:5]))
                except ValueError: pass
            elif n == 8 and 'Reaction' in r[2:5]:
                apoyos.append(r[1])
            elif n == 9 and r[2] in apoyos:
                R.setdefault(r[2], {}).setdefault(int(r[1]), float(r[4]))   # Fy; solo la primera aparición (bloque 7)
    out[pos] = dict(coord={a: coord[a] for a in apoyos}, R=R)
    print(pos, apoyos, {a: coord[a] for a in apoyos}, {a: round(max(R[a].values()), 1) for a in apoyos})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reacciones_v19.json'), 'w'), indent=0)
