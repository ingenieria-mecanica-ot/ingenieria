def cil(p):
    r=[]
    for b in como('IPartDoc',p).GetBodies2(0,False):
        for F in como('IBody2',b).GetFaces():
            s=como('ISurface',como('IFace2',F).GetSurface())
            if s.IsCylinder(): c=s.CylinderParams; r.append((round(c[6]*2000,2),round(c[0]*1000,2),round(c[1]*1000,2)))
    return sorted(set(r))
a0=cil(p2); v0=vol(p2); print(len(a0),[x for x in a0 if x[0]>20 and x[0]<42])
sw.ActivateDoc3(p2.GetTitle(),False,2,0); p2.ClearSelection2(True); croquis_de(p2)['Contorno'].Select2(False,0); p2.EditSketch(); p2.ClearSelection2(True)
[z.Select4(True,None) for z in sueltos(p2,'Contorno')]; p2.EditDelete(); p2.SketchManager.InsertSketch(True); p2.ForceRebuild3(False); verk(p2,'Contorno'); print(errores(p2),round(vol(p2)-v0,2),cil(p2)==a0)
f=next(x for x in cp.operaciones(p2) if x.Name=='Pivote'); m=como('IDimension',como('IDisplayDimension',f.GetFirstDisplayDimension()).GetDimension2(0)); print(m.Name,m.SetSystemValue3(.041,2,None)); p2.ForceRebuild3(False); print(errores(p2),round(vol(p2),1),[x for x in cil(p2) if 40<x[0]<42])
