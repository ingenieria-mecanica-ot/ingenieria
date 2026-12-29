"""Lectura única de las corridas de RISA (V23 Tensores y Pistón; también V22, V19_V2 y V19_Roz) para las memorias del puente.
Por corrida devuelve (y guarda en caché, fuera del repo):
  N   {nudo: (x, y, z)} [mm]           M   {barra: (I, J, set)}
  S   {barra: array (LC, 5 estaciones, 6)}   fuerzas de sección (N, Vy, Vz, T, My, Mz) [kN, kN·m]
  E   {(lc, barra, 'I'|'J'): array(6)}       fuerzas de extremo (misma convención que S)
  UC  {(lc, barra): (UC flexo-axil, UC corte, ecuación)}  code check AISC 360 de RISA
  LC  lista de combinaciones del reporte
Convención de RISA: N > 0 compresión; ejes locales: x de I a J. Estructura de bloques: datos-risa/V19/README.md."""
import csv, lzma, os, pickle
from pathlib import Path
import numpy as np

DR = Path(__file__).resolve().parents[3] / 'datos-risa'
VIG = os.environ.get('PUENTE_RISA', 'V23_Tensores')      # corrida vigente: V23_Tensores o V23_Piston
CACHE = Path(os.environ.get('PUENTE_CACHE', '/tmp/puente-cache')); CACHE.mkdir(exist_ok=True)
POS = ['IZQUIERDA', 'IZQUIERDA-CENTRO', 'RUEDA DER - CENTRO IZQUIERDO', 'CENTRADO',
       'RUEDA IZQ - CENTRO DERECHO', 'DERECHA-CENTRO', 'DERECHA']          # D-33, de izquierda a derecha
AMBAS = [f'{p} ({v})' for v in ('tensores', 'pistón') for p in POS]      # las 14 corridas V23; corrida() resuelve el sufijo
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}


def caso(lc):
    """Combinaciones de RISA V19 (README): 8–17 I, 18–53 II, 54–68 III, 69–93 vuelco, 94–96 servicio; V19_Roz: 97–132 II."""
    if 8 <= lc <= 17: return 'I'
    if 18 <= lc <= 53 or 97 <= lc <= 132: return 'II'
    if 54 <= lc <= 68: return 'III'
    if 69 <= lc <= 93: return 'VU'
    return 'S'


def _parse(f):
    N, M, S, E, UC = {}, {}, {}, {}, {}
    lc = m = None; inicio = 0
    rd = lambda l: next(csv.reader([l], quotechar="'"))
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for i, l in enumerate(h):
            p = l.rstrip('\n').split(',')
            n = len(p)
            if i < 1500:
                if n == 7 and p[0].isdigit() and p[1].startswith("'N"):
                    r = rd(l); N[r[1]] = tuple(float(x) for x in r[2:5]); continue
                if n == 11 and p[0].isdigit() and p[1].startswith("'M"):
                    r = rd(l); M[r[1]] = (r[2], r[3], r[6]); continue
            if n == 10 and p[3] in ('1', '2', '3', '4', '5', 'I', 'J'):
                r = rd(l)
                if r[1]:
                    lc, m = int(r[1]), r[2]
                try:
                    v = np.array([float(x) for x in r[4:10]])
                except ValueError:
                    continue
                # el reporte trae después otras tablas de 10 columnas (tensiones, deflexiones): gana la primera
                if r[3] in ('I', 'J'):
                    E.setdefault((lc, m, r[3]), v)
                else:
                    S.setdefault(m, {}).setdefault((lc, int(r[3])), v)
            elif n == 15:
                r = rd(l)
                if r[1].isdigit():
                    try:
                        UC[(int(r[1]), r[2])] = (float(r[4]), float(r[6]), r[14])
                    except ValueError:
                        pass
    lcs = sorted({k[0] for d in S.values() for k in d})
    ix = {c: j for j, c in enumerate(lcs)}
    SA = {}
    for b, d in S.items():
        a = np.full((len(lcs), 5, 6), np.nan)
        for (c, st), v in d.items():
            a[ix[c], st - 1] = v
        SA[b] = a
    return dict(N=N, M=M, S=SA, E=E, UC=UC, LC=lcs)


def corrida(pos, datos=VIG):
    if pos.endswith(')'):
        pos, var = pos[:-1].split(' (')
        datos = os.environ.get('PUENTE_VERSION', 'V23') + {'tensores': '_Tensores', 'pistón': '_Piston'}[var]
    v = datos[:3]                                        # V22 y V23: .txt.xz fuera del repo por tamaño (carpeta: PUENTE_V22, PUENTE_V23)
    f = (Path(os.environ.get(f'PUENTE_{v}', f'/mnt/project-files/scrapper/datos-risa-{v}')) / f"{pos} - {datos.replace('_', ' ')}.txt.xz" if v in ('V22', 'V23')
         else DR / datos / f'Scrapper_V19_Integrado_{pos}_35.txt.xz')
    c = CACHE / f'{datos}_{pos}.pkl'
    if not c.exists():
        pickle.dump(_parse(f), open(c, 'wb'))
    return pickle.load(open(c, 'rb'))


if __name__ == '__main__':
    import sys
    d = corrida(sys.argv[1] if len(sys.argv) > 1 else 'CENTRADO', sys.argv[2] if len(sys.argv) > 2 else VIG)
    b = 'M408'
    print(len(d['N']), 'nudos', len(d['M']), 'barras', len(d['S']), 'con secciones', len(d['E']), 'extremos', len(d['UC']), 'UC',
          'LC', d['LC'][0], '…', d['LC'][-1], len(d['LC']))
    print(b, d['M'].get(b), np.isnan(d['S'][b]).sum(), d['S'][b][0, :, 0])
