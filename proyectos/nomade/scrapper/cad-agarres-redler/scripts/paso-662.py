sw.CloseAllDocuments(True); S=abre(FS); print('salen',borrar_comps(S,r'EN6-\d+$')); ems=como('IEquationMgr',S.GetEquationMgr())
for i in reversed(range(ems.GetCount())):
    e_=ems.Equation(i)
    if re.search('EN6|ope',e_): print('  quita',e_); ems.Delete(i)
for n,c in croquis_de(S).items():
    dd=c.GetFirstDisplayDimension(); L__=[]
    while dd is not None: L__.append(como('IDimension',como('IDisplayDimension',dd).GetDimension2(0)).Name); dd=c.GetNextDisplayDimension(dd)
    print(n,L__)
S.ForceRebuild3(False); control(S,CS); S.ShowConfiguration2(CS[0]); print(S.Save3(1,0,0)[0],round(como('IMassProperty',S.Extension.CreateMassProperty()).Mass,3))
I=abre(FI); borrar(I,'Maestro topes EN6'); I.ForceRebuild3(False); print(list(croquis_de(I)),nombres_ecs(I)[-45:][:0]); control(I,CI); I.ShowConfiguration2('Derecho'); print(I.Save3(1,0,0)[0])
for A_,f,cs in ((I,FI,CI),(S,FS,CS)):
    for cf in cs:
        A_.ShowConfiguration2(cf)
        for p in {y.GetPathName():y for y in comps(A_) if y.GetSuppression2() and 'agarres' in y.GetPathName()}.values():
            d=como('IModelDoc2',sw.OpenDoc6(p.GetPathName(),1,1,'',0,0)[0]); ocultar(); pm=como('ICustomPropertyManager',d.Extension.CustomPropertyManager(p.ReferencedConfiguration)); print(cf[:9],p.Name2,p.ReferencedConfiguration,{k:pm.Get(k) for k in ('Code','Codigo','Quant','QuantxSubassembly','QuantxProject','SubAssembly','Revision','Operación Manuf') if pm.Get(k)})
        sw.ActivateDoc3(A_.GetTitle(),False,2,0)
