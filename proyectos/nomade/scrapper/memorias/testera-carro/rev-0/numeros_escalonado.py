"""Predimensionado del cabezal con eje escalonado (cabezal_escalonado.py). Corre numeros.py con la geometría nueva. Uso: python3 numeros_escalonado.py
No es memoria: sin revisión independiente. SUPUESTO: centros de gravedad en el medio de la caja y del motor.
22215: C 238 y C0 244 kN (NSK, RS Online); e, Y3 y Y2 del 22216, más desfavorables."""
import types
from math import pi, sqrt
from pathlib import Path
g = 9.81e-3; AQ = Path(__file__).parent / 'numeros.py'
M = 108.5; XG, ZG, H, ZT = (85 * 83 + 23.5 * 480) / M, 978 - 832.2, 180., 895.5 - 832.2; W = M * g
def corre():
    s = AQ.read_text(encoding='utf-8')
    i = s.index('G_MOT, X_MOT, R_BUJ'); j = s.index('   #', i); s = s[:i] + f'G_MOT, X_MOT, R_BUJ, K_BUJ, P_BUJ, X_BUJ, E_RES = {W}, {ZG}, 150., 8.9, 15., {ZT}, 0.' + s[j:]
    i = s.index('fb = 4 * K_BUJ'); j = s.index('if mot else 0.;', i); s = s[:i] + f'fb = (T + {W * XG}) / {H} ' + s[j:]      # tiro de la planchuela
    for a, b in (('D_CUB, D_ROD, D_PUN = 200., 161.2, 80., 65., 50.', 'D_CUB, D_ROD, D_PUN = 200., 161.2, 80., 75., 50.'), ("('escalon', Ri * 37.5, D_ROD)", "('escalon', Ri * 39., D_ROD)"), ("Rr * 34.7 + Mov, 75.)", "Rr * 34.7 + Mov, 85.)"),
                 ('D_ESP, L_ESP, PCD, N_M12 = 150.', 'D_ESP, L_ESP, PCD, N_M12 = 160.'), ('C_, C0, HV = 221., 230.', 'C_, C0, HV = 238., 244.'), ('R + 2.8 * H if H <= .24 * R else .67 * R + 4.2 * H', 'R + 3.1 * H if H <= .22 * R else .67 * R + 4.6 * H')):
        assert a in s, a; s = s.replace(a, b)
    # reacción con sus dos direcciones: vertical (rueda, empuje lateral, peso) y a lo largo del riel (tracción y planchuela)
    for a, b in (('N = hypot(N, max(Lo, 2 * T / D))', 'Lx = max(Lo, 2 * T / D); N0 = N; N = hypot(N, Lx)'),
                 ('R = N / 2 + H * D / 2 / L + ((G_MOT * (1 + X_MOT / L) + fb * (1 + X_BUJ / L)) if mot else 0.)', 'R = hypot(N0 / 2 + H * D / 2 / L + (G_MOT * (1 + X_MOT / L) if mot else 0.), Lx / 2 + fb * (1 + X_BUJ / L))'),
                 ('mov = (G_MOT * X_MOT + fb * X_BUJ)', 'mov = hypot(G_MOT * X_MOT, fb * X_BUJ)')):
        assert a in s, a; s = s.replace(a, b)
    n = types.ModuleType('n'); n.__file__ = str(AQ); exec(compile(s, 'n', 'exec'), n.__dict__); return n
if __name__ == '__main__':
    n = corre(); T = n.T_PAT; F = (T + W * XG) / H; out = []
    def f(t, d, c, u): out.append(d / c); print(f'{t:62} {d:8.1f} / {c:8.1f} {u:5} {d / c:.2f}')
    for c in n.CH:
        if c[0].startswith(('Eje', 'Cajón', 'Rueda')): f(c[0].replace('22213', '22215').replace('Ø80 a Ø65', 'Ø80 a Ø75').replace('hombro Ø75', 'collar'), c[2], c[3], c[4])
    # rodamientos: el del lado del motor flota (sin empuje); el de la punta toma todo el empuje lateral
    kv = (60 * n.RPM * 40000 / 1e6)**.3; q_ = n.C12
    pf = max(z['r'][0] for z in q_)
    def fijo(z):
        m = z['nu']; Rf = sqrt((z['N'] / m / 2 + z['H'] / m * 100 / n.L)**2 + (max(z['Lo'] / m, 2 * n.T_PLACA / 200 if z['mot'] else 0) / 2)**2); h = z['H'] / m
        return Rf + 3.1 * h if h <= .22 * Rf else .67 * Rf + 4.6 * h
    f('Rodamiento 22215 flotante (lado motor): vida, CMAA clase F', pf * kv, 238., 'kN'); f('Rodamiento 22215 fijo (punta): vida con el empuje lateral', max(map(fijo, q_)) * kv, 238., 'kN')
    f('Rodamiento 22215: carga estática, con empuje', max(z['R'] + 4.6 * z['H'] for z in n.F), 244., 'kN')
    LR = 70 - 22; f('Chaveta de la rueda 22 x 14 x 70: aplastamiento, patinando', T / 40 * 1e3 / (5 * LR), .5 * n.FY41, 'MPa')
    LK = 75.; f('Chaveta del reductor 14 x 9 x 75, puntas rectas: aplastamiento, patinando', T / 25 * 1e3 / (3.5 * LK), .5 * n.FY41, 'MPa')
    P = n.gR['R']; t, h = 12.7, 60.; A = t * h + 90 * 6.35; yc = (t * h * h / 2 + 90 * 6.35 * (h + 3.2)) / A; I = t * h**3 / 12 + t * h * (yc - h / 2)**2 + 90 * 6.35 * (h + 3.2 - yc)**2
    f('Pared 12.7 sobre la ranura: flexión', P * 1e3 * 50 / (I / yc), .9 * n.FY, 'MPa')
    f('Caja: aplastamiento del plano de 34 mm contra la pared 12.7', P * 1e3 / (34 * 12.7), .75 * 1.8 * n.FY, 'MPa')
    z = max(n.F, key=lambda z: max(z['Lo'], 2 * T / 200 if z['mot'] else 0)); Lx = max(z['Lo'], 2 * T / 200 if z['mot'] else 0) / 2 + F * (1 + ZT / n.L)      # peor caja: riel y planchuela sumados
    f('5 M12 8.8 de la caja: deslizamiento a lo largo del riel, con empuje', Lx, .85 * .3 * (5 * 47. - n.gH['H']), 'kN')
    f('4 M8 8.8 de la tapa: empuje lateral', n.gH['H'], 4 * .75 * .75 * 800 * pi * 16 / 1e3, 'kN')
    Q = 3 * .5 * 640 * 58 / 1e3; f(f'Placa de la punta 16 mm: flexión con apriete de {Q:.0f} kN', 6 * Q * 1e3 / (4 * pi) * .888 / 16**2 / .78, .9 * n.FY, 'MPa')      # placa apoyada en radio 40, carga en radio 24; resta los 3 agujeros
    Hm = n.gH['H']; f('Placa de la punta: 3 M10 8.8 con el empuje lateral (tracción)', Hm, 3 * .75 * .75 * 800 * pi * 25 / 1e3, 'kN'); f('Collar y casquillo: apoyo del empuje', Hm * 1e3 / (pi / 4 * (85**2 - 82**2)), .5 * 600, 'MPa')
    print(f'empuje lateral {Hm:.1f} kN (xnu); planchuela {F:.1f} kN patinando; par patinando {T:.0f} N·m; peor uso {max(out):.2f}')
