"""Unión cinta–puente Rev. 3 — fuerzas por apoyo desde las 14 corridas RISA V19 del repo (datos-risa/V19/).

Fuerza que cada apoyo hace sobre la cinta = −Σ(fuerza de extremo del poste y del saliente en el nudo superior),
llevada a ejes globales (X largo del puente, Y vertical, Z transversal) con la convención de ejes de RISA
verificada por equilibrio de nudos en la Rev. 2 (iface.py).

Cambios respecto de la Rev. 2 (decisiones de F. Allegri, 9 dic 2026):
- Apoyos fijos: M646 y M648 (x = −63, centro del puente). M306 y M308 (punta) pasan a deslizantes.
  En V19 la cinta está fijada en la punta: la fuerza longitudinal que RISA da a cada línea de la cinta
  (Σ Fx de la línea) se traslada entera al fijo nuevo de esa línea. Corrección a mano: no hay corridas nuevas.
- Rozamiento: ISO 5049-1 §3.2.5 a), μ = 0,25 ("structural parts with sliding friction"). Es carga adicional:
  solo en el caso II (tabla 4, LC 18–53). En la fatiga (§7.1, caso I) va solo como control.
- Rozamiento en el fijo del centro: los deslizantes de cada lado del fijo deslizan en sentidos opuestos
  (desplazamientos de nudos de V19, ver slip_v19.py). Criterio CRIT = 'mitad': H = max(Σ μN_i de cada mitad) + |ΣFx de la línea|;
  CRIT = 'signo': H = |Σ μ·N_i·signo(x_i − x_fijo)| + |ΣFx|.
"""
import lzma, csv, glob, os, pickle, json
import numpy as np
from pathlib import Path
HERE = Path(__file__).parent
D = HERE.parents[2] / 'datos-risa' / 'V19'
CACHE = Path('/tmp/cinta_rev3'); CACHE.mkdir(exist_ok=True)
Yv, Zv = np.array([0, 1., 0]), np.array([0, 0, 1.])
MU = 0.25
CRIT = 'mitad'                   # criterio del rozamiento en el fijo del centro ('mitad' o 'signo'), ver memoria
FIJOS = ('M646', 'M648')
G = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69), 'VU': range(69, 94)}


def leer(fp):
    nodes, mem, E = {}, {}, {}
    lc = m = None
    with lzma.open(fp, 'rt', encoding='latin-1') as h:
        for i, l in enumerate(h):
            p = l.rstrip('\n').split(','); n = len(p)
            if n == 7 and i < 1400:
                r = next(csv.reader([l], quotechar="'"))
                try: nodes[r[1]] = np.array(list(map(float, r[2:5])))
                except ValueError: pass
            elif n == 11 and "'M" in p[1]:
                r = next(csv.reader([l], quotechar="'")); mem[r[1]] = dict(I=r[2], J=r[3], set=r[6])
            elif n == 10 and p[3] in ('I', 'J'):
                r = next(csv.reader([l], quotechar="'"))
                if r[1] != '': lc, m = int(r[1]), r[2]
                if lc <= 93 and mem.get(m, {}).get('set') in ('1_Union Cinta Puente', '1_Saliente C50'):
                    E[(lc, m, r[3])] = np.array(list(map(float, r[4:10])))
    return nodes, mem, E


def axes(nodes, mem, m):
    x = nodes[mem[m]['J']] - nodes[mem[m]['I']]; x /= np.linalg.norm(x)
    if abs(abs(x @ Yv) - 1) < 1e-6:
        z = Zv if x @ Yv > 0 else -Zv; y = np.cross(z, x)
    else:
        z = np.cross(x, Yv); z /= np.linalg.norm(z); y = np.cross(z, x)
    return x, y, z


def interfaz(fp):
    nodes, mem, E = leer(fp)
    posts = [m for m, v in mem.items() if v['set'] == '1_Union Cinta Puente']
    sal = {}
    for m, v in mem.items():
        if v['set'] == '1_Saliente C50': sal[v['I']] = (m, 'I'); sal[v['J']] = (m, 'J')
    F = {}
    for p in posts:
        s, se = sal[mem[p]['J']]
        for lc in range(8, 94):
            f = np.zeros(3)
            for mm, e in ((p, 'J'), (s, se)):
                x, y, z = axes(nodes, mem, mm); v = E[(lc, mm, e)]
                f += (1 if e == 'I' else -1) * (v[0] * x + v[1] * y + v[2] * z)
            F[(p, lc)] = -f
    geo = {p: tuple(nodes[mem[p]['J']]) for p in posts}
    return F, geo


ALL = {}
for fp in sorted(glob.glob(str(D / '*.txt.xz'))):
    k = os.path.basename(fp)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    c = CACHE / f'{k}.pkl'
    if not c.exists(): pickle.dump(interfaz(fp), open(c, 'wb'))
    ALL[k] = pickle.load(open(c, 'rb'))

geo = next(iter(ALL.values()))[1]
posts = sorted(geo)
assert len(posts) == 22 and all(f in posts for f in FIJOS)
SL = [p for p in posts if p not in FIJOS]
linea = lambda p: round(geo[p][2])
fijo_de = {linea(f): f for f in FIJOS}
assert len(fijo_de) == 2          # un fijo por línea de la cinta


def N(F, p, lc):                  # reacción normal a las superficies de rozamiento: peso + contacto transversal
    return max(F[(p, lc)][1], 0) + abs(F[(p, lc)][2])


def Fx_linea(F, z, lc):           # fuerza longitudinal total de RISA sobre la línea (la toma el fijo)
    return sum(F[(p, lc)][0] for p in posts if linea(p) == z)


def H_fijo(F, z, lc, con_roz):
    f = fijo_de[z]; xf = geo[f][0]
    if not con_roz: r = 0.0
    elif CRIT == 'mitad':         # cota: empuja entera la mitad que más carga, sin descontar la otra
        r = max(sum(MU * N(F, p, lc) for p in SL if linea(p) == z and sg * (geo[p][0] - xf) > 0) for sg in (1, -1))
    else:                         # 'signo': las dos mitades deslizan en sentidos opuestos y se compensan
        r = abs(sum(MU * N(F, p, lc) * np.sign(geo[p][0] - xf) for p in SL if linea(p) == z))
    return r + abs(Fx_linea(F, z, lc)), r


def env(fn, sel, lcs):
    return max(fn(ALL[k][0], p, lc) for k in ALL for p in sel for lc in lcs)


est = list(G['I']) + list(G['II']) + list(G['III'])
R = {}
R['desl'] = dict(
    Fv=env(lambda F, p, lc: F[(p, lc)][1], SL, est),
    Ft=env(lambda F, p, lc: abs(F[(p, lc)][2]), SL, est),
    up=-min(ALL[k][0][(p, lc)][1] for k in ALL for p in SL for lc in est + list(G['VU'])),
    H=env(lambda F, p, lc: MU * N(F, p, lc), SL, G['II']),
    Fv_I=env(lambda F, p, lc: F[(p, lc)][1] / 1.5, SL, G['I']),
    Ft_I=env(lambda F, p, lc: abs(F[(p, lc)][2]) / 1.5, SL, G['I']),
    Hroz_I=env(lambda F, p, lc: MU * N(F, p, lc) / 1.5, SL, G['I']),
)
FX = list(FIJOS)
Hs = [(H_fijo(ALL[k][0], linea(f), lc, lc in G['II'])[0], k, lc, f) for k in ALL for f in FX for lc in est]
R['fijo'] = dict(
    Fv=env(lambda F, p, lc: F[(p, lc)][1], FX, est),
    Ft=env(lambda F, p, lc: abs(F[(p, lc)][2]), FX, est),
    up=-min(ALL[k][0][(p, lc)][1] for k in ALL for p in FX for lc in est + list(G['VU'])),
    H=max(Hs)[0], H_donde=list(max(Hs)[1:]),
    Hroz_II=max(H_fijo(ALL[k][0], linea(f), lc, True)[1] for k in ALL for f in FX for lc in G['II']),
    Fx_I=max(abs(Fx_linea(ALL[k][0], linea(f), lc)) / 1.5 for k in ALL for f in FX for lc in G['I']),
    Fv_I=env(lambda F, p, lc: F[(p, lc)][1] / 1.5, FX, G['I']),
    Ft_I=env(lambda F, p, lc: abs(F[(p, lc)][2]) / 1.5, FX, G['I']),
    Hroz_I=max(H_fijo(ALL[k][0], linea(f), lc, True)[1] / 1.5 for k in ALL for f in FX for lc in G['I']),
)
# control: el fijo viejo de la punta con la misma regla (comparación de la Rev. 2 corregida)
R['punta_control'] = dict(
    H=max(sum(MU * N(ALL[k][0], p, lc) for p in posts if linea(p) == z and p not in ('M306', 'M308'))
          + abs(Fx_linea(ALL[k][0], z, lc)) for k in ALL for z in fijo_de for lc in G['II']))
# ciclo de fatiga por apoyo y por contrapeso (caso I sin ν): el carro recorre las 7 posiciones; LC 8–17.
# Para cada apoyo: lista de (Fx longitudinal que toma el apoyo, Fv, Ft) en kN. En los fijos, Fx = ΣFx de su línea.
CIC = {}
for p in posts:
    for cpk in ('27.5', '40'):
        lst = []
        for k in ALL:
            if not k.endswith('_' + cpk): continue
            F = ALL[k][0]
            for lc in G['I']:
                fx = Fx_linea(F, linea(p), lc) if p in FIJOS else 0.0
                lst.append([round(fx / 1.5, 4), round(F[(p, lc)][1] / 1.5, 4), round(F[(p, lc)][2] / 1.5, 4),
                            round(MU * N(F, p, lc) / 1.5, 4) if p in SL else round(H_fijo(F, linea(p), lc, True)[1] / 1.5, 4)])
        CIC[f'{p}|{cpk}'] = lst
R['ciclos_I'] = CIC
R['x'] = {p: geo[p][0] for p in posts}
R['mu'] = MU; R['fijos'] = FX; R['archivos'] = list(ALL)
# autocontrol: los postes deslizantes de V19 no toman fuerza longitudinal (liberación), salvo M306/M308
assert max(abs(ALL[k][0][(p, lc)][0]) for k in ALL for p in SL if p not in ('M306', 'M308') for lc in est) < 0.5
json.dump(R, open(HERE / 'cargas_rev3.json', 'w'), indent=1)
print(json.dumps(R, indent=1))
