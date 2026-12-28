"""Malla del motorreductor Lentax desde el sólido 3D de su DXF (ACIS binario), en ejes de cabezal_3d.
Uso: python3 dxf_a_malla.py <3D_F2T3_90_BH_HB5.dxf> <salida.npz> [lentax.js]
Punta del centraje de la brida en z 907; eje de salida en (X0, 0). Informa las caras que no pudo mallar."""
import math,collections,sys,json,base64
import numpy as np
import ezdxf
from ezdxf.acis import sab
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Ax3
from OCP.Geom import *
from OCP.TColgp import TColgp_Array1OfPnt,TColgp_Array2OfPnt
from OCP.TColStd import *
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.ShapeFix import ShapeFix_Face
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound,TopoDS,TopoDS_Vertex
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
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
def pol(e,n=0):                                # puntos de una arista, en su sentido
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    a=BRepAdaptor_Curve(TopoDS.Edge_s(e)); t0,t1=a.FirstParameter(),a.LastParameter()
    n=1 if a.GetType().name=='GeomAbs_Line' else max(6,int(abs(t1-t0)/.25)) if a.GetType().name in('GeomAbs_Circle','GeomAbs_Ellipse') else 12
    return [(p.X(),p.Y(),p.Z()) for p in (a.Value(t0+(t1-t0)*k/n) for k in range(n+1))]
def tira(s,Ls):
    """Cara de cilindro, cono o toro que OCC no malla: se barre el ángulo y en cada paso se une el borde bajo con el alto."""
    v=[t.value for t in s.data]; o=np.array(v[1]); ax=np.array(v[2])/np.linalg.norm(v[2]); toro=s.name=='torus-surface'
    r0=np.array(v[5] if toro else v[3],float); r0/=np.linalg.norm(r0); r1=np.cross(ax,r0); C=[]
    for L in Ls:
        P_=[]
        for e in L:
            q=pol(e)
            if P_ and math.dist(P_[-1],q[0])>math.dist(P_[-1],q[-1]): q=q[::-1]
            elif not P_ and len(list(L))>1:
                n_=pol(list(L)[1])
                if min(math.dist(q[0],n_[0]),math.dist(q[0],n_[-1]))<min(math.dist(q[-1],n_[0]),math.dist(q[-1],n_[-1])): q=q[::-1]
            P_+=q if not P_ else q[1:]
        d=np.array(P_)-o; h=d@ax; u=np.unwrap(np.arctan2(d@r1,d@r0)); r=np.hypot(d@r0,d@r1)
        w=np.unwrap(np.arctan2(h,r-abs(v[3]))) if toro else h
        C.append((u,w,r))
    if len(C)==2: C[1]=(C[1][0]+2*math.pi*round((C[0][0].min()-C[1][0].min())/(2*math.pi)),)+C[1][1:]
    a=max(c[0].min() for c in C); b=min(c[0].max() for c in C); n=max(2,int((b-a)/.2)); lo=[];hi=[]
    for U in np.linspace(a+1e-6,b-1e-6,n+1):
        z=[]
        for u,w,r in C:
            for k in range(len(u)-1):
                if (u[k]-U)*(u[k+1]-U)<=0 and u[k]!=u[k+1]: f=(U-u[k])/(u[k+1]-u[k]); z.append((w[k]+f*(w[k+1]-w[k]),r[k]+f*(r[k+1]-r[k])))
        if len(z)<2: continue
        for l,q in ((lo,min(z)),(hi,max(z))): l.append((U,)+q)
    m=5 if toro else 1; V=[];F=[]
    for p,q in zip(lo,hi):
        for k in range(m+1):
            w=p[1]+(q[1]-p[1])*k/m; r=p[2]+(q[2]-p[2])*k/m; h=w
            if toro: R,c=abs(v[3]),abs(v[4]); r=R+c*math.cos(w); h=c*math.sin(w)
            V.append(o+ax*h+r*(r0*math.cos(p[0])+r1*math.sin(p[0])))
    for i in range(len(lo)-1):
        for k in range(m): A=i*(m+1)+k; F+=[(A,A+1,A+m+1),(A+1,A+m+2,A+m+1)]
    return V,F
def occ(s,Ls):
    g=surf(s); ws=[]
    for L in Ls:
        l=TopTools_ListOfShape(); [l.Append(e) for e in L]; m=BRepBuilderAPI_MakeWire(); m.Add(l); ws.append(m.Wire())
    mf=BRepBuilderAPI_MakeFace(g,ws[0],True) if ws else BRepBuilderAPI_MakeFace(g,1e-4)
    for w in ws[1:]: mf.Add(w)
    x=ShapeFix_Face(mf.Face()); x.FixOrientation(); x.Perform(); r=x.Result(); BRepMesh_IncrementalMesh(r,.8,False,.4,False); V=[];F=[]
    e=TopExp_Explorer(r,TopAbs_FACE)
    while e.More():
        t=BRep_Tool.Triangulation_s(TopoDS.Face_s(e.Current()),TopLoc_Location()); e.Next()
        if t is None: continue
        o=len(V)-1; V+=[(p.X(),p.Y(),p.Z()) for p in (t.Node(i) for i in range(1,t.NbNodes()+1))]; F+=[tuple(i+o for i in t.Triangle(k).Get()) for k in range(1,t.NbTriangles()+1)]
    return V,F
if __name__=='__main__':
    V=[];F=[];mal=collections.Counter(); n=0
    for f in E:
        if f.name!='face': continue
        n+=1; s=kid(f,'surface'); a=([],[])
        try: Ls=[list(L) for L in loops(f)]
        except Exception: mal[s.name]+=1; continue
        try: a=occ(s,Ls)
        except Exception: pass
        if not a[1] and s.name in('cone-surface','torus-surface'):
            try: a=tira(s,Ls)
            except Exception: pass
        if not a[1]: mal[s.name]+=1; continue
        o=len(V); V+=list(a[0]); F+=[tuple(i+o for i in t) for t in a[1]]
    V=np.array(V); F=np.array(F); punta=V[:,0].max(); ej=V[V[:,0]>punta-.01]; yc=(ej[:,1].min()+ej[:,1].max())/2; zc=(ej[:,2].min()+ej[:,2].max())/2
    V=np.c_[1250-(V[:,1]-yc),V[:,2]-zc,907+punta-V[:,0]]                    # vertical del DXF: su z
    np.savez_compressed(sys.argv[2],v=V.astype('f4'),f=F.astype('i4')); print(n,'caras; sin mallar',dict(mal),'triángulos',len(F),V.min(0).round(1),V.max(0).round(1),'centro',round(yc,2),round(zc,2))
    if len(sys.argv)>3:
        v=np.round((V-[1250,0,750])*10).astype('<i2'); v,q=np.unique(v,axis=0,return_inverse=True); f=q.reshape(-1)[F]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])].astype('<u4')
        b=lambda a: base64.b64encode(a.tobytes()).decode(); open(sys.argv[3],'w').write('window.LENTAX='+json.dumps(dict(v=b(v),f=b(f),k=10)))
