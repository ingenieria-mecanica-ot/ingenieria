import pickle,numpy as np,re,collections
o=pickle.load(open('inst.pkl','rb'))
def short(n): return n.split(' - ',1)[1] if ' - ' in n else n
bars=[];plates=[];other=[]
for x in o:
    n=x['name']; M=x['M']; P=(M[:3,:3]@x['Ploc'].T).T+M[:3,3]
    x['P']=P
    if re.search(r'x\d|HEB|2\.25in',n) and '.01.01' in n:
        c=P.mean(0); u,s,vt=np.linalg.svd(P-c,full_matrices=False); d=vt[0]
        t=(P-c)@d; a=c+d*t.min(); b=c+d*t.max()
        # centerline: centroid of section points near ends
        bars.append(dict(name=short(n),a=a,b=b,L=t.max()-t.min(),d=d,c=c,P=P))
    elif re.search(r'\.01\.0[23]',n): plates.append(dict(name=short(n),lo=P.min(0),hi=P.max(0),c=(P.min(0)+P.max(0))/2,P=P))
    else: other.append(dict(name=short(n),lo=P.min(0),hi=P.max(0)))
pickle.dump((bars,plates,other),open('bars.pkl','wb'))
print(len(bars),len(plates),len(other))
for nm in sorted(set(b['name'] for b in bars)):
    bb=[b for b in bars if b['name']==nm]
    print(nm,len(bb),[ (np.round(b['a']).astype(int).tolist(),np.round(b['b']).astype(int).tolist()) for b in bb[:2]])
oth=collections.defaultdict(list)
for x in other: oth[x['name']].append(x)
for k,v in oth.items(): print(k,len(v),np.round(np.min([x['lo'] for x in v],0)),np.round(np.max([x['hi'] for x in v],0)))
