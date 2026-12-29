MA={}
for p in sorted(glob.glob(RAIZ+r'\10.04*\**\*.SLDASM',recursive=True))+[RAIZ+'\\'+N]:
    if 'Exportados' in p: continue
    d,e,w=sw.OpenDoc6(p,2,3,'',0,0); ocultar(); m=como('IModelDoc2',d); f=m.FirstFeature(); r=[]
    while f:
        f=como('IFeature',f); t=f.GetTypeName2()
        if t=='ProfileFeature':
            s=como('ISketch',f.GetSpecificFeature2()); sg=[]
            for x in s.GetSketchSegments() or ():
                x=como('ISketchSegment',x); sg.append((x.GetType(),round(x.GetLength()*1000,1)))
            r.append((f.Name,'est',s.GetConstrainedStatus(),'seg',len(sg),'ptos',len(s.GetSketchPoints2() or ()),sg[:8]))
        if 'attern' in t or 'Mirror' in t: r.append((f.Name,t)) if t!='ReferencePattern' else None
        f=f.GetNextFeature()
    MA[p]=r; print(p.split('\\')[-1][:-7],r,flush=True); sw.CloseAllDocuments(True)
