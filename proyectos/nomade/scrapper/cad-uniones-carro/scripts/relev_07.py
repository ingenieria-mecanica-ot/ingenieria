def agujeros(p):
    d,e,w=sw.OpenDoc6(p,1,3,'',0,0); m=como('IModelDoc2',d); r={}
    for b in como('IPartDoc',m).GetBodies2(0,True) or ():
        for f in como('IBody2',b).GetFaces():
            s=como('ISurface',como('IFace2',f).GetSurface())
            if s.IsCylinder():
                q=s.CylinderParams; k=round(q[6]*2000,1); r.setdefault(k,set()).add(tuple(round(x*1000,1) for x in q[:3]))
    ext=m.Extension.ListExternalFileReferencesCount2('') if False else m.ListExternalFileReferencesCount()
    sw.CloseAllDocuments(True); return r,ext
T2=RAIZ+r'\10.04.02'
for q in ('10.04.02.02 - Antivuelco\\10.04.02.02 - TT5','10.04.02.02 - Antivuelco\\10.04.02.02 - TT7','10.04.02.01 - Cajón\\10.04.02.01 - TT13','10.04.02.01 - Cajón\\10.04.02.01 - TT14','10.04.02.01 - Cajón\\10.04.02.01 - TE1','10.04.02.01 - Cajón\\10.04.02.01 - TT2','10.04.02.01 - Cajón\\10.04.02.01 - TT11','10.04.02.01 - Cajón\\10.04.02.01 - BR1-UT1','10.04.02.01 - Cajón\\10.04.02.01 - BR1-UT2'):
    r,x=agujeros(T2+'\\'+q+'.SLDPRT'); print(q.split(' - ')[-1],'ext',x,{k:(len(v),sorted(v)[:6]) for k,v in r.items()})
EXT={}
for k in INV:
    d,e,w=sw.OpenDoc6(RAIZ+'\\'+k,1,3,'',0,0); EXT[k]=como('IModelDoc2',d).ListExternalFileReferencesCount(); sw.CloseAllDocuments(True)
print('piezas con referencia externa',{k.split(' - ')[-1]:v for k,v in EXT.items() if v})
