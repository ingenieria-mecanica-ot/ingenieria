# compara las tres disposiciones de rodamientos con el calculo.py vigente, cambiando solo el reparto del empuje. Uso: disposicion.py dos | libre | flot <juego medio s, mm> [tolerancia del juego, mm]
# flot: la de SKF (Rodamientos, B.2, fig. 16): cada tapa frena a su aro exterior en un solo sentido y entre las dos queda un juego s
import sys, re; from pathlib import Path
A = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(A)); s = (A / 'calculo.py').read_text(encoding='utf-8'); M = sys.argv[1]
a, b = "r = fax(m - e / 2, F2, cl) + fax(m + e / 2, F1, cl) + ks * (m - u0) - H", "return ks * (m - u0) / 1e3, fax(m - e / 2, F2, cl) / 1e3, fax(m + e / 2, F1, cl) / 1e3"; assert s.count(a) == s.count(b) == 1
if M == 'libre': s = s.replace(a, "r = fax(m, F1, cl) + ks * (m - u0) - H").replace(b, "return ks * (m - u0) / 1e3, 0., fax(m, F1, cl) / 1e3")
if M == 'flot':
    S, T = float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else .1; g = f"({S} + e / .1 * {T}) / 2"
    s = s.replace(a, f"r = max(fax(m - {g}, F2, cl), 0.) + min(fax(m + {g}, F1, cl), 0.) + ks * (m - u0) - H").replace(b, f"return ks * (m - u0) / 1e3, max(fax(m - {g}, F2, cl), 0.) / 1e3, min(fax(m + {g}, F1, cl), 0.) / 1e3")
s = re.sub(r"\bassert ([^;\n#]*)", lambda m: "_=(" + m[1].rstrip() + ")  ", s); g_ = {'__file__': str(A / 'calculo.py'), '__name__': 'calculo'}; exec(compile(s, 'calculo.py', 'exec'), g_)
f = lambda D: {k: round(float(x), 2) for k, x in D.items()}
print('RES', sys.argv[1:], 'U_AR', round(g_['U_AR'], 2), 'FZ', f(g_['FZ']), 'FZ1', f(g_['FZ1']), 'M', {k: round(float(x), 2) for k, x in g_['O'].items() if k[0] in 'M'})
for r in g_['R']: print('%-104s %9.2f %9.2f %.2f' % (r[1][:104], r[2], r[3], r[5]))
