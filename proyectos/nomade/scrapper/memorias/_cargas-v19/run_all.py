"""Fuerzas apoyo→cinta en los 22 apoyos, desde los .txt de RISA (Datos RISA, Drive). Corrida 30/11.
Convención de ejes RISA verificada por equilibrio de nudos (verticales: z = +Z si x sube, −Z si baja; y = z × x;
no verticales: z = x × Y, y = z × x). Fuerza sobre la cinta = −Σ(fuerza de nudo de poste y saliente), global:
X longitudinal, Y vertical (+ apoya), Z transversal."""
import glob,csv,pickle,json,numpy as np,os
from iface import axes, posts, sal, mem, nodes
KEEP=set(posts)|{m for m,_ in sal.values()}
def ends(path):
    R={}; lc=m=None
    with open(path,errors='replace') as f:
        for l in f:
            p=l.split(',')
            if len(p)==10 and p[3] in ('I','J'):
                r=next(csv.reader([l],quotechar="'"))
                if r[1]!='': lc=int(r[1]); m=r[2]
                if m in KEEP: R[(lc,m,r[3])]=tuple(map(float,r[4:10]))
    return R
def iface(R):
    out={}
    for p in posts:
        top=mem[p]['J']; s,se=sal[top]
        for lc in range(8,97):
            f=np.zeros(3)
            for m,e in ((p,'J'),(s,se)):
                v=R[(lc,m,e)]; x,y,z=axes(m); sg=1 if e=='I' else -1
                f+=sg*(v[0]*x+v[1]*y+v[2]*z)
            out[(p,lc)]=-f
    return out
files=sorted(glob.glob('/mnt/user-data/uploads/03 - Datos RISA/Scrapper_V19_Integrado_*.txt'))
ALL={}
for fp in files:
    key=os.path.basename(fp).replace('Scrapper_V19_Integrado_','').replace('.txt','')
    cache=f'F_{key}.pkl'
    if os.path.exists(cache): F=pickle.load(open(cache,'rb'))
    else: F=iface(ends(fp)); pickle.dump(F,open(cache,'wb'))
    ALL[key]=F
FIX={'M306','M308'}
SL=[p for p in posts if p not in FIX]
line=lambda p: nodes[mem[p]['J']][2]
G={'I':range(8,18),'D':range(8,69),'VU':range(69,94),'S':range(94,97)}
res={}
def env(sel,grp,comp,fn):
    vals=[fn(ALL[k][(p,lc)][comp]) for k in ALL for p in sel for lc in G[grp]]
    return max(vals)
for tag,sel in (('desl',SL),('fijo',list(FIX))):
    res[tag]=dict(Fv_D=env(sel,'D',1,lambda v:v), Ft_D=env(sel,'D',2,abs), Fx_D=env(sel,'D',0,abs),
                  up_VU=-min(ALL[k][(p,lc)][1] for k in ALL for p in sel for lc in list(G['D'])+list(G['VU'])),
                  Fv_I=env(sel,'I',1,lambda v:v), Ft_I=env(sel,'I',2,abs), Fx_I=env(sel,'I',0,abs))
# rozamiento por apoyo deslizante (μ = 0,30 ISO t.12) y en el fijo (suma de la línea + RISA), por combinación
mu=0.30
def Hfix(k,lc,fx):
    z=line(fx); s=sum(mu*(max(ALL[k][(p,lc)][1],0)+abs(ALL[k][(p,lc)][2])) for p in SL if line(p)==z)
    return s+abs(ALL[k][(fx,lc)][0])
for grp in ('D','I'):
    res['fijo']['H_'+grp]=max(Hfix(k,lc,fx) for k in ALL for fx in FIX for lc in G[grp])
    res['desl']['H_'+grp]=max(mu*(max(ALL[k][(p,lc)][1],0)+abs(ALL[k][(p,lc)][2])) for k in ALL for p in SL for lc in G[grp])
res['archivos']=list(ALL)
json.dump(res,open('cargas_apoyos.json','w'),indent=1)
print(json.dumps(res,indent=1))
