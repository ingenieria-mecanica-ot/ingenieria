d=grabado_en('EN2')[0]; sw.ActivateDoc3(d.GetTitle(),False,2,0); c=croquis_de(d)['Croquis Grabado']; dd=c.GetFirstDisplayDimension()
while dd is not None:
    x=como('IDimension',como('IDisplayDimension',dd).GetDimension2(0)); print(x.Name,x.SystemValue)
    if x.Name.startswith('Largo'): print(x.SetSystemValue3(.048,2,None))
    dd=c.GetNextDisplayDimension(dd)
for cf in ('EN2-I','EN2'):
    d.ShowConfiguration2(cf); d.ForceRebuild3(False); _,a,b=grabado_en('EN2'); print(cf,(a*1000).round(1),(b*1000).round(1),errores(d),round(vol(d),1)); d.ShowNamedView2('',5 if cf=='EN2' else 1); d.ViewZoomtofit2(); g=SAL_+r'\_v.bmp'; d.SaveBMP(g,1400,1100); Image.open(g).save(rf'C:\ingenieria\agarres-redler-20261230\_apartado\{cf}.png'); os.remove(g)
d.ClearSelection2(True); print(d.Save3(1,0,0))
