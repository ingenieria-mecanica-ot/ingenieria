"""Nudos soldados del carro del redler: resistencia (AISC 360-22) y fatiga (AISC 360-22 ap. 3, ISO 5049-1 de control).
Geometría: STEP V8 (24 dic 2026), extraída por geo.py. Demanda: RISA V15 Pistones, tal como sale del reporte.
Uso: python3 calc_nudos.py [filete50 filete80]   -> nudos.json"""
import sys, json, pickle, collections
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; PU = AQ.parents[1] / 'puente'
sys.path[:0] = [str(AQ), str(PU / 'lib'), str(PU)]
import base as B
B.PERFIL['50X50X3.2'] = (50, 3.2)
B.SEC['50X50X3.2'] = B.tubo(50, B.K_T * 3.2); B.SEC_NOM['50X50X3.2'] = B.tubo(50, 3.2)
B.SHAPE.update({'2_Columna 50X50 Redler': '50X50X3.2', '2_Refuerzo 50x50 Redler': '50X50X3.2', '2_Columna 80x80 Redler': '80X80X6.35', '2_Refuerzo 80x80 Redler': '80X80X6.35'})
import verif as V, nudo as ND, tubos as TU
from cartela import Cartela
import risa

LC = pickle.load(open(AQ.parent / 'datos' / 'lc.pkl', 'rb')) if (AQ.parent / 'datos' / 'lc.pkl').exists() else {}
def caso(lc):
    n = LC[lc].strip(' "'); return 'III' if n.startswith('III-') else 'II' if n.startswith('II-') else 'I' if n.startswith('I-') else None
BETA = json.loads((AQ.parent / 'datos' / 'beta.json').read_text())           # rotación local de las barras, reporte RISA
def ejes(d, m):
    """Ejes locales de RISA con Z vertical y rotación β. Convención comprobada por equilibrio de los nudos (equilibrio.py)."""
    i, j, _ = d['M'][m]; x = np.subtract(d['N'][j], d['N'][i]); L = np.linalg.norm(x); x = x / L; Zv = np.array([0, 0, 1.0])
    if abs(abs(x @ Zv) - 1) < 1e-6: z = np.array([1.0, 0, 0]) * np.sign(x @ Zv)
    else: z = np.cross(x, Zv); z /= np.linalg.norm(z)
    y = np.cross(z, x); b = np.radians(BETA.get(m, 0)); return x, y * np.cos(b) + z * np.sin(b), z * np.cos(b) - y * np.sin(b), L
ND.ejes = ejes
W50, W80 = 3.0, 5.0                      # cateto de los filetes sobre tubo de 50×50×3,2 y sobre tubo de 80×80×6,35
NERV_G10 = 36.8 + 6.35 + 13.0             # largo de la huella chapa + nervios sobre M182, medido en el STEP (dentro del tubo)
def cat_filete(b): return W50 if b == 50 else W80


def fcomp(v, s):
    return v[0] * 1e3 / s['A'] + abs(v[4]) * 1e6 / s['Sy'] + abs(v[5]) * 1e6 / s['Sz']


class Modelo:
    """barras, cartelas y uniones directas del carro"""
    def __init__(self, D, G):
        D['M'] = {m: x for m, x in D['M'].items() if x[0] in D['N'] and x[1] in D['N']}; self.D, self.G = D, G
        self.T = G['tubos']; self.barras = {}
        for n in D['N']:
            for b in ND.barras_en(D, n):
                self.barras[(b['m'], n)] = b
        self.diag = set(G['diagonales'])

    def sec(self, lc, m, k): return self.D['S'][m][self.D['LC'].index(lc), k]

    def ext(self, lc, m, n):
        b = self.barras[(m, n)]; v = np.array(self.D['E'][(lc, m, b['e'])], float)
        if m in self.diag: v[3:] = 0
        x, y, z = b['ejes']; sg = -1 if b['e'] == 'I' else 1
        return b, v, sg * (v[0] * x + v[1] * y + v[2] * z), sg * (v[3] * x + v[4] * y + v[5] * z)


def armar_cartela(M, g):
    """Cartela en ejes locales con origen en el nudo de RISA de la barra ranurada."""
    b = M.barras[(g['barra'], g['nodo'])]; a = b['dir']; PT = np.array(M.D['N'][g['nodo']], float)
    P = np.array(g['P']); n = np.array(g['n']); cen = P.mean(0)
    ap = sorted(g['apoyos'], key=lambda s: (-s['B'], -s['L'])); e = []
    for s in ap:
        p, q = np.array(s['p']), np.array(s['q']); d = (q - p) / np.linalg.norm(q - p); m = np.cross(n, d); m *= np.sign((cen - p) @ m); e.append((p, q, d, m))
    if len(e) > 1 and abs(e[0][3] @ e[1][3]) > .9: uni = True      # los dos apoyos están sobre un mismo borde recto (tubos enrasados)
    else: uni = len(e) == 1
    ey = e[0][3]                                                      # normal a la cara de la «viga», hacia la chapa
    ex = e[1][3] if not uni else e[0][2] * (np.sign((cen - PT) @ e[0][2]) or 1)
    loc = lambda X: np.array([(X - PT) @ ex, (X - PT) @ ey])
    poli = [tuple(loc(x)) for x in P]
    segs = [sorted(loc(x)[0] for x in s[:2]) for s in e]; vi = segs[0] if not uni else [min(s[0] for s in segs), max(s[1] for s in segs)]; eb = loc(e[0][0])[1]
    if not uni: co = sorted(loc(x)[1] for x in e[1][:2]); ec = loc(e[1][0])[0]
    else: co, ec = (0.0, 1.0), 0.0
    th = float(np.degrees(np.arctan2(a @ ex, a @ ey)))
    bt, t = B.PERFIL[B.SHAPE[b['set']]]; tubo = dict(B=bt, t=B.K_T * t, Fy=B.FY_TUBO, Fu=B.FU_TUBO)
    sW = abs((np.array(g['punta']) - PT) @ a)
    c = Cartela(g['id'], poli, g['t'], B.FY_F24, B.FU_F24, eb, ec, th, sW, g['Lov'], tubo, tuple(vi), tuple(co), K=0.7 if uni else 0.5,
                n_g=np.cross(ex, ey), a_g=a, eje_x=ex, rigido='b')
    c.uni, c.segs = uni, segs
    c.ap, c.h_t, c.exc = ap, cat_filete(bt), float(np.linalg.norm((PT - np.array(g['punta'])) - ((PT - np.array(g['punta'])) @ a) * a))
    return c, b


def borde_unico(c, ac, h, cs):
    """Cartela con un solo borde soldado: toda la acción de la barra pasa por ese borde (método elástico, DG 29 §5.1 para el reparto máx/medio)."""
    y = c.eb; z = c.t / 2
    P, W = V.lineas([((x0, y, s), (x1, y, s)) for x0, x1 in c.segs for s in (-z, z)])
    ey = np.cross(c.n_g, c.eje_x); F = ac['F']; F3 = np.array([F @ c.eje_x, F @ ey, F @ c.n_g]) * 1e3
    cen = (P * W[:, None]).sum(0) / W.sum(); M3 = np.cross(-cen, F3)
    q, i, L, _ = V.grupo(P, W, F3, M3); qm = np.linalg.norm(F3) / L; qp = max(q, 1.25 * qm); r = V.filete(qp, h, cs, Fy_base=B.FY_TUBO)
    lb = L / 2; d = P[:, 0] - cen[0]; Ix = (W * d * d).sum(); A = lb * c.t; N, Vp, Mz = F3[1], F3[0], M3[2]
    Nr, Vr, Mr = .9 * c.Fy * A, 1.0 * .6 * c.Fy * A, .9 * c.Fy * c.t * Ix / 2 / abs(d).max()        # módulo elástico del borde
    Rs = [float((W * (N / L + Mz * d / Ix))[(P[:, 0] > x0 - .1) & (P[:, 0] < x1 + .1)].sum()) for x0, x1 in c.segs]
    r.update(qpk=qp, F=F3 / 1e3, M=M3 / 1e6, L=L, Rs=Rs, borde=abs(N) / Nr + abs(Mz) / Mr + (Vp / Vr) ** 2)
    return r


def eval_cartela(M, c, b, g, lc, cs):
    _, v, F, Mo = M.ext(lc, g['barra'], g['nodo']); ac = c.accion(v, F, Mo); r = {}
    r['rotura del tubo en la ranura'] = c.rotura_tubo(ac['N']); r['filetes tubo-chapa'] = ft = c.filetes_tubo(ac, c.h_t, cs)
    r['pared del tubo junto al filete'] = c.corte_pared(ac['N']); r['sección de Whitmore'] = c.whitmore_seccion(ac); r['bloque de corte'] = c.bloque(ac['N'])
    r['chapa junto al filete del tubo'] = c.metal_base(ft['q'])
    for k, s in enumerate(c.ap):
        tb = B.PERFIL['80X80X6.35' if s['B'] == 80 else '50X50X3.2'][1] * B.K_T; h = cat_filete(s['B']); cual = 'bc'[k]
        if not c.uni: f = c.interfaz(cual, ac, h, cs); bo = c.borde(cual, f)['dcr']
        else: f = borde_unico(c, ac, h, cs); bo = f['borde']
        nm = f"apoyo en {s['barra']}"
        r[f'filetes, {nm}'] = f; r[f'borde de la chapa, {nm}'] = dict(dcr=bo); r[f'pared junto al filete, {nm}'] = c.metal_base(f['qpk'], dict(t=tb, Fu=B.FU_TUBO))
        R = abs(f['Rs'][k]) if c.uni else abs(f['F'][1] if cual == 'b' else f['F'][0]) * 1e3; lg = c.segs[k][1] - c.segs[k][0] if c.uni else (c.lb, c.lc)[k]; fop = max([fcomp(M.sec(lc, m, n), B.SEC['80X80X6.35' if s['B'] == 80 else '50X50X3.2']) for m, n in s['barras_nodo']] + [0])
        if g['pieza'] == 'G10' and s['trans']:                 # con sus dos nervios la huella sobre M182 es un rectángulo de 30 × (37 + 6 + 17) mm
            w = V.pared_T(R, 0, 0, s['B'], tb, B.FY_TUBO, lg, NERV_G10, c.t, c.Fy, 90.0, fop); w['dcr'] = R / (w['lim']['Pcara'][0])
        else: w = V.placa_trans(R, s['B'], tb, B.FY_TUBO, lg, c.t, c.Fy) if s['trans'] else V.placa_long(R, s['B'], tb, B.FY_TUBO, c.t, lg, fop, Fu=B.FU_TUBO); w.update(R=R, fop=fop); r[f'cara del tubo, {nm}'] = w
    return r


def eval_rama(M, u, lc, cs):
    TU.H = min(cat_filete(u['B']), cat_filete(u['Bo'])) if u['Bo'] != u['B'] else cat_filete(u['B'])
    e = M.ext(lc, u['barra'], u['nodo']); pas = M.barras[tuple(u['pasante'])]
    fop = max([fcomp(M.sec(lc, m, n), B.SEC[B.SHAPE[M.D['M'][m][2]]]) for m, n in u['barras_nodo']] + [0])
    w, p, fw = TU.rama(e, pas, fop, cs, X_=u['X'])
    return {'filete perimetral': w, 'cara del tubo pasante': p}


def correr(M, evalua, items):
    best = {}
    for lc in M.D['LC']:
        cs = caso(lc)
        if not cs: continue
        for it in items:
            for k, r in evalua(it, lc, cs).items():
                key = (it['id'], k)
                if r['dcr'] > best.get(key, (-1,))[0]: best[key] = (float(r['dcr']), LC[lc].strip(' "'), lc, r)
    return best


if __name__ == '__main__':
    if len(sys.argv) > 2: W50, W80 = map(float, sys.argv[1:3])
    D = pickle.load(open(AQ.parent / 'datos' / 'P.pkl', 'rb')); G = json.loads((AQ.parent / 'datos' / 'uniones.json').read_text()); M = Modelo(D, G)
    C = {g['id']: armar_cartela(M, g) for g in G['cartelas']}
    print('excentricidad máx eje–nudo', max(c.exc for c, _ in C.values()))
    b1 = correr(M, lambda g, lc, cs: eval_cartela(M, *C[g['id']], g, lc, cs), G['cartelas']); b2 = correr(M, lambda u, lc, cs: eval_rama(M, u, lc, cs), G['ramas'])
    for nom, b in (('CARTELAS', b1), ('RAMAS', b2)):
        print(nom); x = collections.defaultdict(list)
        for (i, k), r in b.items(): x[k.split(', apoyo')[0]].append((round(r[0], 3), i, r[1], k[-5:]))
        for k, L in x.items(): print(f'  {k:36s}', sorted(L, reverse=True)[:3])
    pickle.dump((b1, b2), open('/tmp/n24/res.pkl', 'wb'))
