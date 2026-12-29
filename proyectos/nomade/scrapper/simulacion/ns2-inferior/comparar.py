"""Compara la lectura del FEA (lectura.py) con la memoria de NS-2, con los mismos esfuerzos de RISA V26 y las mismas formulas (LECTURA.md).
La fuerza y el momento de cada cordon y del corte A salen del FEA; las resistencias, las paredes, K5, Whitmore y fatiga son las funciones de memorias/puente/lib.
Dos estados: 'sin M' (diagonales y cruces sin momento de extremo, D-107) y 'con M' (momentos de RISA).
Uso: python comparar.py <r_malla.npz> <secciones.json> <malla.npz> <salida.json>   (V26_*.pkl en PUENTE_CACHE)"""
import importlib.util as iu, json, os, sys
os.environ['OPENBLAS_NUM_THREADS'] = '1'                               # matrices chicas: con varios hilos tarda veinte veces mas
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; PU = AQ.parents[1] / 'memorias/puente'
sys.path[:0] = [str(AQ), str(PU / 'lib')]
import base as B, fatiga as F, nudo as ND, risa, tipo as TP, verif as V
from datos import DIR, DIAG, RECTOS, es_nudo
from lectura import CH, T, cateto
sp = iu.spec_from_file_location('calc_A', PU / 'nudos' / os.environ.get('NUDO', 'A') / 'calc.py'); CA = iu.module_from_spec(sp); sp.loader.exec_module(CA)

VARS = ('V26_Tensores', 'V26_Piston'); ALMA = set(ND.ALMA); MODOS = ('sin M', 'con M')
z = np.load(sys.argv[1]); SEC = json.load(open(sys.argv[2])); ORD = list(z['orden']); IF = dict(zip(z['ifn'], z['IF'])); N = 6 * len(ORD)
for w in {k.split('>')[0] for k in IF if k.endswith('>LLAVE') and k.split('>')[0] + '>G9' in IF}:      # NS-10: ese cordon apoya en la columna y en la llave a la vez; del lado de la columna va la fuerza completa, igual y opuesta a la de la chapa
    IF[w + '>COL'] = -IF[w + '>G9']
m = np.load(sys.argv[3]); _x, _c, _p, _n = m['x'], m['con'], m['pieza'], [str(n) for n in m['nombres']]
CAT_ = {g: dict(barra=cateto(c[4]), viga=cateto(c[5][0]), col=cateto(c[5][1])) for g, c in CH.items()}   # cateto de cada interfaz (D-146)
PLACA = {}                                                              # por chapa: base (x, y, normal), cordones de barra (centro, eje, largo) y de borde
for g, (ij, sg, u, mb, barra, bor, (eb, ec)) in CH.items():
    ex, ey = np.eye(3)[ij[0]] * sg[0], np.eye(3)[ij[1]] * sg[1]; u3 = (u[0] * ex + u[1] * ey) / np.hypot(*u); fb = []
    for k in 'pm':
        for q in 'ab':
            n = f'{barra}_{k}_{q}'; X = _x[np.unique(_c[_p == _n.index(n)])]; s = X @ u3; w = np.cross(np.cross(ex, ey), u3); v = np.sign((X @ w).mean()) * mb
            zz = np.sign((X @ np.cross(ex, ey)).mean()) * T / 2; fb.append((n + '>' + g, (s.max() + s.min()) / 2 * u3 + v * w + zz * np.cross(ex, ey), u3, np.ptp(s)))
    e = [[(b[:-1] + q, np.array(RECTOS[b[:-1] + q][0]), np.eye(3)[RECTOS[b[:-1] + q][1]], RECTOS[b[:-1] + q][2]) for b in ([bb] if isinstance(bb, str) else bb) for q in 'ab'] for bb in bor]
    e = [[(n + '>' + next(k.split('>')[1] for k in IF if k.startswith(n + '>') and k.split('>')[1] != g), c, a, L) for n, c, a, L in par] for par in e]
    PLACA[g] = dict(B=np.stack([ex, ey, np.cross(ex, ey)]), barra=fb, viga=e[0], col=e[1])
LIN = {}; COR = {}; o = 0
for nom, n in zip(z['cortes'], z['n']): COR[tuple(nom.split('|'))] = (z['s'][o:o + n], z['ejes'][len(COR)], z['S'][3 * o:3 * (o + n)].reshape(n, 3, 3, 3, N).astype(float)); o += n
COR = {k: (s, np.einsum('i,spijq,j->spq', e[0], S, e[0])) for k, (s, e, S) in COR.items()}   # tension normal al corte por carga unitaria
W3 = np.array([5, 8, 5]) / 18; Z3 = np.array([-1, 0, 1]) * .6 ** .5 * T / 2


def linea(c, q):
    """Fuerza por mm en las dos puntas de un cordon recto: fuerza total y momento respecto de su centro (sin torsion propia)."""
    n, cen, ax, L = c
    if n not in LIN:
        X = IF[n]; M = X[3:] - np.cross(cen, X[:3].T).T; M = M - np.outer(ax, ax @ M); LIN[n] = np.array([X[:3] / L + np.cross(M.T, s * L / 2 * ax).T / (L ** 3 / 12) for s in (1, -1)])
    return LIN[n] @ q


def grupo(cor, q, puntas=False):
    """Fuerza por mm con el metodo de la memoria (verif.grupo): los cordones de una interfaz como un solo grupo elastico, con la fuerza y el momento totales del FEA.
    Descarta la fuerza que un cordon le hace al otro a traves de la chapa (se anula entre los dos)."""
    k = tuple(c[0] for c in cor)
    if k not in LIN:
        P = np.concatenate([c[1] + np.linspace(-.5, .5, 21)[:, None] * c[3] * c[2] for c in cor]); w = np.concatenate([np.r_[1, np.tile((4, 2), 9), 4, 1] * c[3] / 60 for c in cor])      # Simpson: inercia exacta de cada cordon
        X = sum(IF[c[0]] for c in cor); r = P - (P * w[:, None]).sum(0) / w.sum(); M = X[3:] - np.cross((P * w[:, None]).sum(0) / w.sum(), X[:3].T).T
        om = np.linalg.pinv(sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, w))) @ M; LIN[k] = X[:3] / w.sum() + np.cross(om.T[None], r[:, None]).transpose(0, 2, 1)
        a = np.arange(N) % 7 - 3.; F0 = X @ a; assert abs(np.linalg.norm(LIN[k] @ a, axis=1).max() / V.grupo(P, w, F0[:3], M @ a)[0] - 1) < 1e-9
    v = LIN[k] @ q; return v[[j for i in range(len(cor)) for j in (21 * i, 21 * i + 20)]] if puntas else np.linalg.norm(v, axis=1).max()


def corte(k, q):
    """Fuerza y momentos (N, N.mm) del corte A y tension normal por punto [s, espesor]."""
    s, S = COR[k]; sn = S @ q; ds = s[1] - s[0]; m = sn @ W3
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


ROL = {k['id']: k['rol'] for k in CA.K5}; HK = {'T': cateto('w_x_trans'), 'C': cateto('w_x_col')}


def a_norma(k, v, n, sx, tipo):
    """La memoria usa filetes de 6 mm: su uso se pasa al cateto por norma (la resistencia es proporcional al cateto)."""
    k = k.split('~')[0]
    if '.filete' not in k: return v['dcr']
    i, f = k.split('.')
    return v['dcr'] * 6 / (HK[tipo[i]] if f == 'filete' else CAT_[chapa(dict(id=i), sx)][dict(filete_tubo='barra', filete_viga='viga', filete_col='col')[f]])


PARED = {'cordon_sup_G8': 'G8.filete_viga', 'cordon_lat_G5': 'G5.filete_viga', 'TI_lat_G5': 'G5.filete_col', 'col_G8': 'G8.filete_col', 'TI_sup_G3': 'G3.filete_viga', 'col_G3': 'G3.filete_col'}


def pared_nm(res, t1=6.35):
    """Pared del tubo bajo chapa longitudinal con fuerza normal y momento en el plano de la chapa: N/Rn + M/Mn (D-153).
    Mn: AISC 360-22 K2.3 y J10.10, Manual AISC 15.a parte 9, ec. 9-32 (cara empotrada en sus bordes), phi = 1,00. Suma lineal: DG 24, ec. K3-20, por analogia."""
    out = {}
    for k, r in res.items():
        b = k.rstrip('+-')
        if b in PARED:
            i, f = PARED[b].split('.'); M = abs(res[f'{i}{k[len(b):]}.{f}']['M'][2]) * 1e6; W, L = r['B'], r['N']
            Mn = r['t'] ** 2 * r['Fy'] / 4 * (2 * W / L + 4 * L / (W - t1) + 8 * (W / (W - t1)) ** .5) * L * r['Qf']
            out[k + '.NM'] = dict(dcr=r['dcr'] + M / Mn, R=r['R'], M=M, N=L, Mn=Mn)
    return out


def eval_fea(d, lc, n, cs, q, sx):
    """Mismos chequeos que tipo.eval_nudo, con las fuerzas del FEA."""
    R, inst = TP.instancias(CA.TIPO, d, n); ext = {k: (b, *ND.extremo(d, lc, b)) for k, b in R.items()}; res = {}
    for c, cc, b in inst:
        g = chapa(c, sx); HH = CAT_[g]; P = PLACA[g]; i = c['id']; mx = lambda L: max(np.linalg.norm(linea(k, q), axis=1).max() for k in L)
        res[i + '.filete_tubo'] = V.filete(mx(P['barra']), HH['barra'], cs); res[i + '.base_tubo'] = cc.metal_base(res[i + '.filete_tubo']['q'])
        res[i + '.filete_tubo~grupo'] = V.filete(grupo(P['barra'], q), HH['barra'], cs); res[i + '.base_tubo~grupo'] = cc.metal_base(res[i + '.filete_tubo~grupo']['q'])
        Nn, Mi, Mo, _, _ = corte((g, 'A'), q); res[i + '.whitmore'] = cc.whitmore_seccion(dict(N=-Nn / 1e3, Mip=Mi / 1e6, Mop=Mo / 1e6))
        for cual, par, l, nom in (('b', P['viga'], cc.lb, 'viga'), ('c', P['col'], cc.lc, 'col')):
            X = sum(np.r_[IF[k[0]][:3] @ q, IF[k[0]][3:] @ q - np.cross(sum(p[3] * p[1] for p in par) / sum(p[3] for p in par), IF[k[0]][:3] @ q)] for k in par)
            r = V.filete(mx(par), HH[nom], cs); r.update(F=P['B'] @ X[:3] / 1e3, M=P['B'] @ X[3:] / 1e6, l=l); res[f'{i}.filete_{nom}'] = r
            rg = res[f'{i}.filete_{nom}~grupo'] = V.filete(grupo(par, q), HH[nom], cs); res[f'{i}.base_{nom}~grupo'] = cc.metal_base(rg['q'], TP.RECIBE[c['viga_n' if cual == 'b' else 'col_n']])
            res[f'{i}.borde_{nom}'] = cc.borde(cual, r); res[f'{i}.base_{nom}'] = cc.metal_base(r['q'], TP.RECIBE[c['viga_n' if cual == 'b' else 'col_n']])
    fop = CA.fop(ext)
    for k, r in CA.caras(res, ext, fop, cs): res[k] = r
    for k in CA.K5:
        w = 'w_TRANS_riel>RIEL' if k['rol'] == 'T' else 'w_COL_riel>RIEL'; X = IF[w] @ q; cen = np.array((-60, 0, 0) if k['rol'] == 'T' else (0, 60, 0)); M = X[3:] - np.cross(cen, X[:3])
        P_ = abs(X[0 if k['rol'] == 'T' else 1]); Mip = M[1] if k['rol'] == 'T' else M[0]; Mop = M[2]      # en el plano del larguero: gira alrededor de la normal al plano larguero-barra
        Be = V.k1_Be(k['B'], k['t'], k['Fy'], k['Bb'], k['tb'], k['Fyb']); P_ = P_ * np.sign(ext[k['rol']][1][0] or 1)
        res[k['id'] + '.filete'] = V.k5(P_, Mip, Mop, k['Bb'], k['Bb'], k['th'], HK[k['rol']], Be, beta=k['Bb'] / k['B']); res[k['id'] + '.filete'].update(P=P_, Mip=Mip, Mop=Mop)
        res[k['id'] + '.pared'] = dict(V.pared_T(P_, Mip, Mop, k['B'], k['t'], k['Fy'], k['Bb'], k['Bb'], k['tb'], k['Fyb'], k['th'], fop), P=P_, Mip=Mip, Mop=Mop)
    return res | pared_nm(res)


def serie(q):
    """Tensiones de servicio (dividido 1,5) para fatiga: {punto de lectura: (categoria, vector)}."""
    r = {}
    for g, P in PLACA.items():
        G = {k: .707 * v for k, v in CAT_[g].items()}
        Nn, Mi, Mo, _, s = corte((g, 'A'), q); b = np.ptp(s) * len(s) / (len(s) - 1); r[g + '.A'] = [Nn / (b * T) + i * Mi / (T * b * b / 6) + j * Mo / (b * T * T / 6) for i in (1, -1) for j in (1, -1)]
        r[g + '.barra.garganta~grupo'] = grupo(P['barra'], q, True) / G['barra']; r[g + '.barra.garganta'] = np.concatenate([linea(k, q) for k in P['barra']]) / G['barra']
        for k, c in (('viga', 'Bviga'), ('col', 'Bcol')):
            r[f'{g}.{k}.garganta~grupo'] = grupo(P[k], q, True) / G[k]; r[f'{g}.{k}.garganta'] = np.concatenate([linea(x, q) for x in P[k]]) / G[k]
            _, _, _, sn, s = corte((g, c), q); m, f = sn @ W3, 12 * (sn @ (W3 * Z3)) / T * .5; po = [np.polyval(np.polyfit(s, y, 1), [s[0], s[-1]]) for y in (m, f)]
            r[f'{g}.{k}.B'] = po[0]; r[f'{g}.{k}.B+flexion'] = np.r_[po[0] + po[1], po[0] - po[1]]
    return {k: np.array(v) / 1.5 for k, v in r.items()}


CATS = lambda k: ('E',) if k.endswith('.A') else ('F',) if 'garganta' in k else ('C', 'C2')


def nudos(E):
    ns = [n for n, p in E[0][2]['N'].items() if es_nudo(p) and len(ND.barras_en(E[0][2], n)) == 9]; assert len(ns) == 16, len(ns)
    return ns


def tarea(a):
    """Un estado del carro (posicion, directa o reflejada) de una variante y un modo."""
    var, modo, i = a; E = F.estados(var); ND.ALMA = ALMA if modo == 'sin M' else set(); mem, fea, S = {}, {}, {}; mr = 0; pos, refl, d = E[i]
    ns = nudos(E)
    for lc in d['LC']:
        cs = B.caso(lc)
        if not cs or (refl and lc not in F.LCS): continue            # los estados reflejados solo cuentan para fatiga
        for n in ns:
            q, lib, A, sx = cargas(d, lc, n, modo)
            if modo == 'con M': r = z['R'] @ q; mr = max(mr, (np.abs(r - lib) / np.r_[[np.abs(lib[:3]).max()] * 3, [max(np.abs(lib[3:]).max(), 1e6)] * 3]).max())
            if not refl:
                x, y = TP.eval_nudo(CA.TIPO, d, lc, n, cs), eval_fea(d, lc, n, cs, q, sx)
                x.update(pared_nm(x))
                for k, v in y.items():
                    x[k] = x[k.split('~')[0]]; um = a_norma(k, x[k], n, sx, ROL); f = k.replace('+', '').replace('-', '')              # los lados + y -, juntos
                    for D_, u, o_ in ((mem, um, v['dcr']), (fea, v['dcr'], um)):
                        if u > D_.get(f, (-1,))[0]: D_[f] = (float(u), float(o_), pos, var, n, int(lc))
            if lc in F.LCS:
                for k, v in serie(q).items(): S.setdefault((n, k), []).append(v)
    return a, mem, fea, {k: np.array(v) for k, v in S.items()}, mr


def fatiga(S, var):
    """S: {(nudo, punto): lista de 14 estados}. Mayor uso por tipo de punto y categoria."""
    fat = {}
    for (n, k), v in S.items():
        f = k.replace('P.', '.').replace('M.', '.')
        for c in CATS(k):
            r = F.evaluar(np.array(v), c, w=CAT_[k.split('.')[0]].get(k.split('.')[1], 6.35), tp=T); t = (r['U'], r['dS'], r['dQ'], r['n'], n, var)
            if t[0] > fat.get(f'{f}|{c}', (-1,))[0]: fat[f'{f}|{c}'] = t
    return fat


def main():
    R = {m_: dict(memoria={}, fea={}, fatiga={}) for m_ in MODOS}; mr = 0; SS = {}
    for v in VARS: F.estados(v)                                          # leidos antes de abrir los procesos: los comparten
    with ProcessPoolExecutor(4, mp_context=get_context('fork')) as ex:
        for (var, modo, i), me, fe, S, r in ex.map(tarea, [(v, m_, i) for v in VARS for m_ in MODOS for i in range(14)]):
            mr = max(mr, r)
            for nom, D_ in (('memoria', me), ('fea', fe)):
                for k, v in D_.items():
                    if v[0] > R[modo][nom].get(k, (-1,))[0]: R[modo][nom][k] = v
            for k, v in S.items(): SS.setdefault((var, modo), {}).setdefault(k, []).append(v)
    for (var, modo), S in SS.items():
        for k, v in fatiga(S, var).items():
            if v[0] > R[modo]['fatiga'].get(k, (-1,))[0]: R[modo]['fatiga'][k] = v
    R['reaccion_vs_RISA'] = float(mr); json.dump(R, open(sys.argv[4], 'w'), indent=0, ensure_ascii=False); print('reaccion contra RISA %.2e' % mr)


if __name__ == '__main__': main()
