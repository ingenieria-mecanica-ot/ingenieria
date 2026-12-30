def contra_dxf(y,k,fu):
    A=como('IMathTransform',y.Transform2).ArrayData; R_=np.array(A[:9]).reshape(3,3); T_=np.array(A[9:12]); F=max((como('IFace2',F) for b in y.GetBodies2(0) for F in como('IBody2',b).GetFaces() if como('ISurface',como('IFace2',F).GetSurface()).IsPlane()),key=lambda f:f.GetArea())
    P=np.array(F.GetTessTriangles(True)).reshape(-1,3); Q=(P@R_+T_)*1000; loc0=[tuple(round(float(v),3) for v in fu(q)) for q in Q]; ce=collections.Counter(tuple(sorted((loc0[i+a],loc0[i+b]))) for i in range(0,len(loc0),3) for a,b in ((0,1),(1,2),(0,2))); loc=[p for e,n in ce.items() if n==1 for p in e]
    H=ge.huecos(k); B=ge.lazo(k); m=0
    def ds(p,a,b): u=(b[0]-a[0],b[1]-a[1]); L=u[0]**2+u[1]**2; s=0 if L<1e-12 else max(0,min(1,((p[0]-a[0])*u[0]+(p[1]-a[1])*u[1])/L)); return math.dist(p,(a[0]+s*u[0],a[1]+s*u[1]))
    peor=(0,)
    for q in set((round(a,3),round(b,3)) for a,b in loc):
        d=min([min(ds(q,a,b) for a,b in zip(B,B[1:]+B[:1]))]+[abs(math.dist(q,h[:2])-h[2]/2) for h in H])
        if d>peor[0]: peor=(round(d,3),q)
    ar=ge.area(B)-sum(math.pi*h[2]**2/4 for h in H); print(k,'vértice más alejado del DXF',peor,'| área cara',round(F.GetArea()*1e6,1),'DXF',round(ar,1),'| agujeros DXF',len(H),'| espesor',round(min(caja(como('IModelDoc2',y.GetModelDoc2()))[i+3]-caja(como('IModelDoc2',y.GetModelDoc2()))[i] for i in range(3)),3))
fi=lambda q:(q[2],q[1]); fs=lambda q:(q[1]-39.373,q[2]+286.276)
for k in ('EN2','EN20','EN21'): contra_dxf(next(y for y in comps(I) if re.search(k+'-1$',y.Name2)),k,fi)
for k in ('EN7','EN18','EN19'): contra_dxf(next(y for y in comps(S) if re.search(k+r'-\d+$',y.Name2) and y.GetSuppression2()),k,fs)