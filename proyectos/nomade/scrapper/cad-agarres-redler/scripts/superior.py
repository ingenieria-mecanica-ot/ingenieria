"""Agarre superior D-CR61."""
t=time.time(); S=abre(FS); S.ShowConfiguration2('Derecho cilindro')
GS=dict(CaraEN7=12.9,EspesorEN7=15.875,EspesorEN18=15.875,EspesorEN19=31.75,LargoEP2=78.,EspesorArandela=4.,AltoCabeza=12.5,AltoTuerca=18.,PernoZ=-286.276,PernoY=39.373,ArranqueEN19=54.,FinHorquilla=174.,MedioAncho=40.,Bulon1=84.,Bulon2=144.)
print('salen',borrar_comps(S,r'EN(18|19)-\d+$')); borrar(S,'Maestro agarre'); em=como('IEquationMgr',S.GetEquationMgr())
for i in reversed(range(em.GetCount())):
    if re.search(r'@Maestro agarre"|^"D1@EN1[89]|^"D1@EP2 \w+ X"',em.Equation(i)): print('  quita',em.Equation(i)[:60]); em.Delete(i)
variables(S,GS)
for k in ('EspesorEN7','EspesorEN19','LargoEP2'): poner(S,k,GS[k])
fijar(S,'Maestro espesores',EspesorPlaca=15.875)
ZB={'Bulon z1':'PernoZ + Bulon1','Bulon z2':'PernoZ + Bulon2'}; CB={'B1':('Bulon z1','Perno y',22.),'B2':('Bulon z2','Perno y',22.)}; YA={'Lado y1':'PernoY - MedioAncho','Lado y2':'PernoY + MedioAncho'}
M18_=maestro_c(S,GS,'Maestro EN18',2,{'Perno z':'PernoZ','Fin z':'PernoZ + FinHorquilla',**ZB},{'Perno y':'PernoY',**YA},{'EN18':[('Fin z','Lado y1',15.),('Perno z','Perno y',40.,'c'),('Fin z','Lado y2',15.)]},{**CB,'Perno':('Perno z','Perno y',41.)})
M19_=maestro_c(S,GS,'Maestro EN19',2,{'Arranque z':'PernoZ + ArranqueEN19','Fin z':'PernoZ + FinHorquilla',**ZB},{'Perno y':'PernoY',**YA},{'EN19':[('Arranque z','Lado y1',15.),('Arranque z','Lado y2',15.),('Fin z','Lado y2',15.),('Fin z','Lado y1',15.)]},CB)
for k in ('EN18','EN19'):
    f=DS+rf'\10.04.05.02 - {k}.SLDPRT'
    if os.path.exists(f): d_=sw.GetOpenDocumentByName(f); d_ and sw.CloseDoc(como('IModelDoc2',d_).GetTitle()); os.replace(f,APA+rf'\10.04.05.02 - {k} (hoy).SLDPRT')
sub_='Enganche superior'
c18,p18=pieza_en_contexto(S,GS,M18_,'EN18','EN18',DS+r'\10.04.05.02 - EN18.SLDPRT',15.875,('CaraEN7 - EspesorEN19 - EspesorEN18 / 2',0,0),2,[('Bulones','paso','M20',22.,['B1','B2']),('Pasador','paso','M36',41.,['Perno'])])
datos(p18,'EN18','EN18','Rama interior de la horquilla superior del cilindro','Chapa 15,88','F-36',sub_,'2','Corte láser'); print('EN18',caja(p18),vol(p18),errores(p18),p18.Save3(1,0,0)); sw.ActivateDoc3(S.GetTitle(),False,2,0)
c19,p19=pieza_en_contexto(S,GS,M19_,'EN19','EN19',DS+r'\10.04.05.02 - EN19.SLDPRT',31.75,('CaraEN7 - EspesorEN19 / 2',0,0),2,[('Bulones','paso','M20',22.,['B1','B2'])])
datos(p19,'EN19','EN19','Suplemento de la horquilla superior del cilindro','Chapa 31,75','F-24',sub_,'2','Corte láser'); print('EN19',caja(p19),vol(p19),errores(p19),p19.Save3(1,0,0)); sw.ActivateDoc3(S.GetTitle(),False,2,0)
c7=next(y for y in comps(S) if y.Name2.endswith('EN7-1')); p7=como('IModelDoc2',c7.GetModelDoc2()); poner(p7,'Espesor',15.875); p7.ForceRebuild3(False); print('EN7',caja(p7),vol(p7),errores(p7))
centros(S,c7,M18_,['B1','B2'],plano_medio(p7),'Centros bulones nuevos'); taladrar(p7,'EN7',plano_medio(p7),'Bulones de la horquilla','paso','M20',22.,['B1','B2'],fuente='Centros bulones nuevos')
pm=como('ICustomPropertyManager',p7.Extension.CustomPropertyManager('EN7')); print({n:pm.Get(n) for n in ('Description','Perfil','Material')}); pm.Set2('Material','F-36'); pm.Set2('Perfil','Chapa 15,88'); print('EN7',caja(p7),vol(p7),errores(p7),p7.Save3(1,0,0))
pe=abre(DS+r'\10.04.05.02 - EP2.SLDPRT'); poner(pe,'Espesor',78.0); poner(pe,'LuzRanuras',64.5); pe.ForceRebuild3(False); print('EP2',caja(pe),vol(pe),errores(pe),pe.Save3(1,0,0)); sw.ActivateDoc3(S.GetTitle(),False,2,0); S.ForceRebuild3(False)
print('conjunto',errores(S),[(y.Name2[-12:],[round(v*1000,3) for v in como('IMathTransform',y.Transform2).ArrayData[9:12]]) for y in comps(S) if y.GetSuppression2()],round(time.time()-t,1))
