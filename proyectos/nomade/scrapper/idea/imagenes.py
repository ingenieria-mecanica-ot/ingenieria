"""Imagen de cada modelo con la escena 3D que devuelve IDEA StatiCa (presentations): barras celestes, placas azules, cordones y bulones amarillos.
Uso: xvfb-run -a python imagenes.py <carpeta con *.json.xz (claves e, mb)> <carpeta de salida>; laminas de a seis por grupo."""
import glob, json, lzma, os, sys
import numpy as np, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from collections import Counter

I, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); L = {}; F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
for f in sorted(glob.glob(I + '/*.json.xz')):
    g, n = os.path.basename(f)[:-8].split('__'); d = json.loads(lzma.open(f).read()); e = d['e']; x = np.reshape(e['vertices'], (-1, 3)); k = Counter()
    p = pv.Plotter(off_screen=True, window_size=(1100, 900)); p.set_background('white'); p.enable_parallel_projection(); et = []
    for q in e['groups']:
        t = q['selected']['type']['kind']; k[t] += 1
        if not q.get('faces'): continue
        c = np.reshape(q['faces'], (-1, 3)); m = pv.PolyData(x, np.c_[np.full(len(c), 3), c].ravel()).clean(); p.add_mesh(m, color=[v / 255 for v in q['color'][:3]], opacity=1, ambient=.35, diffuse=.7)
        b = m.extract_feature_edges(25); 
        if b.n_points and t != 'weld': p.add_mesh(b, color='#26324a', line_width=1.6)
        if t == 'member': et.append((next((v['value'] for v in q.get('text') or []), ''), np.array(m.points)))
    ce = (x.min(0) + x.max(0)) / 2
    for s, pt in et:
        r = pt[np.argsort(-np.linalg.norm(pt - ce, axis=1))[:max(4, len(pt) // 12)]].mean(0)
        if s: p.add_point_labels([r], [s], font_size=17, text_color='black', shape_color='white', shape_opacity=.75, show_points=False, always_visible=True)
    p.camera_position = [tuple(ce + np.array([1.0, -1.5, .9])), tuple(ce), (0, 0, 1)]; p.reset_camera(); p.camera.zoom(1.0); im = Image.fromarray(p.screenshot(None, return_img=True)); p.close()
    a = Image.new('RGB', (1100, 1000), 'white'); a.paste(im, (0, 100)); w = ImageDraw.Draw(a); w.text((20, 12), n, fill='#1f3d2b', font=F(34)); w.text((20, 58), f"{k['member']} barras, {k['plate']} placas, {k['boltGrid']} grupos de bulones", fill='#444', font=F(22)); w.rectangle((0, 0, 1099, 999), outline='#999')
    a.save(f'{O}/{g} - {n}.png'); L.setdefault(g, []).append(a); print(g, n, dict(k))
for g, v in L.items():
    for i in range(0, len(v), 6):
        s = Image.new('RGB', (2200, 3000), 'white')
        for j, a in enumerate(v[i:i + 6]): s.paste(a, (j % 2 * 1100, j // 2 * 1000))
        s.crop((0, 0, 2200, 1000 * -(-len(v[i:i + 6]) // 2))).save(f'{O}/lamina-{g.lower()}-{i // 6 + 1}.png')
