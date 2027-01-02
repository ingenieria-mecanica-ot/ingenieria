def abre_y_ve(f,cfg=''):
    sw.CloseAllDocuments(True); t=time.time(); r=sw.OpenDoc6(f,2,3,cfg,0,0); K=como('IModelDoc2',r[0]); ocultar(); T_=[como('IComponent2',z) for z in como('IAssemblyDoc',K).GetComponents(False)]; act=[y for y in T_ if y.GetSuppression2()]
    print(os.path.basename(f),K.ConfigurationManager.ActiveConfiguration.Name,'err/avisos',r[1:],'s',round(time.time()-t),'piezas',len(T_),'errores',errores(K),'masa',round(como('IMassProperty',K.Extension.CreateMassProperty()).Mass,2)); print('  no existen',sorted({y.GetPathName() for y in act if not os.path.exists(y.GetPathName())})[:5]); print('  carro',[(y.Name2,y.GetPathName()[-70:],y.GetSuppression2()) for y in act if y.GetPathName().endswith('10.04 - Carro Redler.SLDASM')],'agarres',sorted({os.path.basename(y.GetPathName())+('' if y.GetPathName().startswith('G:') else ' NO G') for y in act if re.search(r'EN\d+\.SLDPRT|EP\d',y.GetPathName())})); print('  fuera',sorted({y.GetPathName()[:70] for y in act if not y.GetPathName().lower().startswith((r'g:',r'c:\solidworks data'))})[:4])
abre_y_ve(HO+r'\10.04 - Carro Redler.SLDASM','Pistones')
BR=[f for f in glob.glob(r'G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\V_Actual\*.SLDASM')]; print(BR)
for f in BR: 
    h0=s1(f); abre_y_ve(f); sw.CloseAllDocuments(True); print('sin tocar',s1(f)==h0)
print('~$',[os.path.join(r,x) for d_ in ('10.03-Scrapper','10.04-Carro Redler') for r,_,xs in os.walk(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(BR[0]))),d_,'V_Actual')) for x in xs if x.startswith('~$')])
