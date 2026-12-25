"""Saca de los modelos V20 del puente los nudos sueltos: los que no son extremo de
ninguna barra, ni apoyo, ni tienen carga nodal, ni son nudo de una carga móvil.
Esos nudos caen sobre barras físicas y RISA los toma como nudos intermedios, lo que
corta los tramos sin arriostrar («Segment») donde en la realidad no hay nada.

Uso: python v20_limpiar_nudos.py <archivo.r3d> [...]
     Cada archivo se respalda en <carpeta>/_respaldo_antes_de_limpiar/ y se reescribe.
     Con --prueba <salida> escribe en otra carpeta y no toca el original.
"""
import os
import shutil
import sys

import v20_desde_v19 as v


def limpiar(t):
    N = v.nudos(t)
    B = v.barras(t)
    BC = v.bloque(t, 'BOUNDARY_CONDITIONS')[3]
    NL = v.bloque(t, 'NODE_LOADS')[3]
    ML = v.bloque(t, 'MOVING_LOADS')[3]
    # RISA omite el bloque PLATES al guardar un modelo sin placas
    PL = [l for l in v.bloque(t, 'PLATES')[3] if l.strip()] if '\n[PLATES] <' in t else []
    assert not PL, 'el modelo tiene placas: este script no las remapea'
    assert all(b['v'][2] == '0' for b in B), 'hay barras con nudo K'

    usar = set()
    for b in B:
        usar |= {b['a'], b['b']}
    usar |= {int(l.split()[0]) for l in BC + NL}
    for l in ML:
        r = l.split('"')[2].split()
        assert all(x.rstrip(';') == '0' for x in r[4:]), 'carga móvil con más nudos de recorrido'
        usar |= {int(r[2]), int(r[3])}

    nuevo, quedan = {}, []
    for i, n in enumerate(N, 1):
        if i in usar:
            nuevo[i] = len(quedan) + 1
            quedan.append(n[4])
    sacados = [N[i - 1][0] for i in range(1, len(N) + 1) if i not in usar]

    def remap_inicio(l):
        a, r = l.split(' ', 1)
        return '%d %s' % (nuevo[int(a)], r)

    lineas_b = []
    for b in B:
        lineas_b.append(v.linea_barra(b['line'], b['lab'], nuevo[b['a']], nuevo[b['b']], b['set']))
    lineas_ml = []
    for l in ML:
        cab, cola = l.rsplit('"', 1)
        r = cola.split(' ')
        # r[0] es '' (espacio tras la comilla); r[3], r[4] son los nudos del recorrido
        r[3], r[4] = str(nuevo[int(r[3])]), str(nuevo[int(r[4])])
        lineas_ml.append(cab + '"' + ' '.join(r))

    t2 = v.poner(t, 'NODES', quedan)
    t2 = v.poner(t2, '.MEMBERS_MAIN_DATA', lineas_b)
    t2 = v.poner(t2, 'BOUNDARY_CONDITIONS', [remap_inicio(l) for l in BC])
    t2 = v.poner(t2, 'NODE_LOADS', [remap_inicio(l) for l in NL])
    t2 = v.poner(t2, 'MOVING_LOADS', lineas_ml)
    control(t, t2)
    return t2, sacados


def control(t, t2):
    """Misma geometría de barras, mismos apoyos, cargas nodales y móviles en las mismas coordenadas."""
    def xyz(tt):
        return {i: v.clave(*n[1:4]) for i, n in enumerate(v.nudos(tt), 1)}
    P, P2 = xyz(t), xyz(t2)
    B, B2 = v.barras(t), v.barras(t2)
    assert len(B) == len(B2)
    for b, c in zip(B, B2):
        assert (b['lab'], P[b['a']], P[b['b']], b['set']) == (c['lab'], P2[c['a']], P2[c['b']], c['set'])
        assert v.resto(b['line'])[2:] == v.resto(c['line'])[2:]
    for nom in ('BOUNDARY_CONDITIONS', 'NODE_LOADS'):
        a = [(P[int(l.split()[0])], l.split(' ', 1)[1]) for l in v.bloque(t, nom)[3]]
        c = [(P2[int(l.split()[0])], l.split(' ', 1)[1]) for l in v.bloque(t2, nom)[3]]
        assert a == c, nom
    def mov(tt, PP):
        out = []
        for l in v.bloque(tt, 'MOVING_LOADS')[3]:
            r = l.split('"')[2].split()
            out.append((l.split('"')[1], PP[int(r[2])], PP[int(r[3])], r[:2] + r[4:]))
        return out
    assert mov(t, P) == mov(t2, P2)
    claves = list(P2.values())
    assert len(claves) == len(set(claves)), 'nudos duplicados'
    # lo que no son nudos, barras, apoyos ni cargas nodales/móviles queda igual
    fuera = ('NODES', '.MEMBERS_MAIN_DATA', 'BOUNDARY_CONDITIONS', 'NODE_LOADS', 'MOVING_LOADS')
    def resto_archivo(tt):
        for nom in fuera:
            i, j, k, _ = v.bloque(tt, nom)
            tt = tt[:i] + tt[k:]
        return tt
    assert resto_archivo(t) == resto_archivo(t2)


if __name__ == '__main__':
    args = sys.argv[1:]
    prueba = None
    if args[0] == '--prueba':
        prueba, args = args[1], args[2:]
        os.makedirs(prueba, exist_ok=True)
    for f in args:
        t = v.leer(f)
        t2, sacados = limpiar(t)
        if prueba:
            dest = os.path.join(prueba, os.path.basename(f))
        else:
            resp = os.path.join(os.path.dirname(f), '_respaldo_antes_de_limpiar')
            os.makedirs(resp, exist_ok=True)
            r = os.path.join(resp, os.path.basename(f))
            assert not os.path.exists(r), 'ya hay respaldo: ¿ya se limpió? ' + r
            shutil.copy2(f, r)
            dest = f
        v.escribir(dest, t2)
        print('%s: %d nudos -> %d (sacados %d: %s)' % (
            os.path.basename(f), len(v.nudos(t)), len(v.nudos(t2)), len(sacados), ' '.join(sacados)))
