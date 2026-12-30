print(nombres_ecs(p7)); print([(f.Name,f.GetTypeName2()) for f in cp.operaciones(p7)]); f=next(x for x in cp.operaciones(p7) if x.GetTypeName2()=='Extrusion' or x.Name=='Chapa')
d=f.GetFirstDisplayDimension()
while d is not None: m=como('IDimension',como('IDisplayDimension',d).GetDimension2(0)); print(m.FullName,m.SystemValue*1000,m.DrivenState,m.ReadOnly); d=f.GetNextDisplayDimension(d)
print([e for e in nombres_ecs(S)]); print(caja(p7),cj(c7),p7.GetConfigurationNames())
