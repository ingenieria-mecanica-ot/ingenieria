"""Control de equilibrio de los nudos del carro sin barras rígidas ni cargas: suma de las fuerzas de extremo del reporte RISA V15.
Un residuo chico confirma ejes locales, signos y lectura del reporte. Uso: python3 equilibrio.py"""
import pickle, json, numpy as np
import calc_nudos as C
D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); M = C.Modelo(D, json.loads((C.AQ.parent / 'datos/uniones.json').read_text())); M.diag = set()
R = {}
for lc in [l for l in D['LC'] if C.caso(l)][::6]:
    s = {}
    for m, n in M.barras:
        _, _, f, mm = M.ext(lc, m, n); a = s.setdefault(n, [np.zeros(3), np.zeros(3), 0]); a[0] += f; a[1] += mm; a[2] += 1
    for n, (f, mm, k) in s.items():
        if k > 1: R[n] = np.maximum(R.get(n, 0), [np.linalg.norm(f), np.linalg.norm(mm)])
a = np.array(list(R.values())); print(len(a), 'nudos; cierran a 0,2 kN:', (a[:, 0] < .2).sum(), '; a 0,05 kN·m:', (a[:, 1] < .05).sum())
print('no cierran:', {n: r.round(1).tolist() for n, r in R.items() if r[0] >= .2})
assert (a[:, 0] < .2).mean() > .4
