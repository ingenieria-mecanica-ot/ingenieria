"""Contornos nominales de D-CR61, sacados de los DXF del paquete: vértices y radios. Marco del DXF: origen en el eje del perno.
Punto (u, v, radio) = vértice redondeado; (u, v, radio, 'c') = arco con centro en (u, v), tangente a los dos lados vecinos."""
import glob, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dxf import ent
DX = r'C:\ingenieria\agarres-redler-20261230\paquete\cad-cambios-pistones\agarres-redler\dxf'


def corte(a, b, c, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d; D = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4; return ((p * (x3 - x4) - (x1 - x2) * q) / D, (p * (y3 - y4) - (y1 - y2) * q) / D)


r2 = lambda p: tuple(round(v, 2) for v in p)
IZQ2, TAPA2, DER2, BAJA2 = ((-46.51, -18.29), (-124.91, 189.12)), ((17.49, 390.24), (201.49, 297.50)), ((209.80, 283.38), (206.14, 110.53)), ((200.35, 98.65), (33.20, -38.02))
CONT = {
    'EN2': [(-126., round(corte(*IZQ2, (-126, 0), (-126, 9))[1], 2), 15.), (0., 0., 50., 'c'), (*r2(corte(*DER2, *BAJA2)), 15.), (*r2(corte(*TAPA2, *DER2)), 15.), (round(corte(*TAPA2, (0, 392), (9, 392))[0], 2), 392., 15.), (-126., 392., 15.)],
    'EN20': [(-126., round(corte((-46.28, -18.20), (-125.03, 189.43), (-126, 0), (-126, 9))[1], 2), 15.), (0., 0., 50., 'c'), (14., round(corte((17.16, 78.49), (43.78, 23.65), (14, 0), (14, 9))[1], 2), 30.), (14., 392., 15.), (-126., 392., 15.)],
    'EN21': [(-126., 192., 15.), (14., 192., 15.), (14., 392., 15.), (-126., 392., 15.)],
    'EN18': [(-40., 174., 15.), (0., 0., 40., 'c'), (40., 174., 15.)],
    'EN19': [(-40., 54., 15.), (40., 54., 15.), (40., 174., 15.), (-40., 174., 15.)],
}
ARCH = {'EN2': 'inferior-placa-del-redler-EN2', 'EN20': 'inferior-rama-interior', 'EN21': 'inferior-suplemento', 'EN7': 'superior-placa-del-redler-EN7', 'EN18': 'superior-rama-interior', 'EN19': 'superior-suplemento'}


def tangentes(P, R, C):
    """Puntos de tangencia (llegada, salida) de cada vértice, contorno antihorario o no. C[i]: arco con centro en P[i]."""
    n = len(P); A = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); g = 1 if A > 0 else -1; T = [None] * n
    def desde(q, c, r, s):
        dx, dy = c[0] - q[0], c[1] - q[1]; L = math.hypot(dx, dy); a = -s * math.asin(r / L); m = math.sqrt(L * L - r * r) / L
        return (q[0] + (dx * math.cos(a) - dy * math.sin(a)) * m, q[1] + (dx * math.sin(a) + dy * math.cos(a)) * m)
    for i in range(n):
        if C[i]: T[i] = (desde(P[i - 1], P[i], R[i], g), desde(P[(i + 1) % n], P[i], R[i], -g))
    for i in range(n):
        if C[i]: continue
        if not R[i]: T[i] = (P[i], P[i]); continue
        a, b = (T[i - 1][1] if C[i - 1] else P[i - 1]), (T[(i + 1) % n][0] if C[(i + 1) % n] else P[(i + 1) % n]); h = []
        for q in (a, b): d = (q[0] - P[i][0], q[1] - P[i][1]); L = math.hypot(*d); h.append((d[0] / L, d[1] / L))
        co = h[0][0] * h[1][0] + h[0][1] * h[1][1]; t = R[i] * math.sqrt((1 + co) / (1 - co)); T[i] = tuple((P[i][0] + t * d[0], P[i][1] + t * d[1]) for d in h)
    return T, g


def centro(P, R, T, C, i):
    if C[i]: return P[i]
    a, b = T[i]; m = ((a[0] + b[0]) / 2 - P[i][0], (a[1] + b[1]) / 2 - P[i][1]); f = math.hypot(math.dist(a, P[i]), R[i]) / math.hypot(*m); return (P[i][0] + m[0] * f, P[i][1] + m[1] * f)


def puntos(cont, paso=.5):
    """Contorno discretizado, para comparar contra el DXF."""
    P = [p[:2] for p in cont]; R = [p[2] for p in cont]; C = [len(p) > 3 for p in cont]; T, g = tangentes(P, R, C); o = []
    for i in range(len(P)):
        c = centro(P, R, T, C, i); a, b = T[i]; s = g if C[i] else (1 if (a[0] - c[0]) * (b[1] - c[1]) - (a[1] - c[1]) * (b[0] - c[0]) > 0 else -1)
        a0, a1 = math.atan2(a[1] - c[1], a[0] - c[0]), math.atan2(b[1] - c[1], b[0] - c[0]); d = (a1 - a0) * s % (2 * math.pi) * s; m = max(2, int(abs(d) * R[i] / paso))
        o += [(c[0] + R[i] * math.cos(a0 + d * k / m), c[1] + R[i] * math.sin(a0 + d * k / m)) for k in range(m + 1)]
    return o


def lazo(k): return [(d[10][0], d[20][0]) for t, d in ent(os.path.join(DX, ARCH[k] + '.dxf')) if t == 'LINE']
def huecos(k): return [(round(d[10][0], 3), round(d[20][0], 3), round(2 * d[40][0], 3)) for t, d in ent(os.path.join(DX, ARCH[k] + '.dxf')) if t == 'CIRCLE']


def desvio(A, B):
    """Mayor distancia de los puntos de A (refinados) al borde B."""
    def ds(p, a, b): u = (b[0] - a[0], b[1] - a[1]); L = u[0] ** 2 + u[1] ** 2; t = 0 if L < 1e-12 else max(0, min(1, ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1]) / L)); return math.dist(p, (a[0] + t * u[0], a[1] + t * u[1]))
    F = [(a[0] + (b[0] - a[0]) * k / 20, a[1] + (b[1] - a[1]) * k / 20) for a, b in zip(A, A[1:] + A[:1]) for k in range(20)]
    return max((min(ds(p, a, b) for a, b in zip(B, B[1:] + B[:1])), p) for p in F)


area = lambda V: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(V, V[1:] + V[:1]))) / 2
if __name__ == '__main__':
    for k, c in CONT.items():
        A, B = puntos(c), lazo(k); d1, d2 = desvio(A, B), desvio(B, A); print(k, c, '| desvío', round(max(d1[0], d2[0]), 3), 'en', r2(max(d1, d2)[1]), '| área', round(area(A), 1), 'DXF', round(area(B), 1), huecos(k))
