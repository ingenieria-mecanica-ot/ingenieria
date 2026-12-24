"""HOY y PROPUESTA de las cartelas G1, G6 y G10 de la V7 del carro: arma la propuesta, comprueba que entra y genera index.html.
Datos: cartelas_un_apoyo_geometria.json, medido en la V7 (mm, origen en el nudo de RISA)."""
import json, math, base64, re
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
REPO = AQUI.parents[4]
D = json.loads((AQUI / 'cartelas_un_apoyo_geometria.json').read_text(encoding='utf-8'))
E = 6.35
r2 = math.sqrt(2)


def placa(o, u, v, pts, nueva=True):
    return dict(o=o, u=u, v=v, p=[[round(a, 2), round(b, 2)] for a, b in pts], e=E, nueva=nueva)


def nervio(w, h, ew, eh, ch=10):
    """Misma forma que una cartela: w sobre el perfil, h sobre la cartela, salidas ew y eh a 90° y chaflán ch en el rincón."""
    m = E / 2
    return [(m + ch, 0), (m + w, 0), (m + w, ew), (m + eh, h), (m, h), (m, ch)]


def nudo(cod, i=0):
    return [n for n in D['nudos'] if n['cartela']['codigo'] == cod][i]


def hoy(n):
    c = n['cartela']; q = c['plano_medio']
    return placa(q['origen'], q['u'], q['v'], [s['desde'] for s in c['contorno_uv']], False)


# G1: plano ZY en x = 0. La cara queda a 165 mm del nudo, a 90° de la diagonal y con a = b = 20.
def cara(s, b, a):
    c, k = s / r2, (b / 2 + a) / r2
    return c + k, c - k


lej, cer = cara(165, 50, 20)                       # 110 mm hasta la punta de la diagonal + 55 de ranura
izq = -25 + 10                                     # 10 mm antes de la punta del larguero
g1 = placa([0, 0, 0], [0, 0, 1], [0, 1, 0],
           [(izq, 40), (lej, 40), (lej, cer), (cer, lej), (izq + lej - cer, lej), (izq, cer)])
n1 = [placa([0, 40, 40], [s, 0, 0], [0, 1, 0], nervio(27.3 - E / 2, 50, 10, 10)) for s in (1, -1)]
# G6: la cartela no cambia; nervios sobre el costado del larguero, a 15 mm bajo su eje
n6 = [placa([40, -15, 0], [0, 0, s], [1, 0, 0], nervio(80, 80, 20, 20)) for s in (1, -1)]
# G10: la cara a 145 mm (90 hasta la punta + 55 de ranura); sube 40 mm sobre el costado del travesaño
lej2, cer2 = cara(145, 50, 20)
sube = 15
g10 = placa([0, 0, 0], [0, 0, 1], [0, 1, 0],
            [(-25, sube), (-25, -15), (-35, -25), (-25, -35), (-25, -lej2), (-cer2, -lej2), (-lej2, -cer2), (-(lej2 - cer2 - sube), sube)])
n10 = [placa([0, -6, -25], [-1, 0, 0], [0, 0, -1], nervio(50 - E / 2, 40, 15, 20)),
       placa([0, -6, -25], [1, 0, 0], [0, 0, -1], nervio(17, 40, 10, 8))]


# --- control: distancia con signo de cada placa nueva a cada perfil y a cada caja vecina
def puntos(pl, paso=1.5):
    P = np.array(pl['p']); a, b = P.min(0), P.max(0)
    X, Y = np.meshgrid(np.append(np.arange(a[0], b[0], paso), b[0]), np.append(np.arange(a[1], b[1], paso), b[1]))
    x, y = X.ravel(), Y.ravel(); den = np.zeros(len(x), bool); Q = np.roll(P, -1, 0)
    for (x1, y1), (x2, y2) in zip(P, Q):
        if y1 != y2:
            den ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    borde = [p1 + (p2 - p1) * t for p1, p2 in zip(P, Q) for t in np.linspace(0, 1, 60)]
    uv = np.vstack([np.c_[x, y][den], borde])
    u, v = np.array(pl['u'], float), np.array(pl['v'], float); n = np.cross(u, v)
    return np.vstack([np.array(pl['o']) + uv[:, :1] * u + uv[:, 1:] * v + n * k for k in (-E / 2, 0, E / 2)])


def dist_perfil(X, p):
    A, B = map(np.array, p['extremos']); L = np.linalg.norm(B - A); d = (B - A) / L
    n = np.array(p['normal_cara'], float); m = np.cross(d, n); R = p['radio_exterior']; q = X - A; t = q @ d
    g = np.c_[abs(q @ n), abs(q @ m)] - (p['b'] / 2 - R)
    s = np.linalg.norm(np.maximum(g, 0), axis=1) + np.minimum(g.max(1), 0) - R
    f = np.maximum(-t, t - L)
    return np.where((s > 0) & (f > 0), np.hypot(s, f), np.maximum(s, f))


def dist_caja(X, c):
    a, b = np.array(c); g = np.maximum(a - X, X - b)
    return np.where((g > 0).any(1), np.linalg.norm(np.maximum(g, 0), axis=1), g.max(1))


def control(nom, n, cart, ner, apoyo, diag):
    res = {}
    for t, pl in [('cartela', cart)] + [('nervio', x) for x in ner]:
        X = puntos(pl)
        for p in n['perfiles']:
            if t == 'cartela' and p['codigo'] == diag: continue      # entra ranurada
            res.setdefault((t, p['codigo']), []).append(dist_perfil(X, p).min())
        for o in n['otras_piezas']:
            res.setdefault((t, 'caja ' + o['codigo']), []).append(dist_caja(X, o['caja']).min())
    print('==', nom)
    for (t, c), v in res.items():
        m = min(v); assert m > -.1, (nom, t, c, m)
        assert (m < .1) if c in apoyo.get(t, ()) else m > 1, (nom, t, c, m)
        if m < 60: print(f'  {t:8}{c:22}{m:7.1f}')
    return res


control('G1', nudo('G1'), g1, n1, dict(cartela=['T80-02'], nervio=['T80-02']), 'T50-29')
for i in (0, 1):
    n = nudo('G6', i); col = n['perfiles'][0]['codigo']
    control(f'G6 {n["nudo"]}', n, hoy(n), n6, dict(cartela=['T80-02', col], nervio=['T80-02']), 'T80-05')
control('G10', nudo('G10'), g10, n10, dict(cartela=['T50-24', 'T50-05'], nervio=['T50-05']), 'T50-29')
# el control tiene que detectar un choque
mal = json.loads(json.dumps(n6[0])); mal['o'][0] -= 5
assert dist_perfil(puntos(mal), nudo('G6')['perfiles'][1]).min() < -4

centro = lambda pl, i, k: [f(p[i] for p in pl['p'] if abs(p[1 - i] - k) < .1) for f in (min, max)]
a1 = centro(g1, 0, 40); a10 = centro(g10, 1, -25)
print('G1 apoyo', a1, 'eje a', round(sum(a1) / 2 - 40, 1), '| G10 apoyo', a10, 'eje a', round(-25 - sum(a10) / 2, 1))


def sal(cod, i, cart, ner, frente):
    n = nudo(cod, i)
    pf = [dict(c=p['codigo'], b=p['b'], e=p['espesor'], r=p['radio_exterior'], x=p['extremos'], n=p['normal_cara']) for p in n['perfiles']]
    h = hoy(n)
    return dict(pf=pf, hoy=[h], pro=[cart or h] + ner, frente=frente)


J = dict(G1=sal('G1', 0, g1, n1, [1, .55, .75]), G6=sal('G6', 0, None, n6, [.9, .5, 1]), G10=sal('G10', 0, g10, n10, [-1, .45, -.8]))
# brida del canasto con la testera: mallas del CAD V8
J['BR'] = [dict(n=p['nombre'], c=p['color'], v=[round(c, 2) for q in p['vertices'] for c in q], t=[i for q in p['triangulos'] for i in q])
           for p in json.loads((AQUI / 'brida_canasto_mallas.json').read_text(encoding='utf-8'))['piezas']]
base = (REPO / 'herramientas/solidworks-estructural/artefacto/plantilla.html').read_text(encoding='utf-8')
css = re.search(r'<style>(.*?)</style>', base, re.S).group(1)
logo = base64.b64encode((REPO / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_bytes()).decode()
h = (AQUI / 'plantilla.html').read_text(encoding='utf-8').replace('%%CSS%%', css).replace('%%LOGO%%', logo).replace('%%DATOS%%', json.dumps(J, separators=(',', ':')))
(AQUI / 'index.html').write_text(h, encoding='utf-8')
