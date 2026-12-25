"""Mete la rigidez de la chapa G1 (matriz 6x6 de Code_Aster) en la cruz vertical del portico central y recalcula la fatiga del nudo NS-10 arriba.

La cruz (cuatro barras que se cruzan en el centro) se resuelve dos veces con los desplazamientos de RISA V23 en los cuatro extremos: con el nudo
rigido de RISA y con el tramo nudo-corte de FEA. La diferencia de esfuerzos se suma a los esfuerzos de RISA y se corre la misma verificacion
de fatiga de la memoria (memorias/puente/fatiga_nudos.py, con momentos de extremo). El axil queda el de RISA.
Uso: python marco.py <reacciones.json> <80|50: tubo de la cruz>  [solo-control]"""
import csv, json, lzma, os, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent; PU = AQUI.parents[1] / 'memorias/puente'
os.environ['PUENTE_CON_M'] = '1'; sys.path[:0] = [str(PU), str(PU / 'lib')]
import risa, nudo as ND

P = json.load(open(AQUI / 'caso.json')); SC = P['corte']; E = .8 * 199948.; G = 199948. / 2.6      # RISA corre con rigidez a flexion y axil x 0,8 (D-66)
LCS = list(range(8, 18)); CRUZ = 'Cruces Verticales'
cruz = lambda v: np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def tras(r):                                                             # movimiento en p + r de un cuerpo rigido que se mueve q en p
    T = np.eye(6); T[:3, 3:] = -cruz(r); return T


def K_fea(f):
    """Rigidez 6x6 de la seccion de corte respecto de su centro, nudo fijo, base derecha (eje de la barra, fuera del plano, en el plano)."""
    R = json.load(open(f)); C = np.array([*P['eje'], 0]) * SC; K = np.zeros((6, 6)); eq = 0
    for i, r in enumerate(R):
        q = np.array(r['CORTE']); q[3:] -= np.cross(C, q[:3]); K[:, i] = q / (1 if i < 3 else 1e-3)
        s = np.array(r['CORTE']) + r['FIJO_COL'] + r['FIJO_TRA']; eq = max(eq, *(np.abs(s[:3]) / np.linalg.norm(r['CORTE'][:3])), *(np.abs(s[3:]) / np.linalg.norm(r['CORTE'][3:])))
    U = np.array([*P['eje'], 0]); Z = np.array([0, 0, 1.]); B = np.array([U, Z, np.cross(U, Z)]); T = np.kron(np.eye(2), B); K = T @ K @ T.T
    return (K + K.T) / 2 * E / P['E'], eq, abs(K - K.T).max() / abs(K).max()


def viga(L, b, t):
    """Rigidez 12x12 de una barra de tubo cuadrado en su base local."""
    A = b * b - (b - 2 * t) ** 2; I = (b ** 4 - (b - 2 * t) ** 4) / 12; J = t * (b - t) ** 3; K = np.zeros((12, 12)); a, c = E * A / L, G * J / L; k = E * I / L ** 3
    for i, v in ((0, a), (3, c)): K[i, i] = K[i + 6, i + 6] = v; K[i, i + 6] = K[i + 6, i] = -v
    for (d, r, s) in ((1, 5, 1), (2, 4, -1)):
        q = [d, r, d + 6, r + 6]; m = k * np.array([[12, s * 6 * L, -12, s * 6 * L], [s * 6 * L, 4 * L * L, -s * 6 * L, 2 * L * L], [-12, -s * 6 * L, 12, -s * 6 * L], [s * 6 * L, 2 * L * L, -s * 6 * L, 4 * L * L]])
        K[np.ix_(q, q)] += m
    return K


def base(a, b):
    x = (b - a) / np.linalg.norm(b - a); y = np.array([1., 0, 0]); return np.array([x, y, np.cross(x, y)])         # fuera del plano = eje x de RISA


def rigidez(a, c, sec, Kf=None):
    """Barra de a (extremo) a c (cruce) en ejes globales; con Kf, el primer tramo hasta el corte es el de FEA."""
    B = base(a, c); T = np.kron(np.eye(4), B); L = np.linalg.norm(c - a)
    if Kf is None: return T.T @ viga(L, *sec) @ T
    K = np.zeros((18, 18)); K[6:, 6:] += viga(L - SC, *sec); S = np.hstack([-tras(np.array([SC, 0, 0])), np.eye(6)]); K[:12, :12] += S.T @ Kf @ S
    i, j = [*range(6), *range(12, 18)], [*range(6, 12)]; K = K[np.ix_(i, i)] - K[np.ix_(i, j)] @ np.linalg.solve(K[np.ix_(j, j)], K[np.ix_(j, i)])
    return T.T @ K @ T


def desplaz(pos, var, N):
    f = Path('/mnt/project-files/scrapper/datos-risa-V23') / f"{pos} - V23 {'Piston' if 'Pist' in var else 'Tensores'}.txt.xz"; D = {}
    for l in lzma.open(f, 'rt', encoding='latin-1', errors='replace'):
        if l.count(',') != 8: continue
        q = next(csv.reader([l.strip()], quotechar="'"))
        if q[2] in N and q[1].isdigit() and int(q[1]) in LCS:
            try: D[int(q[1]), q[2]] = np.array([float(x) for x in q[3:]])
            except ValueError: pass
    return D


def Kloc(Kf, a, c):
    """Kf en los ejes de `base(a, c)`. En z = +750 el tercer eje queda espejado: sin este cambio el acople entre axil y flexion en el plano entra con el signo invertido."""
    # Kf esta en base (U, Zcad, UxZcad); se pasa a CAD, de CAD a RISA (con det para momentos) y a base(a, c)
    U = np.array([*P['eje'], 0]); Z = np.array([0, 0, 1.]); Bc = np.array([U, Z, np.cross(U, Z)])
    A = np.array([[0, 0, -np.sign(a[2])], [0, -1, 0], [-np.sign(a[0]), 0, 0]]); det = round(np.linalg.det(A))
    M = np.round(base(a, c) @ A.T @ Bc.T); assert abs(np.abs(M) - np.eye(3)).max() < 1e-9; T = np.zeros((6, 6)); T[:3, :3] = M; T[3:, 3:] = det * M
    return T @ Kf @ T.T


def cruces(d):
    """[(cruce, {extremo: barra})] de las cruces verticales junto a la union central (x = +-63)."""
    at = {}
    for m, (i, j, s) in d['M'].items():
        if abs(abs(d['N'][i][0]) - 63) < 1 and d['N'][i][1] != d['N'][j][1] and d['N'][i][2] != d['N'][j][2] and abs(d['N'][i][0] - d['N'][j][0]) < 1: at.setdefault(i, {})[j] = m; at.setdefault(j, {})[i] = m
    return [(n, v) for n, v in at.items() if len(v) == 4]


def corregir(d, pos, var, Kf, sec, hist):
    N = {k: np.array(v) for k, v in d['N'].items()}; X = cruces(d); D = desplaz(pos, var, {k for n, v in X for k in v})
    for c, ex in X:
        for lc in LCS:
            U = {k: D[lc, k] for k in ex}; sal = {}
            for modo in ('ref', 'fea'):
                KK = {k: rigidez(N[k], N[c], sec if modo == 'fea' else (80, 6.35), Kloc(Kf, N[k], N[c]) if modo == 'fea' and N[k][1] > N[c][1] else None) for k in ex}
                uc = np.linalg.solve(sum(q[6:, 6:] for q in KK.values()), -sum(q[6:, :6] @ U[k] for k, q in KK.items()))
                sal[modo] = {k: q[:6, :6] @ U[k] + q[:6, 6:] @ uc for k, q in KK.items()}                     # accion exterior sobre la barra en el extremo k
            for k, m in ex.items():
                if N[k][1] < N[c][1]: continue
                e = 0 if d['M'][m][0] == k else 4; s = 1 if e == 0 else -1; x, y, z, L = ND.ejes(d, m); B = np.array([x, y, z]); il = d['LC'].index(lc)
                f = {q: s * np.r_[B @ v[k][:3] / 1e3, B @ v[k][3:] / 1e6] for q, v in sal.items()}; r = np.array(d['S'][m][il, e], float)
                g = f['fea'].copy(); g[0] = r[0]; hist.append((pos, k, lc, r.copy(), f['ref'], f['fea'], np.r_[B.T @ g[:3] * s * 1e3, B.T @ g[3:] * s * 1e6])); dv = f['fea'] - f['ref']; dv[0] = 0; d['S'][m] = np.array(d['S'][m], float); d['S'][m][il, e] = r + dv; d['E'][lc, m, 'IJ'[e // 4]] = np.array(d['E'][lc, m, 'IJ'[e // 4]], float) + dv
    return d


def variante(a):
    """Una variante de RISA (tensores o piston) completa: chequeos de G1 con la rigidez de FEA y los esfuerzos usados."""
    var, Kf, sec, solo = a; import copy; H = []; orig = risa.corrida; R = {}
    f = lambda p, v=None: corregir(copy.deepcopy(orig(p, var)), p, var, Kf, sec, H)
    if solo: [f(p) for p in risa.POS]
    else:
        import fatiga as F, fatiga_nudos as FN; F.risa.corrida = f; R = {k: r for k, r in FN.tarea(('J1', var))[2].items() if k.startswith('G1')}
    return R, H


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    Kf, eq, sim = K_fea(sys.argv[1]); sec = {'80': (80, 6.35), '50': (50, 4.75)}[sys.argv[2]]; H = []; R = {}
    print(f'equilibrio {eq:.1e}  simetria de K {sim:.1e}'); kv = viga(SC, *sec)[6:, 6:]; print('K FEA / K del tubo solo en el mismo largo, diagonal:', np.round(np.diag(Kf) / np.diag(kv), 3))
    with ProcessPoolExecutor(2) as ex:
        for v, (q, h) in zip(('V23_Tensores', 'V23_Piston'), ex.map(variante, [(v, Kf, sec, 'solo-control' in sys.argv) for v in ('V23_Tensores', 'V23_Piston')])):
            H += [(*x, v) for x in h]
            for k, r in q.items():
                if k not in R or r['U'] > R[k]['U']: R[k] = r
    if R:
        base_ = json.load(open(PU / 'fatiga_nudos_con_M.json'))['J1']['chequeos']; sinM = json.load(open(PU / 'fatiga_nudos.json'))['J1']['chequeos']
        for k, r in R.items(): print(f"{k:28s} con M de RISA {base_[k]['U']:.2f}  con FEA {r['U']:.2f} (rango {r['dS']:.0f} MPa, {r['cat']}, {r['nudo']})  sin M {sinM[k]['U']:.2f}")
    if R:                                                                  # los dos estados que dan el rango en el final del tubo, para la imagen de tensiones: fuerza y momento en el corte, ejes de FEA
        w = max((r for k, r in R.items() if 'whitmore' in k), key=lambda r: r['U']); est = []
        for q in (w['hi'], w['lo']):
            c = [h for h in H if h[0] == q['pos'] and h[2] == q['lc'] and h[7] == w['var']]; est.append((q, [(h[1], h[6]) for h in c]))
        json.dump(dict(nudo=w['nudo'], var=w['var'], U=w['U'], dS=w['dS'], estados=[dict(q, barras=[(n, list(v)) for n, v in b]) for q, b in est]), open(AQUI / f'resultados/estados_{Path(sys.argv[1]).stem[11:]}.json', 'w'), indent=0)
    a = np.array([h[3] for h in H]); r = np.array([h[4] for h in H]); f = np.array([h[5] for h in H])
    for i, n in ((3, 'T'), (4, 'My'), (5, 'Mz')): print(n, 'RISA contra marco de referencia: pendiente', round(np.polyfit(r[:, i], a[:, i], 1)[0], 3), 'corr', round(np.corrcoef(r[:, i], a[:, i])[0, 1], 4), ' FEA/referencia', round(np.polyfit(r[:, i], f[:, i], 1)[0], 3), ' max |RISA|', round(abs(a[:, i]).max(), 3), 'kN m', ' nudos', len({h[1] for h in H}))
