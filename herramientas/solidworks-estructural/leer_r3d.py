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


def unir(nudos, barras):
    """Agrupa tramos alineados, con nudo común y mismo conjunto. Devuelve listas de barras."""
    F = [m for m in barras if m['conjunto']]
    padre = list(range(len(F)))

    def raiz(i):
        while padre[i] != i:
            i = padre[i]
        return i

    def dirección(m):
        a, b = nudos[m['a']][1:], nudos[m['b']][1:]
        return [(q - p) / m['largo'] for p, q in zip(a, b)]

    en = collections.defaultdict(list)
    for k, m in enumerate(F):
        en[m['a']].append(k)
        en[m['b']].append(k)
    for ks in en.values():
        for i in ks:
            for j in ks:
                if i < j and F[i]['conjunto'] == F[j]['conjunto']:
                    if abs(sum(p * q for p, q in zip(dirección(F[i]), dirección(F[j])))) > 0.99999:
                        padre[raiz(i)] = raiz(j)
    g = collections.defaultdict(list)
    for k, m in enumerate(F):
        g[raiz(k)].append(m)
    return list(g.values())


if __name__ == '__main__':
    N, S, M = leer(sys.argv[1])
    G = unir(N, M)
    t = collections.defaultdict(lambda: [0, 0, 0.0])
    for m in M:
        t[m['conjunto'] or '(rígidas)'][0] += 1
        t[m['conjunto'] or '(rígidas)'][2] += m['largo']
    for g in G:
        t[g[0]['conjunto']][1] += 1
    for k in sorted(t):
        print(f'{k:32s} barras {t[k][0]:4d}  unidas {t[k][1]:4d}  largo {t[k][2] / 1000:8.2f} m')
