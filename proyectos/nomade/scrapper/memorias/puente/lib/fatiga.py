"""Fatiga del puente: AISC 360-22 Apéndice 3 (rige, D-122) con el ciclo y el rango de D-125 y D-127.

Rango: máximo menos mínimo del mismo punto entre las 7 posiciones del carro (y las reflejadas) y las LC 8 a 17 (caso I ÷ 1,5).
Ciclos: 1,05e5; si el rango con el carro quieto (misma posición, excavación y marcha) supera 0,25 del total, 1,2e6.
Cada variante (tensores, pistón) por separado. Vectores (filetes): el rango es la mayor distancia entre dos estados."""
import numpy as np
import base as B, risa, nudo as ND, verif as V
from espejo import pares, reflejar

LCS = list(range(8, 18))
QUIETO = [0, 1, 2, 3, 4, 5, 8, 9]                                       # LC 8–13 y 16–17: estados de la pasada con el carro quieto
N1, N2 = 1.05e5, 1.2e6
VARS = ('V28_Piston',)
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


def _mismos_nudos(a, d):
    """La corrida d con los nombres de nudo de a: entre posiciones RISA renombra algunos nudos del puente (misma barra, mismas coordenadas)."""
    R = {}
    for m, (i, j, s) in a['M'].items():
        if s not in B.SHAPE: continue
        for n, o in zip((i, j), d['M'][m][:2]):
            assert R.setdefault(o, n) == n and np.abs(np.subtract(a['N'][n][:3], d['N'][o][:3])).max() < 2, (m, n, o)
    R = {n: R.get(n, 'x' + n if n in set(R.values()) else n) for n in d['N']}
    return dict(d, N={R[n]: x for n, x in d['N'].items()}, M={m: (R[i], R[j], s) for m, (i, j, s) in d['M'].items()})


def estados(var):
    """[(posición, reflejada, corrida)] de una variante: 14 estados del carro."""
    if var not in _mem:
        D = [risa.corrida(p, var) for p in risa.POS]; D = D[:1] + [_mismos_nudos(D[0], d) for d in D[1:]]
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


def iso(cat, n, hi, lo, dS):
    """Control ISO 5049-1 §7 en un punto: (uso, κ, admisible, clase). Tensión normal: K4 (extremos y chapas) o W2 (agujeros), clase B para
    1,05e5 (la A no está relevada; B queda del lado seguro) y C para 1,2e6 (W2 y corte, siempre C). Garganta: τ de la t.24. Bulón: sin control."""
    if cat == 'G': return None
    if cat == 'F':
        m = hi - dS; s, o = (hi, m) if abs(hi) >= abs(m) else (m, hi)            # estado de mayor módulo y su opuesto
        k = max(o / s, -1.0) if abs(s) > 1e-9 else 1.0; a = V.tau_D(k); return abs(s) / a, k, a, 'C'
    s, o = (hi, lo) if abs(hi) >= abs(lo) else (lo, hi)
    if abs(s) < 1e-9: return 0.0, 1.0, 1.0, 'C'
    g, c = ('W2', 'C') if cat == 'B' else ('K4', 'B' if n < 6e5 else 'C')
    a = B.sigma_D(c, g, max(o / s, -1.0), s, B.FY_TUBO); return abs(s) / a, o / s, a, c


def evaluar(v, cat, w=None, tp=None, fmax=None, dat=None):
    """Mayor uso entre puntos: dict(U, dS, dQ, n, FSR, FTH, smax, smin, punto). fmax: 0,66·Fy (3.1) si corresponde."""
    dS, dQ, hi, lo = rango(v)
    n = np.where(dQ > .25 * dS, N2, N1)
    F = np.array([fsr(cat, x, w, tp)[0] for x in n]); u = dS / F; k = int(u.argmax())
    r = dict(U=float(u[k]), dS=float(dS[k]), dQ=float(dQ[k]), n=float(n[k]), FSR=float(F[k]), FTH=fsr(cat, 1e5, w, tp)[1], cat=cat,
             smax=float(hi[k]), smin=float(lo[k]), punto=k)
    a = np.asarray(v)[:, :, k]; b = a.reshape(-1, *a.shape[2:])
    i = (int(b.argmax()), int(b.argmin())) if b.ndim == 1 else np.unravel_index(np.linalg.norm(b[:, None] - b[None], axis=-1).argmax(), (len(b),) * 2)
    for q, m in zip(('hi', 'lo'), i):                                   # los dos estados que dan el rango: posición, reflejada, LC y datos
        e, l = divmod(int(m), a.shape[1]); r[q] = dict(pos=risa.POS[e % 7], refl=e >= 7, lc=LCS[l], v=np.atleast_1d(b[m]).tolist())
        if dat: r[q]['dat'] = [float(x) for x in np.ravel(dat(e, l, k))]
    z = [iso(cat, n[i], hi[i], lo[i], dS[i]) for i in range(len(u))]
    if z[0]: r['iso'] = dict(zip(('U', 'kappa', 'cap', 'clase'), max(z)))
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
