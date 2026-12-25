"""Barras del carro del redler a resistencia: AISC 360-22 cap. D, E, F, G y H con 0,93·t (B4.2) y los esfuerzos de RISA V15 Pistones.
Mismo procedimiento que la memoria de barras del puente (puente/barras/calc.py). Uso: python3 barras.py  -> /tmp/n24/barras.pkl"""
import sys, pickle, re, importlib.util
import numpy as np
import calc_nudos as C
B = C.B
SETS = {**{k: B.SHAPE[k] for k in B.SHAPE if 'Redler' in k}, '2_Viga Ruedas Redler': '160X160X4.8'}
B.PERFIL['160X160X4.8'] = (160, 4.8)
B.SEC['160X160X4.8'] = B.tubo(160, B.K_T * 4.8); B.SEC_NOM['160X160X4.8'] = B.tubo(160, 4.8)
sp = importlib.util.spec_from_file_location('pb', C.PU / 'barras/calc.py'); PB = importlib.util.module_from_spec(sp); sp.loader.exec_module(PB)
RUTA = C.AQ.parent / 'datos' / 'cap.pkl'


def capacidades_risa(txt):
    """(φPnc, φPnt) por combinación y barra del bloque de code check: de φPnc sale la esbeltez que usó el modelo."""
    o = {}
    for l in open(txt, encoding='latin-1'):
        if l.count(',') != 14: continue
        r = [x.strip().strip("'") for x in l.split(',')]
        if re.fullmatch(r'\d+', r[1]) and re.fullmatch(r'M\d+', r[2]): o[(int(r[1]), r[2])] = (float(r[4]), float(r[9]), float(r[10]))
    return o


def esbelta(sh):
    """160×160×4,8: el alma/ala con h/t puede no ser compacta; se informa la relación contra B4.1b."""
    c = CAP[sh]; return c['ht'], c['lim_f'], c['lim_c']


def calcular(D, cap):
    out = {}; lcs = [(k, l) for k, l in enumerate(D['LC']) if C.caso(l)]
    for m, (i, j, st) in D['M'].items():
        if st not in SETS: continue
        c = CAP[SETS[st]]; L = float(np.linalg.norm(np.subtract(D['N'][i], D['N'][j])))
        for k, l in lcs:
            N, Vy, Vz, T, My, Mz = D['S'][m][k].T
            uc, Pnc, Pnt = cap[(l, m)]; lr = L / c['r']; Kr = PB.lam_modelo(Pnc, Pnt) * c['r_mod'] / L if L > 100 and Pnc < Pnt * .999 else 1.0
            Pc = np.where(N > 0, PB.PHI * PB.Fn(max(Kr, 1.0) * lr) * c['A'] / 1e3, c['Pnt'])
            u, p, mm = PB.h1(N, My, Mz, Pc, c['Mn'], c['Mn']); u, kv, kt = PB.h3(u, p, mm, np.maximum(abs(Vy), abs(Vz)), T, c['Vn'], c['Tn'])
            e = int(u.argmax()); U = max(float(u[e]), float((kv + kt).max()))
            if U > out.get(m, dict(U=-1))['U']:
                out[m] = dict(U=U, set=st, L=L, lr=lr, K=Kr, lc=l, comb=C.LC[l].strip(' "'), est=e + 1, f=D['S'][m][k][e].tolist(), Pc=float(Pc[e]), p=float(p[e]), m=float(mm[e]),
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
