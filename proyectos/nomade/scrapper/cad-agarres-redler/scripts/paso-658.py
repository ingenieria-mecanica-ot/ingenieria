def pr(f,cf,**kv):
    p=abre(f); pm=como('ICustomPropertyManager',p.Extension.CustomPropertyManager(cf)); 
    for k,v in kv.items(): print(k,'|',pm.Get(k),'->',v,pm.Set2(k,v))
    p.Save3(1,0,0); sw.CloseDoc(p.GetTitle())
pr(DI+r'\10.04.05.01 - EP1.SLDPRT','EP1',Material='F-24'); pr(DS+r'\10.04.05.02 - EP2.SLDPRT','EP2',Description='Perno superior del cilindro, suelto, dos anillos DIN 471 de 40')
I=abre(FI); print([e for e in nombres_ecs(I) if 'topes EN6' in e or 'EN5' in e or 'EN6' in e]); f=croquis_de(I)['Maestro topes EN6']; print('hijos',[como('IFeature',h).Name for h in (f.GetChildren() or ())])
sw.CloseAllDocuments(True)
for n in ('EN5','EN16'): os.replace(DI+rf'\10.04.05.01 - {n}.SLDPRT',APA+rf'\10.04.05.01 - {n}.SLDPRT')
print(os.listdir(DI),os.listdir(DS))
