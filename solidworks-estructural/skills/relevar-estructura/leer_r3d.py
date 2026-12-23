"""Lee un modelo de RISA-3D (.r3d, texto) y lo convierte en piezas con las reglas del plugin.

Uso: python leer_r3d.py modelo.r3d [--excluir 3_ ...] [--barra 12000] [--csv piezas.csv]

  --excluir  prefijos de conjuntos de sección que no se modelan
  --barra    largo de barra disponible en mm; marca las piezas que lo superan
  --csv      lista de piezas con las coordenadas de sus dos extremos

Los largos son entre ejes: no son largos de corte. Las columnas del .r3d se dedujeron comparando
archivos de la versión 23 con el modelo; no hay documentación oficial. Por eso el lector frena si
la fila de una barra no coincide con su conjunto de sección.
"""
import argparse
import collections
import csv
import math
import re


def leer(ruta):
    L = open(ruta, encoding='utf-8', errors='replace').read().splitlines()

    def sec(nombre):
        i = next(k for k, l in enumerate(L) if l.strip().startswith(f'[{nombre}]'))
        n = int(re.search(r'<(\d+)>', L[i]).group(1))
        return L[i + 1:i + 1 + n]

    textos = lambda x: [a.strip() for a in re.findall(r'"([^"]*)"', x)]
    nudos = []
    for x in sec('NODES'):
        nudos.append((textos(x)[0], *map(float, x.split('"')[2].split()[:3])))
    conjuntos = [textos(x) for x in sec('.HR_STEEL_SECTION_SETS')]
    mat_hr = [textos(x)[0] for x in sec('.HR_STEEL_MATERIAL')]
    # SHAPES_LIST guarda alto y ancho en pulgadas, en cualquier sistema de unidades del modelo.
    lado = {}
    for x in sec('SHAPES_LIST'):
        v = x.split('"')[2].split()
        lado[textos(x)[0]] = round(max(float(v[4]), float(v[6])) * 25.4, 1)
    barras = []
    for x in sec('.MEMBERS_MAIN_DATA'):
        t = textos(x)
        r = x.split('"')[6].split()
        rigida = t[1] == 'None'
        c = None if rigida else conjuntos[int(r[4])]
        # La fila de la barra repite el perfil: si no coincide con el conjunto, el formato cambió.
        assert rigida or c[2] == t[2], f'{t[0]}: perfil {t[2]} distinto del conjunto {c}'
        a, b = int(r[0]) - 1, int(r[1]) - 1
        barras.append(dict(id=t[0], tipo=t[1], perfil=t[2], a=a, b=b, giro=float(r[3]),
                           conjunto='' if rigida else c[0], lado=0 if rigida else lado[t[2]], material='' if rigida else mat_hr[int(r[8])],
                           largo=math.dist(nudos[a][1:], nudos[b][1:])))
    return nudos, conjuntos, barras


def piezas(nudos, barras):
    """Une tramos alineados del mismo perfil y los corta donde aparece un perfil más grande.

    Devuelve (piezas, iguales): cada pieza es dict(perfil, a, b, largo, barras) con largos entre
    ejes, e iguales cuenta los encuentros donde se cruzan barras del mismo tamaño: pasa la más larga.
    """
    P = [n[1:] for n in nudos]
    usados = sorted({i for m in barras for i in (m['a'], m['b'])})
    tramos, en = [], collections.defaultdict(list)
    for m in barras:
        a, b = P[m['a']], P[m['b']]
        sobre = sorted((math.dist(a, P[i]), i) for i in usados
                       if abs(math.dist(a, P[i]) + math.dist(P[i], b) - m['largo']) < 1e-2)
        d = [(q - p) / m['largo'] for p, q in zip(a, b)]
        for (_, i), (_, j) in zip(sobre, sobre[1:]):
            for n in (i, j):
                en[n].append(len(tramos))
            tramos.append((m, i, j, d))
    # En cada nudo, los pares de tramos alineados del perfil más grande que hay ahí.
    pasan = []
    for ks in en.values():
        mayor = max(tramos[k][0]['lado'] for k in ks)
        p = [(i, j) for i in ks for j in ks if i < j
             and tramos[i][0]['perfil'] == tramos[j][0]['perfil']
             and tramos[i][0]['lado'] == mayor
             and abs(sum(p * q for p, q in zip(tramos[i][3], tramos[j][3]))) > 0.99999]
        if p:
            pasan.append(p)

    def unir(listas):
        padre = list(range(len(tramos)))

        def raiz(i):
            while padre[i] != i:
                i = padre[i]
            return i

        for i, j in (par for p in listas for par in p):
            padre[raiz(i)] = raiz(j)
        return raiz

    # Donde se cruzan iguales pasa la barra más larga y la otra se corta.
    raiz, total = unir(pasan), collections.Counter()
    for k, (_, i, j, _) in enumerate(tramos):
        total[raiz(k)] += math.dist(P[i], P[j])
    iguales = sum(len(p) > 1 for p in pasan)
    raiz = unir([[max(p, key=lambda x: round(total[raiz(x[0])], 1))] for p in pasan])
    grupos = collections.defaultdict(list)
    for k in range(len(tramos)):
        grupos[raiz(k)].append(tramos[k])
    salida = []
    for g in grupos.values():
        puntas = {n for _, i, j, _ in g for n in (i, j)}
        a, b = max(((i, j) for i in puntas for j in puntas), key=lambda x: math.dist(P[x[0]], P[x[1]]))
        salida.append(dict(perfil=g[0][0]['perfil'], material=g[0][0]['material'], lado=g[0][0]['lado'], conjunto=g[0][0]['conjunto'], a=a, b=b,
                           largo=math.dist(P[a], P[b]), barras=sorted({m['id'] for m, *_ in g})))
    return salida, iguales


def cruces_sin_nudo(nudos, salida):
    """Pares de piezas que se tocan lejos de sus extremos sin un nudo de RISA en común."""
    def cerca(p, q):
        # Distancia mínima entre dos ejes, con la posición (0 a 1) en cada uno.
        a, b, c, d = (nudos[i][1:] for i in (p['a'], p['b'], q['a'], q['b']))
        u, v, w = ([y - x for x, y in zip(*r)] for r in ((a, b), (c, d), (c, a)))
        e = lambda x, y: sum(i * j for i, j in zip(x, y))
        D = e(u, u) * e(v, v) - e(u, v) ** 2
        if D < 1e-6 * e(u, u) * e(v, v):
            return None  # paralelas
        s = (e(u, v) * e(v, w) - e(v, v) * e(u, w)) / D
        r = (e(u, u) * e(v, w) - e(u, v) * e(u, w)) / D
        return s, r, math.dist([x + s * k for x, k in zip(a, u)], [x + r * k for x, k in zip(c, v)])

    pares = []
    for i, p in enumerate(salida):
        for q in salida[:i]:
            x = cerca(p, q)
            luz = (p['lado'] + q['lado']) / 2
            # Se descarta lo que ocurre en el extremo de una pieza: ahí hay un nudo.
            if x and x[2] < luz - 0.5 and all(luz < k * z['largo'] < z['largo'] - luz for k, z in ((x[0], p), (x[1], q))):
                pares.append((q, p, x[2]))
    return pares


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('modelo')
    ap.add_argument('--excluir', nargs='*', default=[])
    ap.add_argument('--barra', type=float)
    ap.add_argument('--csv')
    o = ap.parse_args()
    N, S, M = leer(o.modelo)
    fuera = tuple(o.excluir)
    dentro = [m for m in M if m['conjunto'] and not (fuera and m['conjunto'].startswith(fuera))]
    Z, iguales = piezas(N, dentro)
    t = collections.defaultdict(list)
    for z in Z:
        t[z['perfil']].append(round(z['largo']))
    for k in sorted(t):
        print(f'{k:18s} piezas {len(t[k]):4d}  largos distintos {len(set(t[k])):3d}  mayor {max(t[k])}')
    print(f'{len(Z)} piezas; {iguales} encuentros entre perfiles iguales')
    print(f'Fuera: {sum(not m["conjunto"] for m in M)} rígidas y {len(M) - len(dentro) - sum(not m["conjunto"] for m in M)} excluidas')
    print('Conjuntos:', ', '.join(sorted({m['conjunto'] for m in dentro})))
    for e, n in enumerate('XYZ', 1):
        print(f'{n}: de {min(p[e] for p in N):g} a {max(p[e] for p in N):g} (confirmar que son mm)')
    for z in Z:
        if o.barra and z['largo'] > o.barra:
            print(f'EMPALME: {z["perfil"]} de {z["largo"]:.0f} supera {o.barra:.0f}; barras {z["barras"][0]} a {z["barras"][-1]}')
    for p, q, d in cruces_sin_nudo(N, Z):
        print(f'CHOQUE SIN NUDO: {p["perfil"]} ({p["barras"][0]}) con {q["perfil"]} ({q["barras"][0]}), ejes a {d:.0f}')
    if o.csv:
        with open(o.csv, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow('perfil conjunto largo_ejes nudo_a xa ya za nudo_b xb yb zb material_RISA barras_RISA'.split())
            for z in sorted(Z, key=lambda z: (z['perfil'], z['largo'])):
                w.writerow([z['perfil'], z['conjunto'], round(z['largo'], 1), *N[z['a']], *N[z['b']], z['material'], ' '.join(z['barras'])])
