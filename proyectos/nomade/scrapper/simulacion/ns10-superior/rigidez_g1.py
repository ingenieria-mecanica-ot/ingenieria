"""Rigidez de la union de la cruz vertical (chapa G1) dentro del nudo completo, en el formato que lee ../g1-cruz-vertical/marco.py.
Las otras seis secciones cortadas van fijas. El corte del tubo pasa de su posicion en el STEP a los 400 mm del nudo que usa marco.py, descontando ese tramo de tubo.
Uso: python rigidez_g1.py <red.json> <secciones.json> <salida.json>"""
import json, sys
import numpy as np

red = json.load(open(sys.argv[1])); sec = json.load(open(sys.argv[2])); ORD = red['orden']; C = np.array(red['C']); a = 6 * ORD.index('CRUZV')
f = [i for i in range(len(C)) if ORD[i // 6] != 'RUEDA']; Kt = np.linalg.inv(C[np.ix_(f, f)]); j = [f.index(a + i) for i in range(6)]; F1 = np.linalg.inv(Kt[np.ix_(j, j)])      # con lo demas fijo
u = np.array([.6097122106680555, .7926228738575949, 0]); u /= np.linalg.norm(u); u = np.array([-u[0], -u[1], 0]); c = np.array(sec['CRUZV']['centro']); L = np.linalg.norm(c) - 400
A = 50 ** 2 - 40.5 ** 2; I = (50 ** 4 - 40.5 ** 4) / 12; J = 4.75 * 45.25 ** 3; E = 2e5; G = E / 2.6
B = np.array([u, [0, 0, 1.], np.cross(u, [0, 0, 1.])]); T = np.kron(np.eye(2), B)
f2 = np.diag([L / E / A, L ** 3 / 3 / E / I, L ** 3 / 3 / E / I, L / G / J, L / E / I, L / E / I]); f2[1, 5] = f2[5, 1] = L ** 2 / 2 / E / I; f2[2, 4] = f2[4, 2] = -L ** 2 / 2 / E / I      # voladizo de largo L
S = np.eye(6); r = -L * u; S[:3, 3:] = -np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])                         # movimiento a L mas cerca del nudo
F400 = S @ (F1 - T.T @ f2 @ T) @ S.T; K = np.linalg.inv(F400); assert np.linalg.eigvalsh(F400).min() > 0
# a los ejes del caso anterior: X hacia el puente y Y hacia abajo (giro de 180 grados alrededor de Z), momentos respecto del nudo
Q = np.kron(np.eye(2), np.diag([-1., -1, 1])); K = Q @ K @ Q.T; c4 = np.array([-u[0], -u[1], 0]) * 400; sal = []
for i in range(6):
    q = K[:, i] * (1 if i < 3 else 1e-3); q[3:] += np.cross(c4, q[:3]); sal.append(dict(CORTE=q.tolist(), FIJO_COL=(-q).tolist(), FIJO_TRA=[0] * 6))
json.dump(sal, open(sys.argv[3], 'w'))
v = np.array(json.load(open('../g1-cruz-vertical/resultados/reacciones_m28.json'))[0]['CORTE']) * 0; K0 = np.zeros((6, 6))
for i, x in enumerate(json.load(open('../g1-cruz-vertical/resultados/reacciones_c80.json' if '--80' in sys.argv else '../g1-cruz-vertical/resultados/reacciones_m28.json'))):
    q = np.array(x['CORTE']); q[3:] -= np.cross(c4, q[:3]); K0[:, i] = q / (1 if i < 3 else 1e-3)
print('rigidez nueva / anterior, diagonal en ejes de la barra (eje, fuera del plano, en el plano; giros):', np.round(np.diag(np.kron(np.eye(2), B @ np.diag([-1., -1, 1])) @ K @ np.kron(np.eye(2), B @ np.diag([-1., -1, 1])).T) / np.diag(np.kron(np.eye(2), B @ np.diag([-1., -1, 1])) @ K0 @ np.kron(np.eye(2), B @ np.diag([-1., -1, 1])).T), 3))
