"""Lámina de los dos casos FORVIS. Uso: python3 -B lamina_forvis.py <carpeta con forvis.pkl>"""
import sys, pickle, numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk
from PIL import Image, ImageDraw, ImageFont
C = sys.argv[1]; D = pickle.load(open(C + '/forvis.pkl', 'rb'))
def poly(V, F):
    p = vtk.vtkPolyData(); q = vtk.vtkPoints(); q.SetData(numpy_to_vtk(np.asarray(V), deep=1)); p.SetPoints(q); c = vtk.vtkCellArray()
    for f in F: c.InsertNextCell(3, [int(x) for x in f])
    p.SetPolys(c); return p
AZ, VE, GR = (.16, .42, .68), (.16, .55, .34), (.72, .74, .77)
def col(k): return next((c for p, c in (('Rueda', (.75, .22, .17)), ('Cabezal', AZ), ('Motor', AZ), ('Viga FORVIS', AZ), ('Viga nuestra', VE), ('Placa', (.85, .35, .19)), ('Bulon', (.2, .2, .2)), ('Columna', (.88, .89, .9)), ('Diagonal', (.88, .89, .9)), ('Brida', (.88, .89, .9))) if k.startswith(p)), GR)
def foto(n, d, u, c, esc, W, H, sin=()):
    R = vtk.vtkRenderer(); R.SetBackground(1, 1, 1)
    for k, m in D[n].items():
        if k.startswith(sin or ('#',)): continue
        N = vtk.vtkPolyDataNormals(); N.SetInputData(poly(*m)); N.SplittingOn(); N.SetFeatureAngle(35); M = vtk.vtkPolyDataMapper(); M.SetInputConnection(N.GetOutputPort()); M.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(M); a.GetProperty().SetColor(*col(k)); a.GetProperty().SetAmbient(.3); a.GetProperty().SetDiffuse(.7); R.AddActor(a)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(W, H); w.AddRenderer(R); k = R.GetActiveCamera(); k.SetFocalPoint(c); k.SetPosition(*[c[i] + 5000 * d[i] for i in range(3)]); k.SetViewUp(u); k.ParallelProjectionOn(); k.SetParallelScale(esc); R.ResetCameraClippingRange(); w.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); q = vtk.vtkPNGWriter(); q.SetFileName(C + '/_t.png'); q.SetInputConnection(g.GetOutputPort()); g.Update(); q.Write(); return Image.open(C + '/_t.png').convert('RGB').copy()
F = lambda s, b=0: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
W, H, E = 3000, 640, 330.; px = H / 2 / E; XC, YC = 0., 60.
o = Image.new('RGB', (3100, 3080), 'white'); d = ImageDraw.Draw(o)
d.text((50, 26), 'Testera del carro con partes de FORVIS', font=F(60, 1), fill='#0a6836')
d.text((50, 108), 'Azul: FORVIS.  Verde: viga nuestra.  Naranja: placas de unión nuestras.  Gris claro: patas del carro.  Medidas en mm.', font=F(36), fill='#333')
d.text((50, 158), 'Esquema: las medidas del cabezal Ø200 están ESTIMADAS entre las del Ø160 y el Ø250 de FORVIS. No apto para fabricar.', font=F(36, 1), fill='#b5301a')
def cota(x1, x2, y, t, y0):
    a, b = X(x1), X(x2); v = y0 + Y(y)
    d.line((a, v, b, v), fill='#111', width=3)
    for q in (a, b): d.line((q, v - 14, q, v + 14), fill='#111', width=3)
    l = d.textlength(t, font=F(34, 1)); m = (a + b) / 2; d.rectangle((m - l / 2 - 8, v - 22, m + l / 2 + 8, v + 22), fill='white'); d.text((m - l / 2, v - 21), t, font=F(34, 1), fill='#111')
X = lambda x: 50 + W / 2 + (x - XC) * px
Y = lambda y: H / 2 - (y - YC) * px
def alto(x, a, b, t, y0, izq=0):
    q = X(x); u, v = y0 + Y(a), y0 + Y(b); d.line((q, u, q, v), fill='#111', width=3)
    for w in (u, v): d.line((q - 14, w, q + 14, w), fill='#111', width=3)
    l = d.textlength(t, font=F(34, 1)); d.rectangle((q + 18, (u + v) / 2 - 22, q + 26 + l, (u + v) / 2 + 22), fill='white'); d.text((q + 22, (u + v) / 2 - 21), t, font=F(34, 1), fill='#111')
for i, (n, t, s) in enumerate(((1, 'Caso 1: testera MH-2520 entera', 'El carro sube unos 54 mm, o se acortan 8 patas. La brida de la diagonal entra 133 mm.'), (2, 'Caso 2: cabezal FORVIS y viga nuestra', 'El carro queda a la altura de hoy. La brida de la diagonal también entra 133 mm.'))):
    y = 240 + i * 1410; d.text((50, y), t, font=F(48, 1), fill='#111'); d.text((50, y + 62), s, font=F(38), fill='#111'); y0 = y + 120
    o.paste(foto(n, (0, 0, -1), (0, 1, 0), (XC, YC, 750), E, W, H, ('Motor',)).transpose(Image.FLIP_LEFT_RIGHT), (50, y0))
    cota(-1250, 1250, -225, '2500 entre ruedas', y0); top = 227 if n == 1 else 172.9; alto(0, -100, top, f'{100 + top:.0f} del riel al apoyo del carro', y0)
    o.paste(foto(n, (.55, .5, .85), (0, 1, 0), (0, 40, 900), 600, 1950, 640), (575, y0 + 645))
o.save(C + '/testera-forvis-dos-casos.png'); o.save(C + '/testera-forvis-dos-casos.pdf', resolution=200)
