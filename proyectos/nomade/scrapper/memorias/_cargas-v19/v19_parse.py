"""Extrae de cada exportación .txt de RISA V19 (Drive › 03 - Datos RISA):
reacciones, desplazamientos de nudos, fuerzas de extremo de barra (I/J, ejes locales) y chequeo AISC (UC).
Salida: v19/<posición>.pkl  {'R':{(lc,nodo):6}, 'D':{(lc,nodo):6}, 'E':{(lc,barra,'I'|'J'):6}, 'UC':{(lc,barra):(uc,ucv,ecuación)}}
Unidades RISA del modelo: kN, kN·m, mm (ver encabezado del modelo)."""
import csv, os, pickle, sys

def parse(path):
    R, D, E, UC = {}, {}, {}, {}
    rd = lambda l: next(csv.reader([l], quotechar="'"))
    lc = m = None
    seen_nodes_block = 0
    with open(path, errors='replace') as f:
        for i, l in enumerate(f):
            p = l.rstrip('\n').split(',')
            n = len(p)
            if n == 9 and i > 1400:
                r = rd(l)
                if r[1].isdigit() and r[2] and not r[2].startswith(('Totals', 'COG')):
                    try:
                        v = tuple(float(x) if x else 0.0 for x in r[3:9])
                    except ValueError:
                        continue
                    # reacciones primero; el índice corrido vuelve a 1 al empezar desplazamientos
                    if r[0] == '1' and R:
                        seen_nodes_block = 1
                    (D if seen_nodes_block else R)[(int(r[1]), r[2])] = v
            elif n == 10 and p[3] in ('I', 'J'):
                r = rd(l)
                if r[1] != '':
                    lc, m = int(r[1]), r[2]
                E[(lc, m, r[3])] = tuple(map(float, r[4:10]))
            elif n == 15:
                r = rd(l)
                if r[1].isdigit():
                    try:
                        UC[(int(r[1]), r[2])] = (float(r[4]), float(r[6]), r[14])
                    except ValueError:
                        pass
    return dict(R=R, D=D, E=E, UC=UC)

if __name__ == '__main__':
    src = sys.argv[1]
    key = os.path.basename(src).replace('Scrapper_V19_Integrado_', '').replace('.txt', '')
    os.makedirs('/home/claude/risa/v19', exist_ok=True)
    d = parse(src)
    pickle.dump(d, open(f'/home/claude/risa/v19/{key}.pkl', 'wb'))
    print(key, {k: len(v) for k, v in d.items()})
