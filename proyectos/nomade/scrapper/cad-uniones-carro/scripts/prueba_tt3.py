P=RAIZ+r'\10.04.02\10.04.02.01 - Cajón\10.04.02.01 - Cajón.SLDASM'
def abrir(P):
    global m,a,cs
    sw.CloseAllDocuments(True); d,e,w=sw.OpenDoc6(P,2,1,'',0,0); ocultar(); m=como('IModelDoc2',d); a=como('IAssemblyDoc',m); cs=[como('IComponent2',c) for c in a.GetComponents(True)]
    a.ResolveAllLightWeightComponents(False); print('abierto',e,w,'todas locales',all(c.GetPathName().startswith(RAIZ) for c in cs),m.GetConfigurationNames())
abrir(P)
for c in cs:
    if c.Name2.split(' - ')[-1][:4] in('TT3-','TT13','TT14','TT1-','TT11'): print(c.Name2.split(' - ')[-1],[round(x,3) for x in c.Transform2.ArrayData[:9]],[round(x*1000,4) for x in c.Transform2.ArrayData[9:12]],c.GetSuppression2(),c.GetConstrainedStatus())
f=oper(m,'Croquis maestro'); A=como('ISketch',f.GetSpecificFeature2()).ModelToSketchTransform.ArrayData; print('maestro',[round(x,4) for x in A[:12]])
print([ (round(q.X*1000,4),round(q.Y*1000,4)) for q in map(lambda q:como('ISketchPoint',q),como('ISketch',f.GetSpecificFeature2()).GetSketchPoints2())])
dd=f.GetFirstDisplayDimension()
while dd: dd=como('IDisplayDimension',dd); q=como('IDimension',dd.GetDimension2(0)); print((q.Name,round(q.SystemValue*1000,4)),end=' '); dd=f.GetNextDisplayDimension(dd)
f=m.FirstFeature(); print()
while f:
    f=como('IFeature',f); print(f.Name,f.GetTypeName2(),end='; '); f=f.GetNextFeature()
print('NO locales',[(c.Name2,c.GetPathName()) for c in cs if not c.GetPathName().upper().startswith(RAIZ.upper())][:6], RAIZ)
f=oper(m,'Contorno'); 
m.ClearSelection2(True); planos(m)[2].Select2(False,0); m.SketchManager.InsertSketch(True); k=Croquis(m); T=mxs(m); s=lambda y,z:T(0,y,z)[:2]
c0=1.5875; q=[s(-82,c0-81),s(-82,c0+81),s(138,c0+81),s(138,c0-81)]
L=k.contorno([k.linea(q[i],q[(i+1)%4]) for i in range(4)])     # tapa inferior, alma, tapa superior, alma
for i in(0,2): k.rel('sgHORIZONTAL2D',L[i])
for i in(1,3): k.rel('sgVERTICAL2D',L[i])
ej=k.linea(s(-82,c0),s(138,c0),True); k.rel('sgATMIDDLE',k.ini(ej),L[0]); k.rel('sgATMIDDLE',k.fin(ej),L[2])
O=[p for p in map(lambda p:como('ISketchPoint',p),como('ISketch',oper(m,'Croquis maestro').GetSpecificFeature2()).GetSketchPoints2()) if abs(p.X)+abs(p.Y)<1e-9][0]
print('estado',k.estado())
k.cota('AnchoInterior',162,(0,-110),L[0]); k.cota('CentroCajon',c0,(5,-95),O,k.ini(ej),metodo=H); k.cota('CaraTapaInferior',82,(-110,-40),O,L[0],metodo=V); k.cota('CaraTapaSuperior',138,(-120,60),O,L[2],metodo=V)
print('estado',k.estado()); m.SketchManager.AddToDB=False; UM=cp.cerrar_croquis(m,'Maestro seccion cajon'); print(UM.Name)
M=[como('ISketchSegment',q) for q in como('ISketch',UM.GetSpecificFeature2()).GetSketchSegments()]
R=[q for q in M if not q.ConstructionGeometry]; mid=lambda q:((k.ini(q).X+k.fin(q).X)*500,(k.ini(q).Y+k.fin(q).Y)*500)
inf,sup=min(R,key=lambda q:mid(q)[1]),max(R,key=lambda q:mid(q)[1]); izq,der=min(R,key=lambda q:mid(q)[0]),max(R,key=lambda q:mid(q)[0])
c=[c for c in cs if c.Name2.endswith('TT3-1')][0]; pm=como('IModelDoc2',c.GetModelDoc2()); print('viejo',vol(pm)); vv=vol(pm)
em=como('IEquationMgr',pm.GetEquationMgr()); print('ec',em.LinkToFile,[em.Equation(i) for i in range(em.GetCount())])
if not em.LinkToFile:
    for i in reversed(range(em.GetCount())):
        if '"D2@Contorno"' in em.Equation(i): print('borro ec',em.Equation(i),em.Delete(i))
pm=editar(c,'Contorno'); k=Croquis(m)
v=[(-71,-110),(71,-110),(81,-100),(81,100),(71,110),(-71,110),(-81,100),(-81,-100)]
L=k.contorno([k.linea(v[i],v[(i+1)%8]) for i in range(8)])
for l,x in((L[0],inf),(L[2],der),(L[4],sup),(L[6],izq)): k.rel('sgCOLINEAR',l,x)
print('caras atadas',k.estado())
for i,t in((3,'sgPERPENDICULAR'),(5,'sgPARALLEL'),(7,'sgPERPENDICULAR')): k.rel(t,L[i],L[1]); k.rel('sgSAMELENGTH',L[i],L[1])
k.cota('PasoCordonH',10,(76,-118),k.ini(L[1]),k.fin(L[1]),metodo=H); k.cota('PasoCordonV',10,(90,-105),k.ini(L[1]),k.fin(L[1]),metodo=V); print('estado',k.estado())
m.SketchManager.AddToDB=False; m.SketchManager.InsertSketch(True); a.EditAssembly(); print('reconstruye',m.ForceRebuild3(False)); salud(pm); salud(m)
print(ptos(pm),'vol',vv,vol(pm),'refs',pm.Extension.ListExternalFileReferencesCount())
p0,v0=ptos(pm),vol(pm)
for n,v,o in(('AnchoInterior',170,162),('CaraTapaSuperior',131.65,138)): seguir(pm,n+'@Maestro seccion cajon',v); cota(m,n+'@Maestro seccion cajon',o)
print('vuelve igual',ptos(pm)==p0,abs(vol(pm)-v0)<.2); print('sueltos',[c.Name2[-6:] for c in cs if c.GetConstrainedStatus()!=3 and 'TT3' in c.Name2])
print('guardar',pm.Save3(1,0,0),m.Save3(1,0,0))
P=RAIZ+r'\10.04.05\10.04.05.01 - Enganche inferior\10.04.05.01 - Enganche inferior.SLDASM'; abrir(P)
for c in cs: print(c.Name2.split(' - ')[-1],[round(x*1000,3) for x in c.Transform2.ArrayData[9:12]],c.GetSuppression2())
pp=como('IModelDoc2',[c for c in cs if c.Name2.endswith('EN2-1')][0].GetModelDoc2()); em=como('IEquationMgr',pp.GetEquationMgr()); print(em.LinkToFile,[em.Equation(i) for i in range(em.GetCount())]); print('vol EN2',vol(pp),pp.GetConfigurationNames())
for n in('Posiciones Bulones','Posiciones Pivote'): print(n,ptos(pp,n))
