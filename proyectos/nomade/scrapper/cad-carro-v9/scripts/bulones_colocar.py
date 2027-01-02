"""Coloca bulones y anillos: semilla en el primer agujero y patrón según los agujeros. Corre después de arranque.py y toolbox_bulones.py."""
def pon(doc,ruta,pos,nombre,cfg,R,G=None):
    y=insertar(doc,ruta,pos,G or {},nombre,cfg,R); y.ReferencedConfiguration=cfg; return y
t=time.time()
def agujeros(comp,op_):
    """Centros de los agujeros de una operación, en coordenadas del ensamble, en el orden del croquis (mm)."""
    mo=como('IModelDoc2',comp.GetModelDoc2()); f=como('IFeature',como('IPartDoc',mo).FeatureByName(op_)); wd=como('IWizardHoleFeatureData2',f.GetDefinition()); assert wd.AccessSelections(mo,None)
    P=[como('ISketchPoint',p) for p in wd.GetSketchPoints()]; sk=como('ISketch',como('IFeature',P[0].GetSketch()).GetSpecificFeature2()) if not hasattr(P[0].GetSketch(),'ModelToSketchTransform') else como('ISketch',P[0].GetSketch())
    M=como('IMathTransform',sk.ModelToSketchTransform).ArrayData; R_=np.array(M[:9]).reshape(3,3); T_=np.array(M[9:12]); Q=[(np.array((p.X,p.Y,p.Z))-T_)@R_.T for p in P]; wd.ReleaseSelectionAccess()
    A=como('IMathTransform',comp.Transform2).ArrayData; Ra=np.array(A[:9]).reshape(3,3); Ta=np.array(A[9:12]); return [np.round((q@Ra+Ta)*1000,3) for q in Q]
t=time.time()
def patron(doc,semillas,comp,op_,nombre):
    """Patrón de componentes que sigue a una operación del Asistente para taladro (marcas: componentes 1, operación 2)."""
    sw.ActivateDoc3(doc.GetTitle(),False,2,0); f=como('IFeature',comp.FeatureByName(op_)); assert f is not None,op_
    pats=lambda: [x for x in cp.operaciones(doc) if x.GetTypeName2()=='DerivedHolePattern']; antes={x.Name for x in pats()}; n0=len(comps(doc)); doc.ClearSelection2(True); sm=como('ISelectionMgr',doc.SelectionManager)
    for y in semillas: sd=como('ISelectData',sm.CreateSelectData()); sd.Mark=1; assert y.Select4(True,sd,False)
    f.Select2(True,2); assert como('IAssemblyDoc',doc).InsertDerivedPattern(),nombre
    n=[x for x in pats() if x.Name not in antes]; assert len(n)==1; n[0].Name=nombre; return len(comps(doc))-n0
def bulones(doc,comp,op_,pila,R,nombre):
    sw.ActivateDoc3(doc.GetTitle(),False,2,0); H=agujeros(comp,op_); ax=np.array(R[:3],dtype=float); S=[]; n0=len(comps(doc))
    for ruta,cfg,c,n in pila:
        R2=(*R[3:6],*R[6:9],*R[:3]) if 'ISO 4032' in ruta else R      # la tuerca tiene su eje en Z
        p=[float(round(x,4)) for x in H[0]*(1-np.abs(ax))+ax*c]; S.append(pon(doc,ruta,p,f'{nombre} {n}',cfg,R2))
    if len(H)>1: patron(doc,S,comp,op_,f'{nombre} según agujeros')
    doc.ForceRebuild3(False); assert len(comps(doc))-n0==len(H)*len(pila)
    O=[np.array(como('IMathTransform',y.Transform2).ArrayData[9:12])*1000 for y in comps(doc) if re.search('ISO (4017|4032|7089)',y.Name2)]
    for h in H:
        for *_,c,n in pila: q_=h*(1-np.abs(ax))+ax*c; assert min(np.linalg.norm(o-q_) for o in O)<.01,(n,q_)
    print('  ',nombre,len(H)*len(pila),'componentes, uno por agujero')
B8=lambda M,L:(HB+rf'\ISO 4017 - {M}.SLDPRT',f'ISO 4017 - {M} x {L}'); A8=lambda M:(WA+rf'\ISO 7089 - {M}.SLDPRT',f'ISO 7089 - {M}')
t=time.time(); ZM=(0,0,-1, 0,1,0, 1,0,0); ZP=(0,0,1, 0,1,0, -1,0,0); XM=(-1,0,0, 0,1,0, 0,0,-1)
def fin(doc,nota=''):
    for c in doc.GetConfigurationNames(): doc.ShowConfiguration2(c); doc.ForceRebuild3(False); print('  ',nota,c,errores(doc),sum(1 for y in comps(doc) if y.GetSuppression2() and re.search('ISO |DIN ',y.Name2)),{k:round(v,1) for k,v in choques2(doc).items() if v>.5})
RA=doc_de(r'.* - Rueda y Accionamiento\.SLDASM'); sw.ActivateDoc3(RA.GetTitle(),False,2,0); ocultar(); RA.ShowConfiguration2('Motriz')
AL=[y for y in comps(RA) if '- AL1' in y.Name2]; print([(y.Name2,cj(y)) for y in AL]); ai=min(AL,key=lambda y:cj(y)[2]); ae=max(AL,key=lambda y:cj(y)[2])
t=time.time(); RA.ShowConfiguration2('Motriz'); print(RA.Save3(1,0,0)[0])
AV=doc_de(r'.* - Antivuelco\.SLDASM'); sw.ActivateDoc3(AV.GetTitle(),False,2,0); ocultar(); g_=next(y for y in comps(AV) if '- TT30' in y.Name2); print('TT30',cj(g_))
bulones(AV,g_,'Paso de los M16',[(*B8('M16',45),-116.3,'bulón'),(*A8('M16'),-103.3,'arandela')],ZM,'M16'); fin(AV,'garra'); print(AV.Save3(1,0,0)[0])
CJ=doc_de(r'.* - Cajón\.SLDASM'); sw.ActivateDoc3(CJ.GetTitle(),False,2,0); T18=[y for y in comps(CJ) if '- TT18' in y.Name2]; print([(y.Name2,cj(y)) for y in T18])
for y in T18:
    der=cj(y)[0]>0; bulones(CJ,y,'Paso de bulones M8',[(*B8('M8',45),-1465.95,'bulón'),(*A8('M8'),-1459.05,'arandela')],XM if der else RECTO,'M8 '+('derecha' if der else 'izquierda'))
print(round(time.time()-t,1)); fin(CJ,'cajón'); CJ.ShowConfiguration2('Motriz'); print(CJ.Save3(1,0,0)[0],round(time.time()-t,1))

t=time.time(); SM=doc_de(r'.* - Soporte Motor\.SLDASM'); sw.ActivateDoc3(SM.GetTitle(),False,2,0); ocultar()
for c in SM.GetConfigurationNames(): SM.ShowConfiguration2(c); print(c,[(y.Name2[14:],cj(y)) for y in comps(SM) if y.GetSuppression2() and re.search('TT3[34]',y.Name2)])
for c in SM.GetConfigurationNames():
    SM.ShowConfiguration2(c); a33,a34=[next(y for y in comps(SM) if y.GetSuppression2() and f'- {k}' in y.Name2) for k in ('TT33','TT34')]
    bulones(SM,a33,'Paso de los M16',[(*B8('M16',45),-116.3,'bulón'),(*A8('M16'),-103.3,'arandela')],ZM,f'M16 pared {c}')
    bulones(SM,a34,'Paso de los M16 de las patas',[(*B8('M16',60),142.,'bulón'),(*A8('M16'),195.7,'arandela'),(HN+r'\ISO 4032 - M16.SLDPRT','ISO 4032 - M16',210.5,'tuerca')],AB,f'M16 patas {c}')
    print(c,len(comps(SM)),round(time.time()-t,1))

t=time.time(); sw.ActivateDoc3(SM.GetTitle(),False,2,0)
def lado(c):
    """componentes semilla y patrones de una mano, por el nombre de sus relaciones"""
    sem=set()
    for x in mates_f(SM):
        if re.match(rf'M16 (pared|patas) {c} ',x.Name):
            mt=como('IMate2',x.GetSpecificFeature2())
            for i in range(mt.GetMateEntityCount()): n=como('IComponent2',como('IMateEntity2',mt.MateEntity(i)).ReferenceComponent).Name2; 'ISO' in n and sem.add(n)
    return sem,[x for x in cp.operaciones(SM) if x.GetTypeName2()=='DerivedHolePattern' and x.Name.endswith(f'{c} según agujeros')]
LD={c:lado(c) for c in ('Derecha','Izquierda')}; print({c:(sorted(a),[x.Name for x in b]) for c,(a,b) in LD.items()})
for c in ('Derecha','Izquierda'):
    SM.ShowConfiguration2(c)
    for c2,(sem,pat) in LD.items():
        on=c2==c
        for y in comps(SM):
            if y.Name2 in sem: y.SetSuppression2(2 if on else 0)
        for x in pat: x.SetSuppression2(1 if on else 0,1,None)
fin(SM,'soporte'); 
for c in ('Izquierda','Derecha'): SM.ShowConfiguration2(c); print(c,[(y.ReferencedConfiguration,cj(y)) for y in comps(SM) if y.GetSuppression2() and re.search('ISO',y.Name2)][:5])
print(SM.Save3(1,0,0)[0],round(time.time()-t,1))

