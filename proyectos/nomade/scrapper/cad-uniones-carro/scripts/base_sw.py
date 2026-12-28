"""Herramientas comunes de la sesión de SolidWorks propia (se ejecuta dentro de repl.py)."""
import collections, glob, importlib, json, math, os, sys, time
import win32con, win32gui, win32process
sys.path[:0] = [r'C:\ingenieria-carro\proyectos\nomade\scrapper\cad-uniones-carro\scripts', r'C:\ingenieria-carro\proyectos\nomade\scrapper\cad-recorrido-motor-step\scripts']
import croquis_ctx
importlib.reload(croquis_ctx)
from croquis_ctx import *
RAIZ = r'C:\ingenieria\carro-uniones-20261228\V_Actual'
P = sw.GetProcessID()
def _w(f):
    def g(h,_):
        if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1]==P: f(h)
        return True
    win32gui.EnumWindows(g,None)
def vis(): r=[]; _w(lambda h:r.append(win32gui.GetWindowText(h))); return r
def ocultar(): sw.UserControl=False; sw.Visible=False; _w(lambda h:win32gui.ShowWindow(h,win32con.SW_HIDE))
ocultar()
def dump(p):
    d,e,w=sw.OpenDoc6(p,1,3,'',0,0); 
    if d is None: return {'error':e}
    m=como('IModelDoc2',d); r={'cfg':list(m.GetConfigurationNames()),'ops':[],'croquis':[]}
    vistos=set()
    def croquis(f):
        if f.Name in vistos: return
        vistos.add(f.Name); s=como('ISketch',f.GetSpecificFeature2())
        rel=collections.Counter()
        for x in (como('ISketchRelationManager',s.RelationManager).GetRelations(0) or ()): rel[como('ISketchRelation',x).GetRelationType()]+=1
        cot=[]; dd=f.GetFirstDisplayDimension()
        while dd:
            dd=como('IDisplayDimension',dd); q=como('IDimension',dd.GetDimension2(0)); cot.append((q.Name,round(q.SystemValue*1000,2))); dd=f.GetNextDisplayDimension(dd)
        seg=[]
        for x in (s.GetSketchSegments() or ()):
            x=como('ISketchSegment',x); t=x.GetType()
            if t==0: l=como('ISketchLine',x); ps=[l.GetStartPoint2(),l.GetEndPoint2()]
            elif t==1: l=como('ISketchArc',x); ps=[l.GetStartPoint2(),l.GetEndPoint2(),l.GetCenterPoint2()]
            else: ps=[]
            seg.append((t,x.ConstructionGeometry,[(round(como('ISketchPoint',q).X*1000,2),round(como('ISketchPoint',q).Y*1000,2)) for q in ps]))
        r['croquis'].append({'n':f.Name,'estado':s.GetConstrainedStatus(),'rel':dict(rel),'cotas':cot,'seg':seg})
    f=m.FirstFeature()
    while f:
        f=como('IFeature',f); t=f.GetTypeName2()
        if t=='ProfileFeature': croquis(f)
        elif t in('Extrusion','ICE','Cut','Boss','HoleWzd','Fillet','Chamfer','SheetMetal','SMBaseFlange','EdgeFlange','MirrorPattern','LPattern','RefPlane'): r['ops'].append((f.Name,t,f.IsSuppressed2(1,None)[0] if f.IsSuppressed2(1,None) else None))
        g=f.GetFirstSubFeature()
        while g:
            g=como('IFeature',g)
            if g.GetTypeName2()=='ProfileFeature': croquis(g)
            g=g.GetNextSubFeature()
        f=f.GetNextFeature()
    em=como('IEquationMgr',m.GetEquationMgr()); r['ec']=[em.Equation(i) for i in range(em.GetCount())]
    sw.CloseAllDocuments(True); return r
def oper(doc,nombre):
    f=doc.FirstFeature()
    while f:
        f=como('IFeature',f)
        if f.Name==nombre: return f
        f=f.GetNextFeature()
def planos(doc):
    r=[];f=doc.FirstFeature()
    while f:
        f=como('IFeature',f)
        if f.GetTypeName2()=='RefPlane': r.append(f)
        f=f.GetNextFeature()
    return r[:3]
def mxs(doc):
    A=cp.croquis_activo(doc).ModelToSketchTransform.ArrayData
    return lambda x,y,z:tuple((x*A[i]+y*A[3+i]+z*A[6+i])*A[12]+A[9+i]*1000 for i in range(3))
def salud(p):
    f=p.FirstFeature()
    while f:
        f=como('IFeature',f); e=f.GetErrorCode2()
        if (e[0] if isinstance(e,tuple) else e): print('  ERROR',f.Name,e)
        f=f.GetNextFeature()
def ptos(p,n='Contorno'):
    s=como('ISketch',oper(p,n).GetSpecificFeature2()); return [(round(q.X*1000,2),round(q.Y*1000,2)) for q in map(lambda q:como('ISketchPoint',q),s.GetSketchPoints2())]
def cota(doc,n,v=None):
    q=como('IDimension',doc.Parameter(n)); o=q.SystemValue
    if v is not None: q.SystemValue=v/1000; m.ForceRebuild3(False)
    return round(o*1000,3)
def vol(p): return round(como('IMassProperty',p.Extension.CreateMassProperty()).Volume*1e9,1)
def abrir(P):
    global m,a,cs
    sw.CloseAllDocuments(True); d,e,w=sw.OpenDoc6(P,2,1,'',0,0); ocultar(); m=como('IModelDoc2',d); a=como('IAssemblyDoc',m); cs=[como('IComponent2',c) for c in a.GetComponents(True)]
    a.ResolveAllLightWeightComponents(False); print('abierto',e,w,'todas locales',all(c.GetPathName().startswith(RAIZ) for c in cs),m.GetConfigurationNames())
def editar(comp,croq):
    """Abre el croquis de la pieza dentro del ensamble y lo vacía."""
    m.ClearSelection2(True); print('sel comp',comp.Select4(False,None,False)); print('editar',a.EditPart2(True,False,0))
    pm=como('IModelDoc2',comp.GetModelDoc2()); f=como('IFeature',comp.FeatureByName(croq)); print('sel croquis',f.Select2(False,0)); m.EditSketch()
    sk=cp.croquis_activo(m); n=0; m.ClearSelection2(True)
    for q in sk.GetSketchSegments() or (): n+=como('ISketchSegment',q).Select4(True,None)
    for q in sk.GetSketchPoints2() or (): n+=como('ISketchPoint',q).Select4(True,None)
    m.Extension.DeleteSelection2(0)
    print('borrados',n,'quedan',len(sk.GetSketchSegments() or ()),'puntos',len(sk.GetSketchPoints2() or ()))
    return pm
def sub(doc,nombre):
    f=doc.FirstFeature()
    while f:
        f=como('IFeature',f); g=f.GetFirstSubFeature()
        while g:
            g=como('IFeature',g)
            if g.Name==nombre: return g
            g=g.GetNextSubFeature()
        f=f.GetNextFeature()
def oper2(doc,n): return oper(doc,n) or sub(doc,n)
def ptosM(n): return [como('ISketchPoint',q) for q in como('ISketch',oper(m,n).GetSpecificFeature2()).GetSketchPoints2()]
def posicion(comp,croq,destinos):
    """Quita las cotas al origen de un croquis de posiciones y apoya cada punto en su punto del maestro."""
    pm=como('IModelDoc2',comp.GetModelDoc2()); m.ClearSelection2(True); comp.Select4(False,None,False); a.EditPart2(True,False,0)
    g=sub(pm,croq); m.ClearSelection2(True)
    dd=g.GetFirstDisplayDimension(); N=[]
    while dd: dd=como('IDisplayDimension',dd); N.append(como('IDimension',dd.GetDimension2(0)).FullName); dd=g.GetNextDisplayDimension(dd)
    g2=como('IFeature',comp.FeatureByName(croq)) if comp.FeatureByName(croq) else g; print('sel',g2.Select2(False,0)); m.EditSketch(); sk=cp.croquis_activo(m); print(croq,'activo',sk is not None,N)
    rm=como('ISketchRelationManager',sk.RelationManager)
    P=[como('ISketchPoint',q) for q in sk.GetSketchPoints2()]; print('puntos',[(round(q.X*1000,2),round(q.Y*1000,2),q.Type) for q in P]); return pm,sk,rm,P,N
def atar_puntos(r,refs):
    pm,sk,rm,P,N=r; k=Croquis(m)
    print('borra',[rm.DeleteRelation(como('ISketchRelation',q)) for q in rm.GetRelations(0) if como('ISketchRelation',q).GetRelationType()==1], 'estado',k.estado())
    for q in (como('ISketchPoint',x) for x in sk.GetSketchPoints2()):
        xy=(round(q.X*1000,1),round(q.Y*1000,1)); k.rel('sgCOINCIDENT',q,refs[xy])
    print('estado',k.estado()); m.SketchManager.AddToDB=False; m.SketchManager.InsertSketch(True); a.EditAssembly()
