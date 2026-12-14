import re,collections,numpy as np,pickle,sys
txt=open('scrapper.step',encoding='latin-1').read()
data=txt[txt.index('DATA;')+5:]
E={}
for m in re.finditer(r'#(\d+)\s*=\s*([A-Z_0-9]*)\s*(\(.*?\))\s*;\s*\n',data,re.S):
    E[int(m.group(1))]=(m.group(2),m.group(3))
refs=lambda s:[int(x) for x in re.findall(r'#(\d+)',s)]
def nums(s): return [float(x) for x in re.findall(r'[-+]?\d+\.\d*(?:[eE][-+]?\d+)?|[-+]?\d+(?:[eE][-+]?\d+)?',s)]
def pt(i): t,a=E[i]; return np.array(nums(a.split("'")[2])[:3])
def ax(i):
    t,a=E[i]; r=refs(a); o=pt(r[0]); z=pt(r[1]) if len(r)>1 else np.array([0,0,1.]); x=pt(r[2]) if len(r)>2 else np.array([1,0,0.])
    z/=np.linalg.norm(z); x=x-z*(x@z); x/=np.linalg.norm(x); y=np.cross(z,x)
    M=np.eye(4); M[:3,0]=x;M[:3,1]=y;M[:3,2]=z;M[:3,3]=o; return M
# product names
pdf2prod={};prodname={}
for i,(t,a) in E.items():
    if t=='PRODUCT': prodname[i]=re.match(r"\(\s*'([^']*)'",a).group(1)
for i,(t,a) in E.items():
    if t.startswith('PRODUCT_DEFINITION_FORMATION'): pdf2prod[i]=refs(a)[0]
pd2name={}
for i,(t,a) in E.items():
    if t=='PRODUCT_DEFINITION': pd2name[i]=prodname[pdf2prod[refs(a)[0]]]
# shape rep per product definition
pds2pd={i:refs(a)[0] for i,(t,a) in E.items() if t=='PRODUCT_DEFINITION_SHAPE'}
pd2rep={}
for i,(t,a) in E.items():
    if t=='SHAPE_DEFINITION_REPRESENTATION':
        r=refs(a); pd2rep[pds2pd[r[0]]]=r[1]
# brep reps linked
rep2brep=collections.defaultdict(list)
for i,(t,a) in E.items():
    if t=='SHAPE_REPRESENTATION_RELATIONSHIP':
        r=refs(a); 
        for x,y in ((r[0],r[1]),(r[1],r[0])):
            if E[y][0]=='ADVANCED_BREP_SHAPE_REPRESENTATION': rep2brep[x].append(y)
# points of a brep rep
def brep_pts(rep):
    seen=set();st=refs(E[rep][1]);P=[]
    while st:
        k=st.pop()
        if k in seen or k not in E: continue
        seen.add(k);t,a=E[k]
        if t=='VERTEX_POINT': P.append(pt(refs(a)[0])); continue
        if t in('CARTESIAN_POINT','DIRECTION','AXIS2_PLACEMENT_3D','PLANE','CYLINDRICAL_SURFACE','B_SPLINE_SURFACE_WITH_KNOTS','LINE','CIRCLE','B_SPLINE_CURVE_WITH_KNOTS','GEOMETRIC_REPRESENTATION_CONTEXT',''): continue
        st+=refs(a)
    return np.array(P)
# assembly: NAUO parent child ; transform via CDSR
nauo={}
for i,(t,a) in E.items():
    if t=='NEXT_ASSEMBLY_USAGE_OCCURRENCE':
        r=refs(a); nauo[i]=(r[0],r[1],re.match(r"\(\s*'([^']*)'",a).group(1))
pds_of={}
for i,(t,a) in E.items():
    if t=='PRODUCT_DEFINITION_SHAPE' and refs(a)[0] in nauo: pds_of[refs(a)[0]]=i
tr={}
for i,(t,a) in E.items():
    if t=='CONTEXT_DEPENDENT_SHAPE_REPRESENTATION':
        r=refs(a); rr=E[r[0]]; idt=[x for x in refs(rr[1]) if E[x][0]=='ITEM_DEFINED_TRANSFORMATION'][0]
        a1,a2=refs(E[idt][1]); M=ax(a1)@np.linalg.inv(ax(a2))
        tr[[k for k,v in pds_of.items() if v==r[1]][0]]=M
children=collections.defaultdict(list)
for k,(p,c,n) in nauo.items(): children[p].append((k,c))
allc={c for p,c,n in nauo.values()}
root=[p for p in pd2name if p not in allc]; print('root',[pd2name[r] for r in root],file=sys.stderr)
inst=[]
def walk(pd,M,path):
    rep=pd2rep.get(pd)
    for b in rep2brep.get(rep,[]): inst.append((pd2name[pd],path,M,b))
    if rep and E[rep][0]=='ADVANCED_BREP_SHAPE_REPRESENTATION': inst.append((pd2name[pd],path,M,rep))
    for k,c in children[pd]: walk(c,M@tr[k],path+[nauo[k][2]])
for r in root: walk(r,np.eye(4),[])
cache={}
out=[]
for name,path,M,b in inst:
    if b not in cache: cache[b]=brep_pts(b)
    P=cache[b]; G=(M[:3,:3]@P.T).T+M[:3,3]
    out.append(dict(name=name,path='/'.join(path),M=M,lo=G.min(0),hi=G.max(0),Ploc=P))
pickle.dump(out,open('inst.pkl','wb'))
print(len(out))
