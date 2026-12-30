w1=[n for n in ref if n.upper().endswith('7416 - M20-1') or n.upper().endswith('7416 - M20-9')]; print({n:ref[n] for n in w1})
print([(y.Name2,ref.get(y.Name2)) for y in comps(I) if re.search(r'7416 - m20-(1|9)$',y.Name2,re.I)])
for cf,on,off in (('Derecho','1','9'),('Izquierdo','9','1')):
    I.ShowConfiguration2(cf); g=lambda k: next(y for y in comps(I) if re.search(rf'7416 - m20-{k}$',y.Name2,re.I))
    print(cf,'on',g(on).SetSuppression2(2),'off',g(off).SetSuppression2(0)); I.ForceRebuild3(False)
for cf in CI: I.ShowConfiguration2(cf); I.ForceRebuild3(False); print(cf,errores(I),sorted((y.Name2[-13:],cj(y)[0]) for y in comps(I) if y.GetSuppression2() and re.search(r'7416 - m20-(\d|1[0-6])$',y.Name2,re.I)),{k[:2]:v for k,v in choques2(I).items() if v>.5 and v!=1260.5})
