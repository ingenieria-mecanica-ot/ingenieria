"""Arranque de la sesión: funciones y rutas. Se corre primero, siempre que se levanta SolidWorks."""
import os,re,sys,time,math,glob,pickle,shutil,hashlib,collections,csv,itertools,inspect
S_=r'C:\ingenieria-carro\proyectos\nomade\scrapper'
LIB=S_+r'\cad-carro-v9\scripts\lib_v9.py'
W_=r'C:\ingenieria\carro-v9-20261229'; LO=W_+r'\V_Actual'; CO=LO+r'\Comerciales'; VA=LO; CR=LO+r'\10.04 - Carro Redler.SLDASM'
CRG=r'G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.04-Carro Redler'; GA,V8=CRG+r'\V_Actual',CRG+r'\V8'
for f_ in (S_+r'\cad-uniones-carro\scripts\base_sw.py',LIB,*(os.path.join(os.path.dirname(LIB),n) for n in ('garra_soporte.py','rueda.py','grabar.py'))): exec(compile(open(f_,encoding='utf-8').read().replace(r"RAIZ = r'C:\ingenieria\carro-uniones-20261228\V_Actual'",'RAIZ = VA'),f_,'exec'),globals())
RL=lambda pat: next(os.path.join(r,x) for r,_,xs in os.walk(LO) for x in xs if re.fullmatch(pat,x))
RU={x:os.path.join(r,x) for r,_,xs in os.walk(LO) for x in xs}
D5=os.path.dirname(RL(r'.* - EN2\.SLDPRT')); fAR=D5+r'\10.04.05.01 - EN15.SLDPRT'; fDI=D5+r'\10.04.05.01 - EN16.SLDPRT'
def abre_K():
    global K,KC
    K=como('IModelDoc2',sw.OpenDoc6(CR,2,1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(K.GetTitle(),False,2,0); KC=[como('IComponent2',x) for x in como('IAssemblyDoc',K).GetComponents(False)]
def comps(doc): return [como('IComponent2',y) for y in (como('IAssemblyDoc',doc).GetComponents(True) or ())]
def doc_de(pat): return como('IModelDoc2',sw.OpenDoc6(RL(pat),2 if pat.endswith('SLDASM') else 1,1,'',0,0)[0])


def abrir(pat): p=como('IModelDoc2',sw.OpenDoc6(RL(pat),1,1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(p.GetTitle(),False,2,0); return p

def busca(pat): return [x for x in KC if re.search(pat,x.Name2) and x.GetSuppression2()]

def caja(p): b=[como('IBody2',b).GetBodyBox() for b in como('IPartDoc',p).GetBodies2(0,False)]; return [round(min(x[i] for x in b)*1000,3) for i in range(3)]+[round(max(x[i+3] for x in b)*1000,3) for i in range(3)]

def cambiar(pat,**V):
    f=RL(pat); p=como('IModelDoc2',sw.OpenDoc6(f,1,1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(p.GetTitle(),False,2,0); a=(vol(p),caja(p))
    for k,v in V.items(): poner(p,k,v)
    p.ForceRebuild3(False); b=(vol(p),caja(p)); mal=[]
    for c in p.GetConfigurationNames():
        if len(p.GetConfigurationNames())>1: p.ShowConfiguration2(c); p.ForceRebuild3(False)
        e=errores(p)
        if e: mal.append((c,e))
    print(os.path.basename(f),V,'vol',round(a[0]),'→',round(b[0]),'caja',a[1],'→',b[1],'errores',mal); assert not mal and p.Save3(1,0,0)[0]; return p

def choques(doc,tol=.5):
    """Interferencias con volumen, en mm³. Agrupa por par de piezas."""
    im=como('IInterferenceDetectionMgr',como('IAssemblyDoc',doc).InterferenceDetectionManager); im.TreatCoincidenceAsInterference=False; im.TreatSubAssembliesAsComponents=False; im.IncludeMultibodyPartInterferences=False; im.MakeInterferingPartsTransparent=False; im.CreateFastenersFolder=False; im.IgnoreHiddenBodies=False
    r=collections.Counter()
    for x in im.GetInterferences() or ():
        x=como('IInterference',x); v=x.Volume*1e9
        if v>tol: r[tuple(sorted(como('IComponent2',c).Name2.split('/')[-1] for c in x.Components))]+=round(v,1)
    im.Done(); return r

def choques2(doc,sub=False):
    m=como('IInterferenceDetectionMgr',como('IAssemblyDoc',doc).InterferenceDetectionManager); m.TreatCoincidenceAsInterference=False; m.TreatSubAssembliesAsComponents=sub; m.IncludeMultibodyPartInterferences=False; r={}
    for i in m.GetInterferences() or ():
        i=como('IInterference',i); k=tuple(sorted(como('IComponent2',c).Name2.split('/')[-1].replace('10.04.02.','') for c in i.Components))+(tuple(sorted({como('IComponent2',c).Name2.split('/')[0][11:] for c in i.Components})),); r[k]=round(r.get(k,0)+i.Volume*1e9,1)
    m.Done(); return r

def chK(tol=.5): return {k:v for k,v in choques2(K).items() if v>tol and not all('10.06' in x or 'SNL' in x or 'SKF 6' in x or 'DSL' in x or 'irclip' in x or 'Tuerca' in x for x in k[:2]) and not str(k[2])=="('ler-1',)"}

def cj(x): b_=x.GetBox(False,False); return [round(v*1000,2) for v in b_]

def disco(codigo,ruta,D,d,esp,**pr):
    p=como('IModelDoc2',sw.NewDocument(sw.GetUserPreferenceStringValue(8),0,0,0)); ocultar(); p.Extension.SetUserPreferenceInteger(cp.UNIDADES,0,cp.MMGS); como('IConfiguration',p.GetActiveConfiguration()).Name=codigo
    em=como('IEquationMgr',p.GetEquationMgr()); assert em.Add2(-1,f'"Espesor"= {esp}mm',True)>=0
    p.Extension.SaveAs3(ruta,0,1,None,None,0,0); assert os.path.exists(ruta),ruta
    p.ClearSelection2(True); planos(p)[0].Select2(False,0); p.SketchManager.InsertSketch(True)
    for nom,r in (('Diámetro',D/2),('Agujero',d/2)):
        if not r: continue
        p.ClearSelection2(True); a_=p.SketchManager.CreateCircle(0,0,0,MM(r),0,0); a_=como('ISketchArc',a_); 
        p.ClearSelection2(True); como('ISketchPoint',a_.GetCenterPoint2()).Select4(False,None); p.Extension.SelectByID2('Point1@Origin','EXTSKETCHPOINT',0,0,0,True,0,None,0); p.SketchAddConstraints('sgCOINCIDENT')
        p.ClearSelection2(True); como('ISketchSegment',a_).Select4(False,None); dd=p.AddDiameterDimension2(MM(r),MM(r),0); como('IDimension',como('IDisplayDimension',dd).GetDimension2(0)).Name=nom
    st=cp.croquis_activo(p).GetConstrainedStatus(); p.SketchManager.InsertSketch(True); assert st==3,(codigo,st); next(iter(croquis_de(p).values())).Name='Contorno'
    print(codigo,terminar(p,codigo,0,esp,()),vol(p),math.pi/4*(D*D-d*d)*esp); datos(p,codigo,codigo,**pr); assert p.Save3(1,0,0)[0]; return p

def docs(R): return [os.path.join(r,f) for r,_,x in os.walk(R) for f in x if f.lower().endswith(('.sldasm','.sldprt')) and not f.startswith('~$')]

def ecset(p,viejo,nuevo,op=2,cfg=None):
    em=como('IEquationMgr',p.GetEquationMgr()); i=next(i for i in range(em.GetCount()) if em.Equation(i).startswith(viejo)); 
    r=em.SetEquationAndConfigurationOption(i,nuevo,op,cfg) if cfg is None else em.SetEquationAndConfigurationOption(i,nuevo,op,cfg); em.EvaluateAll(); return r

def errores(d):
    r=[]; f=d.FirstFeature()
    while f:
        f=como('IFeature',f); e=f.GetErrorCode2(); e=e[0] if isinstance(e,tuple) else e
        if e: r.append((f.Name,e))
        g=f.GetFirstSubFeature()
        while g:
            g=como('IFeature',g); e=g.GetErrorCode2(); e=e[0] if isinstance(e,tuple) else e
            if e: r.append((f.Name+'/'+g.Name,e))
            g=g.GetNextSubFeature()
        f=f.GetNextFeature()
    return r

def foto():
    r={}
    for x in a.GetComponents(False):
        x=como('IComponent2',x)
        if x.GetSuppression2(): r[x.Name2]=(x.GetPathName()[len(VA):],x.ReferencedConfiguration,tuple(round(v,7) for v in como('IMathTransform',x.Transform2).ArrayData[:12]))
    return r

def poner(doc,n,v):
    e=como('IEquationMgr',doc.GetEquationMgr())
    i=next(i for i in range(e.GetCount()) if e.Equation(i).startswith(f'"{n}"')); e._oleobj_.Invoke(e._oleobj_.GetIDsOfNames('Equation'),0,4,0,i,f'"{n}"= {v}mm')

def props(d):
    r={}
    for cf in ['']+list(d.GetConfigurationNames())[:2]:
        pm=como('ICustomPropertyManager',como('IModelDocExtension',d.Extension).CustomPropertyManager(cf)); L=pm.GetNames() or ()
        r[cf]={n:pm.Get5(n,False)[1:3] for n in L}
    return r

def raiz(p):
    p=p.lower()
    for n,k in (('V_Actual',VA),('V8',V8),('G otra','g:\\'),('C uniones',r'c:\ingenieria'),('Toolbox','c:\\')):
        if p.startswith(k.lower()): return n
    return p

def refs(f):
    d=sw.GetDocumentDependencies2(f,False,False,False) or (); return {d[i+1] for i in range(0,len(d),2)}

def relas(doc,pat):
    for f in cp.operaciones(doc):
        if f.GetTypeName2()=='MateGroup':
            s_=f.GetFirstSubFeature()
            while s_ is not None:
                s_=como('IFeature',s_)
                try: m=como('IMate2',s_.GetSpecificFeature2()); n=[como('IComponent2',como('IMateEntity2',m.MateEntity(i)).ReferenceComponent).Name2 for i in range(m.GetMateEntityCount())]
                except Exception as e: n=[]
                if any(re.search(pat,y) for y in n): 
                    dd=s_.GetFirstDisplayDimension(); v=round(como('IDimension',como('IDisplayDimension',dd).GetDimension2(0)).SystemValue*1000,3) if dd is not None else ''
                    print('  ',s_.Name,m.Type,n,v)
                s_=s_.GetNextSubFeature()

def relocar(R,de,a):
    """Reescribe en los archivos de R las referencias que apuntan a la carpeta `de` para que apunten a `a`."""
    n=0; mal=[]
    for f in docs(R):
        for x in refs(f):
            if x.upper().startswith(de.upper()+'\\'):
                y=a+x[len(de):]
                if os.path.exists(y) and sw.ReplaceReferencedDocument(f,x,y): n+=1
                else: mal.append((f[len(R):],x[len(de):]))
    c=collections.Counter()
    for f in docs(R):
        for x in refs(f): c[next((k for k in (GA,V8,LO) if x.upper().startswith(k.upper()+'\\')),os.path.dirname(x))]+=1
    return n,mal,dict(c)

def verp(pat,cfg=''):
    q=como('IModelDoc2',sw.OpenDoc6(RL(pat),1,3,cfg,0,0)[0]); em=como('IEquationMgr',q.GetEquationMgr()); print('##',q.GetTitle(),[em.Equation(i) for i in range(em.GetCount())],caja(q))
    for f in cp.operaciones(q):
        if f.GetTypeName2() in('ProfileFeature','Extrusion','ICE','HoleWzd','Chamfer','Fillet','RefPlane'):
            dd=f.GetFirstDisplayDimension(); L=[]
            while dd is not None: dd=como('IDisplayDimension',dd); m=como('IDimension',dd.GetDimension2(0)); L.append((m.Name,round(m.SystemValue*1000,3))); dd=f.GetNextDisplayDimension(dd)
            print('  ',f.Name,f.GetTypeName2(),L[:14])
    return q

def cotas(f,pat):
    p=como('IModelDoc2',sw.OpenDoc6(f,1,3,'',0,0)[0]); em=como('IEquationMgr',p.GetEquationMgr()); E_=[em.Equation(i) for i in range(em.GetCount())]; print('##',os.path.basename(f),len(p.GetConfigurationNames()),'cfgs'); print([e for e in E_ if re.search(pat,e)][:14])
    N=sorted(p.GetConfigurationNames()); print(N); r={}
    for x in cp.operaciones(p):
        dd=x.GetFirstDisplayDimension()
        while dd is not None:
            dd=como('IDisplayDimension',dd); m=como('IDimension',dd.GetDimension2(0))
            if x.Name.startswith(('Croquis Ranura A','Croquis Enganche A')): r[m.FullName.split('@')[0]+'@'+x.Name]=[round(v*1000,2) for v in m.GetSystemValue3(2,None) or ()][:1]
            dd=x.GetNextDisplayDimension(dd)
    print(r); sw.CloseDoc(p.GetTitle())

def mates(d):
    r=[]; f=d.FirstFeature()
    while f:
        f=como('IFeature',f)
        if f.GetTypeName2()=='MateGroup':
            g=f.GetFirstSubFeature()
            while g:
                g=como('IFeature',g); q=g.GetSpecificFeature2()
                try:
                    M=como('IMate2',q); E=[]
                    for i in range(M.GetMateEntityCount()):
                        e=como('IMateEntity2',M.MateEntity(i)); E.append((e.ReferenceComponent.Name2 if e.ReferenceComponent else '·',e.ReferenceType2))
                    r.append((g.Name,M.Type,E))
                except Exception as x: r.append((g.Name,'?',str(x)[:40]))
                g=g.GetNextSubFeature()
        f=f.GetNextFeature()
    return r
def placa(codigo,ruta,a,b,esp,**pr):
    """Chapa rectangular a×b (x, y), centrada en el origen y a plano medio."""
    p=como('IModelDoc2',sw.NewDocument(sw.GetUserPreferenceStringValue(8),0,0,0)); ocultar(); p.Extension.SetUserPreferenceInteger(cp.UNIDADES,0,cp.MMGS); como('IConfiguration',p.GetActiveConfiguration()).Name=codigo
    assert como('IEquationMgr',p.GetEquationMgr()).Add2(-1,f'"Espesor"= {esp}mm',True)>=0
    p.Extension.SaveAs3(ruta,0,1,None,None,0,0); assert os.path.exists(ruta),ruta
    p.ClearSelection2(True); planos(p)[0].Select2(False,0); p.SketchManager.InsertSketch(True); p.ClearSelection2(True)
    S=[como('ISketchSegment',s) for s in p.SketchManager.CreateCenterRectangle(0,0,0,MM(a/2),MM(b/2),0)]; sk=cp.croquis_activo(p)
    d_=next(x for x in S if x.ConstructionGeometry); d_.Select4(False,None); p.Extension.SelectByID2('Point1@Origin','EXTSKETCHPOINT',0,0,0,True,0,None,0); p.SketchAddConstraints('sgATMIDDLE')
    for nom,h in (('Ancho',True),('Alto',False)):
        for s in S:
            if s.GetType()!=0 or s.ConstructionGeometry: continue
            l=como('ISketchLine',s); u,v=l.GetStartPoint2(),l.GetEndPoint2()
            if (abs(u.Y-v.Y)<1e-9)==h: break
        p.ClearSelection2(True); s.Select4(False,None); dd=p.AddDimension2(MM(a),MM(b),0); como('IDimension',como('IDisplayDimension',dd).GetDimension2(0)).Name=nom
    st=sk.GetConstrainedStatus(); p.SketchManager.InsertSketch(True); assert st==3,(codigo,st); next(iter(croquis_de(p).values())).Name='Contorno'
    terminar(p,codigo,0,esp,()); assert abs(vol(p)-a*b*esp)<1,(codigo,vol(p)); datos(p,codigo,codigo,**pr); assert p.Save3(1,0,0)[0]; return p


# --- agregadas ---
import traceback, numpy as np
mu=como('IMathUtility',sw.GetMathUtility())
PK=W_+r'\paquetes\cad-cambios-pistones\cilindro'
CX={k:CO+rf'\Rexroth\Rexroth CDT3-MP1-80-36-100 {k}.SLDPRT' for k in ('cuerpo','vastago')}
def cota(doc,cro,nom):
    f=croquis_de(doc)[cro]; dd=f.GetFirstDisplayDimension()
    while dd is not None:
        dd=como('IDisplayDimension',dd); m=como('IDimension',dd.GetDimension2(0))
        if m.Name==nom: return m
        dd=f.GetNextDisplayDimension(dd)

def fijar(doc,cro,**V):
    """Cotas de un croquis, dentro de su edición, y comprobadas."""
    sw.ActivateDoc3(doc.GetTitle(),False,2,0); ocultar(); f=croquis_de(doc)[cro]; doc.ClearSelection2(True); f.Select2(False,0); doc.EditSketch()
    for n,v in V.items(): cota(doc,cro,n.replace('_',' ')).SetSystemValue3(v/1000,2,None)
    doc.SketchManager.InsertSketch(True); doc.ForceRebuild3(False); print(cro,[(n,round(cota(doc,cro,n.replace('_',' ')).SystemValue*1000,3)) for n in V],errores(doc))

def mates_f(doc):
    f=como('IFeature',doc.FirstFeature()); L=[]
    while f is not None:
        if f.GetTypeName2()=='MateGroup':
            s=f.GetFirstSubFeature()
            while s is not None: s=como('IFeature',s); L.append(s); s=s.GetNextSubFeature()
        f=f.GetNextFeature(); f=como('IFeature',f) if f is not None else None
    return L

def rel(tipo,nombre,al=2,flip=False,d=0,sup=0,inf=0):
    n0={x.Name for x in mates_f(K)}; r=asm.AddMate5(tipo,al,flip,d,sup,inf,1,1,0,0,0,False,False,0,0); f,e=(r if isinstance(r,tuple) else (r,None)); assert f is not None,(nombre,e); n=[x for x in mates_f(K) if x.Name not in n0]; assert len(n)==1,(nombre,[x.Name for x in n]); n[0].Name=nombre; return n[0]

def pto(c,ap): assert K.Extension.SelectByID2(f'Point1@Origin@{c.Name2}@{K.GetTitle().split(".SLD")[0]}','EXTSKETCHPOINT',0,0,0,ap,1,None,0),c.Name2

def pl(c,i,ap): f=como('IFeature',c.FeatureByName(('Front Plane','Top Plane','Right Plane')[i])) ; assert f.Select2(ap,1)

def cara(c,d_):
    b_=c.GetBodies3(0,None); b_=b_[0] if isinstance(b_[0],(tuple,list)) else b_
    for b in b_:
        for f in como('IBody2',b).GetFaces():
            f=como('IFace2',f); s=como('ISurface',f.GetSurface())
            if s.IsCylinder() and abs(s.CylinderParams[6]*2000-d_)<.01: return f

def selcara(c,d_,ap):
    f=cara(c,d_); assert f is not None,(c.Name2,d_); assert como('IEntity',f).Select2(ap,1),'sel'

def info():
    n=sm_.GetSelectedObjectCount2(-1); L=[]
    for i in range(1,n+1): c=sm_.GetSelectedObjectsComponent4(i,-1); L.append((sm_.GetSelectedObjectType3(i,-1),como('IComponent2',c).Name2 if c is not None else None,sm_.GetSelectedObjectMark(i)))
    return L

def largo(): cu,va=CL['derecho'][:2]; p=lambda c: np.array(como('IMathTransform',c.Transform2).ArrayData[9:12]); return float(np.linalg.norm(p(cu)-p(va)))*1000

def ang(): r=como('IMathTransform',RC.Transform2).ArrayData[:9]; return math.degrees(math.atan2(-r[5],r[4]))

def fila(c): return [round(v,3) for v in como('IMathTransform',c.Transform2).ArrayData[:9]]

def pos(L_m): d.SetSystemValue3(L_m/1000,1,None); K.EditRebuild3(); return round(largo(),3),round(ang(),3),errores(K),[round(float(v),1) for v in CL['izquierdo'][1].GetBox(False,False)[:3]] if 0 else None

def ent(doc,pat):
    for x in mates_f(doc):
        if re.search(pat,x.Name):
            mt=como('IMate2',x.GetSpecificFeature2()); L=[]
            for i in range(mt.GetMateEntityCount()):
                e=como('IMateEntity2',mt.MateEntity(i)); r=e.Reference
                try: nm=como('IFeature',r).Name
                except Exception: nm='?'
                L.append((como('IComponent2',e.ReferenceComponent).Name2[-22:],e.ReferenceType2,nm,[round(v*1000,2) for v in e.EntityParams[:3]]))
            print(x.Name,L)

def props_cfg(q,de,a,**kv):
    pm=como('ICustomPropertyManager',q.Extension.CustomPropertyManager(a)); src=como('ICustomPropertyManager',q.Extension.CustomPropertyManager(de))
    for n in src.GetNames(): pm.Add3(n,30,src.Get(n).replace(f'@{de}@',f'@{a}@').replace(f'@@{de}@@' if 0 else '\0','\0'),1)
    for n,v in kv.items(): pm.Set2(n,v)

def agujero(pat,op,d_):
    q=abrir(pat); h=oper(q,op); d=como('IWizardHoleFeatureData2',h.GetDefinition()); assert d.AccessSelections(q,None); d.ThruHoleDiameter=d_/1000; d.HoleDiameter=d_/1000; assert h.ModifyDefinition(d,q,None); q.ForceRebuild3(False); print(pat,[(round(x,2),[round(v,2) for v in a_]) for x,a_,b in cilindros(q)],errores(q)); assert q.Save3(1,0,0)[0]; return q

def step(f): x=sw.LoadFile4(f,'r',None,0); x=x[0] if isinstance(x,tuple) else x; ocultar(); return como('IModelDoc2',x)

def pr(o,cs=('T50-16','T50-24','T50-30','T50-31')):
    L=[]
    for c in cs:
        try: o.ShowConfiguration2(c); L.append((c,*caja(o)[2::3]))
        except Exception as e: L.append((c,'ROTA'))
    return L

def carga_K():
    """Abre el carro y deja listos los nombres del mecanismo."""
    global asm,RC,CL,d,sm_
    abre_K(); asm=como('IAssemblyDoc',K); sm_=como('ISelectionMgr',K.SelectionManager); C=comps(K); RC=next(y for y in C if 'Enganches Redler' in y.Name2)
    g=lambda p: next(y for y in KC if re.search(p,y.Name2)); CL={'derecho':(g('cuerpo-1$'),g('vastago-1$'),g('EN11-1$'),g('EN7-1$')),'izquierdo':(g('cuerpo-2$'),g('vastago-2$'),g('EN11-2$'),g('EN7-2$'))}
    d=como('IDimension',como('IDisplayDimension',next(x for x in mates_f(K) if x.Name.startswith('Cilindros - tope')).GetFirstDisplayDimension()).GetDimension2(0))
print('arranque listo',sw.GetProcessID())
