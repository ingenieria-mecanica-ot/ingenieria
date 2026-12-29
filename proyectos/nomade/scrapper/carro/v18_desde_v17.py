"""Redler_V18 - Piston.r3d desde V17: todos los tubos 50x50 pasan de 3.2 a 4.75 mm, que es lo comprado (Fede, 29 dic 2026).
Mismas reglas que los demás tubos (espesor 0.93·t, AISC 360-22 B4.2; esquinas 2t). No cambia nada más.
Uso: python3 v18_desde_v17.py V17.r3d V18.r3d"""
import sys, pathlib
import v20_desde_v19 as v
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'memorias/_cargas-v26'))
from v26_final import tubo, pad
VIEJO, NUEVO, IN = '50X50X3.2 T0.93', '50X50X4.75 T0.93', 25.4
def props(t):
    T = .93 * t; A, I, Z, J = tubo(50, T)
    return {3: A / IN ** 2, 5: T / IN, 9: I / IN ** 4, 10: I / IN ** 4, 11: Z / IN ** 3, 12: Z / IN ** 3, 13: J / IN ** 4}, (A, I, I, J)
t = v.leer(sys.argv[1]); antes = v.barras(t); viejo, vs = props(3.2); nuevo, ns = props(4.75)
S = v.bloque(t, 'SHAPES_LIST')[3]; k = next(i for i, l in enumerate(S) if VIEJO in l); f = S[k][35:].split(' ')
assert all(abs(float(f[j]) - x) < 1e-4 for j, x in viejo.items())    # misma regla que el de 3.2
for j, x in nuevo.items(): f[j] = '%.6f' % x
S[k] = '"%s" %s' % (pad(NUEVO), ' '.join(f)); t = v.poner(t, 'SHAPES_LIST', S)
G = v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]; ng = 0
for i, l in enumerate(G):
    if VIEJO in l:
        h, r = l.split(pad(VIEJO) + '" '); c = r.rstrip(';').split(' '); assert all(abs(float(a) - b) < .01 * b for a, b in zip(c[5:9], vs))
        c[5:9] = ['%.6f' % x for x in ns]; G[i] = h + pad(NUEVO) + '" ' + ' '.join(c) + ';'; ng += 1
t = v.poner(t, '.HR_STEEL_SECTION_SETS', G)
n = t.count(pad(VIEJO)); t = t.replace(pad(VIEJO), pad(NUEVO)); assert VIEJO not in t and ng == 2
v.escribir(sys.argv[2], t)
d = v.barras(v.leer(sys.argv[2])); assert len(d) == len(antes) and all((a['a'], a['b'], a['set']) == (b['a'], b['b'], b['set']) for a, b in zip(antes, d))
B = [b for b in d if NUEVO in b['line']]; assert len(B) == n == 66, (n, len(B))
N = v.nudos(t); m = sum(sum((p - q) ** 2 for p, q in zip(N[b['a'] - 1][1:4], N[b['b'] - 1][1:4])) ** .5 for b in B) / 1e3
print(len(B), 'barras a', NUEVO, '|', round(m, 1), 'm entre nudos | peso', round(tubo(50, 3.2)[0] * m * 7.85e-3), 'a', round(tubo(50, 4.75)[0] * m * 7.85e-3), 'kg')
