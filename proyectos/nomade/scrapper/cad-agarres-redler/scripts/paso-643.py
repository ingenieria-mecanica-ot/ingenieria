CS=('Derecho cilindro','Izquierdo cilindro'); EX='( "CaraEN7" + ( "EspesorEN7" - "EspesorEN19" - "EspesorEN18" ) / 2 )'
ems=como('IEquationMgr',S.GetEquationMgr()); refS={}
for cf in CS:
    S.ShowConfiguration2(cf)
    for y in comps(S):
        if y.GetSuppression2(): refS[y.Name2]=refS.get(y.Name2,cf!='Derecho cilindro')
viejos=set(y.Name2 for y in comps(S)); print(len(refS),[y.Name2 for y in comps(S) if y.Name2 not in refS])
for lado,cf in (('derecho',CS[0]),('izquierdo',CS[1])):
    S.ShowConfiguration2(cf); f=next(m for m in mates_f(S) if m.Name==f'EP2 {lado} X'); d=como('IDistanceMateFeatureData',f.GetDefinition()); print(lado,'antes',d.FlipDimension,round(d.Distance*1000,3)); d.FlipDimension=not d.FlipDimension; d.Distance=.002975; print(f.ModifyDefinition(d,S._oleobj_ if 0 else S,None))
    print(ems.Add2(-1,f'"D1@EP2 {lado} X" = -1 * {EX}',True)); ems.EvaluateAll(); S.ForceRebuild3(False)
    print(errores(S),[(y.Name2[-10:],cj(y)[0],cj(y)[3]) for y in comps(S) if y.GetSuppression2() and re.search('EP2|471',y.Name2)])
