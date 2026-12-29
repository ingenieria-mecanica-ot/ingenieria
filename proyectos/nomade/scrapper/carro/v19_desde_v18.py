"""Redler_V19 Articulada - Piston.r3d desde la V18 Articulada: entra la testera propia (D-CR34, D-CR41; STEP del 29 dic). No cambia nada más.
- Vigas de rueda M2 y M4: el cajón propio en lugar del 160x160x4.8 (almas 4.8 x 220 a 167.2 entre ejes, tapa y fondo 6.35 x 180).
  No se modelan las paredes de 19.05 de las puntas, ni los 8 mm entre el eje del cajón (2328) y el del modelo (2336).
- Pesos en las ruedas: que cada testera pese lo que da su STEP, más dos Lentax KL2 con motor (85 + 23.5 kg, catálogo) en la de z = +750.
  La carga va en el eje de la viga; la excentricidad del reductor no se modela (la verifica la memoria de la testera).
El uso que RISA informe en M2 y M4 no vale: el cajón no es un tubo de espesor uniforme. Lo verifica la memoria de la testera.
Uso: python3 v19_desde_v18.py V18.r3d V19.r3d"""
import sys, pathlib, re
import v20_desde_v19 as v
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'memorias/_cargas-v26'))
from v26_final import pad
VIEJO, NUEVO, IN, G = '160X160X4.8', 'TESTERA 180X232.7', 25.4, 9.80665
HA, TA, B, TT, C = 220., 4.8, 180., 6.35, 167.2                     # alto y espesor del alma, ancho y espesor de tapas, entre ejes de almas
PESO = {-750.: 306.8, 750.: 361.1 + 2 * (85 + 23.5)}                 # kg: STEP conducida y motriz (sin reductores) y reductores con motor
D, yt = HA + 2 * TT, (HA + TT) / 2
A = 2 * HA * TA + 2 * B * TT
IX = 2 * TA * HA ** 3 / 12 + 2 * (B * TT ** 3 / 12 + B * TT * yt ** 2); IY = 2 * (HA * TA ** 3 / 12 + HA * TA * (C / 2) ** 2) + 2 * TT * B ** 3 / 12
ZX = 2 * TA * HA ** 2 / 4 + 2 * B * TT * yt; ZY = 2 * HA * TA * C / 2 + 2 * TT * B ** 2 / 4
J = 4 * (C * 2 * yt) ** 2 / (2 * 2 * yt / TA + 2 * C / TT)           # Bredt
if __name__ == '__main__':
    t = v.leer(sys.argv[1]).replace('\r', ''); antes = t; N = v.nudos(t); BA = v.barras(t)
    S = v.bloque(t, 'SHAPES_LIST')[3]; k = next(i for i, l in enumerate(S) if l.startswith('"' + pad(VIEJO))); f = S[k][35:].split(' ')
    for j, x in {3: A / IN ** 2, 4: D / IN, 5: TA / IN, 6: B / IN, 9: IX / IN ** 4, 10: IY / IN ** 4, 11: ZX / IN ** 3, 12: ZY / IN ** 3, 13: J / IN ** 4}.items(): f[j] = '%.6f' % x
    S[k] = '"%s" %s' % (pad(NUEVO), ' '.join(f)); t = v.poner(t, 'SHAPES_LIST', S)
    Q = v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]; i = next(i for i, l in enumerate(Q) if VIEJO in l); h, r = Q[i].split(pad(VIEJO) + '" '); c = r.rstrip(';').split(' ')
    assert abs(float(c[5]) - 2979.84) < .01 and '2_Viga Ruedas' in h
    c[5:9] = ['%.6f' % x for x in (A, IY, IX, J)]; Q[i] = h + pad(NUEVO) + '" ' + ' '.join(c) + ';'; t = v.poner(t, '.HR_STEEL_SECTION_SETS', Q)
    M = [b for b in BA if VIEJO in b['line']]; assert [b['lab'].strip() for b in M] == ['M2', 'M4']
    t = '\n'.join(l.replace(pad(VIEJO), pad(NUEVO)) if re.match(r'"M[24] ', l) else l for l in t.split('\n'))
    L = v.bloque(t, 'NODE_LOADS')[3]; n = 0
    for i in range(43):                                             # las 43 primeras son del caso 1, peso propio
        q = L[i].split(); p = N[int(q[0]) - 1]
        if p[0].strip() in ('N3', 'N4', 'N71', 'N72'):
            nuevo = -(PESO[p[1]] - A * 2500 * 7.85e-6) / 2 * G / 1e3; print(p[0].strip(), 'z', p[1], q[2], '->', round(nuevo, 6), 'kN'); L[i] = L[i].replace(q[2], '%.6f' % nuevo, 1); n += 1
    assert n == 4; t = v.poner(t, 'NODE_LOADS', L); v.escribir(sys.argv[2], t)
    fin = v.leer(sys.argv[2]).replace('\r', ''); a, b = antes.split('\n'), fin.split('\n'); assert len(a) == len(b)
    d = [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]; print(len(d), 'líneas distintas'); [print(' ', re.sub(' +', ' ', y)[:150]) for _, x, y in d]
    print('A', round(A, 1), 'Ix', round(IX / 1e4), 'Iy', round(IY / 1e4), 'J', round(J / 1e4), 'cm4')
