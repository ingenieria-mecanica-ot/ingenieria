import collections,time
def revisar(raiz):
    global m,a,cs
    sw.CloseAllDocuments(True); t=time.time(); d,e,w=sw.OpenDoc6(raiz+r'\10.04 - Carro Redler.SLDASM',2,3,'',0,0); ocultar(); m=como('IModelDoc2',d); a=como('IAssemblyDoc',m); cs=[como('IComponent2',c) for c in a.GetComponents(False)]
    r=collections.Counter(os.path.dirname(c.GetPathName())[:45] for c in cs if c.GetSuppression2() and not c.GetPathName().upper().startswith(raiz.upper())); print(raiz[-12:],'cfg',m.ConfigurationManager.ActiveConfiguration.Name,'cargadas fuera',r)
    m.ForceRebuild3(False); salud(m)
    T1=[c for c in cs if c.Name2=='10.04.02 - Testera-1'][0]; tm=como('IModelDoc2',T1.GetModelDoc2()); print('testera cfg',T1.ReferencedConfiguration); salud(tm)
    dm=como('IInterferenceDetectionMgr',a.InterferenceDetectionManager); dm.TreatCoincidenceAsInterference=False; o=collections.Counter()
    for i in dm.GetInterferences() or (): i=como('IInterference',i); o[(tuple(sorted(como('IComponent2',c).Name2 for c in i.Components)),round(i.Volume*1e9))]+=1
    dm.Done(); print(len(o),round(time.time()-t)); return o
IB=revisar(r'C:\ingenieria\carro-uniones-20261228\_control\base_cmp')
IN_=revisar(RAIZ); print('nuevas',[(x,n) for x,n in (IN_-IB).items()][:8]); print('desaparecen',[(x,n) for x,n in (IB-IN_).items()][:8])
print('con EN2/TT15/TT3',[x for x in IN_ if any(t in n for n in x[0] for t in('EN2-','TT15-','TT3-'))]); sw.CloseAllDocuments(True)
