"""Alternativas de las secciones «Propuestas» de NC-12, NC-14 y NC-17 -> datos/alternativas.json. Uso: python3 alternativas.py"""
import copy, json, math, pickle
import numpy as np
import calc_nudos as C, fatiga_carro as FC, pivotes as P, extras as E
B, V, Q = C.B, C.V, P.Q; dt = C.AQ.parent / 'datos'


def pivote(t1, t2, fy=345., fu=490., fy2=None):
    """Máximos de resistencia y fatiga del pivote con pasador soldado para otros espesores de EN1 y EN2."""
    P.T1, P.T2, P.FY1, P.FU1 = t1, t2, fy, fu; P.YC1, P.YC2 = P.YA - 5 - t1 / 2, P.YA + t2 / 2; P.SEC = Q.secciones(t2, [])
    P.SECP = [s for k in range(15, 166, 5) for d in (35, 45, 55) if (s := Q.seccion(math.radians(k), t2, [], d))]
    r = E.piv_prop(); return max(r['res'], key=lambda z: z[1]), max(r['fat'], key=lambda z: z[1])


def g6(t, dL=0.):
    """Cartela G6 con espesor t y solape del tubo alargado dL."""
    D = pickle.load(open(dt / 'P.pkl', 'rb')); G = json.loads((dt / 'uniones.json').read_text()); G['cartelas'] = [g for g in G['cartelas'] if g['pieza'] == 'G6']; G['ramas'] = []
    for g in G['cartelas']: g['t'] = t; g['Lov'] += dL
    M = C.Modelo(D, G); K = {g['id']: C.armar_cartela(M, g) for g in G['cartelas']}; e = lambda g, l, cs: C.eval_cartela(M, *K[g['id']], g, l, cs)
    R = C.correr(M, e, G['cartelas']); F = {(g['id'], q): r for g in G['cartelas'] for q, r in FC.fat(e, g).items()}
    a = max(R.items(), key=lambda z: z[1][0]); b = max(F.items(), key=lambda z: z[1]['U']); return (a[0], float(a[1][0])), (b[0], float(b[1]['U']))


def piston():
    """Pasador del cilindro de 25 (CAD) y de 28 mm (catálogo) con agujero +1 mm y el mismo contorno de EN11 y EN13."""
    N = max(abs(E.D['S'][v][i, 0, 0]) for v in ('M131', 'M132') for i, l in enumerate(E.D['LC']) if C.caso(l)); o = {}
    for d in (25, 28):
        k = (d - 25) / 2; r = {'EN7, ' + n: u for n, u in P.oreja(N, d, d + 1, [(15.88, 23. - k)], 23. - k).items()}; r |= {'EN11, ' + n: u for n, u in P.oreja(N, d, d + 1, [(15.88, 16. - k), (9.53, 19. - k)], 16. - k).items()}; r['corte del pasador'] = P.pasador(N, d, 0)['corte del pasador']; o[d] = r
    return N, o


if __name__ == '__main__':
    o = dict(pivote=[], g6=[])
    for t1, t2, fy, fu in ((25.4, 25.4, 345., 490.), (25.4, 28.58, 345., 490.), (25.4, 31.75, 345., 490.), (22.23, 25.4, 345., 490.), (19.05, 25.4, 345., 490.), (25.4, 22.23, 345., 490.), (31.75, 31.75, 225., 360.), (38.1, 38.1, 225., 360.)):
        a, f = pivote(t1, t2, fy, fu); o['pivote'].append((t1, t2, fy, a, f)); print(t1, t2, fy, a, f)
    for t, dL in ((6.35, 0), (6.35, 25), (6.35, 50), (7.94, 0), (9.53, 0), (12.7, 0)):
        a, f = g6(t, dL); o['g6'].append((t, dL, a, f)); print(t, dL, a, f)
    N, p = piston(); o['piston'] = (N, p); print(N, p)
    (dt / 'alternativas.json').write_text(json.dumps(o, indent=1, default=str))
