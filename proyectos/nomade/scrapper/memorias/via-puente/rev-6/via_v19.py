"""Cargas V19 sobre la vía D1 y verificación (tosca, riel, levantamiento). Salida: via_v19.json"""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/home/claude/risa')
from via_fe import *
from v19lib import POS, RAW
def pares(lcs):
    out = []
    for q in POS:
        R = RAW[q]['R']
        for lc in lcs:
            for a, b in (('N2', 'N392'), ('N1', 'N393')):
                out.append((R[(lc, a)][1], R[(lc, b)][1], q, lc))
    return out
S = pares(range(94, 97)); D = pares(range(8, 69))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2
CI = [(a / 1.5, b / 1.5, q, lc) for a, b, q, lc in pares(range(8, 18))]       # caso I sin ν (revisión V3)
cS = [max(S, key=lambda t: t[0] + t[1]), max(S, key=lambda t: max(t[0], t[1])), max(CI, key=lambda t: t[0] + t[1]), max(CI, key=lambda t: max(t[0], t[1]))]
cD = [max(D, key=lambda t: t[0] + t[1]), max(D, key=lambda t: max(t[0], t[1]))]
U = -min(RAW[q]['R'][(lc, n)][1] for q in POS for lc in range(69, 94) for n in ('N1', 'N2', 'N392', 'N393'))
DUR = {'D1': (1.08, 0.26, 0.26, 0.35), 'D2': (1.08, 0.26, 0.22, 0.30)}
def job(a):
    P1, P2, kf, d = a
    set_durmiente(*DUR[d])
    return barrido(P1 * 1e3, P2 * 1e3, ks=(kf,), paso=0.05)
if __name__ == '__main__':
    tareas = [(c[0], c[1], kf, d) for d in DUR for c in cS + cD for kf in (0.5, 1, 2)]
    with Pool(8) as p:
        r = p.map(job, tareas)
    res = dict(casos_S=cS[:2], casos_CI=cS[2:], casos_D=cD, U=U)
    for d, (Ld_, Bd_, Hd_, s_) in DUR.items():
        set_durmiente(Ld_, Bd_, Hd_, s_); A = Bd_ * Ld_
        sel = lambda cs: [x for (t, x) in zip(tareas, r) if t[3] == d and (t[0], t[1]) in [(c[0], c[1]) for c in cs]]
        RS = max(x[0] for x in sel(cS[:2])); RI = max(x[0] for x in sel(cS[2:])); M = max(x[1] for x in sel(cD))
        res[d] = dict(Rdur_S=RS, q_S=RS / A * 1.008 / 1e3, Ut_S=RS / A * 1.008 / 196.2e3, Rdur_I=RI, q_I=RI / A * 1.008 / 1e3, Ut_I=RI / A * 1.008 / 196.2e3,
                      M=M, sig=M / W / 1e6, Ur=M / W / 1e6 / 440, lev=levantamiento(U * 1e3, paso=0.25) * 1e3, Wd=Wd, A=A)
    set_durmiente(*DUR['D1']); A = Bd * Ld
    Rv = max(solve([(xa, 100e3)], k=k0 * kf)[1].max() for kf in (0.5, 1, 2) for xa in np.arange(1.0, 23.0, 0.05))
    res['val_q'] = Rv / A / 1e3; res['val_q_neto'] = (Rv - Wd) / A / 1e3; res['val_lev'] = levantamiento(10.6e3) * 1e3
    json.dump(res, open('via_v19.json', 'w'), indent=1, default=float)
    print({d: {k: round(x, 3) for k, x in res[d].items()} for d in DUR}, res['val_q_neto'], res['val_lev'])
