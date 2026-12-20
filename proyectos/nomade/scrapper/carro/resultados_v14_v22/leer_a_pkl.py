"""Lee los 23 reportes y deja un .pkl por corrida.
Uso: python leer_a_pkl.py <carpeta V19_Roz .xz> <carpeta con los .txt V22 y V14> <carpeta de .pkl>"""
import os
import pickle
import sys
from multiprocessing import Pool
from lector import leer

POS = ['IZQUIERDA', 'IZQUIERDA-CENTRO', 'RUEDA DER - CENTRO IZQUIERDO', 'CENTRADO', 'RUEDA IZQ - CENTRO DERECHO', 'DERECHA-CENTRO', 'DERECHA']


def uno(a):
    f, d = a
    R = leer(f, None, 'HEB120')
    res = len({r[0] for r in R['reac']})
    F = R['filas']
    assert F['desp'] >= len(R['nodos']) * res and len(R['desp']) == len(R['nodos']) * res, (f, 'desplazamientos')
    assert F['esf'] == len(R['barras']) * res * 5 and F['ext'] == len(R['barras']) * res * 2, (f, 'esfuerzos', F, res)
    assert 'uclc' not in F or F['uclc'] == len(R['cc']) * res, (f, 'uso por combinación')
    assert 'maxmin' not in F or F['maxmin'] == len(R['barras']) * res * 2, (f, 'máximos por barra')
    assert 'dis' not in F or set(R['cc']) == set(R['dis']), (f, 'parámetros de diseño')
    with open(d, 'wb') as g:
        pickle.dump(R, g, 5)
    return os.path.basename(d), res, len(R['barras']), len(R['cc']), F.get('uclc'), F.get('dis')


if __name__ == '__main__':
    v19, txt, sal = sys.argv[1:4]
    os.makedirs(sal, exist_ok=True)
    J = [(f'{v19}/Scrapper_V19_Integrado_{p}_35.txt.xz', f'{sal}/V19_{p}.pkl') for p in POS]
    J += [(f'{txt}/{p} - V22 {v}.txt', f'{sal}/V22_{v}_{p}.pkl') for v in ('Tensores', 'Piston') for p in POS]
    J += [(f'{txt}/Redler_V14 - {v}.txt', f'{sal}/V14_{v}.pkl') for v in ('Tensores', 'Piston')]
    with Pool(5) as P:
        for r in P.imap(uno, J):
            print(*r, flush=True)
