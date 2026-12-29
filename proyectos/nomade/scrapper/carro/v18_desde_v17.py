"""Redler_V18 - Piston.r3d desde V17: tubos 80x80 poco exigidos de 6.35 a 4.75 mm (menos peso). Los largueros M14 y M16 quedan en 6.35.
Perfil nuevo «80X80X4.75 T0.93», con las mismas reglas que los demás tubos (espesor 0.93·t, AISC 360-22 B4.2; esquinas 2t).
Uso: python3 v18_desde_v17.py V17.r3d V18.r3d"""
import sys, pathlib
import v20_desde_v19 as v
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'memorias/_cargas-v26'))
from v26_final import tubo, pad
VIEJO, NUEVO, IN, QUEDAN = '80X80X6.35 T0.93', '80X80X4.75 T0.93', 25.4, ('M14', 'M16')
t = v.leer(sys.argv[1]); antes = v.barras(t); T = .93 * 4.75; A, I, Z, J = tubo(80, T)
A6, I6, _, J6 = tubo(80, .93 * 6.35)
S = v.bloque(t, 'SHAPES_LIST')[3]; k = next(i for i, l in enumerate(S) if VIEJO in l); f = S[k][35:].split(' ')
assert abs(float(f[3]) - A6 / IN ** 2) < 1e-5 and abs(float(f[9]) - I6 / IN ** 4) < 1e-4 and abs(float(f[13]) - J6 / IN ** 4) < 1e-4    # misma regla que el de 6.35
for j, x in {3: A / IN ** 2, 5: T / IN, 9: I / IN ** 4, 10: I / IN ** 4, 11: Z / IN ** 3, 12: Z / IN ** 3, 13: J / IN ** 4}.items(): f[j] = '%.6f' % x
t = v.poner(t, 'SHAPES_LIST', S[:k + 1] + ['"%s" %s' % (pad(NUEVO), ' '.join(f))] + S[k + 1:])
G = v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]; base = next(l for l in G if '2_Refuerzo 80x80' in l); c = base.split(VIEJO.ljust(32) + '" ')[1].rstrip(';').split(' ')
c[5:9] = ['%.6f' % x for x in (A, I, I, J)]
G.append('"%s" "Tube                            " "%s" %s;' % (pad('2_Refuerzo 80x80x4.75 Redler'), pad(NUEVO), ' '.join(c))); t = v.poner(t, '.HR_STEEL_SECTION_SETS', G); nuevo = len(G) - 1
L = v.bloque(t, '.MEMBERS_MAIN_DATA')[3]; n = 0
for i, b in enumerate(antes):
    if VIEJO in L[i] and b['lab'] not in QUEDAN:
        l = L[i].replace(pad(VIEJO), pad(NUEVO)); h, r = l.split(pad(NUEVO) + '" ', 1); w = r.split(' '); assert w[4] == str(b['set']); w[4] = str(nuevo); L[i] = h + pad(NUEVO) + '" ' + ' '.join(w); n += 1
t = v.poner(t, '.MEMBERS_MAIN_DATA', L); v.escribir(sys.argv[2], t)
d = v.barras(v.leer(sys.argv[2])); assert len(d) == len(antes) and all((a['a'], a['b']) == (b['a'], b['b']) for a, b in zip(antes, d))
cambian = [b['lab'] for a, b in zip(antes, d) if a['set'] != b['set']]; assert len(cambian) == n == 24, n
N = v.nudos(t); largo = sum(sum((p - q) ** 2 for p, q in zip(N[b['a'] - 1][1:4], N[b['b'] - 1][1:4])) ** .5 for b in d if b['set'] == nuevo)
print(n, 'barras a', NUEVO, '| largo entre nudos', round(largo / 1e3, 2), 'm | ahorro', round((tubo(80, 6.35)[0] - tubo(80, 4.75)[0]) * largo * 7.85e-6, 1), 'kg de', round(tubo(80, 6.35)[0] * largo * 7.85e-6, 1)); print(cambian)
