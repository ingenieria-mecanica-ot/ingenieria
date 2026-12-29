"""Predimensionado del cabezal de la testera del carro del redler (rueda, eje, rodamientos, accionamiento).
Norma: CMAA 70-2015 (leída el 28 dic 2026: 2.8, 3.4, 4.1, 4.8.2, 4.11.4, 4.13). Cargas: RISA V22 (carro sobre el puente), sin nu.
Es PREDIMENSIONADO: no reemplaza a la memoria. Uso: python3 predim.py"""
import json
from math import pi, sqrt
from pathlib import Path
H0 = Path(__file__).resolve().parent
d = json.load(open(H0.parents[1] / '_cargas-v22/carro.json'))
IN, KN = 25.4, 4.4482216e-3            # mm/in ; kN/lbf
RUE = {'M508': 'x-, z+750 motriz', 'M511': 'x+, z+750 motriz', 'M509': 'x-, z-750 libre', 'M510': 'x+, z-750 libre'}
nu = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2
CASO12 = [*range(8, 54), *range(97, 133)]
# --- geometría propuesta (mm)
D, L_BARRA, R_CANTO = 200., 57.15, 3.  # rueda; barra 2 1/4"; radio de canto S-041
L = 158.                               # entre centros de rodamientos (centrados en las paredes z 672 y 830)
D_CUBO, D_ROD, D_PUNTA = 75., 65., 50. # eje: asiento de rueda, de rodamiento, punta (eje hueco Lentax 50)
W_MOT, X_MOT = 101 * 9.81e-3, 270.     # kN (peso del CAD, mayor que 55-72 kg informados); mm desde el rodamiento
N_MOT, P_MOT, I_RED = 1420., 1.5, 44.23
BRAZO, X_BR = 165., 115.               # brazo de reacción propuesto; mm desde el rodamiento al plano medio de la caja (a ver con Lentax)
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)

# --- cargas por rueda y combinación (casos I y II, sin nu); empuje = |V_Z| + giro (I-T5, como rueda-riel-carro rev-5)
filas = []
for p in d:
    for lc in CASO12:
        if str(lc) not in d[p]['E']['M508']: continue
        e = {m: [x / nu(lc) for x in d[p]['E'][m][str(lc)]['I']] for m in RUE}
        hg = 0.
        if lc in TRAS:
            sg = 1. if sum(v[1] for v in e.values()) >= 0 else -1.
            hg = abs(sum(e[m][1] for m in ('M509', 'M510')) + sg * .03 * sum(e[m][0] for m in ('M509', 'M510'))) * 1.5 / 2.5
        for m in RUE:
            filas.append(dict(m=m, lc=lc, p=p, N=e[m][0], H=abs(e[m][2]) + hg))
T = 9550 * P_MOT / N_MOT * I_RED * 1e-3      # kN·m en el eje, placa del motor sin descontar rendimiento
T_mm = T * 1e3                               # kN·mm
F_BR = T_mm / BRAZO

def eje(f):
    """momentos (kN·mm): centro del cubo y rodamiento lado motor; reacciones (kN)"""
    mot = f['m'] in ('M508', 'M511')
    Mov = (W_MOT * X_MOT + F_BR * X_BR) if mot else 0.
    Mc = f['N'] * L / 4 + f['H'] * D / 2 / 2 + Mov / 2      # sumados con el mismo signo: lado seguro
    Rmax = f['N'] / 2 + f['H'] * D / 2 / L + (W_MOT * (1 + X_MOT / L) + F_BR * (1 + X_BR / L) if mot else 0.)
    return Mc, Mov, Rmax
W = lambda x: pi * x**3 / 32
for f in filas:
    f['Mc'], f['Mov'], f['R'] = eje(f)
gN = max(filas, key=lambda f: f['N']); gH = max(filas, key=lambda f: f['H']); gM = max(filas, key=lambda f: f['Mc']); gR = max(filas, key=lambda f: f['R'])
for k, f in (('N max', gN), ('H max', gH), ('M max', gM), ('R max', gR)):
    print(f"{k}: N {f['N']:.1f} H {f['H']:.1f} kN  Mc {f['Mc']/1e3:.2f} kN·m  R {f['R']:.1f} kN | {RUE[f['m']]} LC {f['lc']} {f['p']}")

# --- 1. rueda, CMAA 4.13.3
We = (L_BARRA - 2 * R_CANTO) / IN
K = lambda b: 5 * b if b <= 260 else 1300 * (b / 260)**.33
assert abs(10 * 1.25 * K(260) - 16250) < 1          # control contra la tabla 4.13.3-4 (Ø10, ASCE 40, 260 BHN)
assert abs(8 * 1.25 * K(320) - 13900) < 60          # idem 320 BHN
SM = dict(D=1.12, E=1.25, F=1.45)
print(f"\nW ef {We:.3f} in")
for DD in (160., 200., 250.):
    n = 20e3 / pi / DD
    Cs = (1 + (n - 31.5) / 360)**2 if n <= 31.5 else 1 + (n - 31.5) / 328.5
    for b in (200, 262):
        P = DD / IN * We * K(b) * KN
        print(f"Ø{DD:.0f} {b} BHN n {n:.1f} rpm Cs {Cs:.3f} P {P:.1f} kN | uso (Kwt=1) " + '  '.join(f"{c}: {gN['N']*max(1*Cs*s, .95)/P:.2f}" for c, s in SM.items()))
# --- 2. eje, CMAA 4.11.4
KC = dict(E=1.125, F=1.25)
print(f"\nT placa {T_mm:.0f} N·m  fuerza en brazo {F_BR:.2f} kN")
mot = max((f for f in filas if f['m'] in ('M508', 'M511')), key=lambda f: f['Mc'])
secs = {'cubo Ø75': (mot['Mc'], D_CUBO), 'rodamiento Ø65 (borde, 16 mm)': (mot['R'] * 16 + mot['Mov'], D_ROD), 'punta Ø50': (mot['Mov'], D_PUNTA)}
for mat, su, ksc in (('SAE 1045 (Rm 570)', 570, .75), ('SAE 4140 bonificado (Rm 850, a exigir)', 850, 1.0)):
    for s, (M, dd) in secs.items():
        sb = M * 1e3 / W(dd); tt = T_mm * 1e3 / (2 * W(dd)); sc = sqrt(sb**2 + 3 * tt**2)
        se = .36 * su * ksc / KC['F']
        print(f"{mat} | {s}: sB {sb:.0f} tT {tt:.0f} comb {sc:.0f} MPa; estático {sc/(su/5):.2f}; K de fatiga admisible clase F {se/sc:.2f}")
# --- 3. rodamientos, CMAA 4.8.2 (rodillos, exponente 10/3); axial entero en uno
n = 20e3 / pi / D
C, E_, Y_LE, Y_GT = 221., .24, 2.8, 4.2      # NSK 22213EAE4C3 (65x120x31), hoja de datos en docs.rs-online.com, leída 28 dic 2026
def Preq(f): return f['R'] + Y_LE * f['H'] if f['H'] <= E_ * f['R'] else .67 * f['R'] + Y_GT * f['H']
g = max(filas, key=Preq); P = Preq(g); L10h = (C / P)**(10 / 3) * 1e6 / 60 / n
print(f"\nrodamiento 22213: P {P:.1f} kN (R {g['R']:.1f}, H {g['H']:.1f}, LC {g['lc']}); L10 {L10h:.0f} h")
for h, c in ((20000, 'E'), (40000, 'F')): print(f"clase {c} {h} h: C min {P*(60*n*h/1e6)**.3:.0f} kN, uso {P*(60*n*h/1e6)**.3/C:.2f}")
# --- 4. caída si falla el eje, CMAA 3.6.3
print('\ncaída hasta apoyar el cajón en la barra', 100 - 87, 'mm <= 25,4')
