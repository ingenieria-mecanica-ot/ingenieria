"""Datos de las bridas del carro a la testera para sus modelos de IDEA StatiCa: UC-01 (columna sobre la testera), UC-02 (columna mas larguero al costado, STEP NC-08) y UC-03 (pie de diagonal).
Geometria: STEP V8 (memorias/carro/geometria.json); esfuerzos de RISA V15 Pistones. Uso: python spec_carro_bridas.py <carpeta de salida>
La testera entra como un tramo de cajon soldado sin cargas propias, empotrado en una punta: el control es de la brida, no de la testera."""
import json, sys
from pathlib import Path
import numpy as np
import spec_carro as S

HF, T = 5, 'Testera'                                                       # S-CR20
cen = lambda c: np.array(c['P']) + ((np.array(c['c']) - np.array(c['P'][0])) @ np.array(c['n'])) * np.array(c['n'])      # cara -> plano medio


def cajon(fuT, wT, z=(2218., 2438.)):
    return dict(fuT=fuT / 1e3, fuW=.18, wT=wT / 1e3, wH=(z[1] - z[0] + fuT + 4.76) / 1e3, fbT=.00476, fbW=.18, wD=(171.5 - 2 * wT) / 1e3), (z[1] + fuT)


def barra(m, x, y, ini, **k):
    return dict(barra=m, m=m, B=80, origen=[v * ini / 1e3 for v in x], x=list(x), y=list(y), continua=False, ends=[('End', m, k.pop('e'))], **k)


def armar(nc, nudo, titulo, tit_b, wT, placas, cordones, grupos, tapas, miembros, ch=()):
    n = S.N[nudo]; sec, z = cajon(tit_b, wT); pl = lambda P: [[float(v) for v in (np.array(p) - n) / 1e3] for p in P]
    te = dict(barra=T, m=T, B='testera', seccion=sec, tapa_z=(z - n[2]) / 1e3, centro_x=float(np.sign(n[0])) * 1.6e-3, origen=[0, 0, 0], x=[0., 1., 0.], y=[-1., 0., 0.], continua=True, ends=[])
    return dict(nc=nc, nudo=nudo, titulo=titulo, miembros=[te] + miembros, chapas=[dict(c, V=pl(c['V'])) for c in ch], placas=[dict(p, V=pl(p['V'])) for p in placas], cordones=cordones, grupos=[dict(g, centro=pl([g['centro']])[0]) for g in grupos], tapas=tapas)


def rect(c, u, v, a, b): return [np.array(c) + i * a * np.array(u) + j * b * np.array(v) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def brida(x0, y0, sup, tg, tut, eje, pre):
    """Placa G, base UT y cuatro M16. eje 'z': sobre la testera; 'x': en su costado (hacia -x). sup: cara de la testera donde apoya la base."""
    y = (0, 1, 0)
    if eje == 'z': u, d, c0 = (1, 0, 0), np.array([0, 0, 1.]), np.array([x0, y0, sup])
    else: u, d, c0 = (0, 0, 1), np.array([-1., 0, 0]), np.array([sup, y0, x0])
    ut, g = c0 + d * tut / 2, c0 + d * (tut + tg / 2)
    P = [dict(nombre=pre + 'UT', t=tut / 1e3, acero='F-36', V=rect(ut, u, y, 82, 110), aporte='filletFront'), dict(nombre=pre + 'G', t=tg / 1e3, acero='F-24', V=rect(g, u, y, 82, 110))]
    return P, dict(nombre=pre + 'M16', placas=[pre + 'G', pre + 'UT'], centro=list(c0 + d * tut), x=list(u), y=list(y), pos=[(a * .058, b * .082) for a in (-1, 1) for b in (-1, 1)]), float((d * (tut + tg / 2))[2 if eje == 'z' else 0])


def nervios(k, ii, pre): return [dict(nombre=f'{pre}N{j + 1}', t=9.52e-3, acero='F-24', V=cen(S.G[k]['chapas'][i])) for j, i in enumerate(ii)]


def casos(g, nudos, refl):
    F, I = [], []; ks = [(w['barra'], w['ends'][0][2]) for w in g['miembros'] if w['ends']]
    for n, mm in nudos.items():
        E = np.diag(refl[n]).astype(float); dt = np.linalg.det(E)
        for (b0, _), m in zip(ks, mm):                                       # la barra reflejada tiene que coincidir con la del modelo
            i, j, _s = S.D['M'][m]; d = S.N[j if i == n else i] - S.N[n]; d = E @ d / np.linalg.norm(d); assert d @ np.array(next(w['x'] for w in g['miembros'] if w['barra'] == b0)) > .9999, (n, m)
        for lc in S.D['LC']:
            if S.CN.caso(lc) is None: continue
            f = []
            for m in mm: a = S.accion(lc, dict(m=m, e='I' if S.D['M'][m][0] == n else 'J')); f.append(np.r_[E @ a[:3], dt * (E @ a[3:])])
            F.append(f); I.append((lc, n))
    F = np.array(F); sel = {}
    for i in range(len(ks)):
        for j in range(6):
            v = F[:, i, j]
            if abs(v).max() < (100 if j < 3 else 20): continue
            for h in {int(v.argmax()), int(v.argmin())}: sel.setdefault(h, []).append(f'{ks[i][0]}.{"FM"[j > 2]}{"XYZ"[j % 3]}')
    return [dict(nombre=f'LC{I[h][0]} {I[h][1]}', lc=I[h][0], nudo=I[h][1], motivo=mo, barras=[dict(barra=b, extremo='End', F=[round(float(x), 1) for x in F[h, i, :3]], M=[round(float(x), 2) for x in F[h, i, 3:]]) for i, (b, _) in enumerate(ks)]) for h, mo in sorted(sel.items())], len(I)


def nudo_columna(nc, n, cols, k, side):
    c = S.N[n]; s = np.sign(c[0]); P, gr, ini = brida(c[0], 612.5, 2444.35, 15.88, 28.58, 'z', ''); ini += 2444.35 - c[2]; G = [gr]; tapas = {cols[0]: 'G'}; e = lambda m: 'I' if S.D['M'][m][0] == n else 'J'
    P += nervios(k, (5, 7, 8, 9) if k == 'UC-01' else (12, 14, 15, 16), ''); W = [(f'N{i}', o, HF) for i in range(1, 5) for o in ('G', cols[0])]
    P.append(dict(nombre='DIAF', t=.00476, acero='F-24', V=rect([c[0] + 1.6 * s, 612.5, 2328], (1, 0, 0), (0, 0, 1), 81., 110), aporte='doubleFillet'))
    M = [barra(cols[0], (0., 0., 1.), (1., 0., 0.), ini, e=e(cols[0]))]
    if side:
        Q, g2, i2 = brida(2336., 612.5, c[0] - 87.35, 15.88, 22.23, 'x', 'L'); P += Q + nervios(k, (7, 9, 10, 11), 'L'); G.append(g2); tapas[cols[1]] = 'LG'; W += [(f'LN{i}', o, HF) for i in range(1, 5) for o in ('LG', cols[1])]
        M.append(barra(cols[1], (-1., 0., 0.), (0., 1., 0.), 87.35 + abs(i2), e=e(cols[1])))
    return armar(nc, n, S.G[k]['titulo'], 6.35, 4.76, P, W, G, tapas, M)


def pie(nc):
    n = 'N4'; c = S.N[n]; m = 'M169'; d = S.N[S.D['M'][m][1] if S.D['M'][m][0] == n else S.D['M'][m][0]] - c; d /= np.linalg.norm(d); q = S.G['UC-03']; t = q['tubos'][0]; a = np.array(t['a'])
    s0 = (c - np.array(t['c'])) @ a; punta = min((v - s0) * np.sign(a @ d) for v in t['s']); P, gr, _ = brida(750., 1103.33, 2450.7, 15.88, 22.23, 'z', '')
    P += [dict(p, nombre=x) for p, x in zip(nervios('UC-03', (0, 3), ''), ('N1', 'N2'))] + [dict(nombre='DIAF', t=.00476, acero='F-24', V=rect([751.6, 1070., 2328], (1, 0, 0), (0, 0, 1), 68.2, 110), aporte='doubleFillet')]
    w = dict(barra(m, d, (1., 0., 0.), 0, e='I' if S.D['M'][m][0] == n else 'J'), punta=float(punta) / 1e3, cartela='CART')
    ch = [dict(nombre='CART', t=.00952, V=cen(q['chapas'][2]), ranura=m, filete=HF, apoyos=[])]
    return armar(nc, n, q['titulo'], 12.7, 17.46, P, [('CART ' + m, 'G', HF), ('N1', 'G', HF), ('N2', 'G', HF), ('N1', 'CART ' + m, HF), ('N2', 'CART ' + m, HF)], [gr], {}, [w], ch)


if __name__ == '__main__':
    sal = Path(sys.argv[1]); R = {'N13': (1, 1, 1), 'N68': (1, -1, 1), 'N11': (1, 1, 1), 'N67': (1, -1, 1), 'N4': (1, 1, 1), 'N72': (1, -1, 1), 'N3': (-1, 1, 1), 'N71': (-1, -1, 1)}
    for g, nn in ((nudo_columna('UC-01', 'N13', ['M21'], 'UC-01', 0), {'N13': ['M21'], 'N68': ['M22']}), (nudo_columna('UC-02', 'N11', ['M6', 'M120'], 'NC-08', 1), {'N11': ['M6', 'M120'], 'N67': ['M5', 'M121']}),
                  (pie('UC-03'), {'N4': ['M169'], 'N72': ['M170'], 'N3': ['M171'], 'N71': ['M172']})):
        c, tot = casos(g, nn, R); json.dump(g, open(sal / f"{g['nc']}.json", 'w'), ensure_ascii=False, indent=0); json.dump(c, open(sal / 'cargas' / f"{g['nc']}.json", 'w'), ensure_ascii=False, indent=0)
        print(g['nc'], 'barras', [(w['barra'], np.round(w['origen'], 4).tolist(), round(w.get('punta', 0), 4)) for w in g['miembros']], 'placas', [p['nombre'] for p in g['placas']], '| casos', len(c), 'de', tot)
