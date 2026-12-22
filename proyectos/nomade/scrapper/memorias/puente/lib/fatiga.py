"""Fatiga del puente: AISC 360-22 Apéndice 3 (rige, D-122) con el ciclo y el rango de D-125 y D-127.

Rango: máximo menos mínimo del mismo punto entre las 7 posiciones del carro (y las reflejadas) y las LC 8 a 17 (caso I ÷ 1,5).
Ciclos: 1,05e5; si el rango con el carro quieto (misma posición, excavación y marcha) supera 0,25 del total, 1,2e6.
Cada variante (tensores, pistón) por separado. Vectores (filetes): el rango es la mayor distancia entre dos estados."""
import numpy as np
import base as B, risa, nudo as ND
from espejo import pares, reflejar

LCS = list(range(8, 18))
QUIETO = [0, 1, 2, 3, 4, 5, 8, 9]                                       # LC 8–13 y 16–17: estados de la pasada con el carro quieto
N1, N2 = 1.05e5, 1.2e6
VARS = ('V23_Tensores', 'V23_Piston')
CAT = {'A': (250, 170), 'B': (120, 110), "B'": (61, 83), 'C': (44, 69), 'D': (22, 48), 'E': (11, 31), "E'": (3.9, 18), 'G': (3.9, 48)}   # tabla A-3.1: Cf y FTH [MPa]
CAT = {k: (c / 10, f) for k, (c, f) in CAT.items()}


def rfil(w, tp):
    """A-3-6M: raíz de un par de filetes transversales de cateto w sobre una chapa traccionada de espesor tp [mm]."""
    return min(1.0, (0.103 + 1.24 * w / tp) / tp ** .167)


def fsr(cat, n, w=None, tp=None):
    """(FSR, FTH) [MPa]: A-3-1M, A-3-2M (F) y A-3-5M (C2 = C″, sin umbral)."""
    if cat == 'F': return max(690 * (1.5 / n) ** .167, 55.0), 55.0
    if cat == 'C2': return 6900 * rfil(w, tp) * (4.4 / n) ** .333, 0.0
    c, th = CAT[cat]
    return max(6900 * (c / n) ** .333, th), th


_mem = {}


def estados(var):
    """[(posición, reflejada, corrida)] de una variante: 14 estados del carro."""
    if var not in _mem:
        D = [risa.corrida(p, var) for p in risa.POS]
        P = pares(D[0])
        _mem[var] = [(p, 0, d) for p, d in zip(risa.POS, D)] + [(p, 1, reflejar(d, P)) for p, d in zip(risa.POS, D)]
    return _mem[var]


def rango(v, puntos=None):
    """v [estado, LC, punto(, 3)]: tensión de servicio. Devuelve el punto de mayor uso como (rango, rango quieto, máx, mín, i_estado…)."""
    v = np.asarray(v, float)
    if v.ndim == 3:
        hi, lo = v.max((0, 1)), v.min((0, 1)); q = v[:, QUIETO]
        return hi - lo, (q.max(1) - q.min(1)).max(0), hi, lo
    a = v.reshape(-1, *v.shape[2:]); d = lambda x: np.linalg.norm(x[:, None] - x[None], axis=-1).max((0, 1))
    m = np.linalg.norm(a, axis=-1)
    return d(a), np.max([d(x[QUIETO]) for x in v], 0), m.max(0), m.min(0)


def evaluar(v, cat, w=None, tp=None, fmax=None):
    """Mayor uso entre puntos: dict(U, dS, dQ, n, FSR, FTH, smax, smin, punto). fmax: 0,66·Fy (3.1) si corresponde."""
    dS, dQ, hi, lo = rango(v)
    n = np.where(dQ > .25 * dS, N2, N1)
    F = np.array([fsr(cat, x, w, tp)[0] for x in n]); u = dS / F; k = int(u.argmax())
    r = dict(U=float(u[k]), dS=float(dS[k]), dQ=float(dQ[k]), n=float(n[k]), FSR=float(F[k]), FTH=fsr(cat, 1e5, w, tp)[1], cat=cat,
             smax=float(hi[k]), smin=float(lo[k]), punto=k)
    if fmax: r['pico'] = float(np.abs(np.stack([hi, lo])).max() / fmax)
    return r


def esquinas(f, sh):
    """Tensión normal en las 4 esquinas [MPa, tracción +] de esfuerzos f [..., 6] (N > 0 compresión) ×ν; se divide por 1,5."""
    s = B.SEC[sh]; N, My, Mz = f[..., 0], f[..., 4], f[..., 5]
    return np.stack([-N * 1e3 / s['A'] + a * My * 1e6 / s['Sy'] + b * Mz * 1e6 / s['Sz'] for a in (1, -1) for b in (1, -1)], -1) / 1.5


if __name__ == '__main__':                                              # controles
    assert abs(fsr('E', 2e6)[0] - 6900 * (1.1 / 2e6) ** .333) < 1e-9 and round(fsr('E', 2.43e5)[0]) == 115 and round(fsr('F', 2.43e5)[0]) == 93
    v = np.zeros((14, 10, 1)); v[3, 0] = 50; v[5, 2] = -20
    r = evaluar(v, 'E'); assert r['dS'] == 70 and r['dQ'] == 50 and r['n'] == N2
    v = np.zeros((14, 10, 1, 3)); v[0, :, 0, 0] = 3; v[1, :, 0, 1] = 4
    assert abs(evaluar(v, 'F')['dS'] - 5) < 1e-9 and evaluar(v, 'F')['n'] == N1
    print('ok', {c: [round(fsr(c, n)[0]) for n in (N1, N2)] for c in ('A', 'B', 'C', 'D', 'E', "E'", 'F', 'G')}, round(rfil(6, 6.35), 3), round(rfil(6, 12.7), 3))
