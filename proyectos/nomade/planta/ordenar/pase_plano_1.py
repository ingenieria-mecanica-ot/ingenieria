exec(open(r'C:\ingenieria\planta-20261230\guiones\arranque.py',encoding='utf-8').read(),globals()); t=time.time()
PI='10.00-Planta de Acopio\\10.00.03 - Plano de planta.SLDPRT'; KP=PA+'pase-plano\\'; RG=r'C:\ingenieria\respaldo-G-20261231-antes-plano'+'\\'; STG=KP+'para-G\\10.00 - Planta de Acopio.SLDASM'
def foto(p,cfg=''):
    """Abre en frío y solo lectura: aviso, configuración, estado, posiciones, visibles, errores, relaciones, archivos fuera de G:."""
    sw.CloseAllDocuments(True); h=S1(p); t=time.time(); r=sw.OpenDoc6(p,2,3,cfg,0,0); q=como('IModelDoc2',r[0]); ocultar(); c=como('IConfiguration',q.ConfigurationManager.ActiveConfiguration); LM=[g for f in cp.operaciones(q) if f.GetTypeName2()=='MateGroup' for g in subs(f)]
    V=set()
    def rec(k):
        for x in (k.GetChildren() or ()): x=como('IComponent2',x); V.add((x.GetPathName(),x.GetSuppression2()!=0)); rec(x)
    rec(como('IComponent2',c.GetRootComponent3(False)))
    return q,dict(aviso=r[1:],conf=c.Name,estado=[s.strip() for s in c.GetDisplayStates()],pos=pos(q),vis=sorted(y.Name2 for y in hij(q) if y.GetSuppression2()!=0 and not y.IsHidden(False)),err=errores(q),rel=len(LM),relmal=[g.Name for g in LM if g.IsSuppressed() or g.GetErrorCode2()[0]],fijos=[y.Name2 for y in hij(q) if y.IsFixed()],fuera=sorted({os.path.dirname(a) for a,_ in V if not a.startswith('G:')}),faltan=[a for a,s in V if s and not os.path.exists(a)][:5],archivos=len(V),igual=S1(p)==h,seg=round(time.time()-t))
q,A0=foto(GG+PGM); print('HOY',{k:v for k,v in A0.items() if k!='pos'},len(A0['pos'])); sw.CloseAllDocuments(True)
# respaldo del maestro y pieza nueva
assert S1(GG+PGM).startswith('bcf290a51e') and not os.path.exists(GG+PI)
os.makedirs(os.path.dirname(RG+PGM),exist_ok=True); shutil.copy2(GG+PGM,RG+PGM); assert S1(RG+PGM)==S1(GG+PGM)
print('pieza depende de',dps(KP+'10.00.03 - Plano de planta.SLDPRT')); shutil.copyfile(KP+'10.00.03 - Plano de planta.SLDPRT',GG+PI); assert S1(GG+PI)==S1(KP+'10.00.03 - Plano de planta.SLDPRT')
os.makedirs(os.path.dirname(STG),exist_ok=True); shutil.copyfile(PF if 'PF' in globals() else KP+'10.00 - Planta de Acopio.SLDASM',STG)
for x in [x for x in dps(STG) if not x.startswith('G:')]: print('repunta',x,sw.ReplaceReferencedDocument(STG,x,GG+PI))
print('deps fuera de G:',[x for x in dps(STG) if not x.startswith('G:')],'total',len(dps(STG)),'| G: antes',len(dps(GG+PGM)),round(time.time()-t))
