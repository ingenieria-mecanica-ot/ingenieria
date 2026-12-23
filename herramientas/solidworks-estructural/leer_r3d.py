"""Lee un modelo de RISA-3D (.r3d, texto) y devuelve nudos, conjuntos de sección y barras.

Uso: python leer_r3d.py "modelo.r3d"   (imprime el resumen por conjunto de sección)
Las columnas se dedujeron comparando el archivo con el modelo; no hay documentación oficial del formato.
"""
import collections
import math
import re
import sys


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
                           conjunto='' if rigida else c[0], material='' if rigida else mat_hr[int(r[8])],
                           largo=math.dist(nudos[a][1:], nudos[b][1:])))
    return nudos, conjuntos, barras


def lado(perfil):
    """Lado mayor en mm, para decidir qué perfil pasa entero en un encuentro."""
    fijos = {'HEB120': 120, 'TESTERA80TON': 400, 'D38.1': 38.1}
    return fijos[perfil] if perfil in fijos else float(re.match(r'\d+(\.\d+)?', perfil).group())


def piezas(nudos, barras):
    """Une tramos alineados del mismo perfil y los corta donde aparece un perfil más grande.

    Devuelve (piezas, iguales): cada pieza es dict(perfil, a, b, largo, barras) con largos entre
    ejes, e iguales cuenta los encuentros donde dos barras del mismo tamaño se cruzan de largo.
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
    padre = list(range(len(tramos)))

    def raiz(i):
        while padre[i] != i:
            i = padre[i]
        return i

    iguales = 0
    for ks in en.values():
        mayor = max(lado(tramos[k][0]['perfil']) for k in ks)
        pasan = [(i, j) for i in ks for j in ks if i < j
                 and tramos[i][0]['perfil'] == tramos[j][0]['perfil']
                 and lado(tramos[i][0]['perfil']) == mayor
                 and abs(sum(p * q for p, q in zip(tramos[i][3], tramos[j][3]))) > 0.99999]
        iguales += len(pasan) > 1
        for i, j in pasan:
            padre[raiz(i)] = raiz(j)
    grupos = collections.defaultdict(list)
    for k in range(len(tramos)):
        grupos[raiz(k)].append(tramos[k])
    salida = []
    for g in grupos.values():
        puntas = {n for _, i, j, _ in g for n in (i, j)}
        a, b = max(((i, j) for i in puntas for j in puntas), key=lambda x: math.dist(P[x[0]], P[x[1]]))
        salida.append(dict(perfil=g[0][0]['perfil'], conjunto=g[0][0]['conjunto'], a=a, b=b,
                           largo=math.dist(P[a], P[b]), barras=sorted({m['id'] for m, *_ in g})))
    return salida, iguales


if __name__ == '__main__':
    N, S, M = leer(sys.argv[1])
    fuera = tuple(sys.argv[2:]) or ('3_',)  # prefijos de conjuntos que no se modelan
    Z, ig = piezas(N, [m for m in M if m['conjunto'] and not m['conjunto'].startswith(fuera)])
    t = collections.defaultdict(list)
    for z in Z:
        t[z['perfil']].append(round(z['largo']))
    for k in sorted(t):
        print(f'{k:16s} piezas {len(t[k]):4d}  largos distintos {len(set(t[k])):3d}  mayor {max(t[k])} mm')
    print(f'{len(Z)} piezas; {ig} encuentros entre perfiles iguales')
