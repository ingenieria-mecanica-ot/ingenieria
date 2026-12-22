"""Uniones abulonadas UA-1 a UA-7: ¿cambia de signo la fuerza en el ciclo de fatiga? (criterio D-125 y D-127 del PR 48)
Caso I (LC 8 a 17) ÷ 1,5, 7 posiciones del carro, variantes de V23 por separado; las uniones de los extremos se toman junto con su simétrica.
Inversión: mín(|máx|, |mín|) / máx(|máx|, |mín|), solo si máx y mín tienen signo opuesto. Fuerzas en ejes globales (kN, kN·m).
Uso: PUENTE_V23=<carpeta> python3 signos_uniones.py -> signos_uniones.json"""
import json
import sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / 'lib'))
import risa, nudo as ND

LARG, PRATT, CRUZ = '1_Larguero C120', '1_Pratt C80', '1_Cruces C50'
COL = '1_Columas C80'
EXT = {'N373': (-1, -1), 'N19': (-1, 1), 'N383': (1, -1), 'N17': (1, 1)}
# unión: (instancias [(nudo, barras o grupos, signo x, signo z)])
UN = {'UA-1 y UA-3 larguero inferior': [('J', {'M639'}, 1, 1), ('J', {'M637'}, 1, -1)],
      'UA-2 y UA-4 riel superior': [('J', {'M643'}, 1, 1), ('J', {'M641'}, 1, -1)],
      'UA-5 brida BLT': [(n, {LARG, PRATT, CRUZ}, sx, sz) for n, (sx, sz) in EXT.items()],
      'UA-6 brida BS': [(n, {COL, '1_Cruces Verticales C80', '1_Saliente C50'}, sx, sz) for n, (sx, sz) in EXT.items()],
      'UA-7 brida BSR': [('N901', {'1_Refuerzo Puente C80'}, 1, 1), ('N902', {'1_Refuerzo Puente C80'}, -1, 1)]}
COMP = ('Fx', 'Fy', 'Fz', 'Mx', 'My', 'Mz')
# reflejo de fuerzas (vector) y momentos (seudovector) en x y en z, para llevar cada instancia al cuadrante x>0, z>0
RX, RZ = np.array([-1, 1, 1, 1, -1, -1]), np.array([1, 1, -1, -1, -1, 1])


def accion(d, lc, donde, barras):
    """Suma de las acciones de las barras sobre el nudo ('J': en el extremo J de la barra), en el nudo."""
    S = np.zeros(6)
    for m, (i, j, s) in d['M'].items():
        if m not in barras and s not in barras:
            continue
        for e, n in (('I', i), ('J', j)):
            if (donde == 'J' and e == 'J') or n == donde:
                _, F, M = ND.extremo(d, lc, dict(m=m, e=e, set=s, ejes=ND.ejes(d, m)[:3]))
                S += np.r_[F, M]
    return S


if __name__ == '__main__':
    R = {}
    for var in ('V23_Tensores', 'V23_Piston'):
        for p in risa.POS:
            d = risa.corrida(p, var)
            for u, L in UN.items():
                for donde, b, sx, sz in L:
                    for lc in range(8, 18):
                        a = accion(d, lc, donde, b) / 1.5
                        a = a * (RX if sx < 0 else 1) * (RZ if sz < 0 else 1)
                        R.setdefault((u, var), []).append(a)
    out = {}
    for (u, var), A in R.items():
        A = np.array(A); hi, lo = A.max(0), A.min(0)
        out.setdefault(u, {})[var] = {c: dict(max=round(h, 2), min=round(l, 2),
                                            inv=round(min(h, -l) / max(h, -l), 2) if h > 0 > l else 0.0) for c, h, l in zip(COMP, hi, lo)}
    json.dump(out, open(AQUI / 'signos_uniones.json', 'w'), indent=1, ensure_ascii=False)
    for u, v in out.items():
        for var, c in v.items():
            print(u, var[4:7], ' '.join(f"{k} {x['max']:.1f}/{x['min']:.1f}{'*' if x['inv'] > .05 else ''}" for k, x in c.items()))
