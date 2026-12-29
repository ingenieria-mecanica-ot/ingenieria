"""Redler_V20 Articulada - Piston.r3d desde la V19: peso final de la testera motriz (D-CR43 y D-CR44: soporte del reductor soldado con nervios).
Motriz 334.4 kg más dos Lentax KL2 con motor de 108.5; antes 361.1 más los mismos dos. La conducida (306.8) y la sección del cajón no cambian.
Solo cambia el peso en los dos nudos de rueda de z = +750. Uso: python3 carro_v20_desde_v19.py V19.r3d V20.r3d"""
import sys
import v20_desde_v19 as v, v19_desde_v18 as q
PESO = {-750.: 306.8, 750.: 334.4 + 2 * (85 + 23.5)}
kn = lambda P: '%.6f' % (-(P - q.A * 2500 * 7.85e-6) / 2 * q.G / 1e3)
if __name__ == '__main__':
    t = v.leer(sys.argv[1]).replace('\r', ''); a = t.split('\n'); N = v.nudos(t); L = v.bloque(t, 'NODE_LOADS')[3]; n = 0
    for i in range(43):                                             # las 43 primeras son del caso 1, peso propio
        c = L[i].split(); z = N[int(c[0]) - 1][1]
        if N[int(c[0]) - 1][0].strip() in ('N3', 'N4', 'N71', 'N72'):
            assert c[2] == kn(q.PESO[z]), (c, kn(q.PESO[z])); L[i] = L[i].replace(c[2], kn(PESO[z]), 1); n += 1
    assert n == 4; v.escribir(sys.argv[2], v.poner(t, 'NODE_LOADS', L))
    b = v.leer(sys.argv[2]).replace('\r', '').split('\n'); d = [(x, y) for x, y in zip(a, b) if x != y]; assert len(a) == len(b) and len(d) == 2, len(d)
    [print(x, '->', y) for x, y in d]
