"""Contorno nuevo dentro de una pieza que ya existe, centros de agujeros nuevos, bulones y configuraciones."""
def recontornar(doc,comp,M,id_):
    """Cambia el contorno de la pieza por el del maestro, en contexto. Conserva las líneas auxiliares y los agujeros que se apoyan en ellas."""
    asm=como('IAssemblyDoc',doc); p=como('IModelDoc2',comp.GetModelDoc2()); sw.ActivateDoc3(doc.GetTitle(),False,2,0)
    doc.ClearSelection2(True); comp.Select4(False,None,False); asm.EditPart2(True,False,0); doc.ClearSelection2(True)
    como('IFeature',comp.FeatureByName('Contorno')).Select2(False,0); doc.EditSketch(); sk=cp.croquis_activo(doc)
    V=[s for s in map(lambda x:como('ISketchSegment',x),sk.GetSketchSegments()) if not s.ConstructionGeometry]; doc.ClearSelection2(True); [s.Select4(True,None) for s in V]; doc.EditDelete()
    queda=len(sk.GetSketchSegments() or ()); doc.ClearSelection2(True); [s.Select4(True,None) for s in segs(doc,M,id_)]; assert doc.SketchManager.SketchUseEdge3(False,False)
    st=sk.GetConstrainedStatus(); doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True); asm.EditAssembly(); print('contorno',comp.Name2,'borrados',len(V),'auxiliares',queda,'estado',st); return p
def centros(doc,comp,M,ids,plano,nombre):
    """Croquis de la pieza con los círculos del maestro, auxiliares, para apoyar los agujeros nuevos."""
    asm=como('IAssemblyDoc',doc); p=como('IModelDoc2',comp.GetModelDoc2()); antes=set(croquis_de(p)); sw.ActivateDoc3(doc.GetTitle(),False,2,0)
    doc.ClearSelection2(True); comp.Select4(False,None,False); asm.EditPart2(True,False,0); doc.ClearSelection2(True)
    como('IFeature',comp.FeatureByName(planos(p)[plano].Name)).Select2(False,0); doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True)
    for i in ids: [s.Select4(True,None) for s in segs(doc,M,i)]
    assert doc.SketchManager.SketchUseEdge3(False,False); sk=cp.croquis_activo(doc)
    for s in sk.GetSketchSegments(): como('ISketchSegment',s).ConstructionGeometry=True
    st=sk.GetConstrainedStatus(); doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True); asm.EditAssembly(); n,=[x for x in croquis_de(p) if x not in antes]; croquis_de(p)[n].Name=nombre; assert st==3,st; return p
def plano_medio(p):
    """Plano de la pieza paralelo a la chapa: 0 frente, 1 planta, 2 lateral."""
    b=caja(p); e=[b[i+3]-b[i] for i in range(3)]; return {2:0,1:1,0:2}[e.index(min(e))]
def pila(doc,comp,op_,G,lado,donde,xs,nombre,cfg):
    """Bulón, dos arandelas y tuerca en el primer agujero, con relaciones a los planos del conjunto, y patrón que sigue a los agujeros. donde: {(z,y) redondeado: (expr z, expr y)}."""
    s=1 if lado=='derecho' else -1; H=agujeros(comp,op_); h=H[0]; ez,ey=min(donde.items(),key=lambda k:math.dist(k[0],(h[2],h[1])))[1]; S=[]; n0=len(comps(doc))
    assert math.dist((ev(ez,G),ev(ey,G)),(h[2],h[1]))<.01,(h,ez,ey)
    RB=RECTO if s>0 else GIRADO; RT=(0,0,-1,0,1,0,1,0,0) if s>0 else (0,0,1,0,1,0,-1,0,0)
    for ruta,cf,ex,n,R in ((fB,cfg,xs['bulon'],'bulón',RB),(fA,'ISO 7416 - M20',xs['ar1'],'arandela bajo cabeza',RB),(fA,'ISO 7416 - M20',xs['ar2'],'arandela bajo tuerca',RB),(fT,'ISO 7414  -M20',xs['tuerca'],'tuerca',RT)):
        S.append(pon(doc,ruta,(ex if s>0 else f'-1 * ( {ex} )',ey,ez),f'{nombre} {lado} {n}',cf,R,G))
    n=patron(doc,S,comp,op_,f'{nombre} {lado} según agujeros'); doc.ForceRebuild3(False); nu=comps(doc)[n0:] if False else [y for y in comps(doc)]
    print('  ',nombre,lado,'semillas',len(S),'patrón',n,errores(doc)); return S
def reparte(doc,cfs,es_izq,fs=()):
    """Cada componente y cada operación activa solo en la configuración de su lado."""
    for cf,izq in cfs:
        doc.ShowConfiguration2(cf)
        for y in comps(doc):
            k=es_izq(y)
            if k is None: continue
            y.SetSuppression2(2 if k==izq else 0)
        for f in cp.operaciones(doc):
            k=None if f.GetTypeName2()!='DerivedHolePattern' else 'izquierdo' in f.Name
            if k is not None: f.SetSuppression2(1 if k==izq else 0,1,None)
        doc.ForceRebuild3(False)
VA8=lambda a: w32.VARIANT(cp.pythoncom.VT_ARRAY|cp.pythoncom.VT_R8,[float(v) for v in a])
def seegers(doc,cfs,dist):
    """Dos anillos DIN 471 40 x 1.75 por perno, contra la pared de afuera de la ranura (mismo código que en EP2). cfs: ((configuración, final del nombre del perno, lado), ...); dist: mm del centro del perno a esa pared."""
    global A5,mu,nA,pythoncom
    pythoncom=cp.pythoncom; A5=doc; mu=como('IMathUtility',sw.GetMathUtility()); nA=next(p for p in glob.glob(r'C:\SOLIDWORKS Data\browser\DIN\**\DIN 471 - 40 x 1.75.SLDPRT',recursive=True))
    src=open(r'C:\ingenieria\puente-clip-20261229\repl4\c152.py.hecho',encoding='utf-8').read()
    v="(('Derecho cilindro','EP2-1','derecho'),('Izquierdo cilindro','EP2-2','izquierdo'))"; assert v in src
    exec(compile(src.replace(v,repr(tuple(cfs))).replace('.03735',repr(dist/1000)).replace('37.35',repr(dist)),'c152','exec'),globals())
def ranura(p,luz,largo):
    """Ranura DIN 471 de 40 (Ø37.5 x 1.85) en las dos puntas de un perno Ø40 centrado, con la luz entre caras de adentro ligada a «LuzRanuras»."""
    global E2,fE,dS,w32_
    E2=p; a=luz/2; b=a+1.85; R=r'C:\ingenieria\puente-clip-20261229\repl4\c14%d.py.hecho'
    s7=open(R%7,encoding='utf-8').read().splitlines(); s8=open(R%8,encoding='utf-8').read().splitlines()
    t7='\n'.join(['v0=vol(E2); SM=E2.SketchManager; pythoncom=cp.pythoncom']+[l for l in s7[2:] if not l.startswith('SM.InsertSketch')]+['SM.InsertSketch(True)']).replace('(18.75,35.5),(18.75,37.35),(21,37.35),(21,35.5)',f'(18.75,{a}),(18.75,{b}),(21,{b}),(21,{a})').replace('S(0,42)',f'S(0,{largo/2})').replace("'Largo eje',42",f"'Largo eje',{largo/2}").replace("'Media luz ranuras',35.5",f"'Media luz ranuras',{a}")
    t8='\n'.join(s8[:9]).replace('"LuzRanuras"= 71mm',f'"LuzRanuras"= {luz}mm'); return t7,t8
