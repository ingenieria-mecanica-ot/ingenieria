def agujeros(p):
    d,e,w=sw.OpenDoc6(p,1,3,'',0,0); m=como('IModelDoc2',d); r={}
    for b in como('IPartDoc',m).GetBodies2(0,True) or ():
        for f in como('IBody2',b).GetFaces():
            s=como('ISurface',como('IFace2',f).GetSurface())
            if s.IsCylinder():
                q=s.CylinderParams; k=round(q[6]*2000,1); r.setdefault(k,set()).add(tuple(round(x*1000,1) for x in q[:3]))
    ext=m.Extension.ListExternalFileReferencesCount2('') if False else m.ListExternalFileReferencesCount(False)
    sw.CloseAllDocuments(True); return r,ext
T2=RAIZ+r'\10.04.02'
for q in ('10.04.02.02 - Antivuelco\\10.04.02.02 - TT5','10.04.02.02 - Antivuelco\\10.04.02.02 - TT7','10.04.02.01 - Cajón\\10.04.02.01 - TT13','10.04.02.01 - Cajón\\10.04.02.01 - TT14','10.04.02.01 - Cajón\\10.04.02.01 - TE1','10.04.02.01 - Cajón\\10.04.02.01 - TT2','10.04.02.01 - Cajón\\10.04.02.01 - TT11','10.04.02.01 - Cajón\\10.04.02.01 - BR1-UT1','10.04.02.01 - Cajón\\10.04.02.01 - BR1-UT2'):
    r,x=agujeros(T2+'\\'+q+'.SLDPRT'); print(q.split(' - ')[-1],'ext',x,{k:(len(v),sorted(v)[:6]) for k,v in r.items()})
EXT={}
for k in INV:
    d,e,w=sw.OpenDoc6(RAIZ+'\\'+k,1,3,'',0,0); EXT[k]=como('IModelDoc2',d).ListExternalFileReferencesCount(False); sw.CloseAllDocuments(True)
print('piezas con referencia externa',{k.split(' - ')[-1]:v for k,v in EXT.items() if v})
def foto(asm_path,cfg,punto,semi,vista,out,ocultos=()):
    d,e,w=sw.OpenDoc6(asm_path,2,3,'',0,0); ocultar(); m=como('IModelDoc2',d)
    if cfg: m.ShowConfiguration2(cfg)
    a=como('IAssemblyDoc',m); a.ResolveAllLightWeightComponents(False)
    m.ShowNamedView2('',vista); 
    v=como('IModelView',m.ActiveView); p=[x/1000 for x in punto]; s=semi/1000
    m.ViewZoomTo2(p[0]-s,p[1]-s,p[2]-s,p[0]+s,p[1]+s,p[2]+s); ocultar()
    print(out,m.SaveBMP(out,1100,800)); sw.CloseAllDocuments(True)
CC=r'C:\ingenieria\carro-uniones-20261228\_control'
foto(RAIZ+r'\10.04.01\10.04.01 - Estructura.SLDASM','Pistones',(-612,1394,-1175),120,7,CC+r'\n3_lat2.bmp')
foto(RAIZ+r'\10.04.02\10.04.02.02 - Antivuelco\10.04.02.02 - Antivuelco.SLDASM','',(0,0,0),200,7,CC+r'\garra.bmp')
