import gmsh,sys
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); g=gmsh.model.geo
for nom,x,L,z,n in(('A',0,20,0,8),('B',5,10,10,4)):
    s=[g.addPoint(x,0,z),g.addPoint(x+L,0,z),g.addPoint(x+L,10,z),g.addPoint(x,10,z)]
    l=[g.addLine(s[i],s[(i+1)%4]) for i in range(4)]
    for i,m in zip(l,(n,4,n,4)): g.mesh.setTransfiniteCurve(i,m+1)
    f=g.addPlaneSurface([g.addCurveLoop(l)]); g.mesh.setTransfiniteSurface(f); g.mesh.setRecombine(2,f)
    e=g.extrude([(2,f)],0,0,10,[4],recombine=True); g.synchronize()
    for d,t,k in((3,e[1][1],nom),(2,f,nom+'0'),(2,e[0][1],nom+'1')): gmsh.model.setPhysicalName(d,gmsh.model.addPhysicalGroup(d,[t]),k)
gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); gmsh.write(sys.argv[1])
