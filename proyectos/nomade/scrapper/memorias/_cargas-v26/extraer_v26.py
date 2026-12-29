"""Cargas del puente integrado RISA V26 (Tensores y Pistón, 7 posiciones del carro cada una).
Lee los .txt de RISA tal como salen (Drive 10.03-Scrapper/RISA/V26_Tensores y V26_Piston) y deja, con el mismo formato que las tablas de V19:
- carro.json   {corrida: {mem, coord, E: {M508..M511: {lc: {I: [V, H_long, H_trans, ...], J: [...]}}}}}
  Los rígidos de rueda se reconocen por geometría (Y 2336 -> 2200, Z ±750) y se guardan con el nombre de V19:
  M508 = X−1250 Z+750 · M509 = X−1250 Z−750 · M510 = X+1250 Z−750 · M511 = X+1250 Z+750.
- puente.json  {corrida: {coord, R: {nudo: {lc: [X, Y, Z]}}}}   reacciones de los 4 apoyos
- heb.json     {corrida: {barra: {xyzI, xyzJ, F: {lc: [[N, Vy, Vz, T, My, Mz] x5]}}}}  set 1_Larguero HEB120
Uso: python3 extraer_v26.py <carpeta que contiene V26_Tensores y V26_Piston>"""
import csv, glob, json, lzma, os, re, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))

def leer(f):
    pos, var = re.split(r' - V\d+ ', os.path.basename(f).removesuffix('.txt.xz'))
    coord, mem, apo, R, E, heb, F = {}, {}, [], {}, {}, {}, {}
    lc = m = wh = None
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for r in csv.reader(h, quotechar="'"):
            n = len(r)
            if n == 7 and r[1].startswith('N'):
                try: coord.setdefault(r[1], [float(x) for x in r[2:5]])
                except ValueError: pass
            elif n == 8 and 'Reaction' in r: apo.append(r[1])
            elif n == 11 and r[1].startswith('M') and r[1] not in mem: mem[r[1]] = (r[2], r[3], r[6])
            elif n == 9 and r[2] in apo:
                R.setdefault(r[2], {}).setdefault(r[1], [float(x) for x in r[3:6]])   # 1.a aparición = reacciones
            elif n == 10:
                if r[1] != '': lc, m = r[1], r[2]
                if wh is None:   # primera tabla de esfuerzos: ya están los nudos y las barras
                    wh = {}
                    for b, (i, j, s) in mem.items():
                        if s.startswith('RIGID') and i in coord and j in coord:
                            p, q = coord[i], coord[j]
                            if abs(p[1] - 2336) < .5 and abs(q[1] - 2200) < .1 and p[0] == q[0] and p[2] == q[2] and abs(abs(p[2]) - 750) < .1: wh[b] = p
                    xm = sum(p[0] for p in wh.values()) / 4
                    assert len(wh) == 4, (f, wh)
                    wh = {b: {(-1, 1): 'M508', (-1, -1): 'M509', (1, -1): 'M510', (1, 1): 'M511'}[(1 if p[0] > xm else -1, 1 if p[2] > 0 else -1)] for b, p in wh.items()}
                    heb = {b for b, v in mem.items() if v[2] == '1_Larguero HEB120'}
                if r[3] in 'IJ' and m in wh: E.setdefault(wh[m], {}).setdefault(lc, {}).setdefault(r[3], [float(x) for x in r[4:10]])
                elif m in heb and r[3] in '12345' and 'NC' not in r:
                    F.setdefault(m, {}).setdefault(lc, {}).setdefault(r[3], [float(x) for x in r[4:10]])
    k = f'{pos} · {var}'
    inv = {v: b for b, v in wh.items()}
    return (k, dict(mem={w: [b, *mem[b][:2]] for w, b in inv.items()}, coord={w: coord[mem[b][1]] for w, b in inv.items()}, E=E),
            dict(coord={a: coord[a] for a in apo}, R=R),
            {b: dict(xyzI=coord[mem[b][0]], xyzJ=coord[mem[b][1]], F={l: [v[x] for x in '12345'] for l, v in F[b].items()}) for b in F})

if __name__ == '__main__':
    fs = sorted(glob.glob(os.path.join(sys.argv[1], 'V26_[TP]*', '*.txt.xz')))
    assert len(fs) == 14, len(fs)
    with Pool(7) as p: res = p.map(leer, fs, chunksize=1)
    for i, nom in ((1, 'carro'), (2, 'puente')): json.dump({r[0]: r[i] for r in res}, open(f'{H}/{nom}.json', 'w'), ensure_ascii=False)
    json.dump({r[0]: r[3] for r in res}, lzma.open(f'{H}/heb.json.xz', 'wt'), ensure_ascii=False)
    for r in res: print(r[0], len(r[1]['E']['M508']), len(r[2]['R']), len(r[3]))
