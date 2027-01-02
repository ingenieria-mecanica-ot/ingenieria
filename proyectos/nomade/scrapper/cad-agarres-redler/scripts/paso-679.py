for cod in ('EN18','EN20','EN7'):
    d=grabado_en(cod)[0]; sw.ActivateDoc3(d.GetTitle(),False,2,0)
    for f in [x for x in feats(d) if x.GetTypeName2()=='ProfileFeature' and (x.Name.startswith('Sketch') or x.Name=='Croquis Grabado')]:
        if not f.GetChildren(): n=f.Name; d.ClearSelection2(True); f.Select2(False,0); print(cod,'borra',n,d.Extension.DeleteSelection2(0))
    d.ForceRebuild3(False); print(cod,[(x.Name,x.Visible) for x in feats(d) if x.GetTypeName2() in('ProfileFeature','ICE','Cut')],errores(d),d.Save3(1,0,0))
    _,a,b=grabado_en(cod); print((a*1000).round(1),(b*1000).round(1))
for F_,cs in ((FI,CI),(FS,CS)): A_=abre(F_); control(A_,cs); print(A_.Save3(1,0,0))
W=[]
for F_,cs in ((FI,CI),(FS,CS)):
    A_=abre(F_)
    for cf in cs:
        for ang in (0,math.pi):
            A_.ShowConfiguration2(cf); A_.ShowNamedView2('',7); como('IModelView',A_.ActiveView).RotateAboutCenter(0,ang); A_.ViewZoomtofit2(); g=SAL_+r'\_v.bmp'; A_.SaveBMP(g,1100,850); W.append(Image.open(g).convert('RGB').resize((1100,850))); os.remove(g)
M=Image.new('RGB',(4400,1700)); [M.paste(w_,(1100*(i%4),850*(i//4))) for i,w_ in enumerate(W)]; M.save(SAL_+r'\codigos-grabados.png'); [os.remove(x) for x in glob.glob(SAL_+r'\_ver-*')]
