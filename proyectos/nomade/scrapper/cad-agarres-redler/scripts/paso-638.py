def lado_nuevo(n):
    b,i=n.rsplit('-',1); i=int(i); u=b.upper()
    if 'EN20' in u or 'EN21' in u: return i==2
    if '7412' in u or '7414' in u: return i>=13 if i>=9 else None
    if '7416' in u: return i>=25 if i>=17 else None
for n in ref:
    k=lado_nuevo(n)
    if k is not None: ref[n]=k
print(collections.Counter(ref.values()))
def control(doc,cfs):
    for cf in cfs:
        doc.ShowConfiguration2(cf); doc.ForceRebuild3(False); print('##',cf,errores(doc),dict(collections.Counter(re.sub(r'-\d+$','',y.Name2).split(' - ')[-1].upper()+' '+y.ReferencedConfiguration[-9:] for y in comps(doc) if y.GetSuppression2())),'\n  choques',{k[:2]:v for k,v in choques2(doc).items() if v>.5 and v!=1260.5},'\n  sin definir',[y.Name2 for y in comps(doc) if y.GetSuppression2() and y.GetConstrainedStatus()!=3],'fijos',[y.Name2 for y in comps(doc) if y.GetSuppression2() and y.IsFixed()],'\n  puntas',[(y.Name2[-13:],y.ReferencedConfiguration[-7:],cj(y)[0],cj(y)[3]) for y in comps(doc) if y.GetSuppression2() and 'M20 x' in y.ReferencedConfiguration][:8])
CI=('Derecho','Izquierdo')
reparte(I,(('Derecho',False),('Izquierdo',True)),lambda y: ref.get(y.Name2)); control(I,CI)
