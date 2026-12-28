"""Predimensionado del concepto KL2 (cabezal_kl2.py): vuelve a correr numeros.py con el peso, el voladizo y el apoyo del KL2.
Catálogo Lentax 722: KL2 2 HP i 42,72 (pág. 20, par 414 N·m, fz 4,00); 85 kg (pág. 32) + motor 90 L con freno 23,5 kg (pág. 36).
SUPUESTO: centro de gravedad en el medio de la caja y del motor. No es memoria: faltan fatiga y uniones nuevas."""
import types
from pathlib import Path
BR, X_G, W = 350., (85 * 83 + 23.5 * 480) / 108.5, 108.5 * 9.81e-3     # brazo al taco, centro de gravedad desde el eje, peso kN
s = (Path(__file__).parent / 'numeros.py').read_text(encoding='utf-8')
i = s.index('G_MOT, X_MOT, R_BUJ'); j = s.index('   #', i); s = s[:i] + f'G_MOT, X_MOT, R_BUJ, K_BUJ, P_BUJ, X_BUJ, E_RES = {W * (1 - X_G / BR)}, 145.8, 150., 8.9, 15., 145.8, 0.' + s[j:]
i = s.index('fb = 4 * K_BUJ'); j = s.index('if mot else 0.;', i); s = s[:i] + f'fb = T / {BR} ' + s[j:]
n = types.ModuleType('n'); n.__file__ = str(Path(__file__).parent / 'numeros.py'); exec(compile(s, 'n', 'exec'), n.__dict__)
if __name__ == '__main__':
    for c in sorted(n.CH, key=lambda c: -c[5]):
        if c[0].startswith(('Rodam', 'Eje', 'Rueda', 'Cajón')) and c[5] > .3: print(c[0], round(c[5], 2))
    T = n.T_PAT; F = T / BR + W * X_G / BR; print('par patinando', round(T), 'kN·mm; admisible KL2', 414 * 4.0, 'N·m; uso', round(T / 1656, 2)); print('peso', round(W, 2), 'parte del taco', round(X_G / BR, 2), 'carga del taco', round(F, 2), 'kN')
    nu = 1.33; st = lambda M, b, h: M * 1e6 * 6 / (b * h * h)
    print('repisa', round(st(nu * F * .120, 120, 19)), 'placa de apoyo', round(st(nu * F * .240, 120 - 26, 25.4)), 'MPa, contra', .9 * n.FY20)
    P = 24.6 * 1.5; A = 12.7 * 82 + 90 * 6.35; yc = (12.7 * 82 * 41 + 90 * 6.35 * 85.2) / A; I = 12.7 * 82**3 / 12 + 12.7 * 82 * (yc - 41)**2 + 90 * 6.35 * (85.2 - yc)**2
    print('pared sobre la ranura', round(P * 50e3 / (I / yc)), 'labio con el golpe del tope', round(31.9e3 * .9 / 2 / (12.7 * 27) + 31.9e3 * .45 * 5 * 6 / (12.7 * 27**2)), 'planos de la caja', round(P * 1e3 / (34 * 12.5)), 'MPa, contra', .9 * n.FY)
