"""Cargas V19_Roz para las garras antivuelco (HILOS §8).
- Reacciones de los 4 apoyos del puente (bloque 7, primeras filas de cada nudo: Fx, Fy, Fz, Mx, My, Mz; globales, kN; Y vertical) en LC 8-96.
- Esfuerzos en extremos I y J de los 4 vínculos de rueda del carro M508-M511 (bloque 10, ejes locales) en LC 8-96.
Salida: cargas_antivuelco_roz.json {pos: {apoyos: {nudo: [x,y,z]}, R: {nudo: {lc: [6]}}, carro: {barra: {xz, lc: {I,J}}}}}"""
import lzma, csv, glob, json, os
H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, '../../datos-risa/V19_Roz')
BAR = ('M508', 'M509', 'M510', 'M511')
out = {}
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt.xz')):
    pos = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    coord, apo, mem, R, E = {}, [], {}, {}, {}
    lc = m = None
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for r in csv.reader(h, quotechar="'"):
            n = len(r)
            if n == 7 and r[1].startswith('N'):
                try: coord[r[1]] = [float(x) for x in r[2:5]]
                except ValueError: pass
            elif n == 8 and 'Reaction' in r[2:8]:
                apo.append(r[1])
            elif n == 11 and r[1] in BAR and r[1] not in mem:
                mem[r[1]] = r[2:4]
            elif n == 9 and r[2] in apo:
                R.setdefault(r[2], {}).setdefault(r[1], [float(x) for x in r[3:9]])  # 1.er bloque de 9 col = reacciones; el 2.º son desplazamientos
            elif n == 10 and r[3] in ('I', 'J'):
                if r[1] != '': lc = int(r[1]); m = r[2]
                if m in BAR:
                    E.setdefault(m, {}).setdefault(str(lc), {}).setdefault(r[3], [float(x) for x in r[4:10]])
    out[pos] = dict(apoyos={a: coord[a] for a in apo}, R=R,
                    carro={b: dict(nudos=mem[b], xyz=[coord[k] for k in mem[b]], E=E[b]) for b in BAR})
    print(pos, apo, len(R.get(apo[0], {})), {b: len(E[b]) for b in BAR}, flush=True)
json.dump(out, open(os.path.join(H, 'cargas_antivuelco_roz.json'), 'w'))
