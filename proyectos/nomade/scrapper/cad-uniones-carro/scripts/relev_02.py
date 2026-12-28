import glob,os,sys,time
import json,collections,win32gui,win32process,win32con
RAIZ=r'C:\ingenieria\carro-uniones-20261228\V_Actual'
P=sw.GetProcessID(); print('mi PID',P)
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
INV={}
for p in sorted(glob.glob(RAIZ+r'\10.04*\**\*.SLDPRT',recursive=True)):
    if 'Exportados' in p or 'Perfiles' in p: continue
    try: INV[p[len(RAIZ)+1:]]=dump(p)
    except Exception as x: INV[p[len(RAIZ)+1:]]={'error':repr(x)}; sw.CloseAllDocuments(True)
json.dump(INV,open(r'C:\ingenieria\carro-uniones-20261228\_control\inv.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(INV),'piezas; errores',{k:v['error'] for k,v in INV.items() if 'error' in v}); print('ventanas',vis())
