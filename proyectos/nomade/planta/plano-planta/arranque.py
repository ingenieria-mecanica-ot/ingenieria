"""Arranque de una sesión limpia para la planta: rutas y funciones de control. Se ejecuta con exec dentro de la cola."""
import os, re, collections, sys, shutil, hashlib, time, csv, json, glob, importlib, pythoncom
from win32com.client import VARIANT
sys.path.insert(0, r'C:\ingenieria-carro\proyectos\nomade\scrapper\bulones-toolbox\ucp')
for f in ('ini_ag', 'comun', 'contexto', 'libre'):
    exec(open('C:/ingenieria/agarres-redler-20261230/guiones/' + f + '.py', encoding='utf-8').read(), globals())
sys.path.insert(0, r'C:\ingenieria\planta-20261230\guiones')
import armador, plano_datos, plano_planta, plano_color
GG = 'G:\\Unidades compartidas\\Ingeniería\\Proyectos\\10-Frac-sand Silo\\'
PA = 'C:\\ingenieria\\planta-20261230\\'
BR = 'C:\\ingenieria\\respaldo-G-20261231-antes-planta\\'
AB = '10.05-Antecámaras\\Vactual\\'
PGM = '10.00-Planta de Acopio\\10.00 - Planta de Acopio.SLDASM'
PL = PA + 'salida\\' + PGM
PP = PA + 'plano-pieza\\10.00.03 - Plano de planta.SLDPRT'
S1 = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
hij = lambda Q: [como('IComponent2', z) for z in como('IAssemblyDoc', Q).GetComponents(True)]
pos = lambda Q: {y.Name2: tuple(y.Transform2.ArrayData[:12]) for y in hij(Q)}
dps = lambda p: list((sw.GetDocumentDependencies2(p, False, False, False) or ())[1::2])


def subs(f):
    g, o = f.GetFirstSubFeature(), []
    while g:
        g = como('IFeature', g)
        o.append(g)
        g = g.GetNextSubFeature()
    return o


def cap(q, n):
    q.ClearSelection2(True); q.ShowNamedView2('', 5); q.ViewZoomtofit2(); q.ViewDisplayShaded(); q.GraphicsRedraw2()
    return q.SaveBMP(PA + n + '.bmp', 2400, 1350)


def lados_del_plano(sk):
    """{sistema: {lado: segmento}} del croquis que manda, por geometría (sirve en la pieza y en la planta)."""
    C = {'carpa': (-20033.0, -15727.5, 20033.0, 15727.5)} | {k: v for k, v in plano_datos.CAJA.items() if k not in plano_datos.AUX}
    L = []
    for g in sk.GetSketchSegments():
        g = como('ISketchSegment', g)
        if g.GetType() == 0:
            a, b = (como('ISketchPoint', p) for p in (como('ISketchLine', g).GetStartPoint2(), como('ISketchLine', g).GetEndPoint2()))
            L.append((g, ((a.X * 1000, a.Y * 1000), (b.X * 1000, b.Y * 1000))))
    R = {}
    for n, (x0, z0, x1, z1) in C.items():
        T = dict(abajo=((x0, -z1), (x1, -z1)), arriba=((x0, -z0), (x1, -z0)), izq=((x0, -z1), (x0, -z0)), der=((x1, -z1), (x1, -z0)))
        R[n] = {l: next(g for g, p in L if min(max(abs(u - v) for s, w in zip(p, o) for u, v in zip(s, w)) for o in (q, q[::-1])) < 0.5) for l, q in T.items()}
    return R
