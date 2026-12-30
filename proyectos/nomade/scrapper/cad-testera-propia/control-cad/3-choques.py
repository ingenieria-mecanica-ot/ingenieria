import sys,itertools,pickle,numpy as np,cadquery as cq
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
S='/tmp/claude-0/-home-user/8caa998a-20c3-5338-bd70-8584c4638052/scratchpad/ctl/'
t,sx=sys.argv[1],int(sys.argv[2]); o=pickle.load(open(S+'c.pkl','rb')); P={}; X=[]
for n,cam,k,v,g,M in o:
    M=np.array(M); c=M[:,:3]@np.array(g)+M[:,3]; T='Testera_' in ''.join(cam[1:2]); E=T and t in cam[1]
    if T and not E: continue
    if k not in P:
        s=TopoDS_Shape(); BRepTools.Read_s(s,f'{S}p{k}.brep',BRep_Builder()); P[k]=cq.Shape.cast(s)
    f=gp_Trsf(); f.SetValues(*M.reshape(-1).tolist()); s=P[k].moved(cq.Location(TopLoc_Location(f))); X.append((n.replace('10.04.','')[:24],s,s.BoundingBox(),c,E))
d=cq.Vector(.013,.017,.011); print(len(X))
def vol(a,b): return sum(z.Volume() for z in a.intersect(b).Solids())
for (n,a,p,c,e),(m,b,q,h,f) in itertools.combinations(X,2):
    if not(e or f): continue
    if e and f and (min(c[0],h[0])*sx< -60 if sx>0 else max(c[0],h[0])>60): continue
    if not(e and f) and (c if e else h)[0]*sx<-1: continue
    if min(p.xmax,q.xmax)-max(p.xmin,q.xmin)<.05 or min(p.ymax,q.ymax)-max(p.ymin,q.ymin)<.05 or min(p.zmax,q.zmax)-max(p.zmin,q.zmin)<.05: continue
    try: v=min(vol(a,b.translate(d)),vol(a,b.translate(d*-1)))
    except Exception: print('ERR',n,m); continue
    if v>25: print(round(v),n,'|',m,(c if e else h).round(0).tolist(),flush=True)
print('fin')
