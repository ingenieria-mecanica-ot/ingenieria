"""Pivote inferior, segunda parte: EN2, perno, anillos, bulones y configuración izquierda."""
t=time.time(); DO={(ev(f'BulonZ{a}',GI),ev(f'BulonY{b}',GI)):(f'BulonZ{a}',f'BulonY{b}') for a in (1,2) for b in (1,2)}
c2=next(y for y in comps(I) if y.Name2.endswith('EN2-1')); p2=como('IModelDoc2',c2.GetModelDoc2())
for n in ('Chaflán soldadura EN2','Chaflán soldadura EN2-I'): borrar(p2,n)
recontornar(I,c2,M2_,'EN2'); centros(I,c2,M2_,list(BU),plano_medio(p2),'Centros bulones nuevos')
sw.ActivateDoc3(p2.GetTitle(),False,2,0); p2.ForceRebuild3(False); print('EN2',caja(p2),vol(p2),errores(p2))
taladrar(p2,'EN2',plano_medio(p2),'Bulones de la horquilla','paso','M20',22.,list(BU),fuente='Centros bulones nuevos')
for cf in p2.GetConfigurationNames():
    p2.ShowConfiguration2(cf); p2.ForceRebuild3(False); pm=como('ICustomPropertyManager',p2.Extension.CustomPropertyManager(cf)); pm.Set2('Material','F-36'); print('  ',cf,vol(p2),errores(p2),pm.Get('Description'))
p2.ShowConfiguration2('EN2'); print('EN2',caja(p2),p2.Save3(1,0,0))
fE1=DI+r'\10.04.05.01 - EP1.SLDPRT'; pe=abre(fE1); poner(pe,'Espesor',68.0); pe.ForceRebuild3(False); t7,t8=ranura(pe,55.,68.); exec(compile(t7,'ranura1','exec'),globals()); exec(compile(t8,'ranura2','exec'),globals()); print('EP1',caja(pe),vol(pe),errores(pe))
pm=como('ICustomPropertyManager',pe.Extension.CustomPropertyManager('EP1')); print({n:pm.Get(n) for n in pm.GetNames()}); pm.Set2('Description','Perno del pivote inferior, suelto, dos anillos DIN 471 de 40'); print(pe.Save3(1,0,0))
sw.ActivateDoc3(I.GetTitle(),False,2,0); I.ForceRebuild3(False); print('conjunto',errores(I),round(time.time()-t,1))
XS=dict(bulon='CaraEN2 - EspesorEN21 - EspesorEN20 - EspesorArandela - AltoCabeza',ar1='CaraEN2 - EspesorEN21 - EspesorEN20',ar2='CaraEN2 + EspesorEN2 + EspesorArandela',tuerca='CaraEN2 + EspesorEN2 + EspesorArandela + AltoTuerca')
pila(I,c20,'Bulones',GI,'derecho',DO,XS,'M20 horquilla inferior','ISO 7412 - M20 x 90')
