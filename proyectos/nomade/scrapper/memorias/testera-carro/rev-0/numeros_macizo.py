"""Predimensionado del cabezal con el eje macizo del KL2 clavado en la rueda (cabezal_macizo.py). Corre numeros.py con la geometría nueva.
Uso: python3 numeros_macizo.py. No es memoria: sin revisión independiente; faltan fatiga y uniones soldadas.
SUPUESTO: centros de gravedad en el medio de la caja y del motor; material del eje macizo del reductor (Lentax no lo da)."""
import types
from math import pi, sqrt
from pathlib import Path
g = 9.81e-3; AQ = Path(__file__).parent / 'numeros.py'
M, XG, ZG, H, ZT = 113.5, (90 * 83 + 23.5 * 480) / 113.5, 974 - 832.2, 180., 891.5 - 832.2   # KL2 90 kg (723 p. 38) + motor 90 L con freno 23,5; brazo H2; plano de la planchuela
W = M * g
def corre():
    s = AQ.read_text(encoding='utf-8')
    i = s.index('G_MOT, X_MOT, R_BUJ'); j = s.index('   #', i); s = s[:i] + f'G_MOT, X_MOT, R_BUJ, K_BUJ, P_BUJ, X_BUJ, E_RES = {W}, {ZG}, 150., 8.9, 15., {ZT}, 0.' + s[j:]
    i = s.index('fb = 4 * K_BUJ'); j = s.index('if mot else 0.;', i); s = s[:i] + f'fb = (T + {W * XG}) / {H} ' + s[j:]      # tiro de la planchuela, sumado lineal a la vertical (lado seguro)
    for a, b in (('C_, C0, HV = 221., 230.', 'C_, C0, HV = 264., 275.'), ('R + 2.8 * H if H <= .24 * R else .67 * R + 4.2 * H', 'R + 3.1 * H if H <= .22 * R else .67 * R + 4.6 * H'),   # 22216, NSK (RS Online); valores de la variante EAKE4
                 ("gP0['R'] + 4.2 * gP0['H']", "gP0['R'] + 3.0 * gP0['H']")): assert a in s, a; s = s.replace(a, b)
    n = types.ModuleType('n'); n.__file__ = str(AQ); exec(compile(s, 'n', 'exec'), n.__dict__); return n
if __name__ == '__main__':
    n = corre(); T = n.T_PAT; F = (T + W * XG) / H; nu = 1.33; out = []
    def f(t, d, c, u): out.append(d / c); print(f'{t:62} {d:8.1f} / {c:8.1f} {u:5} {d / c:.2f}')
    for c in n.CH:
        if c[0].startswith('Rodam'): f(c[0].replace('22213', '22216'), c[2], c[3], c[4])
    f('Reductor KL2: servicio, 1.8 contra fz', 1.8, 4.0, ''); f('Reductor KL2: rueda patinando contra 2.5 x nominal', T, 2.5 * 414 * 4., 'N·m')
    Fk = T / 25 * 1e3
    f('Chaveta 14 x 9 x 90: aplastamiento, rueda patinando', Fk / (3.5 * 76), .5 * n.FY41, 'MPa')
    f('Chaveta: corte', Fk / (14 * 76), .577 * n.FY41 * .5, 'MPa')
    tau = 16 * T * 1e3 / (pi * 50**3); mb = 32 * W * ZG * 1e6 / (pi * 50**3) / 1e3; vm = sqrt(mb**2 + 3 * tau**2)
    print(f'eje Ø50 del reductor: torsión {tau:.0f}, flexión {mb:.0f}, von Mises {vm:.0f} MPa (material a confirmar por Lentax)')
    f('Carga radial en el eje macizo: peso y planchuela', sqrt(W**2 + F**2) * 100, 1880, 'daN')
    A = pi / 4 * 0; Wc = pi / 32 * (80**4 - 57.6**4) / 80; Rr = n.gR['R'] ; f('Cubo Ø80 en el hombro del rodamiento (von Mises)', sqrt((Rr * 1e3 * 16.5 / Wc)**2 + 3 * (T * 1e3 / (2 * Wc))**2), .6 * 600, 'MPa')
    FY24, FU24 = 235., 360.; Fu = F * nu
    f('Planchuela 50 x 12.7: fluencia', Fu * 1e3 / (50 * 12.7), .9 * FY24, 'MPa'); f('Planchuela: rotura en el agujero', Fu * 1e3 / ((50 - 20) * 12.7), .75 * FU24, 'MPa')
    I = 50 * 12.7**3 / 12; f('Planchuela: pandeo, K 1.2', Fu, .9 * pi**2 * 2e5 * I / (1.2 * 240)**2 / 1e3, 'kN')
    f('Bulón M16 8.8: corte', Fu, 54.29, 'kN'); f('Bulón M16: rozamiento sin deslizar (μ 0.30, 90.5 kN)', Fu, .30 * 90.5, 'kN')
    k = 12 * 2e5 * I / 240**3 / 1e3; print(f'planchuela de costado: {k:.2f} kN/mm; con 0.5 mm, {k * .5:.2f} kN y {3 * 2e5 * 12.7 * .5 / 240**2:.0f} MPa; tiro {F:.1f} kN patinando')
    P = n.gR['R']
    def pared(t, h, P):                                              # empotrada en el cajón y apoyada en la puerta: M = P·a·b·(L+b)/(2L²) = 50·P
        A = t * h + 90 * 6.35; yc = (t * h * h / 2 + 90 * 6.35 * (h + 3.2)) / A; I = t * h**3 / 12 + t * h * (yc - h / 2)**2 + 90 * 6.35 * (h + 3.2 - yc)**2
        return P * 1e3 * 50 / (I / yc)
    f('Pared 19.05 sobre la ranura: flexión', pared(19.05, 138 - 83., P), .9 * n.FY, 'MPa')
    print(f'con pared 12.7: {pared(12.7, 55., P):.0f} MPa; versión de eje hueco (ranura 73, pared 12.7, 36.9 kN): {pared(12.7, 65., 36.9):.0f} MPa')
    f('Planos de la caja: apoyo', P * 1e3 / (34 * 17), .9 * n.FY, 'MPa')
    for a in (100., 150.): print(f'eje macizo rígido por las patas, voladizo {a:.0f}: {3 * 2.05e5 * pi * 50**4 / 64 / (a * a * (a + 161.2)) / 1e3:.0f} kN/mm')
    assert max(out) < 1 and abs(W * 1e3 / 1113.4 - 1) < .001
