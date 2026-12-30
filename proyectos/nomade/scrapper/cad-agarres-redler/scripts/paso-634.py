def sueltos(p,n,borra=False):
    s=como('ISketch',croquis_de(p)[n].GetSpecificFeature2()); E=[]
    for q in map(lambda x:como('ISketchSegment',x),s.GetSketchSegments()):
        l=como('ISketchLine',q) if q.GetType()==0 else como('ISketchArc',q); E+=[(l.GetStartPoint2().X,l.GetStartPoint2().Y),(l.GetEndPoint2().X,l.GetEndPoint2().Y)]
        if q.GetType()==1: E.append((l.GetCenterPoint2().X,l.GetCenterPoint2().Y))
    r=[]
    for z in map(lambda x:como('ISketchPoint',x),s.GetSketchPoints2() or ()):
        if min(math.dist((z.X,z.Y),e) for e in E)>1e-6: r.append(z)
    print(n,'puntos sueltos',[(round(z.X*1000,3),round(z.Y*1000,3),z.Status if hasattr(z,'Status') else '',[como('ISketchRelation',x).GetRelationType() for x in (z.GetRelations() or ())]) for z in r]); return r
sueltos(p2,'Contorno')
for f in cp.operaciones(p2):
    if f.GetTypeName2()=='HoleWzd':
        d=f.GetFirstDisplayDimension()
        while d is not None: m=como('IDimension',como('IDisplayDimension',d).GetDimension2(0)); print(f.Name,m.Name,round(m.SystemValue*1000,3)); d=f.GetNextDisplayDimension(d)
