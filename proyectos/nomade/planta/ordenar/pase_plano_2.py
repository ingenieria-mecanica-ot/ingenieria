t=time.time(); f0=lambda a,b:[k for k in a if k not in b or max(abs(u-v) for u,v in zip(a[k],b[k]))>1e-6]
def comp(n,A,B): print(n,{k:v for k,v in B.items() if k not in('pos','vis')},'movidos',f0(A['pos'],B['pos']),'nuevos',[k for k in B['pos'] if k not in A['pos']],'visibles igual que hoy',A['vis']==B['vis'],flush=True)
q,B0=foto(STG); comp('PRUEBA',A0,B0); sw.CloseAllDocuments(True)
ok=B0['aviso']==A0['aviso'] and B0['err']==[] and not B0['relmal'] and not B0['fuera'] and not f0(A0['pos'],B0['pos']) and B0['vis']==A0['vis'] and B0['conf']==A0['conf']
lk=[x for x in os.listdir(GG+'10.00-Planta de Acopio') if x.startswith('~$')]; print('ok',ok,'~$',lk,'maestro G: igual',S1(GG+PGM)==S1(RG+PGM))
assert ok and not lk and S1(GG+PGM)==S1(RG+PGM)
h=S1(STG); shutil.copyfile(STG,GG+PGM); print('copiado',S1(GG+PGM)==h,h[:10],'pieza',S1(GG+PI)==S1(KP+'10.00.03 - Plano de planta.SLDPRT'))
csv.writer(open(RG+'sha1.csv','w',newline='',encoding='utf-8-sig')).writerows([('archivo','sha1 anterior','sha1 nuevo'),(PGM,S1(RG+PGM),h),(PI,'(no existía)',S1(GG+PI))])
q,B1=foto(GG+PGM); comp('G: LIVIANA',A0,B1)
Q_=como('IConfiguration',q.ConfigurationManager.ActiveConfiguration)
for s in Q_.GetDisplayStates():
    Q_.ApplyDisplayState(s); q.ClearSelection2(True); q.ShowNamedView2('',5); print(s.strip(),'->',len([1 for y in hij(q) if y.GetSuppression2()!=0 and not y.IsHidden(False)]),'visibles; plano',[not y.IsHidden(False) for y in hij(q) if 'Plano de planta' in y.Name2],'| imagen',cap(q,'pase-'+re.sub(r'\W+','-',s.strip())))
sw.CloseAllDocuments(True); print('G: sin cambios al cerrar',S1(GG+PGM)==h,round(time.time()-t))
