"""Contorno de EN7 (STEP V8) con el lóbulo del ojo a R50: envolvente convexa del contorno de hoy y del círculo. Ejes del corte: y vertical, z de avance del redler.
Imprime el ancho de la placa normal a la fuerza a la distancia s del perno. Entrada y salida en datos-cad8/."""
import json, pathlib, numpy as np
A = pathlib.Path(__file__).resolve().parent / 'datos-cad8'
S = np.array([1870.55, 210.]); e = S - np.array([1440., -255.]); e /= np.linalg.norm(e); n = np.array([-e[1], e[0]])
def hull(p):
    p = sorted(map(tuple, p)); r = []
    for L in (p, p[::-1]):
        o = []
        for q in L:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (q[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (q[0] - o[-2][0]) <= 0: o.pop()
            o.append(q)
        r += o[:-1]
    return np.array(r)
def ancho(P, s):
    r = []
    for p, q in zip(P, np.roll(P, -1, 0)):
        u, v = (p - S) @ e - s, (q - S) @ e - s
        if u * v < 0: r.append((p + (q - p) * u / (u - v) - S) @ n)
    return min(r), max(r)
if __name__ == '__main__':
    h = np.array(json.loads((A / 'en7.json').read_text())); a = np.linspace(0, 2 * np.pi, 121)
    P = hull(np.vstack([h, S + 50 * np.c_[np.cos(a), np.sin(a)]])); (A / 'en7_r50.json').write_text(json.dumps(P.round(2).tolist()))
    for s in range(40, 181, 20): print(s, *(tuple(round(x) for x in ancho(p, s)) for p in (h, P)))
    for q in ((1825, 334), (1950, 334), (2000, 334), (1911.25, 459.3), (1961.25, 545.9), (1997.85, 409.3), (2047.85, 495.9)): print(q, 's', round(float((np.array(q) - S) @ e), 1), 'n', round(float((np.array(q) - S) @ n), 1))
