"""Datos del pivote del redler (NC-14) y del apoyo del piston (NC-17) para sus modelos de IDEA StatiCa. Geometria: STEP V8 (memorias/carro/geometria.json); esfuerzos de RISA V15 Pistones.
La placa de 15,88 va ranurada en los tubos. La fuerza del redler o del piston es la que falta para el equilibrio del nudo de RISA y entra por un tubo corto de 40 en el eje del pasador, soldado a la placa:
el agujero, el pasador y las placas EN2 y EN3 no se modelan. Uso: python spec_carro_placas.py <carpeta de salida>"""
import itertools, json, sys
from pathlib import Path
import numpy as np
import spec_carro as S
from spec_carro_bridas import cen

DEF = {'NC-14': dict(nudos=('N14', 'N60'), chapa=9, nombre='EN1', pin=(751.91, 3098.60), ranuras=('M21', 'M16', 'M129'), libres=('M129',), sin=()),
       'NC-17': dict(nudos=('N5', 'N61'), chapa=1, nombre='PP', pin=(-255., 3740.), ranuras=('M183', 'M80', 'M129', 'M207'), libres=('M129', 'M207'), sin=('M129',))}
PIN = 'Redler'


def hacer(nc):
    d = DEF[nc]; g, bs, _, _ = S.geometria(nc); n = g['nudo']; c = S.N[n]
    for w in g['miembros']:
        if w['barra'] in d['sin']: w.pop('contra'); w.pop('filete')
        if w['barra'] in d['libres']:
            q = next(t for t in S.G[nc]['tubos'] if any(b[0] == w['barra'] for b in t['barras'])); a = np.array(q['a']); s0 = (c - np.array(q['c'])) @ a; w['punta'] = float(min((v - s0) * np.sign(a @ np.array(w['x'])) for v in q['s'])) / 1e3; w['origen'] = [0., 0., 0.]
    P = [dict(nombre=d['nombre'], t=.01588, acero='F-24', V=[[float(v) for v in (p - c) / 1e3] for p in cen(S.G[nc]['chapas'][d['chapa']])])]
    o = [(d['pin'][0] - c[0]) / 1e3, 0., (d['pin'][1] - c[2]) / 1e3]
    g['miembros'].append(dict(barra=PIN, m=PIN, B='pasador', origen=[0., 0., 0.], corre=[-o[0], o[2]], x=[0., 1., 0.], y=[-1., 0., 0.], continua=False, ends=[('End', PIN, 'eq')]))
    g.update(placas=P, cordones=[], grupos=[], tapas={PIN: d['nombre']}, ranuras=[[b, d['nombre'], S.W[next(w['B'] for w in g['miembros'] if w['barra'] == b)]] for b in d['ranuras']])
    ks = [w['barra'] for w in g['miembros']]; F, I = [], []
    for m in d['nudos']:
        q = [b for b in S.barras(m) if b['B']]
        for E in S.ESP:
            par = [next((x for x in q if x['B'] == b['B'] and (E @ x['d']) @ b['d'] > .999), None) for b in bs]
            if None not in par and len(q) == len(bs): break
        else: raise SystemExit(f'{m} no es simetrico de {n}')
        dt = np.linalg.det(E); k = [b['m'] for b in bs]
        for lc in S.D['LC']:
            if S.CN.caso(lc) is None: continue
            A = dict(zip(k, (S.accion(lc, b) for b in par))); A[PIN] = -(sum(A.values()) + sum(S.accion(lc, b) for b in S.barras(m) if not b['B'])); F.append([np.r_[E @ A[b][:3], dt * (E @ A[b][3:])] for b in ks]); I.append((lc, m))
    F = np.array(F); sel = {}
    for i, j in itertools.product(range(len(ks)), range(6)):
        v = F[:, i, j]
        if abs(v).max() < (100 if j < 3 else 20): continue
        for h in {int(v.argmax()), int(v.argmin())}: sel.setdefault(h, []).append(f'{ks[i]}.{"FM"[j > 2]}{"XYZ"[j % 3]}')
    C = [dict(nombre=f'LC{I[h][0]} {I[h][1]}', lc=I[h][0], nudo=I[h][1], motivo=mo, barras=[dict(barra=b, extremo='End', F=[round(float(x), 1) for x in F[h, i, :3]], M=[round(float(x), 2) for x in F[h, i, 3:]]) for i, b in enumerate(ks)]) for h, mo in sorted(sel.items())]
    assert max(abs(sum(np.array(b['F']) for b in c['barras'])).max() for c in C) < 1
    return g, C, len(I)


if __name__ == '__main__':
    sal = Path(sys.argv[1])
    for nc in DEF:
        g, C, tot = hacer(nc); json.dump(g, open(sal / f'{nc}.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(sal / 'cargas' / f'{nc}.json', 'w'), ensure_ascii=False, indent=0)
        print(nc, [(w['barra'], np.round(w['origen'], 3).tolist(), round(w.get('punta', 0), 3), w.get('contra', '')) for w in g['miembros']], '| casos', len(C), 'de', tot)
