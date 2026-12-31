"""Fatiga de los nudos del carro: AISC 360-22 ap. 3 rige, ISO 5049-1 §7 de control (criterio D-122, D-123).
Estados: caso I (LC 4 a 13 de RISA V20) ÷ 1,5. Con el carro excavando el rango se repite en cada pasada: n = 1,2e6 (D-125).
Uso: python3 fatiga_carro.py -> /tmp/n24/fat.pkl"""
import sys, json, pickle, collections
import numpy as np
import calc_nudos as C
import fatiga_nudos as FN                                                # envuelve verif.grupo, verif.k5 y Cartela para registrar tensiones
import fatiga as F, barras as BA
F.LCS = list(range(4, 14)); F.QUIETO = list(range(10)); F.N1 = F.N2                    # carro: todos los estados son con el carro excavando
REG, CTX = FN.REG, FN.CTX
_bu = C.borde_unico
def _borde(c, *a):
    CTX.append((c.nombre + '.interfazu', c.t, 1))
    try: return _bu(c, *a)
    finally: CTX.pop()
C.borde_unico = _borde
B = C.B


def series(evalua, item):
    S = {}
    for lc in F.LCS:
        REG.clear(); evalua(item, lc, 'I'); vis = {}
        for x in REG:
            k = vis[x['id']] = vis.get(x['id'], 0) + 1; S.setdefault(f"{x['id'].split('.')[-1]}#{k}", []).append(dict(x))
    return S


def sumar(d, k, r):
    """Guarda en d[k] el registro de mayor uso AISC y, aparte, los máximos reales de la tensión pico (3.1) y del control ISO entre todos los registros."""
    a = d.get(k); n = dict(r) if a is None or r['U'] > a['U'] else a; L = [x for x in (a, r) if x]
    n['picoM'] = max(x.get('picoM', x.get('pico', 0)) for x in L); I = [x.get('isoM') or dict(U=x['iso']['U'], donde=x.get('donde', '')) for x in L if x.get('iso')]
    if I: n['isoM'] = max(I, key=lambda z: z['U'])
    d[k] = n


def fat(evalua, item):
    out = {}; sh = lambda v: np.array(v).reshape(1, 10, *np.shape(v)[1:])
    for k, L in series(evalua, item).items():
        x = L[0]
        if 's' in x: out[k] = F.evaluar(sh([y['s'] for y in L]), 'E' if x.get('d', [0] * 5)[4] <= 13 else "E'", fmax=.66 * B.FY_F24, dat=(lambda e, l, j, L=L: L[l]['d']) if 'd' in x else None); continue
        if 'k5' in x: out[k + '.garganta'] = F.evaluar(sh([y['k5'] for y in L]), 'F'); continue
        q = sh([y['q'] for y in L]); out[k + '.garganta'] = F.evaluar(q / (.707 * x['h']), 'F')
        if x['t'] and x['eje'] is not None:
            qn = q[..., x['eje']]; m = qn.shape[-1]; n = 40; a = [np.arange(i, i + n) for i in range(0, m, n)]
            if k.startswith('interfazu'): i1 = np.concatenate(a[0::2]); i2 = np.concatenate(a[1::2])
            else: i1, i2 = np.arange(m // 2), np.arange(m // 2, m)
            q1, q2 = qn[..., i1], qn[..., i2]; s = np.concatenate([(q1 + q2) / x['t'] + 3 * z * (q1 - q2) / x['t'] for z in (1, -1)], -1)
            dat = lambda e, l, j, a=q1, b=q2: (a[e, l, j % a.shape[-1]], b[e, l, j % a.shape[-1]])
            out[k + '.borde_C'] = F.evaluar(s, 'C', fmax=.66 * B.FY_F24, dat=dat); out[k + '.borde_C2'] = F.evaluar(s, 'C2', w=x['h'], tp=x['t'], dat=dat)
            for z in ('.borde_C', '.borde_C2'): out[k + z].update(t=x['t'], h=x['h'])
    return out


def barras(M):
    out = {}
    for m, (i, j, s) in M.D['M'].items():
        if s not in B.SHAPE: continue
        if i not in M.D['N'] or j not in M.D['N']: continue
        J = BA.nudos_en(M.D, m); S = np.stack([BA.secciones(M.D, m, l, J)[2] for l in range(10)]); P = [(0, i), (4, j)] + [(5 + 2 * q + c, n) for q, (_, n) in enumerate(J) for c in (0, 1)]
        for k, n in P:                                                  # extremos y las dos caras de cada nudo intermedio
            v = S[:, k]; r = F.evaluar(F.esquinas(v, B.SHAPE[s])[None], 'E', fmax=.66 * B.FY_TUBO, dat=lambda e, l, j, v=v: v[l][[0, 4, 5]]); r.update(sec=B.SHAPE[s], barra=m, donde=f'barra {m}, nudo {n}'); sumar(out, (m, n), r)
    return out


if __name__ == '__main__':
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); G = json.loads((C.AQ.parent / 'datos/uniones.json').read_text()); M = C.Modelo(D, G)
    assert D['LC'][:10] == F.LCS and all(C.caso(l) == 'I' for l in F.LCS)
    K = {g['id']: C.armar_cartela(M, g) for g in G['cartelas']}; R = {}
    for g in G['cartelas']:
        for k, r in fat(lambda g, lc, cs: C.eval_cartela(M, *K[g['id']], g, lc, cs), g).items(): R[(g['id'], k)] = r
    for u in G['ramas']:
        for k, r in fat(lambda u, lc, cs: C.eval_rama(M, u, lc, cs), u).items(): R[(u['id'], k)] = r
    Bm = barras(M); pickle.dump((R, Bm), open('/tmp/n24/fat.pkl', 'wb')); X = collections.defaultdict(list)
    for (i, k), r in R.items(): X[k].append((round(r['U'], 2), i, round(r['dS']), round(r['FSR']), round(r.get('pico', 0), 2)))
    for k, L in X.items(): print(f'{k:26s}', sorted(L, reverse=True)[:3])
    print('barras', sorted(((round(r['U'], 2), k, round(r['dS']), round(r['pico'], 2)) for k, r in Bm.items()), reverse=True)[:14])
