"""Cierre de los espesores «a verificar» de la testera final (testera_final.py) con los esfuerzos de RISA V14 (20 dic).
Dimensionamiento de detalle (D-CR, 18 dic): esfuerzos de RISA tal cual (×ν), contra Rp0,2 sin dividir (ISO 5049-1 §5.3)
o contra las tablas ISO de bulones pretensados (§6.3, tablas 12, 13 y 16, vía dim_v10.fila_hsfg). Una combinación por chequeo.
Geometría: STEP V3 (cad20/T.json) y CAMBIOS-CAD.md. Marco: x a lo largo del riel, y vertical, z transversal (mm).

Uso: python testera_cierre.py [T14 P14]  ->  imprime la tabla y escribe testera_cierre.json
"""
import json, math, os, sys
import numpy as np
import v10, demandas_v10 as D
import dim_v10 as DV

H = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
# almas TT-24/25 de 4,8 con 162 libres entre caras: luz entre ejes de almas
L_ALMAS = 162 + 4.8
# bloque DRS 200 B (STEP V3): z 685–815 (130 de ancho), x 1080–1420 (340 de largo); apoya su cara superior contra el inserto
B_BLOQUE, L_BLOQUE = 130.0, 340.0
T_INS = IN / 2                       # TT-18I ½″
# M16 de los tacos (CAMBIOS-CAD): columna 4 × M16 en 150 (x) × 90 (z); diagonal 4 × M16 en 190 (x) × 90 (z)
PAT = {'columna': (150.0, 90.0), 'diagonal': (190.0, 90.0)}
# garra (STEP V3): placa TT-11 en z 842–867, labio TT-12 de 82 × 260, sale 57 mm hacia adentro de la cara de la placa
T_LABIO, B_LABIO, A_LABIO = 5 * IN / 8, 260.0, 57.0
RUEDAS = ('N1', 'N2', 'N73', 'N74')
COLUMNAS = ('M5', 'M6', 'M21', 'M22')
DIAGONALES = ('M169', 'M170', 'M171', 'M172')


def inserto(var):
    """TT-18I: franja de 340 (largo del bloque) simplemente apoyada en las almas (luz 166,8), carga R repartida en 130 centrados.
    M = R/2 · (L/2 − b/4). Conservador: no cuenta el empotramiento de la soldadura a las almas."""
    L = D.LC_TENSION(var)
    r = max((x for x in v10.leer(var)['reac'] if x[0] in L and x[1] in RUEDAS), key=lambda x: x[3])
    R, comb = r[3], L[r[0]]; nu = D.NU(comb)
    M = R * 1e3 / 2 * (L_ALMAS / 2 - B_BLOQUE / 4)
    sig = M / (L_BLOQUE * T_INS ** 2 / 6)
    DV.fila('TT-18I inserto ½″', f'flexión bajo el bloque, rueda {r[1]} R = {R:.1f} kN', var, comb, nu, sig, DV.FY(T_INS), 'MPa',
            'ISO 5049-1 §5.3 (σ ×ν contra Rp0,2)', 'franja 340, apoyos simples en las almas (luz 166,8), carga en 130')


def bulones_bloque(var):
    """4 M16 de arriba del bloque DRS (10.9 pretensados): corte = |X, Z| de la rueda / 4; tracción = levantamiento / 4."""
    L = D.LC_TENSION(var)
    r = max((x for x in v10.leer(var)['reac'] if x[0] in L and x[1] in RUEDAS), key=lambda x: math.hypot(x[2], x[4]))
    comb = L[r[0]]; nu = D.NU(comb)
    DV.fila_hsfg('Bloque DRS, 4 M16', f'rueda {r[1]}, |X,Z| = {math.hypot(r[2], r[4]):.1f} kN', var, comb, nu,
                 math.hypot(r[2], r[4]) / 4, max(-r[3], 0) / 4, d=16)


def taco(var, barras, tipo):
    """Grupo de 4 M16 roscados al taco: reparto elástico conservador (momentos sumados en valor absoluto sobre la palanca
    de cada eje; torsión por r/Σr²). Fuerzas en el extremo de la barra sobre la testera (sección 5)."""
    dx, dz = PAT[tipo]; r = math.hypot(dx, dz) / 2; J = 4 * r ** 2
    L = D.LC_TENSION(var); mejor = None
    for m in barras:
        _, _, x, y, z = D.ejes_locales(var, m)
        for e in v10.esf(var, m):
            if e[0] not in L or e[1] != 5:
                continue
            N, Vy, Vz, T, My, Mz = e[2:8]
            F = -N * x + Vy * y + Vz * z                     # fuerza de la barra sobre el taco (+N compresión empuja)
            Mg = T * x + My * y + Mz * z                     # momento global (kN·m)
            up = max(-F[1], 0) if x[1] < 0 else max(F[1], 0)  # x apunta hacia la testera en las columnas y diagonales
            Nb = up / 4 + abs(Mg[0]) * 1e3 / (2 * dz) + abs(Mg[2]) * 1e3 / (2 * dx)
            Vb = math.hypot(F[0], F[2]) / 4 + abs(Mg[1]) * 1e3 * r / J
            u = Vb / ((DV.F_M16 - max(Nb, 0) / D.NU(L[e[0]])) * DV.MU / DV.NU_T[D.NU(L[e[0]])] * D.NU(L[e[0]]))
            if mejor is None or u > mejor[0]:
                mejor = (u, m, L[e[0]], Vb, Nb)
    u, m, comb, Vb, Nb = mejor
    DV.fila_hsfg(f'Taco de {tipo}, 4 M16', f'barra {m}', var, comb, D.NU(comb), Vb, Nb, d=16)
    return mejor


def garra(var):
    """Labio TT-12: ménsula de 57 mm con el levantamiento de la rueda (combinaciones VU, las de vuelco; ν 1,2 de su caso III)."""
    R = v10.leer(var); Lc = R['lc']
    r = min((x for x in R['reac'] if x[1] in RUEDAS), key=lambda x: x[3])
    F = max(-r[3], 0); comb = Lc[r[0]]
    sig = F * 1e3 * A_LABIO / (B_LABIO * T_LABIO ** 2 / 6)
    DV.fila('TT-11/12 garra ⅝″', f'labio, levantamiento rueda {r[1]} = {F:.2f} kN', var, comb, 1.2, sig, DV.FY(T_LABIO), 'MPa',
            'ISO 5049-1 §5.3', 'ménsula de 57 mm, ancho 260; la placa TT-11 y la chapa de extremo TT-10 llevan la misma fuerza')


def ala_bajo_taco(var, barras, tipo, t, b_x):
    """Ala bajo el taco (TT-18 ¼″ en la columna, TT-18I ½″ en la diagonal): franja del largo del taco, apoyos simples en las
    almas (luz 166,8), compresión vertical de la barra repartida en los 150 del taco. Pesimista: el taco de 22–28 mm es casi
    rígido y lleva la carga a sus bordes, junto a las almas."""
    L = D.LC_TENSION(var); best = None
    for m in barras:
        _, _, x, _, _ = D.ejes_locales(var, m)
        for e in v10.esf(var, m):
            if e[0] in L and e[1] == 5 and (best is None or e[2] * abs(x[1]) > best[0]):
                best = (e[2] * abs(x[1]), m, L[e[0]])
    F, m, comb = best
    sig = F * 1e3 / 2 * (L_ALMAS / 2 - 150 / 4) / (b_x * t ** 2 / 6)
    DV.fila(f'Ala bajo el taco de {tipo}', f'barra {m}, compresión vertical {F:.1f} kN', var, comb, D.NU(comb), sig, DV.FY(t), 'MPa',
            'ISO 5049-1 §5.3', f'franja {b_x:g}, apoyos simples en las almas, carga en 150')


def chapa_extremo(var):
    """TT-10 ⅜″ × 180: lleva el levantamiento de la garra a la caja; ménsula de 104 mm (labio y −191 a fondo de la caja y −87)."""
    R = v10.leer(var); r = min((x for x in R['reac'] if x[1] in RUEDAS), key=lambda x: x[3])
    F = max(-r[3], 0); t = 3 * IN / 8
    sig = F * 1e3 * 104 / (180 * t ** 2 / 6)
    DV.fila('TT-10 chapa de extremo ⅜″', f'levantamiento de la garra {F:.2f} kN', var, R['lc'][r[0]], 1.2, sig, DV.FY(t), 'MPa',
            'ISO 5049-1 §5.3', 'sola, sin contar la placa de la garra TT-11 soldada a la caja')


def soporte_motor_base():
    """TT-23 ½″ (respaldo, x 1130–1370) y TT-16 ⅝″ (lateral exterior del bloque, x 1080–1420, detrás de TT-23).
    Momento de la ménsula de soporte_motor.py (par con variador 2 × M2 + peso 72 kg, S-CR11; no sale de RISA, ν = 1).
    TT-23 sola en voladizo (cota superior, sin contar que va soldada contra TT-16). TT-16: la cupla entra por la soldadura
    superior de TT-23 (y = 70) y por el ala inferior (y = −87), brazo 157; franja de 240 entre alas (luz 225), carga a 68 del ala."""
    import soporte_motor as SM
    t23, t16 = IN / 2, 5 * IN / 8
    DV.fila('TT-23 base ½″', f'ménsula del motor, M = {SM.M / 1e6:.2f} kN·m', 'T/P', 'motor', 1.0, SM.M / (240 * t23 ** 2 / 6), DV.FY(t23),
            'MPa', 'ISO 5049-1 §5.3', 'TT-23 sola en voladizo: cota superior')
    P = SM.M / 157; Mw = P * 68 * 157 / 225
    DV.fila('TT-16 ⅝″ detrás del motor', f'cupla {P / 1e3:.1f} kN fuera del plano', 'T/P', 'motor', 1.0, Mw / (240 * t16 ** 2 / 6), DV.FY(t16),
            'MPa', 'ISO 5049-1 §5.3', 'franja 240, apoyos simples en las alas (luz 225)')


if __name__ == '__main__':
    for var in sys.argv[1:] or ('T14', 'P14'):
        inserto(var); bulones_bloque(var); taco(var, COLUMNAS, 'columna'); taco(var, DIAGONALES, 'diagonal'); garra(var)
        ala_bajo_taco(var, COLUMNAS, 'columna', IN / 4, 200); ala_bajo_taco(var, DIAGONALES, 'diagonal', T_INS, 240); chapa_extremo(var)
    soporte_motor_base()
    for f in DV.FILAS:
        print(f"{f['var']:4} {f['item'][:24]:24} {f['chequeo'][:52]:52} {f['comb']:9} dem×ν {f['dem_nu']:8} cap {f['cap']:7} {f['unidad']:3} uso {f['uso']:.2f} {f['estado']}")
    json.dump(DV.FILAS, open(os.path.join(H, 'testera_cierre.json'), 'w'), ensure_ascii=False, indent=1)
    assert abs(L_ALMAS / 2 - B_BLOQUE / 4 - 50.9) < 0.1     # brazo del inserto (mm)
