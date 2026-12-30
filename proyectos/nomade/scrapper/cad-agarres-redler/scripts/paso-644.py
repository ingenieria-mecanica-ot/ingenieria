f=next(m for m in mates_f(S) if m.Name=='EP2 izquierdo X'); d=como('IDistanceMateFeatureData',f.GetDefinition()); print(d.FlipDimension,round(d.Distance*1000,3)); d.FlipDimension=not d.FlipDimension; print(f.ModifyDefinition(d,S,None)); S.ForceRebuild3(False)
print(errores(S),[(y.Name2[-10:],cj(y)[0],cj(y)[3]) for y in comps(S) if y.GetSuppression2() and re.search('EP2|471|EN7|EN6',y.Name2)])
S.ShowConfiguration2(CS[0]); S.ForceRebuild3(False); print([(y.Name2[-10:],cj(y)[0],cj(y)[3]) for y in comps(S) if y.GetSuppression2() and re.search('EP2|471',y.Name2)])
DOS={(ev(f'PernoZ + Bulon{a}',GS),ev('PernoY',GS)):(f'PernoZ + Bulon{a}','PernoY') for a in (1,2)}; X18,X19='CaraEN7 - EspesorEN19 - EspesorEN18 / 2','CaraEN7 - EspesorEN19 / 2'
XT=dict(bulon='CaraEN7 - EspesorEN19 - EspesorEN18 - EspesorArandela - AltoCabeza',ar1='CaraEN7 - EspesorEN19 - EspesorEN18',ar2='CaraEN7 + EspesorEN7 + EspesorArandela',tuerca='CaraEN7 + EspesorEN7 + EspesorArandela + AltoTuerca')
d18=next(y for y in comps(S) if 'EN18' in y.Name2 and y.GetSuppression2()); n1=set(y.Name2 for y in comps(S)); pila(S,d18,'Bulones',GS,'derecho',DOS,XT,'M20 horquilla superior','ISO 7412 - M20 x 95')
for y in comps(S):
    if y.Name2 not in viejos or y.Name2 not in refS: refS[y.Name2]=False
print(len(refS)); n2=set(refS)
S.ShowConfiguration2(CS[1]); S.ForceRebuild3(False); f18,f19=(DS+rf'\10.04.05.02 - {k}.SLDPRT' for k in ('EN18','EN19'))
i18=pon(S,f18,(f'-1 * ( {X18} )',0,0),'EN18 izquierdo','EN18',Rc,GS); i19=pon(S,f19,(f'-1 * ( {X19} )',0,0),'EN19 izquierdo','EN19',Rc,GS); print(cj(i18),cj(i19)); pila(S,i18,'Bulones',GS,'izquierdo',DOS,XT,'M20 horquilla superior','ISO 7412 - M20 x 95')
for y in comps(S):
    if y.Name2 not in n2: refS[y.Name2]=True
refS.update({y.Name2:False for y in comps(S) if re.search('EN18-3$|EN19-5$',y.Name2)}); print(collections.Counter(refS.values()))
reparte(S,((CS[0],False),(CS[1],True)),lambda y: refS.get(y.Name2)); control(S,CS)
for cf in CS: S.ShowConfiguration2(cf); print(cf,round(como('IMassProperty',S.Extension.CreateMassProperty()).Mass,3))
