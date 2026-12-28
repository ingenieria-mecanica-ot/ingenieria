"""Vistas HOY / PROPUESTA del cabezal. Uso: python3 vistas.py <brep> <salida>"""
import vtk, numpy as np, cadquery as cq
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from cabezal_3d import sh, col, der, OUT, MOTOR
VERDE, NUEVO, GRIS, ACERO, AZUL, NARJ = (.04,.41,.21), (.85,.35,.19), (.62,.64,.66), (.78,.8,.82), (.16,.24,.36), (.93,.65,.2)
hoy = {}
for k in ('TT9', 'TT10', 'TT2-', 'TT4', 'BR1-UT2', 'TT12', 'TT8', 'TT15', 'DRS-200', 'LENTAX', 'TE2', 'TE1', 'TT5', 'TT6', 'TT7'): hoy[k] = der(k)
corte = cq.Workplane('XY').box(738, 700, 1400, centered=False).translate((700, -300, 300)).val()
for k in ('TT1-', 'TT11', 'TT13', 'TT14'): hoy[k] = [s.intersect(corte) for s in col(k)]
hoy['Barra'], hoy['HEB 120'] = sh['Barra'], sh['HEB 120']
def color(k):
    if 'goma' in k: return (.2, .22, .24)
    if k == 'Brida del reductor': return AZUL
    if k in ('Barra', 'HEB 120'): return GRIS
    if k in ('Motorreductor', 'LENTAX', 'Reductor KL2', 'Motor 90 L'): return AZUL
    if k in ('Alma interior', 'Alma exterior', 'Fondo', 'Diafragma') or k.startswith('TT') or k.startswith('TE') or k.startswith('BR'): return VERDE
    if k == 'DRS-200': return ACERO
    return {'Rueda': ACERO, 'Eje': NARJ, 'Rodamiento 22213 interior': NARJ, 'Rodamiento 22213 exterior': NARJ, 'Separador interior': ACERO, 'Pernos': NARJ, 'Brida de la diagonal': VERDE}.get(k, NUEVO)
def malla(v, f):
    p, q, c = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray(); q.SetData(numpy_to_vtk(v.astype(float), 1)); c.SetCells(len(f), numpy_to_vtkIdTypeArray(np.c_[np.full(len(f), 3), f].astype(np.int64).ravel(), 1)); p.SetPoints(q); p.SetPolys(c); return p
def actores(d, plano=None):
    for k, v in d.items():
        for s in v:
            if s.isNull() if hasattr(s, 'isNull') else False: continue
            pd = s if isinstance(s, vtk.vtkPolyData) else s.toVtkPolyData(.05 if k not in ('LENTAX', 'Motorreductor') else 2., .1 if k not in ('LENTAX', 'Motorreductor') else .3, True)
            if plano:
                c = vtk.vtkClipClosedSurface() if False else vtk.vtkClipPolyData(); c.SetInputData(pd); c.SetClipFunction(plano); c.Update(); pd = c.GetOutput()
            m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*color(k)); a.GetProperty().SetAmbient(.25); a.GetProperty().SetDiffuse(.75)
            bf = vtk.vtkProperty(); bf.SetColor(*[min(1, c*1.25+.08) for c in color(k)]); bf.SetAmbient(.8); bf.SetDiffuse(.2); a.SetBackfaceProperty(bf); yield a
def foto(d, n, pos, foco, esc, plano=None, excl=()):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for a in actores({k: v for k, v in d.items() if k not in excl}, plano): ren.AddActor(a)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(1400, 1100); w.SetMultiSamples(8); w.AddRenderer(ren)
    c = ren.GetActiveCamera(); c.SetFocalPoint(*foco); c.SetPosition(*[f + p for f, p in zip(foco, pos)]); c.SetViewUp(0, 1, 0); c.ParallelProjectionOn(); c.SetParallelScale(esc); ren.ResetCameraClippingRange()
    w.Render(); g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.Update(); o = vtk.vtkPNGWriter(); o.SetFileName(str(OUT / n)); o.SetInputConnection(g.GetOutputPort()); o.Write()
prop = {k: v for k, v in sh.items()}; _ = prop.pop('Brida del reductor'); prop['Motorreductor'] = [malla(MOTOR['v'], MOTOR['f'])]
abajo = {k: v if not (k in ('Rueda', 'Eje', 'Chaveta de la rueda', 'Seeger', 'Separador interior', 'Tapa interior', 'Tapa exterior') or k.startswith(('Caja ', 'Rodamiento', 'Reten'))) else [q.translate((0, -260, 0)) for q in v] for k, v in sh.items() if k not in ('Barra', 'HEB 120', 'Brida del reductor', 'Pernos', 'Chaveta del reductor', 'Placa porta-bujes', 'Casquillos', 'Bujes de goma', 'Garra', 'Suplemento antivuelco') and 'ulones M12' not in k and 'antivuelco' not in k and 'M16' not in k and 'Suplementos' not in k and 'uerta' not in k and k != 'Barrevias'}
iso = (900, 600, 1500); p = vtk.vtkPlane(); p.SetOrigin(1250, 0, 0); p.SetNormal(-1, 0, 0)
for d, n in ((hoy, 'hoy'), (prop, 'P')):
    foto(d, n + '.png', iso, (1130, 0, 930), 480); foto(d, n + '_corte.png', (2000, 0, 0), (1250, 30, 1130), 400, p)
foto(abajo, 'entra.png', (900, 350, 1500), (1130, -100, 760), 330)
foto({k: v for k, v in sh.items() if 'M16 de la punta' not in k}, 'agarre.png', (900, 500, 1500), (1200, 0, 880), 330)
