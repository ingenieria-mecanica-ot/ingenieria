"""Dibuja el modelo armado de cada nudo: piezas, cordones, extremos cargados y extremo fijo, mas un acercamiento a la malla de un cordon.
Uso: python armado.py <salida.png> <titulo|carpeta con malla.npz y secciones.json|cordon a mostrar|extremo fijo> ..."""
import json, sys
import numpy as np, pyvista as pv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

V = lambda x: np.asarray(x)[..., [0, 2, 1]] * [-1, 1, 1]
casos = [a.split('|') for a in sys.argv[2:]]; fig, ax = plt.subplots(len(casos), 2, figsize=(15, 7 * len(casos)), dpi=110, width_ratios=(1.25, 1), squeeze=False)
for (tit, car, cor, fijo), (a, b) in zip(casos, ax):
    z = np.load(f'{car}/malla.npz'); x, con, pz, nom = V(z['x']), z['con'], z['pieza'], [str(n) for n in z['nombres']]; S = json.load(open(f'{car}/secciones.json'))
    g = pv.UnstructuredGrid(np.c_[np.full(len(con), 10), con[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]].ravel(), np.full(len(con), 24), x); g['p'] = pz      # T10 curvo; VTK numera al reves los nodos 9 y 10
    p = pv.Plotter(off_screen=True, window_size=(1600, 1280)); p.set_background('white')
    for i, n in enumerate(nom):
        s = g.extract_cells(np.flatnonzero(pz == i)).extract_surface(nonlinear_subdivision=2); w = n.startswith('w_')
        p.add_mesh(s, color='#d9480f' if w else ('#9fb4c7' if n in S or n == 'RIEL' else '#5b8c5a'), smooth_shading=False, ambient=.35)
        if not w: p.add_mesh(s.extract_feature_edges(50), color='black', line_width=1.2)
    for k, v in S.items():
        c, n = V(v['centro']), V(v['normal']); f = k == fijo
        p.add_mesh(pv.Arrow(start=c + n * 15, direction=n, scale=110, shaft_radius=.05, tip_radius=.12, tip_length=.3), color='#111111' if f else '#c2255c')
        p.add_point_labels([c + n * 150], [k + (' (fijo)' if f else '')], font_size=26, shape_color='white', shape_opacity=.8, show_points=False, always_visible=True, text_color='black')
    p.view_vector((1.0, -1.15, .55), (0, 0, 1)); p.camera.zoom(1.25); a.imshow(p.screenshot()); a.set_title(tit, loc='left', fontsize=15, weight='bold'); p.close()
    # acercamiento: corte de la malla por el medio del cordon
    i = nom.index(cor); q = x[con[pz == i]].mean(1); m = q.mean(0); u = np.linalg.svd(q - m, full_matrices=False)[2][0]; u = np.eye(3)[np.argmax(abs(u))]; m = q[np.argmin(abs((q - m) @ u - 0))]
    r = g.extract_cells(np.flatnonzero(np.linalg.norm(x[con].mean(1) - m, axis=1) < 40)).clip(normal=u, origin=m, crinkle=False)
    p = pv.Plotter(off_screen=True, window_size=(1300, 1280)); p.set_background('white')
    for j in np.unique(r['p']): p.add_mesh(r.extract_cells(np.flatnonzero(r['p'] == j)), color='#f08c4a' if nom[j].startswith('w_') else '#c9d5e0', show_edges=True, line_width=1, ambient=.4)
    t = np.eye(3)[(np.argmax(abs(u)) + 1) % 3]; p.view_vector(u, t); p.camera.focal_point = m; p.camera.parallel_projection = True; p.camera.parallel_scale = 17; b.imshow(p.screenshot()); b.set_title(f'Corte de la malla en el cordón {cor}', loc='left', fontsize=13); p.close()
[k.axis('off') for k in ax.ravel()]; plt.tight_layout(); plt.savefig(sys.argv[1])
