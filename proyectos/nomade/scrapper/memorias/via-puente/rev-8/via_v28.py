"""Cargas RISA V28 Pistón (7 corridas) sobre la vía del puente, D1 y D2. Salida: via_v28.json. Modelo: via_fe.py (D-TR8)."""
import json
from pathlib import Path
from multiprocessing import Pool
import via_fe as M
P = json.load(open(Path(__file__).resolve().parents[2] / '_cargas-v28/puente.json'))
def pares(f):
    return [(v['R'][a][l][1], v['R'][b][l][1], p, int(l)) for p, v in P.items() for a, b in (('N2', 'N392'), ('N1', 'N393'))
            for l in v['R'][a] if f(int(l))]
S = pares(lambda l: 94 <= l <= 96); D = pares(lambda l: 8 <= l <= 68 or l >= 97)
NU = lambda l: 1.5 if l < 18 else 1.33 if l < 54 or l >= 97 else 1.2 if l < 69 else 1.0   # ISO 5049-1 §5; 69 a 93 sin dividir (lado seguro)
CI = [(a / NU(l), b / NU(l), p, l) for a, b, p, l in pares(lambda l: 8 <= l <= 93 or l >= 97)]   # casos I, II y III sin ν
dos = lambda c: [max(c, key=lambda t: t[0] + t[1]), max(c, key=lambda t: max(t[:2]))]
MIN = min((R[1], p, n, int(l)) for p, v in P.items() for n, r in v['R'].items() for l, R in r.items())
DUR = {'D1': (1.08, 0.26, 0.26, 0.35), 'D2': (1.08, 0.26, 0.22, 0.30)}
def job(a):
    P1, P2, kf, d = a
    M.set_durmiente(*DUR[d]); return M.barrido(P1 * 1e3, P2 * 1e3, ks=(kf,), paso=0.05)
if __name__ == '__main__':
    cS, cI, cD = dos(S), dos(CI), dos(D)
    t = [(c[0], c[1], kf, d) for d in DUR for c in cS + cI + cD for kf in (0.5, 1, 2)]
    with Pool() as p: r = p.map(job, t)
    res = dict(casos_S=cS, casos_CI=cI, casos_D=cD, MIN=MIN)
    for d, (Ld, Bd, Hd, s) in DUR.items():
        M.set_durmiente(Ld, Bd, Hd, s); A = Bd * Ld
        k = [i for i, x in enumerate(t) if x[3] == d]
        RS, RI, Mm = max(r[i][0] for i in k[:6]), max(r[i][0] for i in k[6:12]), max(r[i][1] for i in k[12:])
        mejor = max(k[12:], key=lambda i: r[i][1])
        res[d] = dict(dim=DUR[d], A=A, Wd=M.Wd, RS=RS, RI=RI, qS=RS / A / 1e3, qI=RI / A / 1e3, M=Mm, kf_M=t[mejor][2], sig=Mm / M.W / 1e6,
                      par_M=(k.index(mejor) - 12) // 3)
    M.set_durmiente(*DUR['D1']); res['val'] = max(M.solve([(xa, 100e3)], k=M.k0 * kf)[1].max() for kf in (0.5, 1, 2) for xa in M.np.arange(1.0, 23.0, 0.05)) - M.Wd
    json.dump(res, open('via_v28.json', 'w'), indent=1); print({d: (round(res[d]['qI'], 1), round(res[d]['qS'], 1), round(res[d]['sig'], 1), res[d]['kf_M'], res[d]['par_M']) for d in DUR}, res['val'] / 0.2808e3, MIN)
