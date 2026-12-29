"""Lee tablas/, compara con la tabla 5 de IIW XIII-2650-16 (malla fina, punto caliente: 1,36 a 1,39) y dibuja. Uso: python leer.py <m.med> <salida.png>  (gmsh, pyvista, matplotlib)"""
import sys
import numpy as np
REF = [1.36, 1.36, 1.37, 1.37, 1.38, 1.37, 1.39, 1.36, 1.38]; C = {}
for k, n in (('g', '2,5 mm'), ('m', '2 mm'), ('f', '1 mm'), ('a50', '2 mm, alto 50 mm')):
    v = []; rz = 0
    for l in open(f'tablas/tablas_{k}.txt', encoding='latin1'):
        q = [s.strip() for s in l.split(';')]
        if q[0] == 'C': rz = float(q[-1])
        try: a = [float(s) for s in q if s]
        except ValueError: continue
        if len(a) == 7: v.append(a)
    v = np.array(v); p = np.array([np.linalg.eigvalsh([[a[1], a[4], a[5]], [a[4], a[2], a[6]], [a[5], a[6], a[3]]])[-1] for a in v])
    a, b = np.interp([4.8, 12], v[:, 0], p); hs = a + (a - b) * 4.8 / 7.2; C[k] = (n, v[:, 0], p, hs)
    assert len(v) == 41 and abs(rz / -870 - 1) < 1e-4, rz
    print(f'{n:18s} s(0,4t) {a:.3f}  s(1,0t) {b:.3f}  SCF {hs:.3f}  contra la media {hs / np.mean(REF) - 1:+.1%}, contra el rango {hs / max(REF) - 1:+.1%} a {hs / min(REF) - 1:+.1%}  reaccion {rz:.1f} N')
if len(sys.argv) > 2:
    import gmsh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pyvista as pv
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); gmsh.open(sys.argv[1]); t, x, _ = gmsh.model.mesh.getNodes(); inv = np.zeros(int(t.max()) + 1, int); inv[t.astype(int)] = np.arange(len(t)); ce, ty = [], []
    for et, k, n, vt in ((11, 4, 10, 10), (18, 6, 15, 13)): c = inv[gmsh.model.mesh.getElementsByType(et)[1].astype(int)].reshape(-1, n)[:, :k]; ce.append(np.c_[np.full(len(c), k), c].ravel()); ty += [vt] * len(c)
    p = pv.Plotter(off_screen=True, window_size=(1500, 1100)); p.set_background('white'); p.add_mesh(pv.UnstructuredGrid(np.concatenate(ce), ty, x.reshape(-1, 3)).extract_surface(), color='#cfe3d6', show_edges=True, edge_color='#1f3d2b', line_width=1.3)
    p.camera_position = [(-150, 120, 210), (25, 0, 85), (0, 1, 0)]; p.camera.zoom(1.25); im = p.screenshot(None, return_img=True)
    f, (a, b) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw=dict(width_ratios=[1.25, 1])); a.imshow(im); a.axis('off'); a.set_title('Un cuarto del caso: tetraedros en el cordón, prismas en el tramo barrido')
    for k, c in (('g', '#9bbf9f'), ('m', '#4d8a5b'), ('f', '#1f3d2b')): b.plot(C[k][1][1:], C[k][2][1:], color=c, lw=2, label=f'malla de {C[k][0]}')
    a4, a10 = np.interp([4.8, 12], C['f'][1], C['f'][2]); b.plot([0, 4.8, 12], [C['f'][3], a4, a10], 'o--', color='#c0392b', label=f"extrapolación al pie: {C['f'][3]:.2f}".replace('.', ','))
    b.axhspan(min(REF), max(REF), color='#e8b84a', alpha=.45, label='publicado, nueve resultados: 1,36 a 1,39'); b.set(xlabel='distancia al pie del cordón (mm)', ylabel='tensión principal / tensión nominal', ylim=(1, 1.8), xlim=(0, 24)); b.legend(); b.grid(alpha=.3); f.tight_layout(); f.savefig(sys.argv[2], dpi=130)
