E1={}
for cf in CI: I.ShowConfiguration2(cf); E1[cf]=next(y.Name2 for y in comps(I) if 'EP1' in y.Name2 and y.GetSuppression2())
print(E1,I.Save3(1,0,0)[0])
seegers(I,[('Derecho',E1['Derecho'].split(' - ')[-1],'derecho'),('Izquierdo',E1['Izquierdo'].split(' - ')[-1],'izquierdo')],29.35)
control(I,CI); I.ShowConfiguration2('Derecho')
for cf in CI: I.ShowConfiguration2(cf); print(cf,[(y.Name2[-12:],cj(y)) for y in comps(I) if y.GetSuppression2() and re.search('471|EP1|EN15|EN2|EN20|EN21',y.Name2)],round(como('IMassProperty',I.Extension.CreateMassProperty()).Mass,3))
