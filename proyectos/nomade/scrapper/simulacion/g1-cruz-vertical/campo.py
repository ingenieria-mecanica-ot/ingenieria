"""Tensiones en la chapa G1 para los dos estados que dan el rango en el final del tubo: superposicion de los seis casos unitarios de Code_Aster con la fuerza y el momento de marco.py.
Compara la tension promediada en la seccion critica (linealizada en el espesor) con la nominal y dibuja el rango. Uso, en la carpeta de la corrida: python campo.py <estados.json> <salida.png>"""
import json, sys
import numpy as np, meshio
P = json.load(open('caso.json')); R = json.load(open('reacciones.json')); E = json.load(open(sys.argv[1])); U = np.array([*P['eje'], 0]); Z = np.array([0, 0, 1.]); V = np.cross(Z, U)
K = np.array([r['CORTE'] for r in R], float).T; A = np.array([[0, 0, 1], [0, -1, 0], [1, 0, 0.]])      # ejes de FEA: X = +z, Y = -y, Z = +x de RISA
q = []
for e in E['estados']:
    n, v = next((n, v) for n, v in e['barras'] if n == ('N372' if e['refl'] == (E['nudo'] == 'N525') else 'N525')); F, M = np.array(v[:3]), np.array(v[3:])
    if e['refl']: F, M = F * [-1, 1, 1], M * [1, -1, -1]
    q.append(np.linalg.solve(K, -np.r_[A @ F, A @ M]) / 1.5)                                        # sin nu: rango de servicio
S = 0; m = None
for i in range(6):
    m = meshio.read(f'u{i}.rmed', file_format='med'); k = next(k for k in m.point_data if 'SIGM' in k); S = S + np.array([a[i] for a in q])[:, None, None] * np.nan_to_num(m.point_data[k])[None]
X = m.points; s = X @ U; w = X @ V; z = X[:, 2]; T = np.zeros((2, len(X), 3, 3))
for j, (a, b) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))): T[:, :, a, b] = T[:, :, b, a] = S[:, :, j]
sn = np.einsum('i,enij,j->en', U, T, U); D = T[0] - T[1]; vm = np.sqrt(((D[:, 0, 0] - D[:, 1, 1]) ** 2 + (D[:, 1, 1] - D[:, 2, 2]) ** 2 + (D[:, 2, 2] - D[:, 0, 0]) ** 2) / 2 + 3 * (D[:, 0, 1] ** 2 + D[:, 0, 2] ** 2 + D[:, 1, 2] ** 2))
print('rango de tension normal al eje de la diagonal en las caras de la chapa, sobre su eje (|w| < 6 mm), MPa:')
for a in range(66, 120, 6):
    o = [(abs(s - a) < 3) & (abs(w) < 6) & (abs(z - c * 3.175) < .05) for c in (1, -1)]
    if min(x.sum() for x in o) > 2: g = [np.mean((sn[0] - sn[1])[x]) for x in o]; print(f'  s = {a:3d} mm   cara +z {g[0]:7.1f}   cara -z {g[1]:7.1f}   flexion {(g[0] - g[1]) / 2:7.1f}   membrana {(g[0] + g[1]) / 2:6.1f}')
print('nominal en el final del tubo (ancho de Whitmore):', round(E['dS'], 1), 'MPa')
import pyvista as pv
pv.OFF_SCREEN = True; g = pv.from_meshio(m); g.point_data.clear(); g['Rango de von Mises [MPa]'] = vm; f = g.extract_surface(nonlinear_subdivision=0) if hasattr(g, 'extract_surface') else g
p = pv.Plotter(off_screen=True, window_size=(1600, 1100)); p.set_background('white'); p.add_mesh(f, scalars='Rango de von Mises [MPa]', clim=(0, 60), cmap='viridis', scalar_bar_args=dict(color='black', title_font_size=26, label_font_size=22, vertical=False)); C = U * 90
p.camera.position = tuple(C + np.array([-120, 160, 430])); p.camera.focal_point = tuple(C); p.camera.up = (0, -1, 0); p.camera.zoom(1.25); p.screenshot(sys.argv[2])
