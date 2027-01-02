t=time.time()
busc=lambda pat: next(z for z in TODO if re.search(pat,z.Name2))
def carasde(y): return [como('IFace2',F) for b in y.GetBodies2(0) for F in como('IBody2',b).GetFaces()]
def dmin(y1,y2,m=60):
    b1,b2=cj(y1),cj(y2); best=(1e9,)
    c=lambda F: F
    A_=carasde(y1); B_f=carasde(y2)
    for F in A_:
        for G_ in B_f:
            r=K.ClosestDistance(F,G_,None,None) if 0 else K.ClosestDistance(F,G_)
            v=r[0] if isinstance(r,tuple) else r
            if v is not None and v>=0 and v*1000<best[0]: best=(round(v*1000,3),r[1:] if isinstance(r,tuple) else None)
    return best,len(A_),len(B_f)
e20,e21,e18,e19,e7=[busc(p) for p in ('EN20-1$','EN21-1$','EN18-3$','EN19-5$','EN7-1$')]
en1=busc('EN1-2$'); an=busc('10.06.08.01 - Anclaje 4xM20-5$'); di=busc(r'Lateral-1/10.04.01.01 - 50x50x4.75-1$') if any(re.search(r'Lateral-1/10.04.01.01 - 50x50x4.75-1$',z.Name2) for z in TODO) else busc('Lateral-1/.*50x50x4.75-1$')
for n,a_,b_ in (('rama-anclaje',e20,an),('supl-anclaje',e21,an),('supl-EN1',e21,en1),('rama-diagonal',e20,di),('rama-EN1',e20,en1)): print(n,dmin(a_,b_),round(time.time()-t))
