"""Compara la lectura del FEA de NS-10 superior con su memoria (LECTURA.md), con el comparador de ../ns2-inferior/comparar.py y las piezas de este nudo.
Uso: python comparar.py <r_malla.npz> <secciones.json> <malla.npz> <salida.json>   (V26_*.pkl en PUENTE_CACHE)"""
import importlib.util as iu, os, sys
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; os.environ['NUDO'] = 'J1'
sys.path.insert(0, str(AQ)); import datos, lectura                      # las de este nudo: quedan cargadas antes que las de NS-2
datos.T = lectura.L.T; lectura.T = lectura.L.T
s = iu.spec_from_file_location('comp_base', AQ.parent / 'ns2-inferior/comparar.py'); C = iu.module_from_spec(s); sys.modules['comp_base'] = C; s.loader.exec_module(C)
V, B, CA, IF = C.V, C.B, C.CA, C.IF

C.chapa = lambda c, sx: c['id']
C.PARED = {'rala_G5': 'G5.filete_viga', 'TI_lat_G5': 'G5.filete_col', 'col_G9': 'G9.filete_col', 'TI_inf_G1': 'G1.filete_viga', 'col_G1': 'G1.filete_col'}
VB = .75 * .60 * B.FU_F24 * 6.35                                         # N/mm: rotura a corte del metal base, un plano (AISC 360-22 J4.2(b), ec. J4-4)


def nudos(E):
    ns = [n for n, p in E[0][2]['N'].items() if datos.es_nudo(p) and len(C.ND.barras_en(E[0][2], n)) >= 7]; assert len(ns) == 4, len(ns)
    DIRECTOS.update(id(e[2]) for e in E if not e[1]); CA.POS_N.update({n: E[0][2]['N'][n] for n in ns}); return ns


car = C.cargas; DIRECTOS = set()


def cargas(d, lc, n, modo):
    """La rueda del carro sobre el nudo (barra RIGID) sale del equilibrio con las siete barras de RISA: vale tambien en los estados reflejados. Sin rueda queda la carga nodal del modelo (menos de 0.6 kN: peso de chapas)."""
    bs = C.ND.barras_en; C.ND.barras_en = lambda d, n: [b for b in bs(d, n) if not b['set'].startswith('RIGID')]
    try: q, lib, A, sx = car(d, lc, n, modo); qm, lm = (q, lib) if modo == 'con M' else car(d, lc, n, 'con M')[:2]
    finally: C.ND.barras_en = bs
    f, m = lm[:3].copy(), lm[3:].copy(); a = 6 * C.ORD.index('RUEDA')
    for i, g in enumerate(C.ORD):
        if i != a // 6: f += qm[6 * i:6 * i + 3]; m += qm[6 * i + 3:6 * i + 6] + np.cross(C.SEC[g]['centro'], qm[6 * i:6 * i + 3])
    q[a:a + 3] = -f; q[a + 3:a + 6] = -m + np.cross(C.SEC['RUEDA']['centro'], f)
    r = [b for b in bs(d, n) if b['set'].startswith('RIGID')]
    if r and (lc, r[0]['m'], r[0]['e']) in d['E']:                       # estado directo: contra la barra de RISA
        F = A @ C.ND.extremo(d, lc, r[0])[1] * 1e3; assert abs(F + f).max() < 600, (n, lc, F, f)
    elif id(d) in DIRECTOS: assert not r and abs(f).max() < 600, (n, lc, f)      # en los reflejados la rueda no figura como barra: se la ve aca
    return q, lib, A, sx


def recto(n):
    x = C._x[np.unique(C._c[C._p == C._n.index(n)])]; l = np.ptp(x, 0); a = l.argmax(); return (x.max(0) + x.min(0)) / 2, np.eye(3)[a], l[a]


# cordones que la memoria no tiene: chapa lateral del riel (R-ALA) y rigidizador (RP)
OTROS = {w: [(n, *recto(w + '_' + q)) for q in 'ab' for n in IF if n.startswith(f'{w}_{q}>')][::1] for w in ('w_RALA_riel', 'w_RP_alma', 'w_RP_rala', 'w_RP_ala_s', 'w_RP_ala_i')}
OTROS = {w: list({c[0].split('>')[0]: c for c in v}.values()) for w, v in OTROS.items()}      # una sola cara de cada cordon
c0, X = np.array((-66.35, 0, 0)), IF['w_TRANS_RALA>RALA']                 # transversal contra R-ALA: el comparador la busca con el nombre y el centro de NS-2
IF['w_TRANS_riel>RIEL'] = np.r_[X[:3], X[3:] - np.cross(c0, X[:3].T).T + np.cross((-60, 0, 0), X[:3].T).T]
base = C.eval_fea


def eval_fea(d, lc, n, cs, q, sx):
    res = base(d, lc, n, cs, q, sx); X = IF['w_COL_riel>RIEL'] @ q; F, M = X[:3] / 1e3, X[3:] / 1e6; b = dict(dir=np.array([0, -1., 0]))
    res['alma_COL'] = CA.alma(F[1], 0., 80., fin=True)
    r = res['COL.filete_perim'] = V.filete(CA.filete_columna(b, None, F, M, cs)['q'], 6.35, cs, Fy_base=B.FY_TUBO)
    k = CA.K5[0]; lr = k['B'] * (1 - k['Bb'] / k['B']) ** .5; res['TI.pared']['dcr'] /= .5 if k['le'] < lr else 1.      # extremo cercano no reforzado, AISC 360-22 K1.4, igual que la memoria
    for w, co in OTROS.items():
        m = max(np.linalg.norm(C.linea(c, q), axis=1).max() for c in co); e = w[2:]
        res[e + '.filete'] = V.filete(m, 6.35, cs); res[e + '.base'] = dict(dcr=m * (1 if 'RALA_riel' in w else 2) / VB)      # RP: filete en las dos caras de la misma chapa
    return res


def a_norma(k, v, n, sx, tipo):
    k = k.split('~')[0]
    if '.filete' not in k: return v['dcr']
    i, f = k.split('.'); return v['dcr'] * 6 / (C.CAT_[i][dict(filete_tubo='barra', filete_viga='viga', filete_col='col')[f]] if i in C.CAT_ else 6.35)


ev = C.TP.eval_nudo


def eval_mem(T, d, lc, n, cs):
    r = ev(T, d, lc, n, cs); r.update({w[2:] + e: dict(dcr=0.) for w in OTROS for e in ('.filete', '.base')}); return r      # 0: la memoria no los verifica


C.TP.eval_nudo = eval_mem; C.nudos, C.eval_fea, C.a_norma, C.cargas = nudos, eval_fea, a_norma, cargas
if __name__ == '__main__': C.main()
