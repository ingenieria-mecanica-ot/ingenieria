assert not lk() and all(s1(GV+'\\'+k)==v for k,v in g_.items()) and not os.path.exists(RB)
for k in cam+sal+stp: z=RB+'\\'+k; os.makedirs(os.path.dirname(z),exist_ok=True); shutil.copy2(GV+'\\'+k,z); assert s1(z)==s1(GV+'\\'+k),k
print('respaldados',len(cam+sal+stp)); org_={k:(TMP+'\\'+os.path.basename(k) if k in asm else STP+'\\'+os.path.basename(k) if k in stp else LO+'\\'+k) for k in nue+cam+stp}
for k in [x for x in org_ if x not in asm]+asm: shutil.copyfile(org_[k],GV+'\\'+k); assert s1(GV+'\\'+k)==s1(org_[k]),k
for k in sal: assert s1(RB+'\\'+k)==g_[k]; os.remove(GV+'\\'+k)
print('copiados',len(org_),'apartados',len(sal)); des={k:s1(GV+'\\'+k) for k in org_}
RG=GV+r'\10.04 - Carro Redler.SLDASM'; sw.CloseAllDocuments(True); t=time.time(); r=sw.OpenDoc6(RG,2,3,'Pistones',0,0); K=como('IModelDoc2',r[0]); ocultar(); print('abre err/avisos',r[1:],round(time.time()-t)); 
Ld=como('IAssemblyDoc',K); T_=[como('IComponent2',z) for z in Ld.GetComponents(False)]; P_={y.GetPathName().lower() for y in T_ if y.GetSuppression2()}
print('piezas',len(T_),'archivos',len(P_),'fuera de G: y Toolbox',[p for p in P_ if not p.startswith(os.path.dirname(GV).lower()) and not p.startswith(r'c:\solidworks data')][:5],'no existen',[p for p in P_ if not os.path.exists(p)][:5],'EN5/6/16',[p for p in P_ if re.search(r'en(5|6|16)\.sldprt',p)])
print('errores',errores(K),'masa',round(como('IMassProperty',K.Extension.CreateMassProperty()).Mass,2))
K.ForceRebuild3(False); print('regenerado: errores',errores(K),'masa',round(como('IMassProperty',K.Extension.CreateMassProperty()).Mass,2)); sw.CloseAllDocuments(True); print('intactos',all(s1(GV+'\\'+k)==v for k,v in des.items()),'~$',lk())
