"""Redler como mecanismo con topes, sin configuraciones de posición (corre dentro de repl.py, con m y a en el carro abierto).

Topes = giro de los enganches con el actuador en su largo mínimo y máximo entre ojos, con las posiciones medidas en el modelo:
Pistones: cilindro Moro 70008, 520 a 723 mm. Tensores: el Green Pin G-6313 1"x6" de arriba, 447 a 554 mm, llega antes que el 1"x12" de abajo.
"""
import numpy as np, pythoncom, win32com.client as w32

ENG_ = '10.04.05 - Enganches Redler-1'
TOPES = {'Pistones': ('Redler - límite de giro (cilindro 520 a 723)', 25.5402, 35.6241),
         'Tensores': ('Redler - límite de giro (tensor alto 447 a 554)', 26.9388, 31.6748)}
POSICION = ('Recorrido', 'Recorrido mínimo', 'Recorrido actual', 'Recorrido máximo')
BS = lambda l: w32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, list(l))


def rel(n):
    g0 = next(f for f in iter_(m) if f.GetTypeName2() == 'MateGroup')
    g = g0.GetFirstSubFeature()
    while g:
        g = como('IFeature', g)
        if g.Name == n:
            return g
        g = g.GetNextSubFeature()


def giro():
    c = next(c for c in map(lambda c: como('IComponent2', c), a.GetComponents(True)) if c.Name2 == ENG_)
    r = np.array(como('IMathTransform', c.Transform2).ArrayData[:9]).reshape(3, 3)
    return float(-np.degrees(np.arctan2(r[1][2], r[1][1])))


def crear_tope(nombre, lo, hi):
    tit, sm = m.GetTitle().rsplit('.SLDASM', 1)[0], como('ISelectionMgr', m.SelectionManager)

    def plano(n, comp=None):
        m.ClearSelection2(True)
        assert m.Extension.SelectByID2(n + (f'@{comp}@{tit}' if comp else ''), 'PLANE', 0, 0, 0, False, 0, None, 0), n
        return sm.GetSelectedObject6(1, -1)
    c = next(c for c in map(lambda c: como('IComponent2', c), a.GetComponents(True)) if c.Name2 == ENG_)
    pl = [f.Name for f in iter_(como('IModelDoc2', c.GetModelDoc2())) if f.GetTypeName2() == 'RefPlane'][0]
    x, y, ref = plano(pl, ENG_), plano('Front Plane'), plano('Right Plane')
    md = como('IAngleMateFeatureData', a.CreateMateData(6))
    md.EntitiesToMate = w32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [x, y])
    md.IsAdvancedMate, md.MateAlignment, md.Angle = True, 0, np.radians(30.0)
    md.MaximumAngle, md.MinimumAngle = np.radians(hi), np.radians(lo)
    md.ReferenceEntity = ref
    m.ClearSelection2(True)
    f = a.CreateMate(md)
    assert f is not None, como('IMateFeatureData', md).ErrorStatus
    f = como('IFeature', f)
    f.Name = nombre
    return f


def comp1(n):
    return next(c for c in map(lambda c: como('IComponent2', c), a.GetComponents(True)) if c.Name2.endswith(n))


def largo(x, y):
    o = [np.array(como('IMathTransform', comp1(n).Transform2).ArrayData[9:12]) * 1000 for n in (x, y)]
    return round(float(np.linalg.norm(o[0] - o[1])), 2)


def tirar(grados, paso):
    """Arrastra los enganches del redler alrededor del bulón (y 800, z 750), de a `paso` grados, y devuelve el giro tras cada tirón."""
    mu, r = como('IMathUtility', sw.GetMathUtility()), []
    d = como('IDragOperator', a.GetDragOperator())
    d.AddComponent(comp1(ENG_), False)
    d.CollisionDetectionEnabled, d.DynamicClearanceEnabled, d.TransformType, d.DragMode, d.UseAbsoluteTransform = False, False, 1, 0, False
    d.BeginDrag()
    t = np.radians(paso) * np.sign(grados)
    c_, s_ = np.cos(t), np.sin(t)
    R_ = np.array([[1, 0, 0], [0, c_, s_], [0, -s_, c_]])   # convención fila: p' = p R + T
    p = np.array([0, .8, .75])
    T_ = p - p @ R_
    x = mu.CreateTransform(w32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*R_.ravel().tolist(), *T_.tolist(), 1., 0., 0., 0.]))
    for _ in range(int(abs(grados) / paso)):
        d.Drag(x)
        r.append(round(giro(), 4))
    d.EndDrag()
    return r


def choques():
    import collections
    dm, o = como('IInterferenceDetectionMgr', a.InterferenceDetectionManager), collections.Counter()
    dm.TreatCoincidenceAsInterference = False
    for i in dm.GetInterferences() or ():
        i = como('IInterference', i)
        o[(tuple(sorted(como('IComponent2', c).Name2 for c in i.Components)), round(i.Volume * 1e9))] += 1
    dm.Done()
    return o
