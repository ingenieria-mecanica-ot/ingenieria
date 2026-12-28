"""Predimensionado de las opciones de motorreductor (cabezal_opciones.py): corre numeros.py con el peso, el voladizo y el apoyo de cada una.
Uso: python3 numeros_opciones.py. No es memoria: faltan fatiga y uniones nuevas.
SUPUESTO: centros de gravedad en el medio de la caja y del motor; reparto del peso entre el apoyo y el eje como viga apoyada en los dos."""
import types
from pathlib import Path
from math import pi
g = 9.81e-3; AQ = Path(__file__).parent / 'numeros.py'
OP = {   # peso kg, cg desde el eje mm, cg desde el rodamiento exterior, brazo al taco, taco desde el rodamiento, par admisible N·m, brazo de la repisa, brazo de la placa, ancho neto de la placa
    'KL2': (108.5, (85 * 83 + 23.5 * 480) / 108.5, 145.8, 350., 923 - 832.2, 414 * 4.0, 65., 240., 82.),                    # catálogo 722: pág. 20, 32 y 36
    'B2-150': (137.5, 53.5 * (210 + 206) / 137.5, 160.8, 350., 160.8, 8350 * .70 / (35 * 2 * pi / 60), 135., 230., 94.),  # catálogo 423: pág. 4 (i 40, 35 rpm) y 5; motor 112 M con freno, 722 pág. 36
    'F2T3 acostado': (101., (55 * 60 + 23.5 * 151) / 78.5, 320.2 - 58, 278., 923 - 832.2, 432 * 3.80, 65., None, None)}  # peso del CAD; catálogo 622: pág. 30; oreja del DXF
def corre(o):
    m, xg, zg, br, zt, *_ = OP[o]; W = m * g; r = xg / br; G = W * (1 - r)
    s = AQ.read_text(encoding='utf-8')
    i = s.index('G_MOT, X_MOT, R_BUJ'); j = s.index('   #', i); s = s[:i] + f'G_MOT, X_MOT, R_BUJ, K_BUJ, P_BUJ, X_BUJ, E_RES = {G}, {(W * zg - W * r * zt) / G}, 150., 8.9, 15., {zt}, 0.' + s[j:]
    i = s.index('fb = 4 * K_BUJ'); j = s.index('if mot else 0.;', i); s = s[:i] + f'fb = T / {br} ' + s[j:]
    n = types.ModuleType('n'); n.__file__ = str(AQ); exec(compile(s, 'n', 'exec'), n.__dict__); return n, W, r
if __name__ == '__main__':
    st = lambda M, b, h: M * 1e6 * 6 / (b * h * h)
    for o, (m, xg, zg, br, zt, adm, lr, lp, bp) in OP.items():
        n, W, r = corre(o); F = n.T_PAT / br + W * r; nu = 1.33; b = 108 if 'F2' in o else 120
        print(f'\n{o}: peso {m} kg, el apoyo lleva {r:.0%}; par admisible {adm:.0f} N·m, uso patinando {n.T_PAT / adm * 1.0:.2f}; taco {F:.2f} kN; repisa {st(nu * F * lr / 1e3, b, 19):.0f} MPa' + (f', placa {st(nu * F * lp / 1e3, bp, 25.4):.0f} MPa' if lp else '') + f' contra {.9 * n.FY20:.1f}')
        print('  ' + '; '.join(f'{c[0].split(":")[0]} {c[5]:.2f}' for c in sorted(n.CH, key=lambda c: -c[5]) if c[0].startswith(('Rodam', 'Eje', 'Cajón')) and c[5] > .4))
    P = 24.6 * 1.5; A = 12.7 * 82 + 90 * 6.35; yc = (12.7 * 82 * 41 + 90 * 6.35 * 85.2) / A; I = 12.7 * 82**3 / 12 + 12.7 * 82 * (yc - 41)**2 + 90 * 6.35 * (85.2 - yc)**2
    print('\npared sobre la ranura', round(P * 50e3 / (I / yc)), 'labio con el golpe del tope', round(31.9e3 * .9 / 2 / (12.7 * 27) + 31.9e3 * .45 * 5 * 6 / (12.7 * 27**2)), 'planos de la caja', round(P * 1e3 / (34 * 12.5)), 'MPa, contra', .9 * n.FY)
