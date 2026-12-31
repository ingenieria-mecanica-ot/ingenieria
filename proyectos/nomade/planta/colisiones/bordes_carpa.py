"""Borde inferior de la tela sobre containers y antecámara, y lo que cada uno entra en la tela; cara de la cabecera frente a CT Colectora."""
from recorridos import *
C = np.load(PA + 'carpa-planta.npy'); V = puntos(C, 60.0)
for n, x0, x1, s, tope in (('Container control', -11740, 452, 1, 2877), ('Container ventilación', -11652, 540, -1, 2862), ('Antecámara', -19985, -11775, 1, 5045)):
    z0 = 13483; m = (V[:, 0] > x0) & (V[:, 0] < x1) & (s * V[:, 2] > z0) & (s * V[:, 2] < 15934)
    v = V[m]; print(n, 'tela más baja encima', v[:, 1].min().round(), 'en X', v[v[:, 1].argmin(), 0].round(), '; techo de la pieza', tope, 'entra', round(tope - v[:, 1].min()))
    b = [(int(a), int(v[(v[:, 0] >= a) & (v[:, 0] < a + 1000), 1].min())) for a in range(int(x0), int(x1), 1000) if ((v[:, 0] >= a) & (v[:, 0] < a + 1000)).any()]; print('   por metro de X', b)
m = (V[:, 0] > 15000) & (abs(V[:, 2] - 11414) < 1300) & (V[:, 1] < 2900); v = V[m]; print('cabecera +X en la CT Colectora: X interior', v[v[:, 0] > 18500, 0].min().round(), 'exterior', v[:, 0].max().round(), 'Z lateral interior', V[(V[:, 0] > 5000) & (V[:, 0] < 17000) & (V[:, 1] < 2900) & (V[:, 2] > 0), 2].min().round())
