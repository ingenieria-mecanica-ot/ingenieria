"""Perfiles de revolución del cabezal: (z desde el centro del riel, radio), en mm. `python perfiles.py` los controla por Pappus contra piezas.csv."""
import math
Z_RI, Z_RE, Z_SEE, A_, ZC, ZF, ZD = -53.4, 55.4, -86.4, -94.4, 156.4, 356.4, 96.4      # rodamientos, anillo, punta del lado de la vía, cara del KL2, puntas del eje motriz y del conducido
PERFIL = {
    'RU1': [(-35, 42.5), (-35, 65), (-27.5, 65), (-27.5, 85), (-52.5, 85), (-52.5, 114), (-32.5, 114), (-32.5, 100), (32.5, 100), (32.5, 114), (52.5, 114), (52.5, 85), (27.5, 85), (27.5, 65), (35, 65), (35, 42.5)],
    'EJ1': [(A_, 0), (A_, 40), (Z_SEE - 2.65, 40), (Z_SEE - 2.65, 38.25), (Z_SEE, 38.25), (Z_SEE, 40), (-33, 40), (-33, 42.5), (35, 42.5), (35, 50), (40, 50), (40, 45), (Z_RE, 45), (Z_RE, 40), (87.8, 40), (87.8, 30), (154.4, 30), (154.4, 25), (ZF, 25), (ZF, 0)],
    'EJ2': [(A_, 0), (A_, 40), (Z_SEE - 2.65, 40), (Z_SEE - 2.65, 38.25), (Z_SEE, 38.25), (Z_SEE, 40), (-33, 40), (-33, 42.5), (35, 42.5), (35, 50), (40, 50), (40, 45), (Z_RE, 45), (Z_RE, 40), (88.4, 40), (88.4, 38.25), (91.05, 38.25), (91.05, 40), (ZD, 40), (ZD, 0)],
    'AL1': [(-93, 70), (-93, 111), (-81, 111), (-81, 80), (-41.4, 80), (-41.4, 55), (-51.4, 55), (-51.4, 64), (Z_RI, 64), (Z_RI, 70)],
    'TP1': [(-105, 0), (-105, 111), (-93, 111), (-93, 69.9), (-86.6, 69.9), (-86.6, 64), (-99, 64), (-99, 0)],
    'TP2': [(93, 46), (95, 46), (95, 55), (105, 55), (105, 111), (93, 111), (93, 69.9), (90.4, 69.9), (90.4, 64), (93, 64)],
    'TP3': [(105, 0), (105, 111), (93, 111), (93, 69.9), (90.4, 69.9), (90.4, 64), (99, 64), (99, 0)],
    'CQ1': [(Z_RI, 40), (Z_RI, 45), (-35, 45), (-35, 40)],
    'CQ2': [(88.4, 30), (88.4, 45), (ZC, 45), (ZC, 30)]}


def pappus(P):
    s = 0.
    for (z0, r0), (z1, r1) in zip(P, P[1:] + P[:1]): s += (z1 - z0) * (r0 * r0 + r0 * r1 + r1 * r1) / 3
    return abs(s) * math.pi


if __name__ == '__main__':
    seg = lambda R, h: R * R * math.acos(h / R) - h * math.sqrt(R * R - h * h)          # área de segmento circular
    franja = lambda R, b, y0: 2 * (b / 2 * math.sqrt(R * R - b * b / 4) + R * R * math.asin(b / 2 / R)) / 2 - b * y0      # |x| < b/2, y > y0, dentro del círculo
    ranura = franja(42.5, 22, 33.5) * 34 + sum(franja(42.5, 2 * math.sqrt(121 - u * u), 33.5) * .11 for u in [(i + .5) * .11 for i in range(100)]) * 2
    ag6, roscaE = lambda t: 6 * math.pi * 6.75 ** 2 * t, math.pi * 49 * 35
    quita = {'RU1': 4 * math.pi * 4.25 ** 2 * 25 + (22 * 47.9 - (11 * math.sqrt(42.5 ** 2 - 121) + 42.5 ** 2 * math.asin(11 / 42.5))) * 70, 'EJ1': ranura + 2 * roscaE + math.pi * 49 * 5 + franja(25, 14, 19.5) * 75, 'EJ2': ranura + roscaE, 'AL1': ag6(12), 'TP1': ag6(12), 'TP2': ag6(12), 'TP3': ag6(12)}
    paquete = {'RU1': 2327415, 'EJ1': 1551759, 'EJ2': 1020499, 'AL1': 520026, 'TP1': 392861, 'TP2': 352309, 'TP3': 383430, 'CQ1': 24567, 'CQ2': 240332}
    for k, P in PERFIL.items():
        v = pappus(P) - quita.get(k, 0); print(k, round(v), paquete[k], f'{(v / paquete[k] - 1) * 100:+.3f} %'); assert abs(v / paquete[k] - 1) < .001, k
