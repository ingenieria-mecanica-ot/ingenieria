"""Lámina KL2 y F2T3 reales en el cabezal, misma escala. Uso: python3 lamina_motores.py <carpeta con reales.pkl>"""
import sys, pickle, vtk
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from vtk.util.numpy_support import numpy_to_vtk
def poly(V, F):
    p = vtk.vtkPolyData(); q = vtk.vtkPoints(); q.SetData(numpy_to_vtk(np.asarray(V), deep=1)); p.SetPoints(q); c = vtk.vtkCellArray()
    for f in F: c.InsertNextCell(3, [int(x) for x in f])
    p.SetPolys(c); return p
C = sys.argv[1]; D = pickle.load(open(C + '/reales.pkl', 'rb'))
COL = (('Rueda', (.75, .22, .17)), ('Eje', (.56, .64, .71)), ('Garra', (.85, .55, .2)), ('Planchuela', (.85, .35, .19)), ('Oreja', (.85, .35, .19)), ('Bulones', (.4, .4, .4)), ('Tapa', (.35, .62, .8)), ('Caja', (.35, .62, .8)), ('Puerta', (.35, .62, .8)), ('Barra', (.45, .45, .48)), ('HEB', (.6, .6, .62)))
def foto(n, d, u, c, esc, W=1500, H=1150):
    R = vtk.vtkRenderer(); R.SetBackground(1, 1, 1)
    P = [(k, m) for k, m in D['fijo'].items() if not (n == 'F2T3' and 'lanchuela' in k)] + [('motor', D[n])]
    for k, m in P:
        N = vtk.vtkPolyDataNormals(); N.SetInputData(poly(*m)); N.SplittingOn(); N.SetFeatureAngle(35); M = vtk.vtkPolyDataMapper(); M.SetInputConnection(N.GetOutputPort()); M.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(M); a.GetProperty().SetColor(*((.16, .5, .32) if k == 'motor' else next((v for p, v in COL if k.startswith(p)), (.8, .82, .85)))); a.GetProperty().SetAmbient(.25); R.AddActor(a)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(W, H); w.AddRenderer(R); k = R.GetActiveCamera(); k.SetFocalPoint(c); k.SetPosition(*[c[i] + 2000 * d[i] for i in range(3)]); k.SetViewUp(u); k.ParallelProjectionOn(); k.SetParallelScale(esc); R.ResetCameraClippingRange(); w.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); q = vtk.vtkPNGWriter(); q.SetFileName(C + '/_t.png'); q.SetInputConnection(g.GetOutputPort()); g.Update(); q.Write(); return Image.open(C + '/_t.png').convert('RGB').copy()
F = lambda s, b=0: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
o = Image.new('RGB', (3100, 2560), 'white'); d = ImageDraw.Draw(o)
d.text((50, 30), 'Los dos motorreductores Lentax reales, montados en el cabezal', font=F(58, 1), fill='#0a6836')
d.text((50, 108), 'Modelos 3D de Lentax. Arriba en perspectiva; abajo visto desde arriba. Misma escala. Concepto: no apto para fabricar.', font=F(36), fill='#333')
for i, (n, t, s) in enumerate((('KL2', 'KL2: motor paralelo al cajón (recomendado)', 'Sobresale 268 mm de la pared, con o sin freno.'), ('F2T3', 'F2T3: motor hacia afuera', 'Sobresale 580 mm, y unos 640 mm con freno.'))):
    x = 50 + i * 1525; d.text((x, 180), t, font=F(44, 1), fill='#111'); d.text((x, 238), s, font=F(38), fill='#111')
    o.paste(foto(n, (.62, .5, .62), (0, 1, 0), (1060, 0, 960), 470), (x, 300)); o.paste(foto(n, (0, 1, .0001), (0, 0, -1), (1060, 0, 1030), 440, 1500, 1080), (x, 1460))
o.save(C + '/motores-reales.png'); o.save(C + '/motores-reales.pdf', resolution=200)
