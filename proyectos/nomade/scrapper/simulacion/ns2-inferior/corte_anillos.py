"""Corte que pasa por el cordon de la columna y de la transversal contra el larguero, que K5 (P, Mip, Mop) no cuenta.
Cordon: P y momentos con K5; corte solo por los dos lados paralelos a el (acota); suma cuadratica. Tubo: corte del alma, AISC 360-22 G4 (Vn = 0,6 Fy 2 (H - 3t) t, phi 0,9).
Fatiga: corte / 1,5 sobre los dos lados, categoria F. Uso: python corte_anillos.py <r.npz> <secciones.json> <malla.npz> <salida.json>"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import comparar as C, numpy as np
GT = {'columna': .707 * C.HK['C'], 'transversal': .707 * C.HK['T']}      # garganta de cada cordon (D-146)
AN = {'columna': ('w_COL_riel>RIEL', 1, (0, 60, 0), C.CA.K5[1]), 'transversal': ('w_TRANS_riel>RIEL', 0, (-60, 0, 0), C.CA.K5[0])}


def tarea(a):
    var, modo, i = a; C.ND.ALMA = C.ALMA if modo == 'sin M' else set(); E = C.F.estados(var); pos, refl, d = E[i]; R, S = {}, {}
    ns = [n for n, p in E[0][2]['N'].items() if C.es_nudo(p) and len(C.ND.barras_en(E[0][2], n)) == 9]
    for lc in d['LC']:
        if not C.B.caso(lc) or (refl and lc not in C.F.LCS): continue
        for n in ns:
            q = C.cargas(d, lc, n, modo)[0]
            for k, (w, ax, cen, g) in AN.items():
                X = C.IF[w] @ q; M = X[3:] - np.cross(cen, X[:3]); V = np.delete(X[:3], ax); t = g['tb']; b = g['Bb']; vs = V / (2 * b * GT[k])      # N/mm2, cada componente por sus dos lados
                if lc in C.F.LCS: S.setdefault((n, k), []).append(vs / 1.5)
                if refl: continue
                Mip, Mop = (M[1], M[2]) if ax == 0 else (M[0], M[2]); u5 = C.V.k5(abs(X[ax]), Mip, Mop, b, b, 90, GT[k] / .7071, C.V.k1_Be(g['B'], g['t'], g['Fy'], b, t, g['Fyb']), beta=b / g['B'])['dcr']
                Vm = np.abs(V).max(); uv = np.abs(vs).max() / (.75 * .6 * C.V.FEXX); r = dict(cordon=(float(np.hypot(u5, uv)), float(u5), float(uv)), tubo=(float(Vm / (.9 * .6 * g['Fyb'] * 2 * (b - 3 * t) * t)),))
                for c, u in r.items():
                    if u[0] > R.get((k, c), ((-1,),))[0][0]: R[k, c] = (u, float(Vm / 1e3), float(X[ax] / 1e3), pos, var, n, int(lc))
    return a, R, S


if __name__ == '__main__':
    R, SS, out = {}, {}, {}
    for v in C.VARS: C.F.estados(v)
    with ProcessPoolExecutor(4, mp_context=get_context('fork')) as ex:
        for (var, modo, i), r, S in ex.map(tarea, [(v, m, i) for v in C.VARS for m in C.MODOS for i in range(14)]):
            for k, v in r.items():
                if v[0][0] > R.get((modo, *k), ((-1,),))[0][0]: R[(modo, *k)] = v
            for (n, k), v in S.items(): SS.setdefault((modo, k, var, n), []).append(v)
    for (modo, k, var, n), v in SS.items():
        e = C.F.evaluar(np.array(v), 'F', w=6., tp=6.35); u = (float(e['U']), float(e['dS']), n, var)
        if u > R.get((modo, k, 'fatiga'), (-1,)): R[modo, k, 'fatiga'] = u
    out = {' | '.join(k): v for k, v in R.items()}; json.dump(out, open(sys.argv[4], 'w'), indent=0, ensure_ascii=False)
    for k, v in sorted(out.items()): print(k, json.dumps(v, ensure_ascii=False))
