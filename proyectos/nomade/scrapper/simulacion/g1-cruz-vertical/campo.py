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
CA = [abs(z - c * 3.175) < .05 for c in (1, -1)]; ds = sn[0] - sn[1]
def perfil(a, paso=5, b=90):
    """Flexion y membrana (rango, MPa) a lo ancho de la chapa en la seccion s = a, promedio en franjas de paso mm."""
    o = []
    for c in np.arange(-b, b, paso):
        g = [(abs(s - a) < 2.5) & (w >= c) & (w < c + paso) & k for k in CA]
        if min(x.sum() for x in g) > 1: u, v = (np.mean(ds[x]) for x in g); o.append((c + paso / 2, (u - v) / 2, (u + v) / 2))
    return np.array(o)
for a in (100, 106, 112):
    o = perfil(a); m1, n1 = (o[:, 1] * 5 * 6.35 ** 2 / 6).sum(), (o[:, 2] * 5 * 6.35).sum(); f = []
    for v in q: r = K @ v; f.append((r[:3] @ U, (r[3:] - np.cross(U * a, r[:3])) @ V))       # axil y momento fuera del plano en la seccion, por estatica
    n0, m0 = np.subtract(*f); print(f's = {a} mm, ancho {o[0, 0] - 2.5:.0f} a {o[-1, 0] + 2.5:.0f}: maxima en la cara {max(abs(o[:, 1]) + abs(o[:, 2])):.1f} MPa; momento por integracion {m1 / 1e3:.2f} contra {m0 / 1e3:.2f} N·m por estatica; axil {n1:.0f} contra {n0:.0f} N')
    print('   w:', *(f'{x:.0f}:{y:.1f}/{k:.1f}' for x, y, k in o[::2]))
pr = np.abs(np.linalg.eigvalsh(D)).max(1); cara = CA[0] | CA[1]; x, y = X[:, 0], X[:, 1]; B2 = float(sys.argv[3]) / 2; d = 6 + 6.35          # lectura a un espesor del pie de cada cordon de 6 mm (informativa)
for n, c in (('costados del tubo', (abs(abs(w) - B2 - d) < 1.5) & (s > 118.5) & (s < 165)), ('delante del tubo', (abs(w) < B2) & (abs(s - 118.5 + 6.35) < 1.5)),
             ('junto a la columna', (abs(x - 40 - d) < 1.5) & (y > 40 + d)), ('junto al transversal', (abs(y - 40 - d) < 1.5) & (x > 40 + d))):
    c &= cara; i = np.flatnonzero(c)[np.argmax(pr[c])]; print(f'{n}: {c.sum()} nodos, rango de tension principal maximo {pr[i]:.1f} MPa en s = {s[i]:.0f}, w = {w[i]:.0f}; medio {pr[c].mean():.1f}')
print('nominal en el final del tubo (ancho de Whitmore):', round(E['dS'], 1), 'MPa')
import pyvista as pv
pv.OFF_SCREEN = True; g = pv.from_meshio(m); g.point_data.clear(); g['Rango de von Mises [MPa]'] = vm; f = g.extract_surface(nonlinear_subdivision=0, algorithm='dataset_surface')
p = pv.Plotter(off_screen=True, window_size=(1600, 1200)); p.set_background('white'); C = U * 100
BA = dict(title='Rango de von Mises [MPa], sin factor de carga (30 = 30 o mas)', color='black', title_font_size=26, label_font_size=24, vertical=False, width=.7, height=.08, position_x=.15, position_y=.9, n_labels=7, fmt='%.0f')
p.add_mesh(f, scalars='Rango de von Mises [MPa]', clim=(0, 30), cmap='turbo', n_colors=12, lighting=False, scalar_bar_args=BA); p.add_mesh(f.extract_feature_edges(25), color='black', line_width=1.5, show_scalar_bar=False)
p.camera.position = tuple(C + np.array([-120, 160, 430])); p.camera.focal_point = tuple(C + V * -10 - U * 25); p.camera.up = (0, -1, 0); p.camera.zoom(.8); p.screenshot(sys.argv[2])
