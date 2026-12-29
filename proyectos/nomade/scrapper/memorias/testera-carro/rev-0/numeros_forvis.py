"""Testera con partes de FORVIS: 1) testera entera; 2) cabezal comprado y viga nuestra. Uso: python3 -B numeros_forvis.py
PRELIMINAR, sin revisión independiente. Medidas de cabezal: tabla FORVIS (Ø160, Ø250); Ø200 interpolado (S-CR44).
Esfuerzos: RISA V15 (extremos-*.csv, reacciones-*.csv) por numeros_tapas.corre(). El momento propio de la viga es reacción x excentricidad."""
from math import pi, hypot
import numeros_tapas as nt
n = nt.corre()
TAB = {160: dict(vuelo=227.5, G=355., B=125., C=770., D=230., alto=245.), 250: dict(vuelo=300., G=500., B=163., C=880., D=350., alto=365.)}      # vuelo = (B - A)/2 de las testeras M, MV y B
TAB[200] = {k: v + (TAB[250][k] - v) * 40 / 90 for k, v in TAB[160].items()}
MESA, L_BR = 100 + 172.9, 220.                                  # del riel al apoyo de las patas del carro; largo de la brida de la diagonal
FY, FYP = .9 * n.FY, .9 * n.FY36
def cajon(ts, ti, h=220., tw=4.8, b=180., luz=162.):
    """área, módulo vertical (fibra más alejada) y lateral de un cajón de dos almas"""
    p = [(b, ts, ti + h + ts / 2), (2 * tw, h, ti + h / 2), (b, ti, ti / 2)]; A = sum(w * k for w, k, _ in p); y = sum(w * k * z for w, k, z in p) / A
    I = sum(w * k**3 / 12 + w * k * (z - y)**2 for w, k, z in p); xw = (luz + tw) / 2
    return A, I / max(y, ts + h + ti - y), ((ts + ti) * b**3 / 12 + 2 * h * tw * xw**2) / (b / 2)
def viga(xb, d=200, sec=None):
    """peor tensión del cajón en la brida de la diagonal: esfuerzos de RISA, con la reacción a (1250 - xb) y el par del motor de la rueda d"""
    A, W, Wh = sec or cajon(6.35, 4.8)                       # cajón de hoy, cerrado (n.W_V es la zona abierta de la rueda)
    return max((c['Nx'] * 1e3 / A + (abs(c['N']) * (1250 - xb) * 1e3 + max(c['my'], c['mz']) * 1e6 + n.T_CAJ * d / 200 * 1e3) / W + min(c['my'], c['mz']) * 1e6 / Wh, c['v'], c['comb']) for c in n.CJ)
def junta(xj, alto, D, d=16):
    """placa frontal, 4 bulones por fila horizontal extrema (2 filas arriba y 2 abajo): tracción por par de fuerzas, 8.8"""
    z = alto - 60 - 35.; P = []
    for c in n.CJ:
        M = abs(c['N']) * (1250 - xj) * 1e-3 + max(c['my'], c['mz']) + n.T_CAJ * D / 200 * 1e-3; Mh = min(c['my'], c['mz'])
        P.append((M / (z * 1e-3) / 4 + Mh / .2 / 4 + c['Nx'] / 8, abs(c['N']) / 8, M, c['comb']))
    T, V, M, q = max(P); Ab = pi * d * d / 4e3
    ft = .75 * .75 * 800 * Ab; fv = .75 * .45 * 800 * Ab
    m = 45.; s = (4 * T * m * 1e3 / (.9 * n.FY * 90)) ** .5    # placa: voladizo m, ancho tributario 90 por bulón, sin palanca
    return T, V, M, q, T / ft, V / fv, s
if __name__ == '__main__':
    P = 49.2 / 9.80665 * 1e3; mx = max(abs(c['N']) for c in n.CJ); print(f'carga por rueda {P:.0f} kg sin nu; reacción xnu {mx:.1f} kN; par patinando {n.T_CAJ:.0f} N·m; hoy, zona abierta de la rueda, brida en 1103: {viga(1103, 200, (n.A_S, n.W_V, n.W_H))[0] / FY:.2f}')
    for d in (200, 250):
        t = TAB[d]; xj = 1250 + t['vuelo'] - t['G']; xb = xj - 10 - L_BR / 2; s = viga(xb, d); j = junta(xj, t['D'], d)
        print(f"Ø{d}: junta x = {xj:.0f}; tope del cabezal {t['alto']:.0f} sobre el riel contra apoyo {MESA:.0f}; semiancho {t['B']:.0f}; del centro a la punta del motor {t['C']:.0f}; brida de la diagonal: centro {xb:.0f} (hoy 1103), luz a la de columna {xb - L_BR / 2 - 723:.0f}")
        print(f"   viga nuestra: {s[0]:.0f} MPa, uso {s[0] / FY:.2f} ({s[1]} {s[2]}); junta: M {j[2]:.1f} kN·m, 8 M16 8.8: tracción {j[0]:.1f} kN uso {j[4]:.2f}, corte uso {j[5]:.2f}; placa mínima {j[6]:.1f} mm ({j[3]})")
        print(f"   par por rueda en marcha {251 * d / 200:.0f} N·m a {20e3 / pi / d:.1f} rpm; patinando {n.T_CAJ * d / 200:.0f} N·m")
