"""Bulones, tuerca, arandelas y anillo en la Toolbox local: archivos nuevos, medidas de swbrowser.sldedb. Corre después de arranque.py."""
TB=r'C:\SOLIDWORKS Data\browser'
t=time.time(); import shutil
ISO=TB+r'\ISO'; HB=ISO+r'\bolts and screws\hex bolts and screws'; HN=ISO+r'\nuts\hex nuts'; WA=ISO+r'\washers\plain washers'; RI=TB+r'\DIN\retaining rings\external'
BU={}
def genera(orig,nuevo,cfgs,supr={}):
    """Copia la pieza de Toolbox a un archivo propio y le agrega configuraciones con las medidas de la base de Toolbox."""
    if not os.path.exists(nuevo): shutil.copy2(orig,nuevo); os.chmod(nuevo,0o666)
    q=como('IModelDoc2',sw.OpenDoc6(nuevo,1,1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(q.GetTitle(),False,2,0)
    for nom,desc,D in cfgs:
        if nom not in q.GetConfigurationNames(): q.ShowConfiguration2('PreviewCfg'); assert q.AddConfiguration3(nom,desc,'',0) is not None,nom
        q.ShowConfiguration2(nom)
        for op_,s in supr.items(): como('IFeature',como('IPartDoc',q).FeatureByName(op_)).SetSuppression2(0 if s else 1,1,None)
        for k,v in D.items(): x=q.Parameter(k); assert x is not None,k; como('IDimension',x).SetSystemValue3(math.radians(v) if '_ang@' in k else v/1000,1,None)
        q.ForceRebuild3(False); pm=como('ICustomPropertyManager',q.Extension.CustomPropertyManager(nom)); pm.Add3('Description',30,desc,1)
    for nom,desc,D in cfgs:
        q.ShowConfiguration2(nom); q.ForceRebuild3(False); mal={k:como('IDimension',q.Parameter(k)).SystemValue*1000 for k,v in D.items() if '_ang@' not in k and abs(como('IDimension',q.Parameter(k)).SystemValue*1000-v)>1e-4}; print('  ',nom,caja(q),round(vol(q),1),errores(q),mal or 'ok'); BU[nom]=nuevo
    e=q.Save3(1,0,0); print(os.path.basename(nuevo),e,'tb',q.Extension.ToolboxPartType); sw.CloseDoc(q.GetTitle())
import math
TAB={'M8':(8,13,5.3,.6,.4,6.619,1.25,6.8,6.8,(45,)),'M12':(12,18,7.5,.6,.6,10.072,1.75,10.2,10.8,(40,)),'M16':(16,24,10,.8,.6,13.797,2.,14.,14.8,(35,40,45,60))}
for M,(D_,s_,kh,bh,rf,mn,ad,td,mt,Ls) in TAB.items():
    genera(HB+r'\hex screw gradeab_iso.sldprt',HB+rf'\ISO 4017 - {M}.SLDPRT',[(f'ISO 4017 - {M} x {L}',f'ISO 4017 - {M} x {L}'+(' - 8.8' if M=='M16' else ''),{'Diameter@BodySke':D_,'Minor_dia@BodySke':mn,'Advance@BodySke':ad,'Length@BodySke':L,'Width_flats@Sketch1':s_,'Head_ht@BaseHead':kh,'Bearing_ht@Sketch4':bh,'Fillet_radius@HeadFillet':rf,'Head_ch_ang@Sketch3':30,'Body_ch_ang@BodySke':45}) for L in Ls])
print(round(time.time()-t,1))

t=time.time()
genera(HN+r'\hex nut style 1 gradeab_iso.sldprt',HN+r'\ISO 4032 - M16.SLDPRT',[('ISO 4032 - M16','Tuerca M16 ISO 4032',{'Width_flats@BaseNutSke':24,'Thread_major@ThreadCosmetic':16,'Tap_drill@BaseNutSke':14,'Thickness@BaseNut':14.8,'Bearing_ht@Sketch4':.8,'Advance@ThdSchSke':2})],{'Bearing-Face':False,'Double-Chamfer':False})
for M,(di,de_,e_) in {'M8':(8.4,16,1.6),'M12':(13,24,2.5),'M16':(17,30,3)}.items():
    genera(WA+r'\plain washer normal grade a_iso.sldprt',WA+rf'\ISO 7089 - {M}.SLDPRT',[(f'ISO 7089 - {M}',f'Arandela {M} ISO 7089',{'Inside_dia@Sketch1':di,'Outside_dia@Sketch1':de_,'Thickness@Sketch1':e_})])
genera(RI+r'\circlip for shafts normal_din.sldprt',RI+r'\DIN 471 - 80 x 2.5.SLDPRT',[('Circlip DIN 471 - 80 x 2.5','Anillo elástico DIN 471 - 80 x 2.5',{'GrooveDia@BodySke':76.5,'LargeSection@Clipboard':7.4,'Thickness@Body':2.5,'LugSection@Clipboard':8.6,'HoleDia@Clipboard':3,'ShaftDia@Clipboard':80})],{'Notch':True,'Unlug':True})
print(round(time.time()-t,1))

