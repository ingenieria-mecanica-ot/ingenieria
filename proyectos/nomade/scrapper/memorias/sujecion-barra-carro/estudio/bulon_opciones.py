"""Opciones de bulón para la sujeción de la barra del carro (14 dic 2026). Estudio, no memoria.
A: tope-grapa (reemplaza un par de topes) con M12 10.9 pretensado.
B: topes ⅝″ existentes + grapa intercalada con M12 8.8 sin pretensar (bulón solo a corte).
C: topes ⅝″ existentes + grapa intercalada con M12 10.9 pretensado.
AISC 360-22 rige (×ν contra φRn); ISO 5049-1 §6.3 control (rozamiento, cargas sin ν).
Leído: AISC J3.1, Tabla J3.1M, J3.2, J3.7, J3.8, J3.11; ISO 5049-1 §6.2.2, §6.3.1, t.12, t.13, t.14, §6.3.2, t.15, t.16;
Shigley t.8-11 (10.9: Fu 1040, M5–M36)."""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = json.load(open(HERE.parents[1] / 'potencia-traslacion-carro/rev-0/cargas_carro_v19v2.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.33
CASO = lambda lc: 'I' if lc < 18 else 'III' if 54 <= lc < 69 else 'II'
LCS = tuple(range(8, 69)) + tuple(range(97, 133))
RIEL = {'+750': ('M508', 'M511'), '-750': ('M509', 'M510')}
A_B, T_P, Y_B, H_P = 57.15, 12.7, 18.0, 36.0
D, AB = 12.0, math.pi * 12**2 / 4
FV = 1.5 * 1.01e3; FV0 = 1.01e3                     # D-42 con ν I y sin ν
H_TOPE = 15.875                                     # tope ⅝″
PHI = 0.75
# ISO t.14, M12 10.9, μ 0,3 (superficies limpias): F 53,3 kN; t.13 ν_T
F_ISO, MU, N_PL = 53.3e3, 0.3, 2
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}
# ISO §6.3.2 y t.15: N_a = 0,12 Rp0,2 As / (ν_a φ); M12 As 84,3 (t.14), Rp0,2 900 (10.9), l_g = barra + 2 chapas
AS12, LG = 84.3, A_B + 2 * T_P
_T15 = [(0.5, .43), (1, .42), (1.5, .40), (2, .38), (2.5, .36), (3, .33), (3.5, .32), (4, .30), (4.5, .29), (5, .27), (5.5, .26), (6, .25), (6.5, .24), (7, .22), (7.5, .21)]
def _phi(x):
    for (a, fa), (b, fb) in zip(_T15, _T15[1:]):
        if a <= x <= b: return fa + (fb - fa) * (x - a) / (b - a)
PHI_E = _phi(LG / D)
NA = {k: 0.12 * 900 * AS12 / (v * PHI_E) for k, v in {'I': 1.5, 'II': 1.33, 'III': 1.2}.items()}
assert abs(0.12 * 900 * 157 / (1.5 * _phi(100 / 16)) / 1e3 - 46.5) < 0.6   # control contra t.16, M16, l_g 100

def bulon(fu):
    return 0.75 * fu, 0.450 * fu

def casos():
    for p in C:
        for lc in LCS:
            if str(lc) not in C[p]['E']['M508']:
                continue
            for r, ms in RIEL.items():
                e = [C[p]['E'][m][str(lc)]['I'] for m in ms]
                yield p, lc, r, max(abs(x[2]) for x in e) * 1e3, abs(sum(x[1] for x in e)) * 1e3

def opcion(nombre, fu, tope, pret):
    fnt, fnv = bulon(fu)
    peor = {}
    for p, lc, r, H, Fz in casos():
        nu = NU(lc)
        yrange = [0.5 * i for i in range(73)] if not tope else [0.0]
        for yc in yrange:
            if tope:   # H la toman los topes; la barra gira sobre el tope y la grapa toma la torsión con un par vertical en el bulón
                Vv = H * (A_B - 0.0) / (A_B + T_P) + FV; T = 0.0
            else:
                Vv = H * (A_B - yc) / (A_B / 2) + FV; T = H * yc / Y_B
            V = math.hypot(Vv, Fz)
            frv = V / AB
            fntp = min(1.3 * fnt - fnt / (PHI * fnv) * frv, fnt)
            u = {'corte': V / (PHI * fnv * AB), 'tracción': T / (PHI * fntp * AB) if T else 0.0,
                 'aplastamiento chapa': V / (PHI * min(1.2 * 11.0 * T_P * 360, 2.4 * D * T_P * 360)),
                 'filete grapa': (math.sqrt((T * Y_B / T_P + Vv)**2 + T**2 + Fz**2) if not tope else math.hypot(Vv, Fz)) / 140 / (PHI * 0.6 * 480 * 0.707 * 6)}
            if pret:   # ISO §6.3.1/6.3.2: rozamiento con la fuerza de apriete reducida por la tracción (cargas sin ν)
                N0 = T / nu; Ta = (F_ISO - N0) * MU * N_PL / NU_T[CASO(lc)]
                u['ISO rozamiento'] = math.hypot(Vv / nu, Fz / nu) / Ta
                u['ISO N_a'] = N0 / NA[CASO(lc)]
            for k, v in u.items():
                if v > peor.get(k, (0,))[0]:
                    peor[k] = (round(v, 3), p.replace('_35', ''), lc, r, yc)
    return peor

for args in (('A tope-grapa 10.9 pretensado', 1040, False, True), ('B intercalada 8.8 sin pretensar', 800, True, False),
             ('C intercalada 10.9 pretensado', 1040, True, True), ('0 tope-grapa 8.8 sin pretensar', 800, False, False)):
    print(args[0], opcion(*args))
print('l_g', LG, 'phi', round(PHI_E, 4), 'N_a kN', {k: round(v / 1e3, 2) for k, v in NA.items()})
