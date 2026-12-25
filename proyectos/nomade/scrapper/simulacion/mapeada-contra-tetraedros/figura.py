"""Las dos mallas lado a lado, con las aristas reales de cada elemento. Uso: python figura.py <hex.med> <tet.med> <salida.png>"""
import sys
import gmsh, numpy as np, pyvista as pv
from PIL import Image, ImageDraw, ImageFont

G = []
for f in sys.argv[1:3]:
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); gmsh.open(f); t, x, _ = gmsh.model.mesh.getNodes(); x = x.reshape(-1, 3); inv = np.zeros(int(t.max()) + 1, int); inv[t.astype(int)] = np.arange(len(t))
    et, _, el = gmsh.model.mesh.getElements(3); n = gmsh.model.mesh.getElementProperties(et[0])[3]; k = 8 if n == 20 else 4; c = inv[el[0].astype(int)].reshape(-1, n)[:, :k]; gmsh.finalize()
    G.append(pv.UnstructuredGrid(np.c_[np.full(len(c), k), c].ravel(), np.full(len(c), 12 if k == 8 else 10), x))
p = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(2400, 1250), border=False)
for i, g in enumerate(G):
    p.subplot(0, i); p.set_background('white'); p.add_mesh(g.extract_surface(), color='#cfe3d6', show_edges=True, edge_color='#1f3d2b', line_width=1.6, lighting=True)
    p.camera_position = [(75, 70, -115), (0, 12, 22), (0, 1, 0)]; p.camera.zoom(1.1)
s = Image.fromarray(p.screenshot(None, return_img=True)); im = Image.new('RGB', (s.width, s.height + 90), 'white'); im.paste(s, (0, 90)); d = ImageDraw.Draw(im); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
for x, s in ((40, 'Mapeada: hexaedros de 20 nodos'), (1240, 'Libre: tetraedros de 10 nodos')): d.text((x, 25), s, fill='#1f3d2b', font=F)
im.save(sys.argv[3])
