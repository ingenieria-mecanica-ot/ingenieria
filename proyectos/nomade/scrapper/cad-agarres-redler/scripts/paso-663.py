sw.CloseAllDocuments(True); us2=[os.path.basename(a_) for a_ in asm_ if any('en6.sldprt' in z.lower() and '10.04.05' in z for z in (sw.GetDocumentDependencies2(a_,False,True,False) or ())[1::2])]; print('usan EN6',us2); assert not us2
os.replace(DI+r'\10.04.05.01 - EN6.SLDPRT',APA+r'\10.04.05.01 - EN6.SLDPRT')
A_=abre(FS); A_.ShowConfiguration2('Derecho cilindro')
for v,n in ((7,'iso'),(4,'lado')): cap(A_,f'PROPUESTA-superior-{n}',v)
A_.ShowNamedView2('',7); como('IModelView',A_.ActiveView).RotateAboutCenter(0,math.pi*.62); A_.ViewZoomtofit2(); g=SAL_+r'\PROPUESTA-superior-dentro.bmp'; A_.SaveBMP(g,1600,1200); Image.open(g).save(g[:-3]+'png'); os.remove(g); sw.CloseAllDocuments(True)
K=carro(CR,'Pistones'); dCt=next(m for m in mates_f(K) if m.Name=='Cilindros - tope 539 a 639'); dC=como('IDimension',como('IDisplayDimension',dCt.GetFirstDisplayDimension()).GetDimension2(0)); vC0=dC.SystemValue
CLc={i:(next(y for y in comps(K) if f'cuerpo-{i}' in y.Name2),next(y for y in comps(K) if f'vastago-{i}' in y.Name2)) for i in '12'}
for L_ in (639,539):
    print(pos_(L_),mal(K)); r=choques2(K); print('choques agarres',{k[:2]:v for k,v in r.items() if v>.5 and re.search(r'EN\d|EP[12]|7412|7414|7416|471 - 40',str(k[:2])) and not (re.search('7412',str(k[:2])) and re.search('7414',str(k[:2])))},'otros',{k[:2]:v for k,v in r.items() if v>50 and not re.search(r'EN\d|EP[12]|741|471',str(k[:2]))} if L_==639 else '')
    f=STP+rf'\10.04 - Carro Redler - Pistones - cilindros a {L_}.STEP'; K.ClearSelection2(True); print(K.SaveAs3(f,0,1),round(os.path.getsize(f)/1e6,2),'MB')
print(dC.SetSystemValue3(vC0,1,None)); K.EditRebuild3(); print(largos(),errores(K),round(como('IMassProperty',K.Extension.CreateMassProperty()).Mass,2),K.Save3(1,0,0)); sw.CloseAllDocuments(True)
a,b=arb(LO),arb(HO); print('nuevos',sorted(set(a)-set(b)),'\nsalen',sorted(set(b)-set(a)),'\ncambian',[os.path.basename(k) for k in a if k in b and a[k]!=b[k]])
