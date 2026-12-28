"""Pasa el sólido 3D de un DXF de Lentax (ACIS binario) a .brep para medirlo. Uso: python3 dxf_a_brep.py <archivo.dxf> <salida.brep>
Con 3D_F3T2_90_BH_HB5.dxf (28 dic 2026) convierte 4477 de 4661 caras; el resto se informa y se omite."""
import math,collections,sys,time
import ezdxf
from ezdxf.acis import sab
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Ax3
from OCP.Geom import *
from OCP.TColgp import TColgp_Array1OfPnt,TColgp_Array2OfPnt
from OCP.TColStd import *
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.ShapeFix import ShapeFix_Face,ShapeFix_Wire
from OCP.ShapeAnalysis import ShapeAnalysis_Surface
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound,TopoDS,TopoDS_Vertex
from OCP.BRepTools import BRepTools
from OCP.TopTools import TopTools_ListOfShape
E=sab.parse_sab(next(e.sab for e in ezdxf.readfile(sys.argv[1]).modelspace() if e.dxftype()=='3DSOLID')).entities
isp=lambda t: hasattr(t.value,'name')
def kid(e,s): return next((t.value for t in e.data if isp(t) and s in t.value.name and t.value.name!='null-ptr'),None)
def P(v): return gp_Pnt(*[float(x) for x in v])
def nub(vals,i,rat):
    deg=vals[i]; n=vals[i+2]; i+=3; k=[];m=[]
    for _ in range(n): k.append(vals[i]);m.append(vals[i+1]);i+=2
    m[0]+=1;m[-1]+=1; nc=sum(m)-deg-1; pt=[]
    w=4 if rat else 3
    for _ in range(nc): pt.append(vals[i:i+w]); i+=w
    A=TColgp_Array1OfPnt(1,nc); W=TColStd_Array1OfReal(1,nc); K=TColStd_Array1OfReal(1,n); M=TColStd_Array1OfInteger(1,n)
    for j,q in enumerate(pt,1): A.SetValue(j,P(q[:3])); W.SetValue(j,q[3] if rat else 1.)
    for j in range(n): K.SetValue(j+1,k[j]); M.SetValue(j+1,m[j])
    return Geom_BSplineCurve(A,W,K,M,deg)
def curve(c):
    v=[t.value for t in c.data]
    if c.name=='straight-curve': return Geom_Line(P(v[1]),gp_Dir(*v[2]))
    if c.name=='ellipse-curve':
        R=math.dist(v[3],(0,0,0)); ax=gp_Ax2(P(v[1]),gp_Dir(*v[2]),gp_Dir(*v[3])); r=abs(v[4])
        return Geom_Circle(ax,R) if abs(r-1)<1e-9 else Geom_Ellipse(ax,R,R*r)
    v=res(v); s=[x if isinstance(x,str) else None for x in v]
    k=next(i for i,x in enumerate(s) if x in('nubs','nurbs')); return nub(v,k+1,s[k]=='nurbs')
def surf(q):
    v=[t.value for t in q.data]
    if q.name=='plane-surface': return Geom_Plane(gp_Ax3(P(v[1]),gp_Dir(*v[2])))
    if q.name=='sphere-surface': return Geom_SphericalSurface(gp_Ax3(P(v[1]),gp_Dir(*v[4])),abs(v[2]))
    if q.name=='torus-surface': return Geom_ToroidalSurface(gp_Ax3(P(v[1]),gp_Dir(*v[2])),abs(v[3]),abs(v[4]))
    if q.name=='cone-surface':
        a=gp_Ax3(P(v[1]),gp_Dir(*v[2]),gp_Dir(*v[3])); R=math.dist(v[3],(0,0,0)); s=v[7];c=v[8]
        return Geom_CylindricalSurface(a,R) if abs(s)<1e-9 else Geom_ConicalSurface(a,math.atan(s/c),R)
    v=res(v); s=[x if isinstance(x,str) else None for x in v]; k=next(i for i,x in enumerate(s) if x in('nubs','nurbs')); rat=s[k]=='nurbs'
    du,dv=v[k+1],v[k+2]; i=k+3
    if rat: i+=1
    i+=4; nu,nv=v[i],v[i+1]; i+=2
    def kn(n,i):
        a=[];m=[]
        for _ in range(n): a.append(v[i]);m.append(v[i+1]);i+=2
        m[0]+=1;m[-1]+=1; return a,m,i
    ku,mu,i=kn(nu,i); kv,mv,i=kn(nv,i); a=sum(mu)-du-1;b=sum(mv)-dv-1; w=4 if rat else 3
    A=TColgp_Array2OfPnt(1,a,1,b); W=TColStd_Array2OfReal(1,a,1,b)
    for jv in range(1,b+1):
        for ju in range(1,a+1): A.SetValue(ju,jv,P(v[i:i+3])); W.SetValue(ju,jv,v[i+3] if rat else 1.); i+=w
    def r(a): x=TColStd_Array1OfReal(1,len(a)); [x.SetValue(j,float(q)) for j,q in enumerate(a,1)]; return x
    def z(a): x=TColStd_Array1OfInteger(1,len(a)); [x.SetValue(j,q) for j,q in enumerate(a,1)]; return x
    return Geom_BSplineSurface(A,W,r(ku),r(kv),z(mu),z(mv),du,dv)
SUB=[]                                        # definiciones de subtipo en orden de archivo, para resolver 'ref n'
for q in E:
    v=[t.value for t in q.data]; g=[t.tag for t in q.data]
    for i in range(len(g)-1):
        if g[i]==15 and v[i+1]!='ref': SUB.append(v[i:])
def res(v):
    i=next((i for i,x in enumerate(v) if isinstance(x,str)),None)
    return SUB[v[i+1]] if i is not None and v[i]=='ref' else v
vc={}
def vert(w):
    if id(w) not in vc:
        q=next(t.value for t in w.data if isp(t) and t.value.name=='point').data[1].value; x=TopoDS_Vertex(); BRep_Builder().MakeVertex(x,P(q),.02); vc[id(w)]=x
    return vc[id(w)]
ec={}
def edge(e):
    if id(e) in ec: return ec[id(e)]
    d=e.data; C=next((t.value for t in d if isp(t) and t.value.name.endswith('-curve')),None)
    if C is None: ec[id(e)]=None; return None
    t0,t1=float(d[2].value),float(d[4].value); c=curve(C); V=[vert(d[1].value),vert(d[3].value)]
    if C.name=='straight-curve': k=math.dist(C.data[2].value,(0,0,0)); t0*=k; t1*=k
    if C.name=='intcurve-curve' and C.data[1].value: t0,t1,V=-t1,-t0,V[::-1]
    if isinstance(c,Geom_BSplineCurve):
        f,l=c.FirstParameter(),c.LastParameter(); t0=min(max(t0,f),l); t1=min(max(t1,f),l)
    m=BRepBuilderAPI_MakeEdge(c,V[0],V[1],t0,t1); r=m.Edge(); ec[id(e)]=r; return r
def loops(f):
    l=kid(f,'loop'); out=[]
    while l is not None and l.name=='loop':
        c0=kid(l,'coedge'); c=c0; L=TopTools_ListOfShape(); n=0; k=0
        while True:
            e=edge(c.data[4].value)
            if e is not None: L.Append(e); k+=1
            c=c.data[1].value; n+=1
            if c is c0 or n>5000: break
        if k: out.append(L)
        nx=l.data[1].value; l=nx if getattr(nx,'name','')=='loop' else None
    return out
if __name__=='__main__':
    B=BRep_Builder(); C=TopoDS_Compound(); B.MakeCompound(C); bad=collections.Counter(); ok=0; t=time.time()
    for f in E:
        if f.name!='face': continue
        s=kid(f,'surface')
        try:
            g=surf(s); ws=[]
            for L in loops(f):
                m=BRepBuilderAPI_MakeWire(); m.Add(L); ws.append(m.Wire())
            mf=BRepBuilderAPI_MakeFace(g,1e-4) if not ws else BRepBuilderAPI_MakeFace(g,ws[0],True)
            for w in ws[1:]: mf.Add(w)
            x=ShapeFix_Face(mf.Face()); x.FixOrientation(); x.Perform(); r=x.Result(); B.Add(C,r); ok+=1
        except Exception as ex: bad[s.name+' '+type(ex).__name__+str(ex)[:50]]+=1
    print(ok,bad.most_common(8),round(time.time()-t)); BRepTools.Write_s(C,sys.argv[2])
