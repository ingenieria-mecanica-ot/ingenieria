def repara(q,ancho=.2,prof=.05):
    fr=[x for x in cp.operaciones(q) if x.GetTypeName2()=='RefPlane'][0]; print('plano',fr.Name)
    q.ClearSelection2(True); fr.Select2(False,0); sm=q.SketchManager; sm.InsertSketch(True); sm.AddToDB=True
    for x in (-231,-80): sm.CreateCornerRectangle((x-prof)/1e3,.0549,0,(x+prof)/1e3,.0576,0)
    sm.AddToDB=False; sk=como('IFeature',q.GetActiveSketch2()) if False else None; sm.InsertSketch(True)
    s_=[x for x in cp.operaciones(q) if x.GetTypeName2()=='ProfileFeature'][-1]; s_.Name='Croquis ranura de la conexion'; q.ClearSelection2(True); s_.Select2(False,0)
    f=q.FeatureManager.FeatureCut4(True,False,False,6,0,ancho/1e3,0,False,False,False,False,0,0,False,False,False,False,False,True,True,True,True,False,0,0,False,False)
    if f is None: print('no corta'); return None
    f=como('IFeature',f); f.Name='Abre ranura de ancho cero'; s_.Select2(False,0); q.BlankSketch(); q.ForceRebuild3(False); return f
q=como('IModelDoc2',sw.OpenDoc6(VX+'\\'+NB[0],1,1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(q.GetTitle(),False,2,0); A0=foto7(q) if 'foto7' in globals() else None
v0=sum(como('IBody2',b).GetMassProperties(1)[3] for b in como('IPartDoc',q).GetBodies2(0,False))*1e9; m0=como('IMassProperty2',q.Extension.CreateMassProperty2()).Mass
f=repara(q); va=vacias(q); v1=sum(como('IBody2',b).GetMassProperties(1)[3] for b in como('IPartDoc',q).GetBodies2(0,False))*1e9
print('caras sin dibujar',len(va),'volumen',round(v0,2),'→',round(v1,2),round(v1-v0,3),'masa',round(m0,5),round(como('IMassProperty2',q.Extension.CreateMassProperty2()).Mass,5),'cuerpos',len(como('IPartDoc',q).GetBodies2(0,False)),'errores',nota(q))
for g in va: print(round(g.GetBox()[0]*1000,2)); datos(g)
print(foto(q,FT+r'\prueba1_iso.png',7)); 
