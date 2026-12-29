"""Serie V26 del puente y V16 del carro (D-154): arma copias nuevas, nunca pisa un modelo existente.

Parte de V25 (puente, 14 modelos) y V15 (carro, 2 modelos) y aplica:
 a) testera del carro a su altura real en el puente (D-CR10: y 2300 -> 2336 y 2650 -> 2668), que solo estaba en el carro;
 b) tubos con costura con 0.93 del espesor nominal y esquinas redondeadas (AISC 360-22 B4.2); radio exterior 2t, interior t;
 c) material propio para esos tubos, con la densidad corregida para que el peso siga siendo el del espesor nominal.
Ademas arma la serie SM (control): puntas de diagonales y refuerzos sin momento flector (D-107, D-124, D-152).

uso: v26_final.py <V25_Tensores> <V25_Piston> <carro V15 Tensores.r3d> <carro V15 Piston.r3d> <uniones.json> <salida>
"""
import collections, json, re, sys
from math import pi, sqrt
from pathlib import Path

IN = 25.4
TUBOS = {'80X80X6.35': (80, 6.35), '50X50X4.75': (50, 4.75), '50X50X3.2': (50, 3.2), '120X120X6.35': (120, 6.35)}
FUERA = {'TESTERA80TON', '160X160X4.8'}         # cajon del proveedor y cajon de la testera del carro: no son tubos con costura
MAT, MATN = 'IRAM-IAS U 500-2592', 'IRAM-IAS U 500-2592 T'
DIAG = {'1_Pratt C80', '1_Cruces C50', '1_Cruces Verticales C80', '1_Refuerzo Puente C80'}
LIBRE = 1 << 4 | 1 << 5 | 1 << 10 | 1 << 11     # My y Mz libres en I y en J; la torsion queda tomada
LIB_I, LIB_J = 1 << 4 | 1 << 5, 1 << 10 | 1 << 11


def tubo(b, t):
    """A, I, Z plastico y J del tubo cuadrado con esquinas ro = 2t, ri = t"""
    def cuad(h, r, n=4000):
        """area, inercia y momento estatico de media seccion de un cuadrado con esquinas de radio r"""
        A = h * h - (4 - pi) * r * r; I = h ** 4 / 12; S = h ** 3 / 4      # S = 2 * (h*h/2)*(h/4)
        for k in range(n):
            y = (k + .5) / n * r; w = r - sqrt(r * r - y * y)
            I -= 4 * w * (h / 2 - r + y) ** 2 * r / n; S -= 4 * w * (h / 2 - r + y) * r / n
        return A, I, S
    e, i = cuad(b, 2 * t), cuad(b - 2 * t, t)
    rm = 1.5 * t; Am = (b - t) ** 2 - (4 - pi) * rm ** 2; p = 4 * (b - t) - 2 * (4 - pi) * rm
    return e[0] - i[0], e[1] - i[1], e[2] - i[2], 4 * Am ** 2 * t / p


def leer(p): return Path(p).read_bytes().decode('latin-1')


class R3D:
    def __init__(s, p): s.t = leer(p); s.p = p

    def bloque(s, n):
        m = re.search(r'(?m)^\[\.*%s\] <(\d+)>[^\r]*\r\n' % re.escape(n), s.t); k = int(m[1])
        return m, s.t[m.end():].split('\r\n', k)[:k]

    def poner(s, n, L):
        m, V = s.bloque(n); fin = m.end() + len('\r\n'.join(V))
        s.t = s.t[:m.start()] + m[0].replace('<%s>' % m[1], '<%d>' % len(L)) + '\r\n'.join(L) + s.t[fin:]

    def nodos(s):
        return [(l[1:33].strip(), *map(float, l[34:].rstrip(';').split()[:3])) for l in s.bloque('NODES')[1]]


CAMPO = re.compile(r'^("[^"]*" "[^"]*" )"([^"]*)" (.*)$')


def pad(x): assert len(x) <= 32, x; return x.ljust(32)


def barras(r):
    o = []
    for l in r.bloque('MEMBERS_MAIN_DATA')[1]:
        m = CAMPO.match(l); f = m[3].split(' ')
        o.append(dict(m=l[1:33].strip(), pre=m[1], sh=m[2].strip(), f=f, a=int(f[0]) - 1, b=int(f[1]) - 1, set=int(f[4])))
    return o


def corrido(r, puntos):
    """nudos del puente que coinciden con los puntos del carro, con un mismo corrimiento en x"""
    P = r.nodos(); en = collections.defaultdict(list)
    for i, p in enumerate(P): en[round(p[2], 1), round(p[3], 1)].append((p[1], i))
    c = [[(round(x - q[0], 1), i) for x, i in en[round(q[1], 1), round(q[2], 1)]] for q in puntos]
    dx, n = collections.Counter(z for l in c for z in {z for z, _ in l}).most_common(1)[0]
    return dx, n, [i for l in c for z, i in l if z == dx]


def testera(r, rc):
    """sube los nudos de la testera del carro dentro del puente: 12 de 2300 a 2336 y 3 de 2650 a 2668"""
    usados = {k for x in barras(rc) for k in (x['a'], x['b'])}
    pts = [ejes_puente(rc, p) for k, p in enumerate(rc.nodos()) if k in usados]
    baja = {2336.0: 2300.0, 2668.0: 2650.0}; pts = [(x, baja[round(y, 1)], z) for x, y, z in pts if round(y, 1) in baja]
    dx, n, idx = corrido(r, pts); assert n == len(pts) == len(set(idx)) == 15, (r.p, dx, n, len(pts), idx)
    _, L = r.bloque('NODES')
    for i in idx:
        q = L[i][34:].split()[1]; L[i] = L[i].replace(' ' + q + ' ', {2300.0: ' 2336.000000 ', 2650.0: ' 2668.000000 '}[round(float(q), 1)], 1)
    r.poner('NODES', L); return dx


def ejes_puente(rc, p): return (p[2], p[3], p[1]) if 'Piston' in str(rc.p) else p[1:]      # el V15 Piston esta guardado con el eje Z vertical


def espesores(r):
    N = {n: tubo(b, t) for n, (b, t) in TUBOS.items()}; D = {n: tubo(b, .93 * t) for n, (b, t) in TUBOS.items()}
    B = barras(r); P = r.nodos()
    largo = collections.Counter()
    for x in B:
        if x['sh'] in TUBOS: largo[x['sh']] += sum((P[x['a']][i] - P[x['b']][i]) ** 2 for i in (1, 2, 3)) ** .5
    ro = 7849.047 * sum(N[n][0] * l for n, l in largo.items()) / sum(D[n][0] * l for n, l in largo.items())
    # material: el mismo, con otro nombre y otra densidad
    _, L = r.bloque('HR_STEEL_MATERIAL'); i = [k for k, l in enumerate(L) if l[1:33].strip() == MAT]; assert len(i) == 1
    nuevo = L[i[0]].replace(pad(MAT), pad(MATN)).replace('7849.047000', '%.6f' % ro); assert nuevo != L[i[0]]
    im = len(L); r.poner('HR_STEEL_MATERIAL', L + [nuevo])
    # perfiles
    _, L = r.bloque('SHAPES_LIST'); n = 0
    for k, l in enumerate(L):
        s = l[1:33].strip()
        if s in TUBOS:
            b, t = TUBOS[s]; A, I, Z, J = D[s]; f = l[35:].split(' ')
            assert abs(float(f[4]) * IN - b) < .01 and abs(float(f[5]) * IN - t) < .01, l
            for j, v in {3: A / IN ** 2, 5: .93 * t / IN, 9: I / IN ** 4, 10: I / IN ** 4, 11: Z / IN ** 3, 12: Z / IN ** 3, 13: J / IN ** 4}.items(): f[j] = '%.6f' % v
            L[k] = '"%s" %s' % (pad(s + ' T0.93'), ' '.join(f)); n += 1
    r.poner('SHAPES_LIST', L); assert n == len({x['sh'] for x in B} & set(TUBOS)) or n == 4, n
    # grupos de seccion
    _, L = r.bloque('HR_STEEL_SECTION_SETS')
    for k, l in enumerate(L):
        q = CAMPO.match(l); s = q[2].strip()
        if s in TUBOS:
            f = q[3].rstrip(';').split(' '); assert f[2] == '8', l
            f[2] = str(im); A, I, Z, J = D[s]; f[5:9] = ['%.6f' % v for v in (A, I, I, J)]
            L[k] = '%s"%s" %s;' % (q[1], pad(s + ' T0.93'), ' '.join(f))
    r.poner('HR_STEEL_SECTION_SETS', L)
    # barras
    _, L = r.bloque('MEMBERS_MAIN_DATA'); c = collections.Counter()
    for k, x in enumerate(B):
        if x['sh'] in TUBOS:
            assert x['f'][8] == '8', L[k]; x['f'][8] = str(im); c[x['sh']] += 1
            L[k] = '%s"%s" %s' % (x['pre'], pad(x['sh'] + ' T0.93'), ' '.join(x['f']))
        else: assert not re.match(r'\d+X\d+X', x['sh']) or x['sh'] in FUERA, x['sh']
    r.poner('MEMBERS_MAIN_DATA', L)
    return dict(c), ro


def diagonales_carro(rc, rp, uniones):
    """diagonales del carro como pares de puntos (x, y, z) en ejes del puente. La lista de uniones.json esta numerada como el
    modelo con pistones (rp); el de tensores tiene ademas las cruces de su marco trasero (barras 50x50 inclinadas que rp no tiene)"""
    par = lambda r, x: tuple(sorted(tuple(round(v, 1) for v in ejes_puente(r, r.P[k])) for k in (x['a'], x['b'])))
    for r in (rc, rp): r.P = r.nodos()
    U = {par(rp, x) for x in barras(rp) if x['m'] in uniones}; T = {par(rp, x) for x in barras(rp)}; assert len(U) == len(uniones)
    X = {par(rc, x): x for x in barras(rc)}
    inc = {k for k, x in X.items() if k not in T and x['sh'] == '50X50X3.2' and sum(abs(a - b) > 1 for a, b in zip(*k)) > 1}
    return sorted(k for k in X if k in U or k in inc)


def sin_momento(r, diag_carro, solo_carro=False):
    """libera la flexion en las puntas de diagonal que llegan a una cartela; en los cruces de diagonales sigue continua"""
    B = barras(r); P = r.nodos(); S = [l[1:33].strip() for l in r.bloque('HR_STEEL_SECTION_SETS')[1]]
    D = {x['m'] for x in B if S[x['set']] in DIAG and x['sh']}; nc = 0      # sin perfil = vinculo rigido del redler
    if solo_carro: D = {x['m'] for x in B if tuple(sorted(tuple(round(v, 1) for v in ejes_puente(r, P[k])) for k in (x['a'], x['b']))) in set(diag_carro)}; nc = len(D); assert nc == len(diag_carro)
    else:
        # el carro esta corrido en x dentro del puente: se busca el corrimiento que hace coincidir todas
        ent = {}
        for x in B:
            a, b = P[x['a']][1:], P[x['b']][1:]
            for u, v in ((a, b), (b, a)): ent.setdefault(tuple(round(k) for k in (v[0] - u[0], v[1] - u[1], v[2] - u[2], u[1], u[2])), []).append((u[0], x['m']))
        votos = collections.Counter(); cand = []
        for a, b in diag_carro:
            c = ent.get(tuple(round(k) for k in (b[0] - a[0], b[1] - a[1], b[2] - a[2], a[1], a[2])), []); cand.append([(round(x - a[0], 1), m) for x, m in c]); votos.update({z for z, _ in cand[-1]})
        dx, nv = votos.most_common(1)[0]; assert nv == len(diag_carro), (r.p, nv, len(diag_carro), votos.most_common(3))
        for c in cand: D.add(next(m for z, m in c if z == dx)); nc += 1
    en = collections.defaultdict(list)
    pts = {k for x in B if x['m'] in D for k in (x['a'], x['b'])}
    for x in B:                                      # tambien cuenta la barra que pasa por el nudo sin cortarse
        a, b = P[x['a']][1:], P[x['b']][1:]; v = [q - p for p, q in zip(a, b)]; vv = sum(c * c for c in v)
        for k in pts:
            w = [q - p for p, q in zip(a, P[k][1:])]; s = sum(c * d for c, d in zip(v, w)) / vv
            if -1e-6 < s < 1 + 1e-6 and sum((d - s * c) ** 2 for c, d in zip(v, w)) < .25: en[k].append(x['m'])
    _, L = r.bloque('MEMBERS_MAIN_DATA'); lib = cont = 0; raros = []
    for k, x in enumerate(B):
        if x['m'] not in D: continue
        cod = int(x['f'][9])
        for n, bits in ((x['a'], LIB_I), (x['b'], LIB_J)):
            if all(m in D for m in en[n]):
                cont += 1
                if len(en[n]) < 3: raros.append((P[n], en[n]))
            else: cod |= bits; lib += 1
        x['f'][9] = str(cod); L[k] = '%s"%s" %s' % (x['pre'], pad(x['sh']), ' '.join(x['f']))
    r.poner('MEMBERS_MAIN_DATA', L)
    return len(D), nc, lib, cont, raros


def main(a):
    ten, pis, ct, cp, uj, sal = map(Path, a[:6]); U = set(json.loads(uj.read_text())['diagonales']); sal.mkdir(parents=True, exist_ok=True)
    casos = [(p, v, c) for d, v, c in ((ten, 'Tensores', ct), (pis, 'Piston', cp)) for p in sorted(d.glob('*.r3d'))]; assert len(casos) == 14
    for sm in (False, True):
        for p, v, c in casos + [(ct, 'Tensores', None), (cp, 'Piston', None)]:
            r = R3D(p); n0 = r.t.count('\r\n')
            if c: print('dx', testera(r, R3D(c)), end=' ')
            info = espesores(r)
            if sm:
                rc = R3D(c) if c else None; d = sin_momento(r, diagonales_carro(rc or R3D(p), R3D(cp), U), not c)
                info += d
            suf = ' SM' if sm else ''; tag = 'V26' if c else 'V16'
            nom = p.name.replace(' - V25 %s' % v, ' - V26%s %s' % (suf, v)) if c else 'Redler_V16%s - %s.r3d' % (suf, v)
            q = sal / ('%s%s_%s' % (tag, suf.replace(' ', '_'), v)) / nom; q.parent.mkdir(exist_ok=True); assert not q.exists(), q
            q.write_bytes(r.t.encode('latin-1')); assert r.t.count('\r\n') == n0 + 1, (n0, r.t.count('\r\n'))
            print(q.name, *info[:1], 'densidad %.1f' % info[1], *info[2:6], *info[6:])


if __name__ == '__main__':
    A, I, Z, J = tubo(80, 3.2); assert abs(A - 957) < 2 and abs(I - 92.65e4) < 5e3 and abs(Z - 27300) < 300, (A, I, Z)   # tabla IRAM-IAS U 500-2592
    main(sys.argv[1:])
