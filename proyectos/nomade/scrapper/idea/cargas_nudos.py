"""Cargas de cada union del puente para IDEA StatiCa, desde las 14 corridas de RISA (PUENTE_VERSION=V24, PUENTE_CACHE con sus .pkl).

Cada modelo se describe por sus barras: nombre en IDEA, perfil y direccion saliente del nudo. El script busca solo los
nudos de RISA que tienen esas barras, girando o espejando el nudo, y pasa fuerzas y momentos a los ejes del modelo.
F y M son lo que el resto de la barra aplica sobre la union, en ejes globales del modelo (los momentos cambian de signo
al espejar). Seleccion: por barra y componente, las combinaciones con maximo y minimo; cada caso es UNA combinacion.
Diagonales sin momento de extremo (D-107) y refuerzo solo con axil (D-124): lo aplica nudo.extremo.
Uso: python3 cargas_nudos.py <carpeta memorias/puente/lib> <carpeta de salida> [modelo ...]"""
import itertools, json, os, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import nudo as ND, risa
ND.ALMA = set() if os.environ.get('CON_MOMENTOS') else ND.ALMA | {'1_Cruces C50 central'}      # CON_MOMENTOS=1: control con los momentos de RISA en diagonales y cruces

a, b, c, d = .72, .69, .81, .59            # Pratt (x, z) y cruces de techo y base (x, y)
e, f = .61, .79                            # cruces verticales (y, z)
H, L, C5, C8 = 'HEB120', 'SHS120', 'SHS50', 'SHS80'
# nombre: [(barra de IDEA, extremo, perfil, direccion saliente, obligatoria)]
MOD = {
 'Montante-HEB': [('Larguero HEB', 'Begin', H, (-1, 0, 0), 1), ('Larguero HEB', 'End', H, (1, 0, 0), 1), ('Montante', 'End', C5, (0, 0, -1), 1), ('RU', 'End', 'R', (0, 0, 1), 0)],
 'Cruce Pratt-Montante': [('P', 'Begin', C8, (-a, 0, b), 1), ('P', 'End', C8, (a, 0, -b), 1), ('P1', 'End', C8, (-a, 0, -b), 0), ('P2', 'End', C8, (a, 0, b), 0), ('Montante', 'End', C5, (0, 0, 1), 1)],
 'Cruce horizontal C50': [('C', 'Begin', C5, (-c, -d, 0), 1), ('C', 'End', C5, (c, d, 0), 1), ('D1', 'End', C5, (-c, d, 0), 1), ('D2', 'End', C5, (c, -d, 0), 1)],
 'Cruce transversal C50': [('C', 'Begin', C5, (0, -e, -f), 1), ('C', 'End', C5, (0, e, f), 1), ('D1', 'End', C5, (0, e, -f), 1), ('D2', 'End', C5, (0, -e, f), 1)],
 'Cruce vertical C80': [('C', 'Begin', C8, (0, -e, -f), 1), ('C', 'End', C8, (0, e, f), 1), ('D1', 'End', C8, (0, e, -f), 1), ('D2', 'End', C8, (0, -e, f), 1)],
 'Punta del voladizo': [('Larguero HEB', 'End', H, (1, 0, 0), 1), ('S', 'End', C5, (.2, 0, -.98), 1), ('Trasversal', 'End', C8, (0, -1, 0), 1)],
 'Nudo 1': [('Larguero', 'Begin', L, (-1, 0, 0), 1), ('Larguero', 'End', L, (1, 0, 0), 1), ('Columna', 'Begin', C5, (0, 0, 1), 1), ('Columna', 'End', C5, (0, 0, -1), 0),
            ('DIzq', 'End', C8, (-a, 0, b), 1), ('DDer', 'End', C8, (a, 0, b), 1), ('Trasversal', 'Begin', C8, (0, -1, 0), 1), ('Trasversal', 'End', C8, (0, 1, 0), 0),
            ('DBDer', 'End', C5, (c, -d, 0), 1), ('DBIzq', 'End', C5, (-c, -d, 0), 1), ('DV', 'End', C5, (0, -e, f), 1)],
 'Nudo 2': [('Larguero HEB', 'Begin', H, (-1, 0, 0), 1), ('Larguero HEB', 'End', H, (1, 0, 0), 1), ('Columna', 'End', C5, (0, 0, -1), 1), ('DI', 'End', C8, (-a, 0, -b), 1), ('DD', 'End', C8, (a, 0, -b), 1),
            ('Trasversal', 'End', C8, (0, -1, 0), 1), ('DV', 'End', C5, (0, -e, -f), 1), ('DT1', 'End', C5, (c, -d, 0), 1), ('DT2', 'End', C5, (-c, -d, 0), 1), ('RU', 'End', 'R', (0, 0, 1), 0)],
 'Extremo superior': [('Larguero HEB', 'Begin', H, (-1, 0, 0), 1), ('Larguero HEB', 'End', H, (1, 0, 0), 1), ('Columna', 'End', C8, (0, 0, -1), 1), ('DI', 'End', C8, (-a, 0, -b), 1),
            ('Trasversal', 'End', C8, (0, -1, 0), 1), ('DV', 'End', C8, (0, -e, -f), 1), ('DT2', 'End', C5, (-c, -d, 0), 1), ('R', 'End', 'R', (0, 0, 1), 0)],
 'Extremo superior con refuerzo': [('Larguero HEB', 'Begin', H, (-1, 0, 0), 1), ('Larguero HEB', 'End', H, (1, 0, 0), 1), ('Columna', 'End', C8, (0, 0, -1), 1), ('DI', 'End', C8, (-a, 0, -b), 1),
            ('R', 'End', C8, (0, .32, -.95), 1), ('Trasversal', 'End', C8, (0, -1, 0), 1), ('DV', 'End', C8, (0, -e, -f), 1), ('DT2', 'End', C5, (-c, -d, 0), 1), ('Rueda', 'End', 'R', (0, 0, 1), 0)],
 'Base refuerzo': [('R', 'End', C8, (0, .32, .95), 1), ('Testera', 'Begin', 'T', (0, -1, 0), 1), ('Testera', 'End', 'T', (0, 1, 0), 1)],
 'BLT + BS': [('DB', 'End', C5, (d, -c, 0), 1), ('D', 'End', C8, (0, -a, b), 1), ('Larguero', 'End', L, (0, -1, 0), 1), ('CT', 'End', C8, (0, 0, 1), 1), ('DV', 'End', C8, (e, 0, f), 1), ('S', 'End', C5, (0, .2, .98), 1), ('Testera', 'Begin', 'T', (-1, 0, 0), 1), ('Testera', 'End', 'T', (1, 0, 0), 1)],
}
GIROS = [np.array([[s[i] if p[i] == j else 0 for j in range(3)] for i in range(3)], float) for p in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)]


def perfil(s):
    if s.startswith('RIGID'): return 'R'
    if s == '1_Testera': return 'T'
    if 'HEB' in s: return H
    for q in ('C120', '120'):
        if q in s: return L
    return C8 if 'C80' in s else C5 if 'C50' in s else s


def pasantes(r, n):
    """Barras de RISA que cruzan el nudo sin cortarse: dos extremos ficticios, con los esfuerzos de las estaciones de cada lado."""
    out = []
    for g, est in ND.pasantes(r, n):
        if not g['set'].startswith('1_'): continue
        assert 0 < est < 4, (n, g['m'], est)
        if 'HEB' in g['set']:                                         # puede haber una rueda entre estaciones: un lado, la estacion del nudo; el otro, por equilibrio
            assert abs(np.linalg.norm(np.subtract(r['N'][n], r['N'][r['M'][g['m']][0]])) - est * g['L'] / 4) < 2, (n, g['m'])
            out += [dict(g, e='J', dir=-g['dir'], est=est), dict(g, e='I', dir=g['dir'], eq=True)]; continue
        out += [dict(g, e='J', dir=-g['dir'], est=est - 1), dict(g, e='I', dir=g['dir'], est=est + 1)]
    return out


def extremo(r, lc, g):
    if 'est' not in g: return ND.extremo(r, lc, g)
    k = (lc, g['m'], g['e']); viejo = r['E'][k]
    r['E'][k] = r['S'][g['m']][r['LC'].index(lc), g['est']]           # estacion vecina: del lado que corresponde del salto
    try: return ND.extremo(r, lc, g)
    finally: r['E'][k] = viejo


def central50(r):
    """La cruz vertical de los porticos centrales (x = +-63 en RISA) es de 50x50 en el CAD: va al modelo de 50x50 (S-ID2)."""
    for m, (i, j, s) in list(r['M'].items()):
        if s == '1_Cruces Verticales C80' and abs(r['N'][i][0]) < 100: r['M'][m] = (i, j, '1_Cruces C50 central')


def encajar(barras, mod):
    """Mejor giro o espejo: {(barra, extremo): barra de RISA} y las barras de RISA sin lugar en el modelo."""
    mejor = None
    for Q in GIROS:
        if abs(Q[2] @ [0, 1, 0]) < .5: continue                   # la vertical queda vertical
        libres = list(barras); par = {}; err = 0; ok = True
        for n, ex, pf, u, ob in mod:
            u = np.array(u) / np.linalg.norm(u); q = [(float((Q @ g['dir']) @ u), k) for k, g in enumerate(libres) if perfil(g['set']) == pf]
            m = max(q, default=(0, -1))
            if m[0] > .985: par[(n, ex)] = libres.pop(m[1]); err += 1 - m[0]
            elif ob: ok = False; break
        if ok:
            t = (len(libres), -np.linalg.det(Q), round(err, 4), Q[2] @ [0, -1, 0])
            if mejor is None or t < mejor[0]: mejor = (t, Q, par, libres)
    return mejor


def main():
    sal = sys.argv[2]; os.makedirs(sal, exist_ok=True); quien = sys.argv[3:] or list(MOD)
    for nombre in quien:
        mod = MOD[nombre]; barr = sorted({m[:2] for m in mod}); casos = []; V = []; peor = 0; nodos = {}; sob = {}
        for pos in risa.AMBAS:
            r = risa.corrida(pos); central50(r); cand = {}; at = {}
            for m, (i, j, s) in r['M'].items(): at.setdefault(i, []).append(perfil(s)); at.setdefault(j, []).append(perfil(s))
            need = [m[2] for m in mod if m[4]]
            for n, l in at.items():
                if abs(r['N'][n][0]) < 100 and nombre == 'Extremo superior': continue      # esos nudos son de la union central
                l = l + [perfil(g['set']) for g in pasantes(r, n) ] if len(l) < 9 and {C5, C8, 'T'} & set(l) else l
                if all(l.count(p) >= need.count(p) for p in set(need)):
                    q = encajar(ND.barras_en(r, n) + pasantes(r, n), mod)
                    if q and not any(g['set'].startswith('1_') for g in q[3]): cand[n] = q
            for n, (t, Q, par, lib) in cand.items():
                xyz = tuple(round(float(v)) for v in r['N'][n]); nodos.setdefault(xyz, set()).add(n)
                for g in lib: sob.setdefault(xyz, set()).add(g['set'])
                dt = np.linalg.det(Q)
                for lc in r['LC']:
                    if risa.caso(lc) is None: continue
                    fila = np.zeros((len(barr), 6)); res = np.zeros(3)
                    for k, g in par.items():
                        if 'eq' in g: continue
                        _, F, M = extremo(r, lc, g); fila[barr.index(k)] = np.concatenate([Q @ F * 1e3, dt * (Q @ M) * 1e3])
                    eq = [k for k, g in par.items() if 'eq' in g]
                    if eq: fila[barr.index(eq[0])] = -fila.sum(0)
                    for g in list(par.values()) + lib if not eq else []: res += extremo(r, lc, g)[1]
                    peor = max(peor, abs(res).max() * 1e3); V.append(fila); casos.append((pos, n, xyz, lc))
        if not V: print(nombre, 'SIN NUDOS'); continue
        V = np.array(V); sel = {}
        for i, k in enumerate(barr):
            for j in range(6):
                v = V[:, i, j]
                if abs(v).max() < (100 if j < 3 else 20): continue
                for q in {int(v.argmax()), int(v.argmin())}: sel.setdefault(q, []).append(f'{k[0]}.{k[1][0]}.{"FM"[j > 2]}{"XYZ"[j % 3]}')
        out = [dict(nombre=f'LC{casos[q][3]} {casos[q][1]} {casos[q][0]}', pos=casos[q][0], nudo=casos[q][1], xyz=casos[q][2], lc=casos[q][3], motivo=mo,
                    barras=[dict(barra=k[0], extremo=k[1], F=[round(float(x), 1) for x in V[q, i, :3]], M=[round(float(x), 2) for x in V[q, i, 3:]]) for i, k in enumerate(barr)]) for q, mo in sorted(sel.items())]
        json.dump(out, open(os.path.join(sal, nombre + '.json'), 'w'), ensure_ascii=False)
        print(f'{nombre}: {len(nodos)} nudos, {len(V)} casos, {len(out)} elegidos, residuo del nudo {peor:.0f} N')
        print('   ', sorted(nodos)[:10], '| barras de RISA fuera del modelo:', {k: sorted(v) for k, v in list(sob.items())[:4]})


main()
