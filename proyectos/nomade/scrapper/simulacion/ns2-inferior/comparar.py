"""Compara la lectura del FEA (lectura.py) con la memoria de NS-2, con los mismos esfuerzos de RISA V24 y las mismas formulas (LECTURA.md).
La fuerza y el momento de cada cordon y del corte A salen del FEA; las resistencias, las paredes, K5, Whitmore y fatiga son las funciones de memorias/puente/lib.
Dos estados: 'sin M' (diagonales y cruces sin momento de extremo, D-107) y 'con M' (momentos de RISA).
Uso: python comparar.py <r_malla.npz> <secciones.json> <malla.npz> <salida.json>   (V24_*.pkl en PUENTE_CACHE)"""
import importlib.util as iu, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; PU = AQ.parents[1] / 'memorias/puente'
sys.path[:0] = [str(AQ), str(PU / 'lib')]
import base as B, fatiga as F, nudo as ND, risa, tipo as TP, verif as V
from datos import DIR, DIAG, RECTOS, es_nudo
from lectura import CH, T
sp = iu.spec_from_file_location('calc_A', PU / 'nudos/A/calc.py'); CA = iu.module_from_spec(sp); sp.loader.exec_module(CA)

VARS = ('V24_Tensores', 'V24_Piston'); ALMA = set(ND.ALMA); H = 6.; G = .707 * H; MODOS = ('sin M', 'con M')
z = np.load(sys.argv[1]); SEC = json.load(open(sys.argv[2])); ORD = list(z['orden']); IF = dict(zip(z['ifn'], z['IF'])); N = 6 * len(ORD)
m = np.load(sys.argv[3]); _x, _c, _p, _n = m['x'], m['con'], m['pieza'], [str(n) for n in m['nombres']]
PLACA = {}                                                              # por chapa: base (x, y, normal), cordones de barra (centro, eje, largo) y de borde
for g, (ij, sg, u, mb, barra, bor, (eb, ec)) in CH.items():
    ex, ey = np.eye(3)[ij[0]] * sg[0], np.eye(3)[ij[1]] * sg[1]; u3 = (u[0] * ex + u[1] * ey) / np.hypot(*u); fb = []
    for k in 'pm':
        for q in 'ab':
            n = f'{barra}_{k}_{q}'; X = _x[np.unique(_c[_p == _n.index(n)])]; s = X @ u3; w = np.cross(np.cross(ex, ey), u3); v = np.sign((X @ w).mean()) * mb
            zz = np.sign((X @ np.cross(ex, ey)).mean()) * T / 2; fb.append((n + '>' + g, (s.max() + s.min()) / 2 * u3 + v * w + zz * np.cross(ex, ey), u3, np.ptp(s)))
    e = [[(b[:-1] + q, np.array(RECTOS[b[:-1] + q][0]), np.eye(3)[RECTOS[b[:-1] + q][1]], RECTOS[b[:-1] + q][2]) for q in 'ab'] for b in bor]
    e = [[(n + '>' + next(k.split('>')[1] for k in IF if k.startswith(n + '>') and k.split('>')[1] != g), c, a, L) for n, c, a, L in par] for par in e]
    PLACA[g] = dict(B=np.stack([ex, ey, np.cross(ex, ey)]), barra=fb, viga=e[0], col=e[1])
COR = {}; o = 0; op = 0
for nom, n in zip(z['cortes'], z['n']): COR[tuple(nom.split('|'))] = (z['s'][o:o + n], z['ejes'][len(COR)], z['S'][3 * o:3 * (o + n)].reshape(n, 3, 3, 3, N)); o += n
W3 = np.array([5, 8, 5]) / 18; Z3 = np.array([-1, 0, 1]) * .6 ** .5 * T / 2


def linea(c, q):
    """Fuerza por mm en las dos puntas de un cordon recto: fuerza total y momento respecto de su centro (sin torsion propia)."""
    n, cen, ax, L = c; X = IF[n] @ q; M = X[3:] - np.cross(cen, X[:3]); M = M - (M @ ax) * ax
    return np.array([X[:3] / L + np.cross(M, s * L / 2 * ax) / (L ** 3 / 12) for s in (1, -1)])


def corte(k, q):
    """Fuerza y momentos (N, N.mm) del corte A y tension normal por punto [s, espesor]."""
    s, (n, tg, e), S = COR[k]; sn = np.einsum('i,spijq,j,q->sp', n, S, n, q); ds = s[1] - s[0]; m = sn @ W3
    return m.sum() * ds * T, (m * (s - s.mean())).sum() * ds * T, (sn @ (W3 * Z3)).sum() * ds * T, sn, s


def cargas(d, lc, n, modo):
    p = d['N'][n]; A = np.array([[0, 0, np.sign(p[2])], [0, 1, 0], [-np.sign(p[0]), 0, 0]]); det = round(np.linalg.det(A)); q = np.zeros(N); lib = None; P = {}
    for b in ND.barras_en(d, n):
        g = max(DIR, key=lambda k: np.dot(DIR[k], A @ b['dir'])); assert np.dot(DIR[g], A @ b['dir']) > .995 and g not in P; P[g] = 1
        v = d['E'][(lc, b['m'], b['e'])]; x, y, zz = b['ejes']; s = -1 if b['e'] == 'I' else 1; f = s * (v[0] * x + v[1] * y + v[2] * zz); M = s * (v[3] * x + v[4] * y + v[5] * zz)
        f = A @ f * 1e3; M = det * A @ M * 1e6 * (0 if modo == 'sin M' and g in DIAG else 1)
        if g == 'RIEL_L': lib = np.r_[f, M]; continue
        a = 6 * ORD.index(g); q[a:a + 3] = f; q[a + 3:a + 6] = M - np.cross(SEC[g]['centro'], f)
    return q, lib, A, -np.sign(p[0])


def chapa(c, sx): return 'G4' if c['id'] == 'G3' else c['id'][:2] + ('P' if (1 if c['id'][2] == '+' else -1) * sx > 0 else 'M')


def eval_fea(d, lc, n, cs, q, sx):
    """Mismos chequeos que tipo.eval_nudo, con las fuerzas del FEA."""
    R, inst = TP.instancias(CA.TIPO, d, n); ext = {k: (b, *ND.extremo(d, lc, b)) for k, b in R.items()}; res = {}
    for c, cc, b in inst:
        g = chapa(c, sx); P = PLACA[g]; i = c['id']; mx = lambda L: max(np.linalg.norm(linea(k, q), axis=1).max() for k in L)
        res[i + '.filete_tubo'] = V.filete(mx(P['barra']), H, cs); res[i + '.base_tubo'] = cc.metal_base(res[i + '.filete_tubo']['q'])
        Nn, Mi, Mo, _, _ = corte((g, 'A'), q); res[i + '.whitmore'] = cc.whitmore_seccion(dict(N=-Nn / 1e3, Mip=Mi / 1e6, Mop=Mo / 1e6))
        for cual, par, l, nom in (('b', P['viga'], cc.lb, 'viga'), ('c', P['col'], cc.lc, 'col')):
            X = sum(np.r_[IF[k[0]][:3] @ q, IF[k[0]][3:] @ q - np.cross((par[0][1] + par[1][1]) / 2, IF[k[0]][:3] @ q)] for k in par)
            r = V.filete(mx(par), H, cs); r.update(F=P['B'] @ X[:3] / 1e3, M=P['B'] @ X[3:] / 1e6, l=l); res[f'{i}.filete_{nom}'] = r
            res[f'{i}.borde_{nom}'] = cc.borde(cual, r); res[f'{i}.base_{nom}'] = cc.metal_base(r['q'], TP.RECIBE[c['viga_n' if cual == 'b' else 'col_n']])
    fop = CA.fop(ext)
    for k, r in CA.caras(res, ext, fop, cs): res[k] = r
    for k in CA.K5:
        w = 'w_TRANS_riel>RIEL' if k['rol'] == 'T' else 'w_COL_riel>RIEL'; X = IF[w] @ q; cen = np.array((-60, 0, 0) if k['rol'] == 'T' else (0, 60, 0)); M = X[3:] - np.cross(cen, X[:3])
        P_ = abs(X[0 if k['rol'] == 'T' else 1]); Mip = M[1] if k['rol'] == 'T' else M[0]; Mop = M[2]      # en el plano del larguero: gira alrededor de la normal al plano larguero-barra
        Be = V.k1_Be(k['B'], k['t'], k['Fy'], k['Bb'], k['tb'], k['Fyb']); P_ = P_ * np.sign(ext[k['rol']][1][0] or 1)
        res[k['id'] + '.filete'] = V.k5(P_, Mip, Mop, k['Bb'], k['Bb'], k['th'], k['h'], Be, beta=k['Bb'] / k['B']); res[k['id'] + '.filete'].update(P=P_, Mip=Mip, Mop=Mop)
        res[k['id'] + '.pared'] = dict(V.pared_T(P_, Mip, Mop, k['B'], k['t'], k['Fy'], k['Bb'], k['Bb'], k['tb'], k['Fyb'], k['th'], fop), P=P_, Mip=Mip, Mop=Mop)
    return res


def serie(q):
    """Tensiones de servicio (dividido 1,5) para fatiga: {punto de lectura: (categoria, vector)}."""
    r = {}
    for g, P in PLACA.items():
        Nn, Mi, Mo, _, s = corte((g, 'A'), q); b = np.ptp(s) * len(s) / (len(s) - 1); r[g + '.A'] = [Nn / (b * T) + i * Mi / (T * b * b / 6) + j * Mo / (b * T * T / 6) for i in (1, -1) for j in (1, -1)]
        r[g + '.barra.garganta'] = np.concatenate([linea(k, q) for k in P['barra']]) / G
        for k, c in (('viga', 'Bviga'), ('col', 'Bcol')):
            r[f'{g}.{k}.garganta'] = np.concatenate([linea(x, q) for x in P[k]]) / G
            _, _, _, sn, s = corte((g, c), q); m, f = sn @ W3, 12 * (sn @ (W3 * Z3)) / T * .5; po = [np.polyval(np.polyfit(s, y, 1), [s[0], s[-1]]) for y in (m, f)]
            r[f'{g}.{k}.B'] = po[0]; r[f'{g}.{k}.B+flexion'] = np.r_[po[0] + po[1], po[0] - po[1]]
    return {k: np.array(v) / 1.5 for k, v in r.items()}


CATS = lambda k: ('E',) if k.endswith('.A') else ('F',) if 'garganta' in k else ('C', 'C2')


def tarea(a):
    var, modo = a; E = F.estados(var); ND.ALMA = ALMA if modo == 'sin M' else set(); mem, fea, ig, S = {}, {}, {}, {}; mr = 0; ns = [n for n, p in E[0][2]['N'].items() if es_nudo(p) and len(ND.barras_en(E[0][2], n)) == 9]; assert len(ns) == 16, len(ns)
    for i, (pos, refl, d) in enumerate(E):
        for lc in d['LC']:
            cs = B.caso(lc)
            if not cs: continue
            for n in ns:
                q, lib, A, sx = cargas(d, lc, n, modo)
                if modo == 'con M': r = z['R'] @ q; mr = max(mr, (np.abs(r - lib) / np.r_[[np.abs(lib[:3]).max()] * 3, [max(np.abs(lib[3:]).max(), 1e6)] * 3]).max())
                if not refl:
                    x, y = TP.eval_nudo(CA.TIPO, d, lc, n, cs), eval_fea(d, lc, n, cs, q, sx)
                    for k, v in y.items():
                        f = k.replace('+', '').replace('-', '')          # los lados + y -, juntos
                        for D_, u in ((mem, x[k]['dcr']), (fea, v['dcr'])):
                            if u > D_.get(f, (-1,))[0]: D_[f] = (float(u), float(v['dcr'] if D_ is mem else x[k]['dcr']), pos, var, n, int(lc))
                if lc in F.LCS:
                    for k, v in serie(q).items(): S.setdefault((n, k), []).append(v)
    fat = {}
    for (n, k), v in S.items():
        v = np.array(v).reshape(len(E), len(F.LCS), *np.shape(v)[1:]); f = k.replace('P.', '.').replace('M.', '.')
        for c in CATS(k):
            r = F.evaluar(v, c, w=H, tp=T); t = (r['U'], r['dS'], r['dQ'], r['n'], n, var)
            if t[0] > fat.get(f'{f}|{c}', (-1,))[0]: fat[f'{f}|{c}'] = t
    return modo, mem, fea, fat, mr


if __name__ == '__main__':
    R = {m_: dict(memoria={}, fea={}, fatiga={}) for m_ in MODOS}; mr = 0
    with ProcessPoolExecutor(4, mp_context=get_context('fork')) as ex:
        for modo, me, fe, fa, r in ex.map(tarea, [(v, m_) for v in VARS for m_ in MODOS]):
            mr = max(mr, r)
            for nom, D_ in (('memoria', me), ('fea', fe), ('fatiga', fa)):
                for k, v in D_.items():
                    if v[0] > R[modo][nom].get(k, (-1,))[0]: R[modo][nom][k] = v
    R['reaccion_vs_RISA'] = float(mr); json.dump(R, open(sys.argv[4], 'w'), indent=0, ensure_ascii=False); print('reaccion contra RISA %.2e' % mr)
