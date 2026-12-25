"""Prueba de las reglas de corte sin modelo de RISA. Uso: python prueba_leer_r3d.py"""
import math

from leer_r3d import cruces_sin_nudo, piezas

N = [('N0', 0, 0, 0), ('N1', 1000, 0, 0), ('N2', 2000, 0, 0), ('N3', 1000, -500, 0), ('N4', 1000, 500, 0)]


def barra(i, a, b, lado):
    return dict(id=i, perfil=f'{lado}', conjunto='c', material='', lado=lado, a=a, b=b,
                largo=math.dist(N[a][1:], N[b][1:]))


def largos(*barras):
    z, iguales = piezas(N, list(barras))
    return sorted((p['perfil'], round(p['largo'])) for p in z), iguales


# Dos tramos alineados se unen en una barra.
assert largos(barra('a', 0, 1, 50), barra('b', 1, 2, 50)) == ([('50', 2000)], 0)
# El 80 pasa entero y corta al 50, aunque RISA dibuje el 50 de una sola vez.
assert largos(barra('a', 0, 2, 50), barra('b', 3, 1, 80), barra('c', 1, 4, 80)) == ([('50', 1000), ('50', 1000), ('80', 1000)], 0)
# Si se cruzan iguales, pasa el más largo y el otro se corta.
assert largos(barra('a', 0, 2, 50), barra('b', 3, 1, 50), barra('c', 1, 4, 50)) == ([('50', 500), ('50', 500), ('50', 2000)], 1)
# Dos barras que se cruzan sin nudo no se cortan, pero se avisan.
z, _ = piezas(N, [barra('a', 0, 2, 50), barra('b', 3, 4, 50)])
assert len(z) == 2 and len(cruces_sin_nudo(N, z)) == 1
# Un cambio de dirección no se une.
assert largos(barra('a', 0, 1, 50), barra('b', 1, 4, 50)) == ([('50', 500), ('50', 1000)], 0)
print('OK')
