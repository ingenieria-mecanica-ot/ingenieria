import shlex,collections,numpy as np,pickle
L=open('model.r3d',encoding='latin-1').read().split('\n')
def block(tag):
    i=[k for k,l in enumerate(L) if l.startswith(tag)][0]; n=int(L[i].split('<')[1].rstrip('>'))
    return [shlex.split(l.rstrip(';')) for l in L[i+1:i+1+n]]
N=block('[NODES]'); nodes={r[0].strip():np.array(list(map(float,r[1:4]))) for r in N}; nlist=[r[0].strip() for r in N]
sets=[r[0].strip() for r in block('[.HR_STEEL_SECTION_SETS]')]
M=block('[.MEMBERS_MAIN_DATA]')
mem={}
for r in M:
    mem[r[0].strip()]=dict(I=nlist[int(r[3])-1],J=nlist[int(r[4])-1],set=sets[int(r[7])] if int(r[7])<len(sets) else r[7],shape=r[2].strip())
pickle.dump((nodes,mem),open('risa_model.pkl','wb'))
c=collections.Counter(v['set'] for v in mem.values()); print(c)
P=np.array([nodes[n] for v in mem.values() if v['set'].startswith('1_') for n in (v['I'],v['J'])]); print(P.min(0),P.max(0))
