"""Datos de los nudos soldados del carro para armar sus modelos de IDEA StatiCa: geometria de los STEP V8 (memorias/carro/datos/uniones.json) y esfuerzos de RISA Pistones: V15, o la corrida de CARRO_PKL (mismos nudos y barras).
Uso: python spec_carro.py <carpeta de salida> [NC-xx ...]     Escribe NC-xx.json (geometria, m) y cargas/NC-xx.json (N, N·m; mismo formato que el puente).
Las diagonales van sin T, My ni Mz, como en las memorias del carro; con CARRO_M=1 conservan los momentos de RISA (memorias/_cargas-v26/RESULTADOS.md, Lectura 2). Se elige el caso maximo y minimo de cada componente de cada barra; cada caso es una sola combinacion."""
import itertools, json, os, pickle, re, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; CA = R / 'memorias/carro'; sys.path[:0] = [str(CA / 'lib'), str(R / 'memorias/puente/lib'), str(R / 'memorias/puente')]
from nodos import NC
import calc_nudos as CN                                                  # ejes locales de RISA del carro y caso de cada combinacion

NC['NC-01b'] = (['N89', 'N90'], 'Esquinas inferiores de atras del canasto (una diagonal menos)', ''); NC['NC-01'] = (['N91', 'N92'], *NC['NC-01'][1:])
D = pickle.load(open(os.environ.get('CARRO_PKL', CA / 'datos/P.pkl'), 'rb')); U = json.load(open(CA / 'datos/uniones.json')); G = json.load(open(CA / 'geometria.json')); DG = set(U['diagonales'])
N = {k: np.array(v, float) for k, v in D['N'].items()}; lado = lambda s: 80 if '80x80' in s else 50; W = {50: 3, 80: 5}
ESP = [np.diag(s).astype(float) for s in itertools.product((1, -1), (1, -1), (1,))]


def barras(n):
    o = []
    for m, (i, j, s) in ((m, v) for m, v in D['M'].items() if v[0] in N and v[1] in N):
        if n in (i, j): d = N[j if i == n else i] - N[n]; o.append(dict(m=m, e='I' if i == n else 'J', B=lado(s) if 'GID' not in s else 0, d=d / np.linalg.norm(d)))
        elif 'GID' not in s:                                             # cruza el nudo sin cortarse en RISA
            v = N[j] - N[i]; L = np.linalg.norm(v); t = (N[n] - N[i]) @ v / L
            if 1 < t < L - 1 and np.linalg.norm(N[n] - N[i] - t * v / L) < 1: o += [dict(m=m, e='pasa', t=t, B=lado(s), d=v / L), dict(m=m, e='eq', B=lado(s), d=-v / L)]
    return o


def accion(lc, b):
    """Accion de la barra sobre el nudo en ejes globales [N, N·m]."""
    x, y, z, L = CN.ejes(D, b['m']); il = D['LC'].index(lc)
    if b['e'] == 'pasa':                                                 # lado J: estacion siguiente, llevada al nudo (el corte es constante salvo peso propio)
        k = int(np.floor(b['t'] / L * 4 + 1e-6)) + 1; v = np.array(D['S'][b['m']][il, k], float); sg = -1; r = (k * L / 4 - b['t']) / 1e3 * x
    else: v = np.array(D['E'][(lc, b['m'], b['e'])], float); sg = -1 if b['e'] == 'I' else 1; r = 0 * x
    if b['m'] in DG and not os.environ.get('CARRO_M'): v[3:] = 0
    F = sg * (v[0] * x + v[1] * y + v[2] * z); M = sg * (v[3] * x + v[4] * y + v[5] * z) + np.cross(r, F)
    return np.r_[F, M] * 1e3


def geometria(nc):
    n = NC[nc][0][0]; bs = [b for b in barras(n) if b['B']]; c = N[n]; mm = {b['m'] for b in bs}
    ra = {r['barra']: r['pasante'][0] for r in U['ramas'] if r['nodo'] == n and r['pasante'][0] in mm}; ct = {q['barra']: q for q in U['cartelas'] if q['nodo'] == n}
    ini = {}
    for q in G.get(nc, {'tubos': []})['tubos']:                                             # extremo del tubo en el STEP, medido desde el nudo sobre su eje
        for t in q['barras']:
            for b in bs:
                if b['m'] == t[0]: a = np.array(q['a']); s0 = (c - np.array(q['c'])) @ a; s = [(v - s0) * np.sign(a @ b['d']) for v in q['s']]; ini[b['m']] = min(s)
    for m in mm - set(ini) - set(ra) - set(ct): ini[m] = -40.0            # sin STEP propio (NC-01b): igual que en su nudo gemelo
    if ra:
        for m in [m for m in ra if ini.get(m, 1) < 0]: ra.pop(m)          # la que llega hasta la cara de afuera es la que pasa
    con = {}
    for a, b in itertools.combinations(bs, 2):
        if a['B'] == b['B'] and a['d'] @ b['d'] < -.9999 and (a['m'] == b['m'] or (a['m'] not in ra and b['m'] not in ra and a['m'] not in ct and b['m'] not in ct)): con[a['m'], a['e']] = b; con[b['m'], b['e']] = None
    M = []
    for b in bs:
        k = (b['m'], b['e'])
        if con.get(k, 0) is None: continue
        d = b['d']; q = ct.get(b['m']); nn = np.array(q['n']) if q else next(np.eye(3)[i] for i in (1, 0, 2) if abs(d[i]) < 1e-3); nn = nn - (nn @ d) * d
        ex = min(0, ini.get(b['m'], 0)) if k not in con else 0
        w = dict(barra=b['m'] if k not in con or con[k]['m'] == b['m'] else f"{b['m']}-{con[k]['m']}", m=b['m'], B=b['B'], origen=list(d * ex / 1e3), x=list(d), y=list(nn / np.linalg.norm(nn)), continua=k in con)
        if q: w.update(punta=float(abs((np.array(q['punta']) - c) @ d)) / 1e3, cartela=q['pieza'])
        elif b['m'] in ra: w['contra'] = ra[b['m']]
        w['ends'] = ([('Begin', con[k]['m'], con[k]['e'])] if k in con else []) + [('End', b['m'], b['e'])]; M.append(w)     # End: lado del eje x positivo, como en los modelos del puente
    nom = {e[1]: w['barra'] for w in M for e in w['ends']}
    for w in M:
        if 'contra' in w: w['contra'] = nom[w['contra']]; w['filete'] = min(W[w['B']], W[next(v['B'] for v in M if v['barra'] == w['contra'])])
    P = [dict(nombre=q['pieza'], t=q['t'] / 1e3, V=[[float(v) for v in (np.array(p) - c) / 1e3] for p in q['P']], ranura=nom[q['barra']], filete=W[50], apoyos=[(nom[a['barra']], W[a['B']], a['L']) for a in q['apoyos'] if a['barra'] in nom]) for q in ct.values()]
    suel = [w['barra'] for w in M if not w['continua'] and 'contra' not in w and 'punta' not in w]
    falta = [(q['pieza'], a['barra']) for q in ct.values() for a in q['apoyos'] if a['barra'] not in nom]
    return dict(nc=nc, nudo=n, titulo=NC[nc][1], miembros=M, chapas=P), bs, suel, falta


def casos(nc, g, bs):
    ref = N[g['nudo']]; F = []; I = []; peor = 0; kk = [(w['barra'], *e) for w in g['miembros'] for e in w['ends']]; sin = []
    for n in NC[nc][0]:
        q = barras(n); bien = None
        for E in ESP:
            par = {}; lib = [b for b in q if b['B']]
            for b in bs:
                j = next((i for i, x in enumerate(lib) if x['B'] == b['B'] and (E @ x['d']) @ b['d'] > .999), None)
                if j is None: break
                par[b['m'], b['e']] = lib.pop(j)
            else:
                if not lib: bien = E, par; break
        if not bien: sin.append(n); continue
        E, par = bien; dt = np.linalg.det(E); gid = [b for b in q if not b['B']]
        for lc in D['LC']:
            if CN.caso(lc) is None: continue
            A = {}
            for k, b in par.items():
                if b['e'] != 'eq': A[k] = accion(lc, b)
            t = sum(A.values()) + sum(accion(lc, b) for b in gid)        # el contrapeso entra por el vinculo rigido: su accion queda en la barra que pasa
            for k, b in par.items():
                if b['e'] == 'eq': A[k] = -t; t = 0 * t
            peor = max(peor, abs(np.array(t)[:3]).max()); F.append([np.r_[E @ A[k[2], k[3]][:3], dt * (E @ A[k[2], k[3]][3:])] for k in kk]); I.append((lc, n))
    F = np.array(F); sel = {}
    for i, k in enumerate(kk):
        for j in range(6):
            v = F[:, i, j]
            if abs(v).max() < (100 if j < 3 else 20): continue
            for h in {int(v.argmax()), int(v.argmin())}: sel.setdefault(h, []).append(f'{k[0]}.{"FM"[j > 2]}{"XYZ"[j % 3]}')
    out = [dict(nombre=f'LC{I[h][0]} {I[h][1]}', lc=I[h][0], nudo=I[h][1], motivo=mo, barras=[dict(barra=k[0], extremo=k[1], F=[round(float(x), 1) for x in F[h, i, :3]], M=[round(float(x), 2) for x in F[h, i, 3:]]) for i, k in enumerate(kk)]) for h, mo in sorted(sel.items())]
    return out, peor, sin, len(I)


if __name__ == '__main__':
    sal = Path(sys.argv[1]); (sal / 'cargas').mkdir(parents=True, exist_ok=True)
    for nc in sys.argv[2:] or [k for k in NC if k not in ('NC-14', 'NC-17')]:      # pivote y apoyo del piston llevan placas propias
        g, bs, suel, falta = geometria(nc); c, peor, sin, tot = casos(nc, g, bs)
        json.dump(g, open(sal / f'{nc}.json', 'w'), ensure_ascii=False, indent=0); json.dump(c, open(sal / 'cargas' / f'{nc}.json', 'w'), ensure_ascii=False, indent=0)
        print(nc, g['nudo'], 'barras', len(g['miembros']), 'pasan/sueltas', suel, 'continuas', [w['barra'] for w in g['miembros'] if w['continua']], 'chapas', len(g['chapas']), falta or '', '| casos', len(c), 'de', tot, '| desequilibrio N', round(peor), '| nudos sin encajar', sin)
