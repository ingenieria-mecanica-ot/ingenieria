import pickle
N='10.04 - Carro Redler.SLDASM'
MESH={}; INST={}
def malla(c):
    k=(c.GetPathName(),c.ReferencedConfiguration)
    if k in MESH: return
    bs=c.GetBodies3(0)[0] if isinstance(c.GetBodies3(0),tuple) else c.GetBodies3(0)
    T=[]
    for b in bs or ():
        for f in como('IBody2',b).GetFaces() or ():
            f=como('IFace2',f); t=f.GetTessTriangles(True); s=como('ISurface',f.GetSurface())
            T.append((bool(s.IsPlane()),tuple(f.Normal),list(t or ())))
    MESH[k]=T
for g in ('Recorrido','Tensores'):
    sw.CloseAllDocuments(True); d,e,w=sw.OpenDoc6(RAIZ+'\\'+N,2,3,'',0,0); ocultar(); m=como('IModelDoc2',d); asm=como('IAssemblyDoc',m)
    if g!='Recorrido': m.ShowConfiguration2(g)
    asm.ResolveAllLightWeightComponents(False); L=[]
    for c in asm.GetComponents(False):
        c=como('IComponent2',c); p=c.GetPathName()
        if p.upper().endswith('ASM') or c.GetSuppression2()==0 or c.IsHidden(True) and False: continue
        if '\\10.06 - Redler\\' in p and '10.06.08' not in p: continue
        if 'LENTAX' in p: continue
        malla(c); L.append((c.Name2,p,c.ReferencedConfiguration,list(como('IMathTransform',c.Transform2).ArrayData)))
    INST[g]=L; print(g,len(L),'mallas',len(MESH),'fuera',{x[1] for x in L if not x[1].startswith(RAIZ)},vis(),flush=True)
sw.CloseAllDocuments(True)
pickle.dump((MESH,INST),open(r'C:\ingenieria\carro-uniones-20261228\_control\malla.pkl','wb'))
