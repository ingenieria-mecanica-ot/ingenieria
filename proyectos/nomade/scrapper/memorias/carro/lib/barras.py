"""Barras del carro del redler a resistencia: AISC 360-22 cap. D, E, F, G y H con 0.93·t (B4.2) y los esfuerzos de RISA V20 Articulada, Pistones.
Mismo procedimiento que la memoria de barras del puente (puente/barras/calc.py). Uso: python3 barras.py  -> /tmp/n24/barras.pkl"""
import sys, pickle, re, importlib.util
import numpy as np
import calc_nudos as C
B = C.B
SETS = {k: B.SHAPE[k] for k in B.SHAPE if 'Redler' in k}              # la testera (viga de ruedas) va en su propia memoria
sp = importlib.util.spec_from_file_location('pb', C.PU / 'barras/calc.py'); PB = importlib.util.module_from_spec(sp); sp.loader.exec_module(PB)
R_MOD = {'80X80X6.35': (1.476e6 / 1660.45) ** .5, '50X50X4.75': (2.523e5 / 755.189) ** .5}      # √(I/A) de la tabla de secciones del reporte V20 (0.93·t)
RUTA = C.AQ.parent / 'datos' / 'cap.pkl'


def capacidades_risa(txt):
    """(φPnc, φPnt) por combinación y barra del bloque de code check: de φPnc sale la esbeltez que usó el modelo."""
    o = {}
    for l in open(txt, encoding='latin-1'):
        if l.count(',') != 14: continue
        r = [x.strip().strip("'") for x in l.split(',')]
        if re.fullmatch(r'\d+', r[1]) and re.fullmatch(r'M\d+', r[2]): o[(int(r[1]), r[2])] = (float(r[4]), float(r[9]), float(r[10]))
    return o


def nudos_en(D, m):
    """Nudos del modelo sobre la barra, entre sus extremos: [(x en mm, nombre)]."""
    i, j = D['M'][m][:2]; a, b = np.array(D['N'][i], float), np.array(D['N'][j], float); L = np.linalg.norm(b - a); u = (b - a) / L; P = np.array(list(D['N'].values()), float) - a; s = P @ u
    ok = (s > 1) & (s < L - 1) & (np.linalg.norm(P - s[:, None] * u, axis=1) < 2); return sorted((float(x), n) for x, n, k in zip(s, D['N'], ok) if k)


DV = {5: (1, -1), 4: (2, 1)}                                            # momento: (su corte, signo de dM/dx en la convención del modelo)


def tramos(f, L, J):
    """Reconstruye por equilibrio lo que pasa en cada nudo intermedio, a partir de las cinco secciones f [5, 6]: ([(antes, después)], peso propio por mm)."""
    h = L / 4; k = [(s - 1, s + 1) if abs(x - (s := round(x / h)) * h) < 1 else (int(x / h), int(x / h) + 1) for x, _ in J]     # secciones limpias a cada lado; la que cae justo en el nudo no se usa
    oc = [i for a, b in k for i in range(a, b)]; assert len(set(oc)) == len(oc); lib = [i for i in range(4) if i not in oc]; w = np.mean([(f[i + 1] - f[i]) / h for i in lib], axis=0); w[3:] = 0; o = []
    for (x, _), (i, j) in zip(J, k):
        a, c = x - i * h, j * h - x; p, q = f[i] + w * a, f[j] - w * c
        for m, (v, g) in DV.items(): p[m] = f[i][m] + g * (f[i][v] + w[v] * a / 2) * a / 1e3; q[m] = f[j][m] - g * (f[j][v] - w[v] * c / 2) * c / 1e3
        o.append((p, q))
    return o, w


def secciones(D, m, k, J=None):
    """Las cinco secciones del modelo y las dos caras de cada nudo intermedio: (x, rótulo, esfuerzos [n, 6])."""
    f = D['S'][m][k]; L = float(np.linalg.norm(np.subtract(*(D['N'][n] for n in D['M'][m][:2])))); X = [i * L / 4 for i in range(5)]; R = [f'sección {i + 1} de 5' for i in range(5)]
    J = nudos_en(D, m) if J is None else J
    if not J: return X, R, f
    o, _ = tramos(f, L, J)
    return X + [x for x, _ in J for _ in (0, 1)], R + [f'junto al nudo {n}' for _, n in J for _ in (0, 1)], np.vstack([f] + [np.array(p) for p in o])


def calcular(D, cap):
    out = {}; lcs = [(k, l) for k, l in enumerate(D['LC']) if C.caso(l)]
    for m, (i, j, st) in D['M'].items():
        if st not in SETS: continue
        c = CAP[SETS[st]]; L = float(np.linalg.norm(np.subtract(D['N'][i], D['N'][j])))
        J = nudos_en(D, m)
        for k, l in lcs:
            xs, rot, f = secciones(D, m, k, J); N, Vy, Vz, T, My, Mz = f.T
            uc, Pnc, Pnt = cap[(l, m)]; lr = L / c['r']; Kr = PB.lam_modelo(Pnc, Pnt) * R_MOD[SETS[st]] / L if L > 100 and Pnc < Pnt * .999 else 1.0
            Pc = np.where(N > 0, PB.PHI * PB.Fn(max(Kr, 1.0) * lr) * c['A'] / 1e3, c['Pnt'])
            u, p, mm = PB.h1(N, My, Mz, Pc, c['Mn'], c['Mn']); u, kv, kt = PB.h3(u, p, mm, np.maximum(abs(Vy), abs(Vz)), T, c['Vn'], c['Tn'])
            e = int(u.argmax()); U = max(float(u[e]), float((kv + kt).max()))
            if U > out.get(m, dict(U=-1))['U']:
                out[m] = dict(U=U, set=st, L=L, lr=lr, K=Kr, lc=l, comb=C.LC[l].strip(' "'), est=rot[e], x=xs[e], f=f[e].tolist(), Pc=float(Pc[e]), p=float(p[e]), m=float(mm[e]),
                              kv=float(kv[e]), kt=float(kt[e]), uc=max(cap[(q, m)][0] for _, q in lcs), nodos=(i, j))
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1: pickle.dump(capacidades_risa(sys.argv[1]), open(RUTA, 'wb'))
    CAP = {}
    for sh in set(SETS.values()):
        try: CAP[sh] = PB.capacidades(sh)
        except AssertionError: print(sh, 'NO compacta')
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); cap = pickle.load(open(RUTA, 'rb'))
    D['M'] = {m: x for m, x in D['M'].items() if x[0] in D['N'] and x[1] in D['N']}
    r = calcular(D, cap); pickle.dump(r, open('/tmp/n24/barras.pkl', 'wb'))
    print(len(r), 'barras; esbeltez máx', max((round(x['lr']), m) for m, x in r.items()), 'K distinto de 1:', [(m, round(x['K'], 2)) for m, x in r.items() if abs(x['K'] - 1) > .01][:8])
    for st in SETS:
        q = sorted(((round(x['U'], 3), m, x['comb'], round(x['uc'], 3), round(x['lr'])) for m, x in r.items() if x['set'] == st), reverse=True)[:3]; print(f'{st:26s}', len([1 for x in r.values() if x['set'] == st]), q)
