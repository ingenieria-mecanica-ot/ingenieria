I.ShowConfiguration2('Derecho'); Rc=tuple(como('IMathTransform',next(y for y in comps(I) if 'EN20' in y.Name2).Transform2).ArrayData[:9]); print(Rc); I.ShowConfiguration2('Izquierdo'); I.ForceRebuild3(False)
i20=pon(I,f20,(f'-1 * ( {X20} )',0,0),'EN20 izquierdo','EN20',Rc,GI); i21=pon(I,f21,(f'-1 * ( {X21} )',0,0),'EN21 izquierdo','EN21',Rc,GI)
print(cj(i20),cj(i21),errores(I)); pila(I,i20,'Bulones',GI,'izquierdo',DO,XS,'M20 horquilla inferior','ISO 7412 - M20 x 90')
izq_=lambda y: (cj(y)[0]+cj(y)[3])/2<0 if y.GetSuppression2() else None
ref={}
for cf in ('Derecho','Izquierdo'):
    I.ShowConfiguration2(cf)
    for y in comps(I):
        if y.GetSuppression2() and y.Name2 not in ref: ref[y.Name2]=izq_(y)
print(len(ref),collections.Counter(ref.values()),[y.Name2 for y in comps(I) if y.Name2 not in ref])
reparte(I,(('Derecho',False),('Izquierdo',True)),lambda y: ref.get(y.Name2))
for cf in ('Derecho','Izquierdo'):
    I.ShowConfiguration2(cf); I.ForceRebuild3(False); print(cf,errores(I),collections.Counter(re.sub(r'-\d+$','',y.Name2).split(' - ')[-1].upper()+' '+y.ReferencedConfiguration[-9:] for y in comps(I) if y.GetSuppression2()),{k:v for k,v in choques2(I).items() if v>.5},[y.Name2 for y in comps(I) if y.GetSuppression2() and y.GetConstrainedStatus()!=3])
print([ (f.Name,f.GetTypeName2()) for f in cp.operaciones(I) if 'attern' in f.GetTypeName2()])
