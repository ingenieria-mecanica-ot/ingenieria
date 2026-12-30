"""Pivote inferior D-CR61. Se ejecuta con exec dentro de la sesión, después de ini_ag.py."""
t=time.time()
I=abre(FI); I.ShowConfiguration2('Derecho')
GI=dict(CaraEN2=12.9,EspesorEN2=15.875,EspesorEN20=15.875,EspesorEN21=22.225,LargoEP1=68.,EspesorArandela=4.,AltoCabeza=12.5,AltoTuerca=18.,BordeZ1=-126.,BordeZ2=14.,BordeY1=192.,BordeY2=392.,BulonZ1=-96.,BulonZ2=-16.,BulonY1=222.,BulonY2=362.)
print('salen',borrar_comps(I,r'EN(5|6|16)-\d+$'))
em=como('IEquationMgr',I.GetEquationMgr())
for i in reversed(range(em.GetCount())):
    if re.match(r'"(D1@EN16|EspesorEN16|LuzEN16|CaraEN1|EspesorEN1)\b',em.Equation(i)): print('  quita',em.Equation(i)); em.Delete(i)
variables(I,GI); poner(I,'LargoEP1',68.0)
i_=next(i for i in range(em.GetCount()) if em.Equation(i).startswith('"SobresaleEP1"')); em._oleobj_.Invoke(em._oleobj_.GetIDsOfNames('Equation'),0,4,0,i_,'"SobresaleEP1"= ( "LargoEP1" - "EspesorEN2" - "EspesorEN20" - "EspesorEN21" ) / 2')
BU={f'B{a}{b}':(f'Bulon z{a}',f'Bulon y{b}',22.) for a in (1,2) for b in (1,2)}
UB,VB={f'Bulon z{a}':f'BulonZ{a}' for a in (1,2)},{f'Bulon y{a}':f'BulonY{a}' for a in (1,2)}
M20_=maestro_c(I,GI,'Maestro EN20',2,{'Borde z1':'BordeZ1','Borde z2':'BordeZ2','Perno z':0.,**UB},{'Arranque y':'BordeY1','Quiebre y':85.,'Borde y2':'BordeY2','Perno y':0.,**VB},
    {'EN20':[('Borde z1','Arranque y',15.),('Perno z','Perno y',50.,'c'),('Borde z2','Quiebre y',30.),('Borde z2','Borde y2',15.),('Borde z1','Borde y2',15.)]},{**BU,'Perno':('Perno z','Perno y',41.)})
M21_=maestro_c(I,GI,'Maestro EN21',2,{'Borde z1':'BordeZ1','Borde z2':'BordeZ2',**UB},{'Borde y1':'BordeY1','Borde y2':'BordeY2',**VB},{'EN21':[('Borde z1','Borde y1',15.),('Borde z2','Borde y1',15.),('Borde z2','Borde y2',15.),('Borde z1','Borde y2',15.)]},BU)
M2_=maestro_c(I,GI,'Maestro EN2',2,{'Borde z1':'BordeZ1','Tapa z':'BordeZ2','Baja z':205.99,'Alta z':210.01,'Perno z':0.,**UB},{'Arranque y':'BordeY1','Borde y2':'BordeY2','Baja y':103.26,'Alta y':293.21,'Perno y':0.,**VB},
    {'EN2':[('Borde z1','Arranque y',15.),('Perno z','Perno y',50.,'c'),('Baja z','Baja y',15.),('Alta z','Alta y',15.),('Tapa z','Borde y2',15.),('Borde z1','Borde y2',15.)]},BU)
print('maestros',errores(I),round(time.time()-t,1))
sub_='Enganche inferior'; f20,f21=DI+r'\10.04.05.01 - EN20.SLDPRT',DI+r'\10.04.05.01 - EN21.SLDPRT'; X20,X21='CaraEN2 - EspesorEN21 - EspesorEN20 / 2','CaraEN2 - EspesorEN21 / 2'
c20,p20=pieza_en_contexto(I,GI,M20_,'EN20','EN20',f20,15.875,(X20,0,0),2,[('Bulones','paso','M20',22.,list(BU)),('Pivote','paso','M36',41.,['Perno'])])
datos(p20,'EN20','EN20','Rama interior de la horquilla del pivote inferior','Chapa 15,88','F-36',sub_,'2','Corte láser'); print('EN20',caja(p20),vol(p20),errores(p20),p20.Save3(1,0,0))
sw.ActivateDoc3(I.GetTitle(),False,2,0)
c21,p21=pieza_en_contexto(I,GI,M21_,'EN21','EN21',f21,22.225,(X21,0,0),2,[('Bulones','paso','M20',22.,list(BU))])
datos(p21,'EN21','EN21','Suplemento de la horquilla del pivote inferior','Chapa 22,23','F-24',sub_,'2','Corte láser'); print('EN21',caja(p21),vol(p21),errores(p21),p21.Save3(1,0,0))
print(round(time.time()-t,1))
