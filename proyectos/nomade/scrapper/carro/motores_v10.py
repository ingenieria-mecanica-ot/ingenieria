"""Demanda de traslación del carro con las reacciones de rueda de RISA V10 (exportación .txt de Fede, 18 dic 2026).
Uso: python motores_v10.py "Redler_V10 - Tensores.txt" ["Redler_V10 - Piston.txt"]
Método de la memoria potencia-traslacion-carro Rev. 0: casos I y II, F = |sum FX|/nu + 0,03 sum P/nu (ISO §3.2.5 b),
P_motor = F v / (n eta), adherencia: rueda motriz menos cargada de la misma combinación (D-TR11)."""
import collections, sys
V, ETA, N = 20 / 60, 0.7, 2
nu = lambda n: 1.5 if n.startswith('I-') else 1.33 if n.startswith('II-') else None

def load(f):
    L = open(f, encoding='latin-1').read().replace('\r', '').split('\n')
    i = next(i for i, l in enumerate(L) if "'AUX-R1" in l); names = {}
    while len(L[i].split(',')) == 17:
        names[int(L[i].split(',')[0])] = L[i].split(',')[1].strip("'"); i += 1
    R = collections.defaultdict(dict); prev = 0
    for l in L[i:]:                      # tabla de reacciones: termina cuando el índice reinicia
        c = l.split(',')
        if len(c) != 9 or int(c[0]) < prev: break
        prev = int(c[0])
        if c[2].startswith("'N"): R[int(c[1])][c[2].strip("'")] = [float(x) for x in c[3:6]]
    return names, R

for f in sys.argv[1:]:
    names, R = load(f)
    for exc in (True, False):
        rows = []
        for lc, d in R.items():
            n = names[lc]; v = nu(n)
            if not v or (not exc and n.startswith('II-1')): continue
            F = abs(sum(x[0] for x in d.values())) / v + 0.03 * sum(x[1] for x in d.values()) / v
            rows.append((F, lc, n, F / N / (min(d['N1'][1], d['N73'][1]) / v)))
        F, lc, n, _ = max(rows); mu = max(r[3] for r in rows)
        print(f"{f} | {'con' if exc else 'sin'} excavación: F = {F:.2f} kN (LC {lc} {n}); "
              f"P motor = {F * V / N / ETA:.2f} kW; mu nec (motrices N1, N73) = {mu:.3f}")
