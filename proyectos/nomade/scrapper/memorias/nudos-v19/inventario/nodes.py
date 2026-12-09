import pickle,numpy as np,collections
bars,plates,other=pickle.load(open('bars.pkl','rb'))
cont={'Lateral 120x120x6.35_LI-E','Lateral 120x120x6.35_LI-H','Lateral HEB120_LS','Riel 2.25in_RC'}
ends=[]
for i,b in enumerate(bars):
    if b['name'] in cont: continue
    ends.append((i,'a',b['a']));ends.append((i,'b',b['b']))
P=np.array([e[2] for e in ends]); n=len(P)
# single-linkage clustering tol
tol=260; lab=-np.ones(n,int); k=0
for s in range(n):
    if lab[s]>=0: continue
    st=[s]; lab[s]=k
    while st:
        u=st.pop(); d=np.linalg.norm(P-P[u],axis=1)
        for v in np.where((d<tol)&(lab<0))[0]: lab[v]=k; st.append(v)
    k+=1
print('clusters',k)
def segdist(p,a,b):
    ab=b-a; t=np.clip((p-a)@ab/(ab@ab),0,1); return np.linalg.norm(p-(a+t*ab)),t
nodes=[]
for c in range(k):
    idx=np.where(lab==c)[0]; cen=P[idx].mean(0)
    mem=collections.Counter(bars[ends[j][0]]['name'] for j in idx)
    thru=[bars[i]['name'] for i in range(len(bars)) if bars[i]['name'] in cont and segdist(cen,bars[i]['a'],bars[i]['b'])[0]<200]
    pl=collections.Counter(p['name'] for p in plates if np.all(p['hi']>cen-[250,250,300]) and np.all(p['lo']<cen+[250,250,300]))
    nodes.append(dict(c=cen,mem=mem,thru=thru,pl=pl,n=len(idx)))
pickle.dump(nodes,open('nodes.pkl','wb'))
nodes.sort(key=lambda d:(round(d['c'][1]/300),round(d['c'][0]/300),d['c'][2]))
for d in nodes:
    print(np.round(d['c']).astype(int), dict(d['mem']), d['thru'], dict(d['pl']))
