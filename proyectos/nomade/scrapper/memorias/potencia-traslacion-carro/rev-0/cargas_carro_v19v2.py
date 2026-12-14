"""Fuerzas en los 4 vínculos de rueda del carro (M508–M511, barra redonda de 40 entre testera y riel) en las 7 corridas RISA V19_V2 y las 7 V19_Roz (V19_V2 + BLC 41, rozamiento cinta–puente), contrapeso 35 kN.
Bloque 10 del reporte (esfuerzos en extremos I y J, ejes locales). Salida: cargas_carro_v19v2.json {pos: {barra: {lc: {I: [...6], J: [...6]}}}}
y coordenadas de sus nudos (bloques 1 y 3) para saber qué eje local es vertical."""
import lzma, csv, glob, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../datos-risa')
FUENTES = [(f, '') for f in sorted(glob.glob(f'{R}/V19_V2/Scrapper_V19_Integrado_*_35.txt.xz')) if '_Roz_' not in f] + [(f, '_Roz') for f in sorted(glob.glob(f'{R}/V19_Roz/Scrapper_V19_Integrado_*_35.txt.xz'))]
BAR = ('M508', 'M509', 'M510', 'M511')
out = {}
for f, suf in FUENTES:
    pos = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('_35.txt.xz')] + suf
    coord, mem, E = {}, {}, {}
    lc = m = None
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for r in csv.reader(h, quotechar="'"):
            n = len(r)
            if n == 7 and r[1].startswith('N'):
                try: coord[r[1]] = tuple(map(float, r[2:5]))
                except ValueError: pass
            elif n == 11 and r[1] in BAR and r[1] not in mem:
                mem[r[1]] = r[2:]
            elif n == 10 and r[3] in ('I', 'J'):
                if r[1] != '': lc = int(r[1]); m = r[2]
                if m in BAR and (lc <= 68 or 94 <= lc <= 132):   # 94–96 servicio; 97–132 casos II con rozamiento cinta–puente invertido (solo en la corrida _Roz)
                    E.setdefault(m, {}).setdefault(str(lc), {}).setdefault(r[3], list(map(float, r[4:10])))
    out[pos] = dict(mem=mem, E=E, coord={k: coord.get(k) for v in mem.values() for k in v if isinstance(k, str) and k.startswith('N')})
    print(pos, {b: mem.get(b, '?')[:3] for b in BAR})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cargas_carro_v19v2.json'), 'w'))
