import hashlib
for cod in ('EN18','EN20'):
    d=grabado_en(cod)[0]; f=next(x for x in feats(d) if x.Name=='Sketch6'); f.Name='Croquis Grabado'; print(f.Name,d.Save3(1,0,0)[0])
d=grabado_en('EN2')[0]
for cf in ('EN2-I','EN2'):
    d.ShowConfiguration2(cf); d.EditRebuild3(); _,a,b=grabado_en('EN2'); print(cf,(a*1000).round(1),(b*1000).round(1),[como('ISketchText',t).Text for f in feats(d) if f.Name=='Croquis Grabado' for t in (como('ISketch',f.GetSpecificFeature2()).GetSketchTextSegments() or ())])
sw.CloseAllDocuments(True)
K=carro(CR,'Pistones') if 'CR' in globals() else carro(glob.glob(LO+r'\10.04 - Carro Redler.SLDASM')[0],'Pistones')
dCt=next(m for m in mates_f(K) if m.Name=='Cilindros - tope 539 a 639'); dC=como('IDimension',como('IDisplayDimension',dCt.GetFirstDisplayDimension()).GetDimension2(0)); vC0=dC.SystemValue
CLc={i:(next(y for y in comps(K) if f'cuerpo-{i}' in y.Name2),next(y for y in comps(K) if f'vastago-{i}' in y.Name2)) for i in '12'}
for L_ in (639,539):
    print(pos_(L_)); r=choques2(K); print('choques agarres',{k[:2]:v for k,v in r.items() if v>.5 and re.search(r'EN\d|EP[12]|7412|7414|7416|471 - 40',str(k[:2])) and not (re.search('7412',str(k[:2])) and re.search('7414',str(k[:2])))})
    f=STP+rf'\10.04 - Carro Redler - Pistones - cilindros a {L_}.STEP'; K.ClearSelection2(True); print(K.SaveAs3(f,0,1),os.path.getsize(f),hashlib.md5(open(f,'rb').read()).hexdigest())
print(dC.SetSystemValue3(vC0,1,None)); K.EditRebuild3(); print(largos(),errores(K),round(como('IMassProperty',K.Extension.CreateMassProperty()).Mass,2),K.Save3(1,0,0)); sw.CloseAllDocuments(True)
a,b=arb(LO),arb(HO); print('nuevos',sorted(set(a)-set(b)),'\nsalen',sorted(set(b)-set(a)),'\ncambian',[os.path.basename(k) for k in a if k in b and a[k]!=b[k]])
GV=r'G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.04-Carro Redler\V_Actual'; g_=arb(GV); print('G vs hoy: faltan',sorted(set(b)-set(g_)),'sobran',sorted(set(g_)-set(b)),'distintos',[k for k in b if k in g_ and g_[k]!=b[k]]); print('~$',[os.path.join(r,x) for r,_,xs in os.walk(os.path.dirname(GV)) for x in xs if x.startswith('~')])
