"""Mando de los cilindros de regulación: presión inducida, golpes de bomba y contrapresión. Candidato Rexroth CDT3 80/36, dos en paralelo.
Fuerzas M131 y M132 de RISA V28 Pistones, casos I, II y III, sin el factor de carga ν.
Uso: python3 cilindro_mando.py <carro_v28_piston.pkl>"""
import sys, pickle, math
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
Aa, Ap = math.pi / 4 * (80**2 - 36**2), math.pi / 4 * 80**2      # mm2: lado del vástago y lado del pistón
GOLPE = 25                                                       # cm3, bomba Moro 60133 (S-CR16)
R = []
for pos, v in pickle.load(open(sys.argv[1], 'rb')).items():
    for l in v['LC']:
        n = v['nombres'][l].strip(' "'); c = n.split('-')[0]
        if c in NU: R.append((c, n, pos, [abs(float(v['E'][(l, v['barras'][m], 'I')][0])) / NU[c] for m in ('M131', 'M132')],
                              [float(v['E'][(l, v['barras'][m], 'I')][0]) for m in ('M131', 'M132')]))
sg = {x > 0 for r in R for x in r[4]}; assert len(sg) == 1        # siempre del mismo signo: siempre tira
bar = lambda kN: kN * 1e4 / Aa
for c in NU:
    q = [r for r in R if r[0] == c]; M = max(q, key=lambda r: max(r[3]))
    print(c, M[1], M[2], [round(x, 1) for x in M[3]], 'kN', [round(bar(x)) for x in M[3]], 'bar; suma máx', round(max(sum(r[3]) for r in q), 1), 'mín', round(min(min(r[3]) for r in q), 1))
F = max(max(r[3]) for r in R); S = max(sum(r[3]) for r in R)
print(f'un solo cilindro 80/36 con todo: {bar(S):.0f} bar')
print(f'150 bar del lado del pistón con el lado del vástago cerrado: {bar(F) + 150*Ap/Aa:.0f} bar; máximo para no pasar 210: {(210-bar(F))*Aa/Ap:.0f} bar')
V = 2 * Aa * 100 / 1000
print(f'100 mm en los dos: {V:.0f} cm3, {V/GOLPE:.0f} golpes, {GOLPE*1000/(2*Aa):.1f} mm por golpe; a 20-30 golpes/min {20/60*GOLPE*1000/(2*Aa):.1f}-{30/60*GOLPE*1000/(2*Aa):.1f} mm/s; 30 mm/s pide {30*2*Aa*60/1e6:.1f} l/min')
