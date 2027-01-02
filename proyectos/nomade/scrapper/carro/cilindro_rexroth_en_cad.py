"""Cilindro Rexroth CDT3 80/36/220 (STEP del configurador, 29 dic 2026) puesto en el CAD V8 del carro: distancia mínima a cada pieza en los dos extremos de la regulación.
Medidas del STEP, en ejes del cilindro (u a lo largo desde el perno de la horquilla, w perpendicular, x a lo ancho del carro); todo son cajas envolventes, más grandes que el sólido.
Entrada: carpeta con enl.py y las mallas del STEP V8. Uso: python3 cilindro_rexroth_en_cad.py <carpeta> [MP5 | LY105]"""
import sys, math
import numpy as np
sys.path.insert(0, sys.argv[1])
from enl import D, V
B, T, PIV = np.array([1440., -255.]), np.array([1870.55, 210.]), np.array([800., 750.])   # pernos inferior y superior, y pivote (y, z)
X0 = 612.5                                                                              # eje del cilindro: el de EN11 y las columnas
CUERPO = [((-34, 34), 34, 40), ((34, 440), 57.5, 57.5)]                                  # (u, medio alto w, medio ancho x): horquilla y cuerpo con cabezas
if sys.argv[2:] == ['MP5']: CUERPO = [((-50, -35), 36, 14), ((-35, -15), 48, 14), ((-15, 15), 51, 14), ((15, 49), 64, 14), ((49, 449), 57.5, 57.5)]        # base de ojo R50 con rótula y engrasador (563 a 783 entre pernos) en lugar de horquilla MP1 (554 a 774)
if sys.argv[2:] == ['LY105']: CUERPO = [((-34, 34), 34, 40), ((34, 320), 57.5, 57.5), ((320, 480), 18, 18)]                 # carrera 100 y vástago prolongado 105 (539 a 639 entre pernos)
OJO = ((-70, 50), 56, 22.5)                                                             # medido desde el perno del vástago
FUERA = ('Moro', 'EN7', 'EN11', 'EN13')
REDLER = ('10.06', '10.04.05')
def puntos(v, tri, paso=12.):
    out = [v]
    a, b, c = (v[tri[:, k]] for k in range(3)); n = np.ceil(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)) / paso).astype(int)
    for m in np.unique(n):
        s = n == m; g = [(i / m, j / m) for i in range(m + 1) for j in range(m + 1 - i)]
        for i, j in g: out.append(a[s] + (b - a)[s] * i + (c - a)[s] * j)
    return np.concatenate(out)
def caja(P, u, w, x): return np.sqrt(np.maximum(np.maximum(u[0] - P[:, 0], P[:, 0] - u[1]), 0) ** 2 + np.maximum(abs(P[:, 1]) - w, 0) ** 2 + np.maximum(abs(P[:, 2]) - x, 0) ** 2).min()
def gira(p, a): c, s = math.cos(a), math.sin(a); q = p - PIV; return PIV + q @ np.array([[c, s], [-s, c]])
def largo(a): return np.linalg.norm(gira(T, a) - B)
def angulo(L):
    lo, hi = -.1, .1
    s = np.sign(largo(hi) - largo(lo))
    for _ in range(60):
        m = (lo + hi) / 2
        if s * (largo(m) - L) < 0: lo = m
        else: hi = m
    return lo
import base64
PZ = []
for i in D['inst']:
    if any(f in i['n'] for f in FUERA): continue
    v = V(i); a, b = v.min(0), v.max(0)
    if b[0] < 500 or a[0] > 720 or b[1] < 1250 or a[1] > 2100 or b[2] < -450 or a[2] > 450: continue
    t = np.frombuffer(base64.b64decode(D['protos'][i['n']]['f']), '<u4').reshape(-1, 3)
    PZ.append((i['n'][:40], any(r in i['p'] + i['n'] for r in REDLER), puntos(v, t)))
print('entre pernos en el CAD', round(largo(0), 1)); assert abs(largo(angulo(620)) - 620) < .01
for L in (539, 565, 590, 615, 639) if sys.argv[2:] == ['LY105'] else (606.4, largo(0), 660.7):
    a = angulo(L); t = gira(T, a); e = (t - B) / L; n = np.array([-e[1], e[0]]); r = []
    for nom, mov, P in PZ:
        q = gira(P[:, 1:], a) if mov else P[:, 1:]; loc = np.c_[(q - B) @ e, (q - B) @ n, P[:, 0] - X0]
        r.append((round(min([caja(loc, *c) for c in CUERPO] + [caja(loc - [L, 0, 0], *OJO)]), 1), nom))
    print(round(L, 1), 'giro', round(math.degrees(a), 2), sorted(r)[:6])
