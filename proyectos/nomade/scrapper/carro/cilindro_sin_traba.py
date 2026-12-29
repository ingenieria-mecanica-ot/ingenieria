"""Cilindro que sostiene la carga de servicio, sin traba mecánica (Fede, 29 dic 2026 10:25). Candidato Rexroth CDT3 80/36/220.
Fuerza del vínculo: M131 y M132 de RISA V27 Pistones, cada posición y combinación por separado. La hidráulica se controla sin ν, porque el catálogo trae sus propios límites.
Uso: python3 cilindro_sin_traba.py <carro_v27_piston.pkl>"""
import sys, pickle, math
d = pickle.load(open(sys.argv[1], 'rb')); NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
R = []
for pos, v in d.items():
    for l in v['LC']:
        n = v['nombres'][l].strip(' "'); c = n.split('-')[0]
        for m in ('M131', 'M132'): R.append((float(v['E'][(l, v['barras'][m], 'I')][0]), c, n, m, pos))
s = -1 if sum(r[0] for r in R) < 0 else 1                           # RISA: tracción negativa; acá tracción positiva
R = [(s * r[0], *r[1:]) for r in R]
Aa = math.pi / 4 * (80 ** 2 - 36 ** 2)                               # área anular [mm2]
print('combinaciones', len(R), 'mínimo ×ν', min(R)); assert min(R)[0] > 0   # siempre tira
for c in NU:
    f = [r for r in R if r[1] == c]; M = max(f); F = M[0] / NU[c]; m = min(f)
    print(f'{c}: máx ×ν {M[0]:.1f} {M[2:]}, sin ν {F:.1f} kN, {F*1e3/Aa*10:.0f} bar, uso presión 160 {F*1e3/Aa*10/160:.2f}, rótula 57.6 {F/57.6:.2f}; mín ×ν {m[0]:.1f}')
# rango dentro de cada posición y lado, caso I sin ν
print('rango caso I', max((max(x) - min(x), k) for k in {(r[3], r[4]) for r in R} for x in [[r[0] / 1.5 for r in R if r[1] == 'I' and (r[3], r[4]) == k]]))
