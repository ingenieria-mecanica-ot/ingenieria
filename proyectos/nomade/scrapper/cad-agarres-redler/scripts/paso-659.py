def tapa(d):
    for A_ in [d]:
        for f in cp.operaciones(A_):
            if f.GetTypeName2()=='ProfileFeature': A_.ClearSelection2(True); f.Select2(False,0); A_.BlankSketch()
        A_.ClearSelection2(True)
HO=LO.replace(r'\cad\10.04',r'\cad-hoy\10.04')
for base,et in ((LO,'PROPUESTA'),(HO,'HOY')):
    for f,k,cf in ((FI,'inferior','Derecho'),(FS,'superior','Derecho cilindro')):
        f=f.replace(LO,base); A_=abre(f); A_.ShowConfiguration2(cf); pa={y.GetPathName()[:44] for y in comps(A_) if y.GetSuppression2() and 'agarres' in y.GetPathName()}; print(et,k,pa)
        tapa(A_)
        for y in {y.GetPathName():y for y in comps(A_) if y.GetSuppression2() and 'agarres' in y.GetPathName()}.values(): m=y.GetModelDoc2(); m and tapa(como('IModelDoc2',m))
        for v,n in ((7,'iso'),(4,'lado')): cap(A_,f'{et}-{k}-{n}',v)
        A_.ShowNamedView2('',7); v_=como('IModelView',A_.ActiveView); v_.RotateAboutCenter(0,math.pi*.62); A_.ViewZoomtofit2(); A_.GraphicsRedraw2(); g=SAL_+rf'\{et}-{k}-dentro.bmp'; A_.SaveBMP(g,1600,1200)
        from PIL import Image; Image.open(g).save(g[:-3]+'png'); os.remove(g)
        if et=='PROPUESTA': print(errores(A_),A_.Save3(1,0,0)[0])
        sw.CloseAllDocuments(True)
import hashlib
h=lambda p:hashlib.sha1(open(p,'rb').read()).hexdigest()
def arb(R): return {os.path.relpath(os.path.join(r,x),R):h(os.path.join(r,x)) for r,_,xs in os.walk(R) for x in xs if not x.startswith('~')}
a,b=arb(LO),arb(HO); print('nuevos',sorted(set(a)-set(b)),'\nsalen',sorted(set(b)-set(a)),'\ncambian',[k for k in a if k in b and a[k]!=b[k]])
