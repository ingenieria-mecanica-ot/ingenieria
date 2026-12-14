"""Inventario de nudos y uniones del puente Scrapper (hilo «Nudos», 9 dic 2026).

Fuentes (normas §4.5, D-50):
  - Geometría: ../../cad/10.03 - Scrapper.STEP.xz (exportado el 7 dic, D-37).
  - Topología del modelo: ../../datos-risa/V19/Scrapper_V19_Integrado_CENTRADO_40.txt.xz
    (bloques 1 «nudos» y 3 «barras», estructura inferida: supuesto S-033).
Imprime: (1) tipos de nudo de RISA por las familias de barras que llegan;
(2) piezas de unión del STEP (cartelas G*, bridas, llaves, empalme) con su posición;
(3) extremos del riel HEB y del larguero 120×120 junto a la unión central.
Ejes: RISA x = luz, y = vertical, z = lateral. STEP z = luz, y = vertical, x = lateral. mm.
Uso: python3 inventario.py  (tarda ~1 min por el STEP de 20 MB)
"""
import csv, collections, lzma, re
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
SCR = AQUI.parents[1]
STEP = SCR / 'cad' / '10.03 - Scrapper.STEP.xz'
RISA = SCR / 'datos-risa' / 'V19' / 'Scrapper_V19_Integrado_CENTRADO_40.txt.xz'

AB = {'1_Union Cinta Puente': 'UCP', '1_Pratt C80': 'Pratt80', '1_Montante C50': 'Mont50',
      '1_Cruces C50': 'Cruz50', '1_Saliente C50': 'Sal50', '1_Refuerzo Puente C80': 'Ref80',
      '1_Transversal Puente C80': 'Trans80', '1_Cruces Verticales C80': 'CruzV80',
      '1_Columas C80': 'Col80', '1_Columna C50': 'Col50', '1_Larguero HEB120': 'HEB',
      '1_Testera': 'Test', '1_Larguero C120': 'L120'}


def risa_tipos():
    nudos, barras = {}, []
    with lzma.open(RISA, 'rt', encoding='latin-1') as h:
        for i, l in enumerate(h):
            if i > 1500:
                break
            r = next(csv.reader([l], quotechar="'"))
            if len(r) == 7 and r[0].isdigit() and r[1].startswith('N'):
                nudos[r[1]] = tuple(float(x) for x in r[2:5])
            elif len(r) == 11 and r[0].isdigit() and r[1].startswith('M'):
                barras.append((r[1], r[2], r[3], r[6]))
    llegan = collections.defaultdict(list)
    for _, i, j, s in barras:
        for n in (i, j):
            llegan[n].append(AB.get(s, s[:6]))
    tipos = collections.defaultdict(list)
    for n, L in llegan.items():
        if any(x in AB.values() for x in L):
            k = ' + '.join(f'{c}×{x}' if c > 1 else x for x, c in sorted(collections.Counter(L).items()))
            tipos[k].append(n)
    print(f'## RISA V19: {sum(map(len, tipos.values()))} nudos con barras del puente, {len(tipos)} tipos')
    for k, L in sorted(tipos.items(), key=lambda a: -len(a[1])):
        xs = sorted({round(nudos[n][0]) for n in L})
        print(f'{len(L):3d} | {k} | x = {xs[:6]}{"…" if len(xs) > 6 else ""} | {", ".join(sorted(L)[:4])}…')


def step_piezas():
    with lzma.open(STEP) as a:
        t = a.read().decode('latin-1')
    data = t[t.find('DATA;'):]
    E = {int(m.group(1)): (m.group(2), m.group(3)) for m in
         re.finditer(r"#(\d+)\s*=\s*([A-Z_0-9]*)\s*(\(.*?\))\s*;\s*(?=#|ENDSEC)", data, re.S)}
    refs = lambda s: [int(x) for x in re.findall(r'#(\d+)', s)]
    num = lambda s: [float(y) for y in re.findall(r'[-\d.]+(?:E[-+]?\d+)?', s.split(',', 1)[1])][:3]

    def ax(i):
        r = refs(E[i][1]); o = np.array(num(E[r[0]][1]))
        z = np.array(num(E[r[1]][1])) if len(r) > 1 else np.array([0, 0, 1.])
        x = np.array(num(E[r[2]][1])) if len(r) > 2 else np.array([1., 0, 0])
        z /= np.linalg.norm(z); x -= z * (x @ z); x /= np.linalg.norm(x)
        T = np.eye(4); T[:3, :3] = np.c_[x, np.cross(z, x), z]; T[:3, 3] = o
        return T

    prod = {i: re.match(r"\(\s*'([^']*)'", v[1]).group(1) for i, v in E.items() if v[0] == 'PRODUCT'}
    pdf = {i: refs(v[1])[0] for i, v in E.items() if v[0] == 'PRODUCT_DEFINITION'}
    pdff = {i: refs(v[1])[0] for i, v in E.items() if v[0].startswith('PRODUCT_DEFINITION_FORMATION')}
    nombre = lambda pd: prod[pdff[pdf[pd]]]
    pds = {i: refs(v[1])[-1] for i, v in E.items() if v[0] == 'PRODUCT_DEFINITION_SHAPE'}
    sdr = {pds[refs(v[1])[0]]: refs(v[1])[1] for v in E.values() if v[0] == 'SHAPE_DEFINITION_REPRESENTATION'}
    nauo = {i: refs(v[1])[:2] for i, v in E.items() if v[0] == 'NEXT_ASSEMBLY_USAGE_OCCURRENCE'}
    trans = {}
    for v in E.values():
        if v[0] == 'CONTEXT_DEPENDENT_SHAPE_REPRESENTATION':
            rr, p = refs(v[1])[:2]
            idt = [x for x in refs(E[rr][1]) if E[x][0] == 'ITEM_DEFINED_TRANSFORMATION'][0]
            a1, a2 = refs(E[idt][1])[:2]
            trans[pds[p]] = ax(a1) @ np.linalg.inv(ax(a2))   # hijo -> padre
    srr = collections.defaultdict(list)
    for v in E.values():
        if v[0] == 'SHAPE_REPRESENTATION_RELATIONSHIP':
            a, b = refs(v[1])[:2]; srr[a].append(b); srr[b].append(a)

    def puntos(pd):
        P, seen = [], set()
        st = [x for x in srr.get(sdr.get(pd), []) if E[x][0] == 'ADVANCED_BREP_SHAPE_REPRESENTATION']
        while st:
            x = st.pop()
            if x in seen:
                continue
            seen.add(x); ty, b = E[x]
            if ty == 'CARTESIAN_POINT':
                P.append(num(b))
            elif ty not in ('AXIS2_PLACEMENT_3D', 'DIRECTION', 'GEOMETRIC_REPRESENTATION_CONTEXT'):
                st += refs(b)
        return np.array(P)

    hijos = collections.defaultdict(list)
    for n, (a, b) in nauo.items():
        hijos[a].append((n, b))
    raiz = [a for a in hijos if a not in {b for _, b in nauo.values()}][0]
    hojas = []

    def baja(pd, T):
        if not hijos.get(pd):
            hojas.append((nombre(pd), pd, T)); return
        for n, c in hijos[pd]:
            baja(c, T @ trans[n])
    baja(raiz, np.eye(4))

    corto = lambda n: re.sub(r'^10\.03(\.\d+)* - ', '', n).split('_')[0]
    cache, grupos = {}, collections.defaultdict(list)
    for nm, pd, T in hojas:
        s = corto(nm)
        if re.match(r'(G\d|BLT|BS|BSR|N1|EI|ES|E$|HI|HS|H$|BPJ|R - AL)', s):
            P = cache.setdefault(pd, puntos(pd)); W = (T[:3, :3] @ P.T).T + T[:3, 3]
            c, d = (W.min(0) + W.max(0)) / 2, W.max(0) - W.min(0)
            grupos[s].append((round(c[2]), round(c[0]), round(c[1]), tuple(int(round(x)) for x in d)))
    print('\n## STEP: piezas de unión (centro z luz, x lateral, y vertical; caja x, y, z) [mm]')
    for s in sorted(grupos):
        L = sorted(grupos[s])
        print(f'{s}: n = {len(L)}; caja {dict(collections.Counter(x[3] for x in L))}; centros {[x[:3] for x in L][:8]}')
    print('\n## STEP: extremos junto a la unión central (z de la geometría con |z| < 400 mm)')
    for nm, pd, T in hojas:
        if 'HEB120' in nm or '120x120' in nm:
            P = cache.setdefault(pd, puntos(pd)); W = (T[:3, :3] @ P.T).T + T[:3, 3]
            if W[:, 0].mean() > 0:
                print(corto(nm), sorted({float(round(z, 1)) for z in W[np.abs(W[:, 2]) < 400, 2]})[:10])


if __name__ == '__main__':
    risa_tipos()
    step_piezas()
