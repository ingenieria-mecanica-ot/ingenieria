# STEP -> vertices por solido, ubicados en el ensamble. Guarda pickle.
import re,sys,pickle,collections
import numpy as np
t=open(sys.argv[1],encoding='latin-1').read(); t=t[t.index('DATA;')+5:]
E={}
for m in re.finditer(r"#(\d+)\s*=\s*((?:[^;']|'(?:[^']|'')*')*);",t): E[int(m[1])]=re.sub(r'\s+',' ',m[2]).strip()
refs=lambda s:[int(x) for x in re.findall(r'#(\d+)',re.sub(r"'(?:[^']|'')*'",'',s))]
kind=lambda i:re.match(r'[A-Z_0-9]*',E[i])[0]
K=collections.defaultdict(list)
for i in E: K[kind(i)].append(i)
xyz=lambda i:np.array([float(x) for x in re.findall(r'[-+]?\d*\.\d*(?:E[-+]?\d+)?',re.sub(r"'[^']*'",'',E[i]))][:3])
def ax(i):
    r=refs(E[i]); o=xyz(r[0]); z=xyz(r[1]) if len(r)>1 else np.array([0,0,1.]); x=xyz(r[2]) if len(r)>2 else np.array([1.,0,0])
    z=z/np.linalg.norm(z); x=x-z*(x@z); x/=np.linalg.norm(x); T=np.eye(4); T[:3,0]=x; T[:3,1]=np.cross(z,x); T[:3,2]=z; T[:3,3]=o; return T
# producto: PRODUCT_DEFINITION -> nombre ; SHAPE_DEFINITION_REPRESENTATION -> rep
name=lambda s:re.search(r"'((?:[^']|'')*)'",s)[1]
def prod(pd):
    f=refs(E[pd])[0]; return name(E[refs(E[f])[0]])
rep_pd={}
for i in K['SHAPE_DEFINITION_REPRESENTATION']:
    a,b=refs(E[i])[:2]; d=refs(E[a])[-1]
    if kind(d)=='PRODUCT_DEFINITION': rep_pd[b]=d
pd_rep={v:k for k,v in rep_pd.items()}
# reps equivalentes (SHAPE_REPRESENTATION_RELATIONSHIP simple)
eq=collections.defaultdict(set)
for i in K['SHAPE_REPRESENTATION_RELATIONSHIP']:
    a,b=refs(E[i])[-2:]; eq[a].add(b); eq[b].add(a)
def solids(rep):
    v={rep}; s=[rep]
    while s:
        for o in eq[s.pop()]:
            if o not in v and o not in rep_pd: v.add(o); s.append(o)
    return [x for r in v for x in refs(E[r]) if kind(x) in ('MANIFOLD_SOLID_BREP','SHELL_BASED_SURFACE_MODEL')]
def verts(b):
    vis=set(); st=[b]; P=[]; R=[]
    while st:
        i=st.pop()
        if i in vis or i not in E: continue
        vis.add(i); k=kind(i)
        if k=='VERTEX_POINT': P.append(xyz(refs(E[i])[0])); continue
        if k=='CYLINDRICAL_SURFACE':
            r=float(re.findall(r'[\d.]+(?:E[-+]?\d+)?',E[i])[-1]); R.append((r,ax(refs(E[i])[0]))); continue
        st+=refs(E[i])
    return np.array(P),R
geo={}
def g(pd):
    if pd not in geo: geo[pd]=[verts(b) for b in (solids(pd_rep[pd]) if pd in pd_rep else [])]
    return geo[pd]
hij=collections.defaultdict(list); mal=0
for i in K['CONTEXT_DEPENDENT_SHAPE_REPRESENTATION']:
    rr,pds=refs(E[i])[:2]; n=refs(E[pds])[-1]
    pa,ch=[x for x in refs(E[n]) if kind(x)=='PRODUCT_DEFINITION'][:2]
    r=refs(E[rr]); idt=next(x for x in r if kind(x)=='ITEM_DEFINED_TRANSFORMATION'); r1,r2=r[0],r[1]
    a1,a2=refs(E[idt])[-2:]; A1,A2=ax(a1),ax(a2)
    # r1=rep hijo, r2=rep padre en exportaciones SW; se comprueba
    if rep_pd.get(r1)==ch: T=A2@np.linalg.inv(A1)
    elif rep_pd.get(r2)==ch: T=A1@np.linalg.inv(A2)
    else: mal+=1; T=A2@np.linalg.inv(A1)
    hij[pa].append((ch,T))
allc={c for l in hij.values() for c,_ in l}; roots=[p for p in hij if p not in allc]
out=[]
def rec(pd,T,path):
    nm=prod(pd); p=path+[nm]
    for P,R in g(pd):
        if len(P): out.append((nm,p,(T[:3,:3]@P.T).T+T[:3,3],[(r,T@A) for r,A in R]))
    for c,U in hij.get(pd,[]): rec(c,T@U,p)
for r in roots: rec(r,np.eye(4),[])
pickle.dump(out,open(sys.argv[2],'wb'))
al=np.vstack([o[2] for o in out])
print('entidades',len(E),'solidos',len(K['MANIFOLD_SOLID_BREP']),'raices',[prod(r) for r in roots],'instancias',len(out),'sin relacion clara',mal)
print('caja',al.min(0).round(1),al.max(0).round(1),'unidad',[E[i][:80] for i in E if 'SI_UNIT' in E[i] and 'METRE' in E[i]][:2])
c=collections.defaultdict(list)
for o in out: c[o[0]].append(o[2])
for k in sorted(c):
    if re.search('HEB|TS|TI|G\\d|ALA|_C|50x50x4.8_M|R - AL|Riel',k): p=c[k][0]; print(ascii(k),len(c[k]),'1a caja',p.min(0).round(1),p.max(0).round(1))
