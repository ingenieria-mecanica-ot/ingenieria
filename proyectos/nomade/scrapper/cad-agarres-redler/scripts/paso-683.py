import hashlib
def s1(f): return hashlib.sha1(open(f,'rb').read()).hexdigest()
sw.CloseAllDocuments(True); GV=r'G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.04-Carro Redler\V_Actual'; RB=r'C:\ingenieria\respaldo-G-20261230-antes-agarres\10.04-Carro Redler\V_Actual'; TMP=r'C:\ingenieria\agarres-redler-20261230\_apartado\para-G'
a,b=arb(LO),arb(HO); nue=sorted(set(a)-set(b)); sal=sorted(set(b)-set(a)); cam=sorted(k for k in a if k in b and a[k]!=b[k]); stp=[rf'Archivos Exportados\STEP\10.04 - Carro Redler - Pistones - cilindros a {L}.STEP' for L in (539,639)]
print(len(nue),len(sal),len(cam)); assert (len(nue),len(sal),len(cam))==(2,3,9) and all(re.search(r'EN20|EN21',x) for x in nue) and all(re.search(r'EN(5|6|16)\.SLDPRT',x) for x in sal)
lk=lambda: [os.path.join(r,x) for r,_,xs in os.walk(os.path.dirname(GV)) for x in xs if x.startswith('~$')]
g_={k:s1(GV+'\\'+k) for k in cam+sal}; assert all(g_[k]==s1(HO+'\\'+k) for k in g_),'G: cambió'; assert not any(os.path.exists(GV+'\\'+k) for k in nue); assert not lk(),lk()
# nadie más en G: usa las que salen
print('usan EN5/6/16 fuera de los agarres:',[os.path.basename(k) for k in b if k.lower().endswith('.sldasm') and k not in cam and any(os.path.basename(x) in str(sw.GetDocumentDependencies2(HO+'\\'+k,False,False,False)) for x in sal)])
def dep(f): return list(sw.GetDocumentDependencies2(f,False,False,False) or ())[1::2]
asm=[k for k in cam if k.lower().endswith('.sldasm')]
for k in asm:
    z=TMP+'\\'+os.path.basename(k); shutil.copy2(LO+'\\'+k,z); n=0
    for p in dict.fromkeys(dep(z)):
        if p.lower().startswith(LO.lower()+'\\'): q=GV+p[len(LO):]; ok=sw.ReplaceReferencedDocument(z,p,q); n+=bool(ok)
    print(os.path.basename(k),'cambiadas',n,'quedan locales',[p[-60:] for p in dep(z) if 'agarres-redler' in p.lower()],'otras',sorted({p[:45] for p in dep(z) if not p.startswith(GV)}))
