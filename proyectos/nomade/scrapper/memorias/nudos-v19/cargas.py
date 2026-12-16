"""Esfuerzos de extremo de barra de RISA V19, tal como los reporta (D-46), para las memorias de nudos.
Lee el bloque de fuerzas de extremo I/J (10 columnas; estructura inferida, supuesto S-033) de las 14 corridas
de ../../datos-risa/V19/ y guarda un caché .npz por corrida (fuera del repo).
Cada fila: (LC, barra, extremo) -> (N, Vy, Vz, T, My, Mz) en ejes locales, kN y kN·m; N > 0 compresión (README).
Uso:  from cargas import extremos, nudos_barras;  E = extremos()  ->  {posición_contrapeso: {(lc, barra, 'I'|'J'): array(6)}}
"""
import csv, lzma, os, pickle
from pathlib import Path
import numpy as np

DR = Path(__file__).resolve().parents[2] / 'datos-risa'
V19 = DR / 'V19'
CACHE = Path(os.environ.get('NUDOS_CACHE', '/tmp/nudos-v19-cache')); CACHE.mkdir(exist_ok=True)


def _lee(f):
    E, lc, m = {}, None, None
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for l in h:
            p = l.rstrip('\n').split(',')
            if len(p) == 10 and p[3] in ("'I'", "'J'", 'I', 'J'):
                r = next(csv.reader([l], quotechar="'"))
                if r[1]:
                    lc, m = int(r[1]), r[2]
                E[(lc, m, r[3])] = np.array([float(x) for x in r[4:10]])
    return E


def _corridas(datos):
    """Archivos de una carpeta de datos-risa (V19, V19_V2, V19_Roz); en V19_V2 se excluye la corrida *_Roz_* (está en V19_Roz)."""
    for f in sorted((DR / datos).glob('Scrapper_V19_Integrado_*.txt.xz')):
        if '_Roz_' not in f.name:
            yield f.name.replace('Scrapper_V19_Integrado_', '').replace('.txt.xz', ''), f


def extremos(datos='V19'):
    out = {}
    for k, f in _corridas(datos):
        c = CACHE / (datos + '_' + k + '.pkl')
        if not c.exists():
            pickle.dump(_lee(f), open(c, 'wb'))
        out[k] = pickle.load(open(c, 'rb'))
    return out


def _lee_sec(f, barras):
    # Bloque de fuerzas de sección: empieza en la fila "1,8,'M1',1," y termina en la primera fila que no es
    # de estación (mismo criterio que _cargas-v19/v19_sec.py).
    S, lc, m, dentro = {}, None, None, False
    with lzma.open(f, 'rt', encoding='latin-1') as h:
        for l in h:
            if not dentro:
                dentro = l.startswith("1,8,'M1',1,")
                if not dentro:
                    continue
            p = l.rstrip('\n').split(',')
            if len(p) != 10 or p[3] not in ('1', '2', '3', '4', '5'):
                break
            r = next(csv.reader([l], quotechar="'"))
            if r[1]:
                lc, m = int(r[1]), r[2]
            if m in barras:
                S[(lc, m, int(r[3]))] = np.array([float(x) for x in r[4:10]])
    return S


def secciones(barras, datos='V19'):
    """Fuerzas de sección de RISA (5 estaciones: 1 = extremo I ... 5 = extremo J) de las barras pedidas.
    {corrida: {(lc, barra, estación): array(6)}}; mismos ejes y signos que extremos()."""
    out, barras = {}, set(barras)
    for k, f in _corridas(datos):
        c = CACHE / (datos + '_' + k + '_sec_' + '_'.join(sorted(barras)) + '.pkl')
        if not c.exists():
            pickle.dump(_lee_sec(f, barras), open(c, 'wb'))
        out[k] = pickle.load(open(c, 'rb'))
    return out


def topologia(corrida='CENTRADO_40', datos='V19'):
    """Nudos {label: (x, y, z)} y barras {label: (I, J, set)} de una corrida (bloques 1 y 3)."""
    N, M = {}, {}
    with lzma.open(DR / datos / f'Scrapper_V19_Integrado_{corrida}.txt.xz', 'rt', encoding='latin-1') as h:
        for i, l in enumerate(h):
            if i > 1500:
                break
            r = next(csv.reader([l], quotechar="'"))
            if len(r) == 7 and r[0].isdigit() and r[1].startswith('N'):
                N[r[1]] = np.array([float(x) for x in r[2:5]])
            elif len(r) == 11 and r[0].isdigit() and r[1].startswith('M'):
                M[r[1]] = (r[2], r[3], r[6])
    return N, M


if __name__ == '__main__':
    E = extremos()
    k = next(iter(E)); print(len(E), 'corridas;', k, len(E[k]), 'filas;', next(iter(E[k].items())))
