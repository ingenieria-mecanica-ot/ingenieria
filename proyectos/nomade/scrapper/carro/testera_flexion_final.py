"""Testera final del carro: flexión y corte con los esfuerzos de RISA V12 (barras M2 y M4, tubo 160×160×4,8 en el modelo).

Estimación de dimensionamiento con los esfuerzos tal cual los reporta RISA (×ν), contra la sección de chapas de
testera_final.py. No es la verificación por norma (la cierra la memoria de la testera con la corrida V14).
Secciones: cajón cerrado entre x = ±1070 (ala sup. TT-18 ¼″, almas 4,8 × 220, ala inf. TT-03 4,8) y cajón abierto
en la rueda (inserto TT-18I ½″ + almas, sin ala inferior; el bloque DRS no se cuenta). Ejes del modelo: no se
asigna My/Mz a vertical/horizontal; se toma el peor de los dos repartos (lado seguro).
Criterio ISO 5049-1 (D-65): σ ×ν ≤ Rp0,2 = 235 MPa (F-24, U 500-42); corte τ ≤ 235/√3.
"""
import math, sys
import v10, demandas_v10 as D

FY = 235.0
BW, HW, TW = 180.0, 220.0, 4.8
BI = 162.0                                   # luz entre almas


def seccion(t_sup, t_inf):
    """Área, Wv (flexión vertical, fibra más alejada) y Wh (lateral) de un cajón de 2 almas a BI de luz."""
    partes = [(BW, t_sup, t_inf + HW + t_sup / 2)] + [(TW, HW, t_inf + HW / 2)] * 2
    if t_inf:
        partes.append((BW, t_inf, t_inf / 2))
    A = sum(b * h for b, h, _ in partes)
    yc = sum(b * h * y for b, h, y in partes) / A
    I = sum(b * h ** 3 / 12 + b * h * (y - yc) ** 2 for b, h, y in partes)
    H = t_inf + HW + t_sup
    Wv = I / max(yc, H - yc)
    xw = BI / 2 + TW / 2                      # eje de cada alma
    Ih = t_sup * BW ** 3 / 12 + t_inf * BW ** 3 / 12 + 2 * (HW * TW ** 3 / 12 + HW * TW * xw ** 2)
    return A, Wv, Ih / (BW / 2)


SEC = {'cerrado (entre ruedas)': seccion(25.4 / 4, 4.8), 'abierto (en la rueda)': seccion(25.4 / 2, 0.0)}


def peor(var, m, secs):
    L = D.LC_TENSION(var); best = None
    for lc, s, N, Vy, Vz, T, My, Mz in v10.esf(var, m):
        if lc not in L or s not in secs:
            continue
        A, Wv, Wh = SEC['abierto (en la rueda)' if s in (1, 5) else 'cerrado (entre ruedas)']
        sig = abs(N) * 1e3 / A + max(abs(My) / Wv + abs(Mz) / Wh, abs(Mz) / Wv + abs(My) / Wh) * 1e6
        tau = math.hypot(Vy, Vz) * 1e3 / (2 * TW * HW)
        if best is None or sig > best[0]:
            best = (sig, tau, L[lc], s, N, My, Mz)
    return best


if __name__ == '__main__':
    for k, (A, Wv, Wh) in SEC.items():
        print(f'{k}: A = {A:.0f} mm² ; Wv = {Wv / 1e3:.0f} cm³ ; Wh = {Wh / 1e3:.0f} cm³')
    for var in sys.argv[1:] or ('T12', 'P12'):
        for m in ('M2', 'M4'):
            for nombre, secs in (('rueda', (1, 5)), ('tramo', (2, 3, 4))):
                s, t, c, sec, N, My, Mz = peor(var, m, secs)
                print(f'{var} {m} {nombre}: σ = {s:.0f} MPa (uso {s / FY:.2f}) ; τ = {t:.0f} MPa ; {c} sec {sec} N {N:.1f} kN My {My:.2f} Mz {Mz:.2f} kN·m')
    assert SEC['cerrado (entre ruedas)'][1] > SEC['abierto (en la rueda)'][1] * 0.5
