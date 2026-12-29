import importlib,croquis_ctx; importlib.reload(croquis_ctx); from croquis_ctx import *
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
AS=a; ASM=m
m.ClearSelection2(True); planos(m)[2].Select2(False,0); m.SketchManager.InsertSketch(True)
k=Croquis(m); T=mxs(m); s=lambda y,z:T(0,y,z)[:2]
print('ejes croquis', T(0,1,0),T(0,0,1))
Y,Z=-146.44,100.0
Y=-146.4375; print('pto N1', [ (round(como('ISketchPoint',q).X*1000,4),round(como('ISketchPoint',q).Y*1000,4)) for q in como('ISketch',oper(m,'Croquis maestro').GetSpecificFeature2()).GetSketchPoints2()])
Zc=100.05
C,A1,A2,B1,B2=s(Y,Zc),s(Y,Zc+20),s(Y,Zc+120),s(Y-20,Zc),s(Y-100,Zc)
r1=k.linea(C,A1,True); w1=k.linea(A1,A2); r2=k.linea(C,B1,True); w2=k.linea(B1,B2)
for u,v in((k.fin(r1),k.ini(w1)),(k.fin(r2),k.ini(w2)),(k.ini(r1),k.ini(r2))): k.rel('sgMERGEPOINTS',u,v)
k.rel('sgHORIZONTAL2D',r1); k.rel('sgHORIZONTAL2D',w1); k.rel('sgVERTICAL2D',r2); k.rel('sgVERTICAL2D',w2); k.rel('sgSAMELENGTH',r1,r2)
N1=[q for q in map(lambda q:como('ISketchPoint',q),como('ISketch',oper(m,'Croquis maestro').GetSpecificFeature2()).GetSketchPoints2()) if q.X<-.1][0]
k.rel('sgHORIZONTALPOINTS2D',k.ini(r1),N1); print('antes de cotas',k.estado())
O=[q for q in map(lambda q:como('ISketchPoint',q),como('ISketch',oper(m,'Croquis maestro').GetSpecificFeature2()).GetSketchPoints2()) if abs(q.X)+abs(q.Y)<1e-9][0]
k.cota('CaraTT12',Zc,(-50,-60),O,k.ini(r1),metodo=H); k.cota('Rincon',20,(-110,-135),r1); k.cota('CordonTT8',100,(-170,-130),w1); k.cota('CordonTT12',80,(-85,-200),w2)
print('estado',k.estado()); m.SketchManager.AddToDB=False; UM=cp.cerrar_croquis(m,'Maestro union TT15'); print(UM.Name,UM.GetTypeName2())
for g in cp.croquis_activo(m) and [] or como('ISketch',UM.GetSpecificFeature2()).GetSketchRelationManager().GetSketchRelations(0) if False else []: pass
importlib.reload(croquis_ctx); from croquis_ctx import *
def editar(comp,croq):
    """Abre el croquis de la pieza dentro del ensamble y lo vacía."""
    m.ClearSelection2(True); print('sel comp',comp.Select4(False,None,False)); print('editar',a.EditPart2(True,False,0))
    pm=como('IModelDoc2',comp.GetModelDoc2()); f=como('IFeature',comp.FeatureByName(croq)); print('sel croquis',f.Select2(False,0)); m.EditSketch()
    sk=cp.croquis_activo(m); n=0; m.ClearSelection2(True)
    for q in sk.GetSketchSegments() or (): n+=como('ISketchSegment',q).Select4(True,None)
    m.Extension.DeleteSelection2(0)
    print('borrados',n,'quedan',len(sk.GetSketchSegments() or ()),'puntos',len(sk.GetSketchPoints2() or ()))
    return pm
TT15=[c for c in cs if c.Name2.endswith('TT15-1')][0]
pm=editar(TT15,'Contorno'); A=cp.croquis_activo(m).ModelToSketchTransform.ArrayData; print([round(x,4) for x in A[:13]])
M=[como('ISketchSegment',q) for q in como('ISketch',UM.GetSpecificFeature2()).GetSketchSegments()]
W=[q for q in M if not q.ConstructionGeometry]; W8=[q for q in W if abs(k.ini(q).Y-k.fin(q).Y)<1e-6][0]; W12=[q for q in W if q is not W8][0]
k=Croquis(m); V6=[(20,0),(0,-20),(0,-100),(15,-100),(120,-15),(120,0)]
L=k.contorno([k.linea(V6[i],V6[(i+1)%6]) for i in range(6)])   # 0 rincón, 1 cordón TT12, 2 salida, 3 borde libre, 4 salida, 5 cordón TT8
print('sin atar',k.estado())
def une(p,q): k.rel('sgCOINCIDENT',p,q)
une(k.fin(L[5]),k.ini(W8)); une(k.ini(L[5]),k.fin(W8)); une(k.ini(L[1]),k.ini(W12)); une(k.fin(L[1]),k.fin(W12))
k.rel('sgPERPENDICULAR',L[2],L[1]); k.rel('sgPERPENDICULAR',L[4],L[5]); k.rel('sgSAMELENGTH',L[2],L[4])
print('atado, falta la salida:',k.estado()); k.cota('Salida',15,(7,-108),L[2]); print('estado',k.estado())
print([ (round(q.X*1000,3),round(q.Y*1000,3)) for q in map(lambda q:como('ISketchPoint',q),cp.croquis_activo(m).GetSketchPoints2())])
m.SketchManager.AddToDB=False; m.SketchManager.InsertSketch(True); a.EditAssembly(); print('reconstruye',m.ForceRebuild3(False))
def salud(p):
    f=p.FirstFeature()
    while f:
        f=como('IFeature',f); e=f.GetErrorCode2()
        if (e[0] if isinstance(e,tuple) else e): print('  ERROR',f.Name,e)
        f=f.GetNextFeature()
salud(pm); salud(m); pm.ForceRebuild3(False)
ne=pm.Extension.ListExternalFileReferencesCount(); print('refs ext',ne); print(dump.__code__.co_varnames[:3])
import subprocess,hashlib
def ptos(p,n='Contorno'):
    s=como('ISketch',oper(p,n).GetSpecificFeature2()); return [(round(q.X*1000,2),round(q.Y*1000,2)) for q in map(lambda q:como('ISketchPoint',q),s.GetSketchPoints2())]
def cota(doc,n,v=None):
    q=como('IDimension',doc.Parameter(n)); o=q.SystemValue
    if v is not None: q.SystemValue=v/1000; m.ForceRebuild3(False)
    return round(o*1000,3)
def vol(p): return round(como('IMassProperty',p.Extension.CreateMassProperty()).Volume*1e9,1)
def seguir(pm,n,v):
    print('---',n,'de',cota(m,n,v),'a',v); print('  puntos',ptos(pm),'vol',vol(pm)); salud(pm); salud(m)
v0=vol(pm); p0=ptos(pm); print('hoy',p0,v0)
seguir(pm,'CordonTT8@Maestro union TT15',130); cota(m,'CordonTT8@Maestro union TT15',100)
seguir(pm,'CordonTT12@Maestro union TT15',100); cota(m,'CordonTT12@Maestro union TT15',80)
seguir(pm,'Rincon@Maestro union TT15',25); cota(m,'Rincon@Maestro union TT15',20)
print('vuelve igual',ptos(pm)==p0,vol(pm)==v0)
print([ (c.Name2[-7:],[round(v*1000,4) for v in c.Transform2.ArrayData[9:12]],c.GetConstrainedStatus()) for c in cs])
print('guardar pieza',pm.Save3(1,0,0)); print('guardar asm',m.Save3(1,0,0))
i=INV[r'10.04.02\10.04.02.03 - Soporte Motor\10.04.02.03 - TT15.SLDPRT']; print('ops antes',[o[0] for o in i['ops']])
