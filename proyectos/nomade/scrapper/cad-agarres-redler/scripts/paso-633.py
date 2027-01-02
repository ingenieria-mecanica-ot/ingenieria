def verk(p,n):
    s=como('ISketch',croquis_de(p)[n].GetSpecificFeature2()); print(n,'estado',s.GetConstrainedStatus())
    for q in map(lambda x:como('ISketchSegment',x),s.GetSketchSegments() or ()):
        R=[(como('ISketchRelation',r).GetRelationType()) for r in (q.GetRelations() or ())]
        if q.GetType()==0: l=como('ISketchLine',q); a,b=l.GetStartPoint2(),l.GetEndPoint2(); g=[round(v*1000,2) for v in (a.X,a.Y,b.X,b.Y)]
        else: l=como('ISketchArc',q); a,b=l.GetStartPoint2(),l.GetEndPoint2(); c=l.GetCenterPoint2(); g=['arco',round(l.GetRadius()*1000,2)]+[round(v*1000,2) for v in (c.X,c.Y,a.X,a.Y,b.X,b.Y)]
        print('  ',q.ConstructionGeometry,q.Status,g,R)
    d=croquis_de(p)[n].GetFirstDisplayDimension()
    while d is not None: dd=como('IDisplayDimension',d); m=como('IDimension',dd.GetDimension2(0)); print('   cota',m.Name,round(m.SystemValue*1000,3)); d=croquis_de(p)[n].GetNextDisplayDimension(d)
verk(p2,'Contorno'); verk(p2,'Posiciones Bulones') if 'Posiciones Bulones' in croquis_de(p2) else print(list(croquis_de(p2)))
hoy_=como('IModelDoc2',sw.OpenDoc6(r'C:\ingenieria\agarres-redler-20261230\cad-hoy\10.04-Carro Redler\V_Actual\10.04.05\10.04.05.01 - Enganche inferior\10.04.05.01 - EN2.SLDPRT',1,3,'',0,0)[0]) if 0 else None
