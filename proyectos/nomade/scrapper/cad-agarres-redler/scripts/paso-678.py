_t=open(r'C:\ingenieria-carro\proyectos\nomade\scrapper\cad-carro-v9\scripts\grabar.py',encoding='utf-8').read(); _t=_t.replace('InsertSketchText(P0[0] / 1000, P0[1] / 1000','InsertSketchText(A[0] / 1000, A[1] / 1000'); assert 'A[0] / 1000, A[1]' in _t; exec(_t,globals()); _z=zona
def rehacer(cod,ax,h,el):
    """ax: eje de la normal; el: eje a lo largo del texto (el x del croquis)."""
    global zona
    mn,mx,m,H=MJ[(cod,ax,1)]; H2=MJ[(cod,ax,-1)][3]; H=np.minimum(H,H2); m=m&MJ[(cod,ax,-1)][2]; ej=[i for i in range(3) if i!=ax]; L_=[x for x in lugares(m,H,mn,mx,ax,1.0*h*len(cod)/1000,h/1000,.002) if x[1]=='xyz'[el]]; print(cod,h,L_)
    if not L_: return
    q=[v/1000 for v in map(float,L_[0][2])]; q[ax]=float(mx[ax]); d=como('IModelDoc2',sw.OpenDoc6(RL(rf'.* - {cod}\.SLDPRT'),1,1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(d.GetTitle(),False,2,0)
    d.ClearSelection2(True); [f.Select2(True,0) for f in feats(d) if 'Grabado' in f.Name or f.Name=='Sketch7']; print(' borra',d.Extension.DeleteSelection2(1),[f.Name for f in feats(d) if f.GetTypeName2()=='ProfileFeature'])
    zona=lambda *a_: (q,el)
    try: grabar(d,cod,float(h),1)
    finally: zona=_z
    f=next(x for x in feats(d) if x.Name=='Croquis Grabado'); f.Select2(False,0); d.BlankSketch(); d.ClearSelection2(True); g=next(x for x in feats(d) if x.GetTypeName2() in('ICE','Cut') and x.Name not in('Contorno',) and 'rabado' in x.Name) if any('rabado' in x.Name and x.GetTypeName2()!='ProfileFeature' for x in feats(d)) else None
    print(' ',[(x.Name,x.GetTypeName2(),x.Visible) for x in feats(d)][-3:],errores(d),d.Save3(1,0,0)[0])
    _,a,b=grabado_en(cod); I0=((a[ej]-mn[ej])/PASO).round().astype(int); I1=((b[ej]-mn[ej])/PASO).round().astype(int)+1; s_=np.s_[I0[0]:I1[0],I0[1]:I1[1]]; print('  caja',(a*1000).round(1),(b*1000).round(1),'libre',round(float(H[s_].min())*1000,1),'en cara',bool(m[s_].all()))
rehacer('EN18',0,8,2); rehacer('EN20',0,12,2); rehacer('EN7',2,12,0)
