A=r'C:\ingenieria\carro-limites-20261228\V_Actual'
def arbol(p,cfgs=None):
    out={}
    d,e,w=sw.OpenDoc6(p,2,3,'',0,0); ocultar(); m=como('IModelDoc2',d); asm=como('IAssemblyDoc',m)
    for g in (cfgs or m.GetConfigurationNames()):
        m.ShowConfiguration2(g); r=[]
        for c in asm.GetComponents(True) or ():
            c=como('IComponent2',c); t=c.Transform2; a=como('IMathTransform',t).ArrayData if t else None
            r.append((c.Name2,c.GetSuppression2(),c.ReferencedConfiguration,[round(x,3) for x in a[:9]]+[round(x*1000,1) for x in a[9:12]] if a else None))
        out[g]=r
    fs=[]; f=m.FirstFeature()
    while f:
        f=como('IFeature',f); t=f.GetTypeName2()
        if t not in('Reference','OriginProfileFeature','HistoryFolder','SensorFolder','DocsFolder','DetailCabinet','CommentsFolder','FavoriteFolder','SelectionSetFolder','EnvFolder','AmbientLight','DirectionLight','SolidBodyFolder','SurfaceBodyFolder','EqnFolder','InkMarkupFolder','EditBoxFolder'): fs.append((f.Name,t))
        if t=='MateGroup':
            g=f.GetFirstSubFeature(); ms=[]
            while g: g=como('IFeature',g); ms.append((g.Name,g.GetTypeName2())); g=g.GetNextSubFeature()
            fs.append(('mates',len(ms)))
        f=f.GetNextFeature()
    sw.CloseAllDocuments(True); return out,fs
AS={}
for v,R in(('ANTES',A),('FEDE',RAIZ)):
    for q in (r'10.04.02\10.04.02 - Testera',r'10.04.02\10.04.02.01 - Cajón\10.04.02.01 - Cajón',r'10.04.02\10.04.02.02 - Antivuelco\10.04.02.02 - Antivuelco',r'10.04.02\10.04.02.03 - Soporte Motor\10.04.02.03 - Soporte Motor'):
        AS[v,q]=arbol(R+'\\'+q+'.SLDASM')
for (v,q),(o,fs) in AS.items():
    if v=='FEDE':
        a=AS['ANTES',q]; print('##',q.split(' - ')[-1],list(o),'\n  ops',fs)
        for g in o:
            x,y={c[0]:c for c in a[0].get(g,[])},{c[0]:c for c in o[g]}
            print('  ',g,'quitados',sorted(set(x)-set(y)),'agregados',sorted(set(y)-set(x)),'movidos/estado',[(k,x[k][1:],y[k][1:]) for k in x if k in y and x[k]!=y[k]])
        if a[1]!=fs: print('  ops antes',a[1])
