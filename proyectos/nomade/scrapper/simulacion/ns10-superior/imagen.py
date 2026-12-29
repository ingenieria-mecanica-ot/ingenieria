"""Dibuja el nudo completo con la tension de Von Mises, en dos vistas. Uso: python imagen.py <campo.npz> <salida.png>"""
import sys
import numpy as np, pyvista as pv
sys.path.insert(0, '.'); from datos import ROT, TITULO, CENTRO, ESCALA      # del caso: se corre desde su carpeta
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

d = np.load(sys.argv[1]); x, t = d['x'], d['t']; m = pv.PolyData(x[:, [0, 2, 1]] * [-1, 1, 1], np.c_[np.full(len(t), 3), t]); m['Von Mises (MPa)'] = d['vm']; m = m.compute_normals(consistent_normals=True, split_vertices=False, cell_normals=True)      # Y del modelo hacia arriba
fig, ax = plt.subplots(1, 2, figsize=(15, 7.6), dpi=130)
for a, cam in zip(ax, ((1.0, -1.15, -.55), (1.0, .95, .62))):
    p = pv.Plotter(off_screen=True, window_size=(1500, 1300)); p.set_background('white')
    p.add_mesh(m, scalars='Von Mises (MPa)', cmap='turbo', clim=(0, 120), show_scalar_bar=False, smooth_shading=False, ambient=.35)
    p.add_mesh(m.extract_feature_edges(35), color='black', line_width=1.2)
    c = np.array(CENTRO); p.camera_position = [tuple(c + np.array(cam) * 1500), tuple(c), (0, 0, 1)]; p.enable_parallel_projection(); p.camera.parallel_scale = ESCALA
    im = p.screenshot(return_img=True); a.imshow(im); a.axis('off'); r = p.renderer
    for n, q in ROT:
        if n.startswith('Riel, lado') and cam[1] < 0: continue                      # en esta vista queda detras
        r.SetWorldPoint(-q[0], q[2], q[1], 1); r.WorldToDisplay(); u, v, _ = r.GetDisplayPoint(); v = 1300 - v; w = np.array([u - 750, v - 650]); w = w / (np.linalg.norm(w) + 1e-9) * 130; w = np.array([-150, -20]) if n.startswith('Riel HEB') and cam[1] < 0 else w
        a.annotate(n, (u, v), (np.clip(u + w[0], 190, 1310), np.clip(v + w[1], 30, 1270)), fontsize=9, ha='center', va='center', arrowprops=dict(arrowstyle='-', lw=.8), bbox=dict(fc='white', ec='0.6', lw=.6, pad=2))
    p.close()
cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(0, 120), 'turbo'), ax=ax, orientation='horizontal', fraction=.035, pad=.02, extend='max'); cb.set_label('Tensión de Von Mises (MPa)')
fig.suptitle(TITULO, fontsize=12); fig.savefig(sys.argv[2], bbox_inches='tight')
