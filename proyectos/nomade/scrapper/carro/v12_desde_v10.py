"""V12 del carro solo: V10 final de Fede (Tensores o Pistón) + combinaciones de montaje.

Uso: python v12_desde_v10.py <Redler_V10_T.r3d> <Redler_V10_P.r3d> <carpeta_salida>

Cambios respecto de la V10 (nada más):
1. Se agregan dos combinaciones de montaje (regulación de la punta), sin ν (factor 1):
   MONT-1 pesos            = BLC 1 PP carro + 2 peso redler + 3 contrapeso
   MONT-2 pesos + incrust. = MONT-1 + BLC 5 incrustación del redler (cadena vacía)
2. S1-S4 pasan a resolverse (mismas banderas que I-1a) para exportar sus desplazamientos:
   con eso sale la caída en Y de la punta en servicio, sin ν.
Las banderas de «resolver» se copian de la línea de I-1a del mismo archivo.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v20_desde_v19 import leer, escribir, bloque, poner, q

NUEVAS = [('MONT-1 pesos', [('1', 1.0), ('2', 1.0), ('3', 1.0)]),
          ('MONT-2 pesos + incrustacion', [('1', 1.0), ('2', 1.0), ('3', 1.0), ('5', 1.0)])]


def banderas(l):
    return l[len(q(l)[0]):].split('"')[0]          # texto entre el nombre y el primer BLC


def con_banderas(l, b):
    return q(l)[0] + b + l[len(q(l)[0]) + len(banderas(l)):]


def armar(f):
    t = leer(f)
    LC = bloque(t, 'LOAD_COMBINATIONS')[3]
    ref = next(l for l in LC if q(l)[0].strip('" ') == 'I-1a')
    b = banderas(ref)
    for i, l in enumerate(LC):
        if q(l)[0].strip('" ') in ('S1', 'S2', 'S3', 'S4'):
            LC[i] = con_banderas(l, b)
    nombres = {q(l)[0].strip('" ') for l in LC}
    vacio = '"%-32s" 0.000000' % ''
    for nom, items in NUEVAS:
        assert nom not in nombres
        pares = ['"%-32s" %.6f' % (blc, fac) for blc, fac in items]
        pares += [vacio] * (10 - len(pares))
        LC.append('"%-79s"' % nom + b + ' '.join(pares) + ';')
    # control: misma cantidad de campos que la línea de referencia
    assert all(len(l.split('"')) == len(ref.split('"')) for l in LC[-2:])
    return poner(t, 'LOAD_COMBINATIONS', LC)


if __name__ == '__main__':
    fT, fP, sal = sys.argv[1:4]
    os.makedirs(sal, exist_ok=True)
    for f, nom in ((fT, 'Redler_V12 - Tensores.r3d'), (fP, 'Redler_V12 - Piston.r3d')):
        t = armar(f)
        escribir(os.path.join(sal, nom), t)
        LC = bloque(t, 'LOAD_COMBINATIONS')[3]
        print(nom, len(LC), 'combinaciones; últimas:', [q(l)[0].strip('" ') for l in LC[-2:]])
