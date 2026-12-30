import pickle,sys,numpy as np
sys.path.insert(0,'/tmp')
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
S='/tmp/claude-0/-home-user/8caa998a-20c3-5338-bd70-8584c4638052/scratchpad/ctl/'
t,f=sys.argv[1:3]; o=pickle.load(open(S+'c.pkl','rb')); sg=1 if t=='Motriz' else -1
def lee(k):
    s=TopoDS_Shape(); BRepTools.Read_s(s,f'{S}p{k}.brep',BRep_Builder()); return cq.Shape.cast(s)
P={}; A=[]
for n,cam,k,v,g,M in o:
    if len(cam)<2 or 'Testera_'+t not in cam[1]: continue
    M=np.array(M); M=M if sg==1 else np.diag([-1,1,-1])@M
    if k not in P: P[k]=lee(k)
    from OCP.gp import gp_Mat
    T=gp_Trsf(); T.SetValues(*M.reshape(-1).tolist()); s=P[k].moved(cq.Location(TopLoc_Location(T)))
    A.append((n,v,s,np.array(s.Center().toTuple()) if False else M[:,:3]@np.array(g)+M[:,3]))
pickle.dump([(a[0],a[1],a[3]) for a in A],open(S+t+'.pkl','wb'))
m=cq.importers.importStep('/mnt/project-files/scrapper/carro/testera-nueva/testera-completa/'+f+'.step').solids().vals()
B=[(s,s.Volume(),np.array(s.Center().toTuple())) for s in m]; us=set()
com=('ISO','DIN','NSK','SKF','LENTAX','Parker')
for n,v,s,c in A:
    if n.startswith(com) : continue
    j=min((i for i in range(len(B)) if i not in us),key=lambda i:np.linalg.norm(B[i][2]-c)+abs(B[i][1]-v)/v*300)
    b=B[j]; us.add(j); d=np.linalg.norm(b[2]-c)
    r=f'{n[:24]:25} v {v:9.0f}/{b[1]:9.0f} dcg {d:6.3f}'
    try:
        for q,(x,y) in (('sobra',(s,b[0])),('falta',(b[0],s))):
            w=x.cut(y); vs=[z for z in w.Solids() if z.Volume()>1.5]
            r+=f' | {q} {sum(z.Volume() for z in vs):.0f}'
            for z in sorted(vs,key=lambda z:-z.Volume())[:2]: r+=' '+str([round(e,1) for e in z.Center().toTuple()])+f'={z.Volume():.0f}'
    except Exception as e: r+=' ERR '+str(e)[:40]
    print(r,flush=True)
print('sin par',[(round(b[1]),b[2].round(1).tolist()) for i,b in enumerate(B) if i not in us][:200])
