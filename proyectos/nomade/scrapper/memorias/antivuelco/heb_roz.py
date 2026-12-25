"""Esfuerzos del riel HEB 120 (set '1_Larguero HEB120') en las 14 corridas V19, LC 8-93, 5 estaciones por barra.
Bloque 3: barra, nudo I, nudo J, set. Bloque 8 (10 col., estación 1-5): N, Vy, Vz, T, My, Mz [kN, kN·m]; RISA: N>0 compresión,
Mz eje fuerte, My eje débil. Se toma la primera aparición de cada (LC, barra, estación): el bloque 13 repite el formato con 'NC'.
Salida: heb_roz.json {pos: {barra: {xyzI, xyzJ, F: {lc: [[N,Vy,Vz,T,My,Mz] x5]}}}}"""
import lzma, csv, glob, json, os
H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, '../../datos-risa/V19_Roz')
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt.xz')):
    pos = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    coord, mem, F = {}, {}, {}
    lc = m = None
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for r in csv.reader(h, quotechar="'"):
            n = len(r)
            if n == 7 and r[1].startswith('N'):
                try: coord[r[1]] = [float(x) for x in r[2:5]]
                except ValueError: pass
            elif n == 11 and r[1].startswith('M') and r[6] == '1_Larguero HEB120':
                mem[r[1]] = (r[2], r[3])
            elif n == 10 and r[3] in ('1', '2', '3', '4', '5'):
                if r[1] != '': lc = int(r[1]); m = r[2]
                if m in mem and (lc <= 93 or 97 <= lc <= 132):
                    s = F.setdefault(m, {}).setdefault(str(lc), {})
                    if r[3] not in s and 'NC' not in r: s[r[3]] = [float(x) for x in r[4:10]]
    out[pos] = {b: dict(xyzI=coord[i], xyzJ=coord[j], F={lc: [v[k] for k in '12345'] for lc, v in F[b].items()}) for b, (i, j) in mem.items()}
    print(pos, len(mem), flush=True)
json.dump(out, open(os.path.join(H, 'heb_roz.json'), 'w'))
