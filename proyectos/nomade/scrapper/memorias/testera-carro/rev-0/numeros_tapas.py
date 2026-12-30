"""Predimensionado del cabezal con alojamientos embutidos (cabezal_tapas.py). Corre numeros.py con la geometría nueva. Uso: python3 numeros_tapas.py
No es memoria: sin revisión independiente. SUPUESTO: centros de gravedad en el medio de la caja y del motor.
22216: C 264, C0 275 kN, e 0.22, Y3 3.1, Y2 4.6 (NSK)."""
import types
from math import pi, sqrt
from pathlib import Path
g = 9.81e-3; AQ = Path(__file__).parent / 'numeros.py'
M = 108.5; XG, ZG, ZB = (85 * 83 + 23.5 * 480) / M, 1013 - 819.9, 906.4 - 846.95; W = M * g; RS, RA, MR, MB, MP = 11.0, 1.0, .89, 1.17, .56      # fuerza del soporte sobre el eje: por la carga y el par, y por el armado, kN; MR y MB: momento del reductor sobre el eje, en el rodamiento de afuera y en la boca del eje hueco, con el empuje a lo largo que toma el soporte, kN·m (ver «Soporte del reductor» en rev-1/calculo.py)
# ZB: del plano de la placa del soporte (z 846.95) a la cara del eje hueco; hasta el rodamiento hay 27.05. Los dos momentos son de signo contrario: vale el mayor
def hombro(D, d, r=1.5):
    """Kt a flexión y Kts a torsión de un escalón de eje: Peterson 3.ª ed., gráficos 3.10 y 3.12 (la torsión, para t/r de 0.25 a 4)."""
    t = (D - d) / 2; h = t / r; q = sqrt(h); x = 2 * t / D; assert .1 <= h <= 20
    c = (.947 + 1.206*q - .131*h, .022 - 3.405*q + .915*h, .869 + 1.777*q - .555*h, -.810 + .422*q - .260*h) if h <= 2 else (1.232 + .832*q - .008*h, -3.813 + .968*q - .260*h, 7.423 - 4.868*q + .869*h, -3.839 + 3.070*q - .600*h)
    s = (.905 + .783*q - .075*h, -.437 - 1.969*q + .553*h, 1.557 + 1.073*q - .578*h, -1.061 + .171*q + .086*h)
    return tuple(sum(a * x**i for i, a in enumerate(k)) for k in (c, s))
R_CH = 1.                                                         # radio del fondo del chavetero del reductor, mm: r/d = 0.02, el de los gráficos 5.1 y 5.2
KP = dict(cubo=(3.9, 3.9), escalon=hombro(85., 80.), hombro=hombro(100., 90.), rodamiento=(3.9, 3.9), punta=(2.20, 3.0), cambio=hombro(60., 50.))      # aro calado: Peterson tabla 5.1, caso 2b; chavetero: gráficos 5.1 y 5.2 y Shigley 11.ª, tabla 7-1
def corre():
    s = AQ.read_text(encoding='utf-8')
    i = s.index('G_MOT, X_MOT, R_BUJ'); j = s.index('   #', i); s = s[:i] + f'G_MOT, X_MOT, R_BUJ, K_BUJ, P_BUJ, X_BUJ, E_RES = {W}, {ZG}, 150., 8.9, 15., {ZB}, 0.' + s[j:]
    i = s.index('fb = 4 * K_BUJ'); j = s.index('if mot else 0.;', i); s = s[:i] + f'fb = {RS + RA} ' + s[j:]      # fuerza vertical del soporte sobre el eje, en el plano de la chapa del brazo
    for a, b in (('D_CUB, D_ROD, D_PUN = 200., 161.2, 80., 65., 50.', 'D_CUB, D_ROD, D_PUN = 200., 139.8, 85., 80., 50.'), ("('escalon', Ri * 37.5, D_ROD)", "('escalon', Ri * 39., D_ROD)"), ("Rr * 34.7 + Mov, 75.)", "Rr * 34.7 + Mov, 90.)"), ('Rr * 15.5 + Mov', 'Rr * 16.5 + Mov'),
                 ('D_ESP, L_ESP, PCD, N_M12 = 150.', 'D_ESP, L_ESP, PCD, N_M12 = 160.'), ('C_, C0, HV = 221., 230.', 'C_, C0, HV = 264., 275.'), ('R + 2.8 * H if H <= .24 * R else .67 * R + 4.2 * H', 'R + 3.1 * H if H <= .22 * R else .67 * R + 4.6 * H')):
        assert a in s, a; s = s.replace(a, b)
    # reacción con sus dos direcciones: vertical (rueda, empuje lateral, peso del reductor) y a lo largo del riel (tracción). El par del reductor sale por el soporte como cupla: no carga el eje
    for a, b in (('N = hypot(N, max(Lo, 2 * T / D))', 'Lx = max(Lo, 2 * T / D); N0 = N; N = hypot(N, Lx)'),
                 ('R = N / 2 + H * D / 2 / L + ((G_MOT * (1 + X_MOT / L) + fb * (1 + X_BUJ / L)) if mot else 0.)', 'R = hypot(N0 / 2 + H * D / 2 / L + (K_ * RA_ if mot else 0.) + (K_ * MR_ / L if mot else 0.), Lx / 2)'.replace('RA_', str(RS + RA)).replace('MR_', str(MR * 1e3))),
                 ("f['Mov'] / n, f['fb'] / n)", f"{MP * 1e3} if f['mot'] else 0., f['fb'] / n)"),      # rueda patinando: el rozamiento se agota a lo largo del riel y no hay empuje lateral de oblicuidad; MP es el momento de ese caso
                 ('mov = (G_MOT * X_MOT + fb * X_BUJ)', f'mov = K_ * {max(MR, MB) * 1e3}'),
                 ('def reac(N, H, T, Lo):', 'def reac(N, H, T, Lo, K_=1.):'), ("f['Nr'] = reac(N, H, T, Lo)", "f['Nr'] = reac(N, H, T, Lo, nu(lc))"),      # K_: el nu de la combinación, también en el peso y en la fuerza del soporte
                 ('9550 * 1.5 / 1420 * 44.23', '9550 * 1.5 / 1410 * 42.72')):      # KL2 de 33 rpm, Lentax 723, pág. 20
        assert a in s, a; s = s.replace(a, b)
    i = s.index("KFAT = {"); j = s.index('}', i) + 1; s = s[:i] + f'KFAT = {KP!r}' + s[j:]
    a = 'FY20, FU, FY36, FU36, FEXX = 235., 225., 360., 355.'; assert a in s; s = s.replace(a, a.replace('355.', '345.'))      # F-36 de 16 a 40 mm
    n = types.ModuleType('n'); n.__file__ = str(AQ); exec(compile(s, 'n', 'exec'), n.__dict__); return n
if __name__ == '__main__':
    n = corre(); T = n.T_PAT; out = []
    def f(t, d, c, u): out.append(d / c); print(f'{t:62} {d:8.1f} / {c:8.1f} {u:5} {d / c:.2f}')
    for c in n.CH:
        if c[0].startswith(('Eje', 'Cajón', 'Rueda', 'Lateral: a', 'Lateral: d', 'Lateral: fl', 'Alma', 'Bulones M12 de la caja', 'Cordón lateral')): f(c[0].replace('22213', '22216').replace('Ø80 a Ø65', 'Ø85 a Ø80').replace('hombro Ø75', 'collar'), c[2], c[3], c[4])
    # rodamientos: el del lado del motor flota (sin empuje); el de la punta toma todo el empuje lateral
    kv = (60 * n.RPM * 40000 / 1e6)**.3; q_ = n.C12
    pf = max(z['r'][0] for z in q_)
    def fijo(z):
        m = z['nu']; Rf = sqrt((z['N'] / m * .5 + (MR * 1e3 / n.L if z['mot'] else 0.) + z['H'] / m * 100 / n.L)**2 + (max(z['Lo'] / m, 2 * n.T_PLACA / 200 if z['mot'] else 0) / 2)**2); h = z['H'] / m
        return Rf + 3.1 * h if h <= .22 * Rf else .67 * Rf + 4.6 * h
    f('Rodamiento 22216 flotante (lado motor): vida, CMAA clase F', pf * kv, 264., 'kN'); f('Rodamiento 22216 fijo (punta): vida con el empuje lateral', max(map(fijo, q_)) * kv, 264., 'kN')
    f('Rodamiento 22216: carga estática, con empuje', max(z['R'] + 3. * z['H'] for z in n.F), 275., 'kN')
    FYCH = 430.      # chavetas SAE 1045, fluencia 430 a 550 MPa (a exigir): más blandas que el eje y con reserva 1.5 o más (Fede, 29 dic)
    LR = 56 - 22; f('Chaveta de la rueda 22 x 14 x 56: aplastamiento, patinando', T / 42.5 * 1e3 / (5 * LR), FYCH / 1.5, 'MPa')
    LK = 75.; f('Chaveta del reductor 14 x 9 x 75, puntas rectas: aplastamiento, patinando', T / 25 * 1e3 / (3.5 * LK), FYCH / 1.5, 'MPa')
    Hm = n.gH['H']; f('Seeger 80: apoyo en la ranura del eje, empuje lateral', Hm * 1e3 / (pi / 4 * (80**2 - 76.5**2)), .5 * n.FY41, 'MPa')
    f('6 M12 de la tapa interior: empuje lateral', Hm, 6 * .75 * .75 * 800 * pi * 36 / 1e3, 'kN')
    dl = .059; pr = 200e3 * dl * (1 - (85 / 130)**2) / (2 * 85); FE = .15 * pr * pi * 85 * 70 / 1e3      # H7/p6, interferencia máxima, Ø80 a Ø120 (Shigley ec. 7-39 y tabla A-12)
    f(f'4 M10 8.8 del extractor en el cubo ({FE:.0f} kN)', FE, 4 * .75 * .75 * 800 * pi * 25 / 1e3, 'kN')
    print(f'empuje lateral {Hm:.1f} kN (xnu); par patinando {T:.0f} N·m; peor uso {max(out):.2f}')
