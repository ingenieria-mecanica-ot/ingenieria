import pickle,numpy as np,sys
nodes,mem=pickle.load(open('/home/claude/risa/geo.pkl','rb'))
Y=np.array([0,1.,0]);Z=np.array([0,0,1.])
def axes(m):
    I,J=mem[m]['I'],mem[m]['J']
    x=np.array(nodes[J])-np.array(nodes[I]); x/=np.linalg.norm(x)
    if abs(abs(x@Y)-1)<1e-6:
        z=Z if x@Y>0 else -Z; y=np.cross(z,x)
    else:
        z=np.cross(x,Y); z/=np.linalg.norm(z); y=np.cross(z,x)
    return x,y,z
posts=[m for m,v in mem.items() if v['set']=='1_Union Cinta Puente']
sal={}
for m,v in mem.items():
    if v['set']=='1_Saliente C50': sal[v['I']]=(m,'I'); sal[v['J']]=(m,'J')
def iface(R):
    out={}
    for p in posts:
        top=mem[p]['J']; s,se=sal[top]
        for lc in range(8,97):
            f=np.zeros(3)
            for m,e in ((p,'J'),(s,se)):
                v=R[(lc,m,e)]; x,y,z=axes(m); sg=1 if e=='I' else -1
                f+=sg*(v[0]*x+v[1]*y+v[2]*z)
            out[(p,lc)]=f   # fuerza que el apoyo hace sobre la cinta, global (X long, Y vert, Z transv)
    return out
if __name__=='__main__':
    R=pickle.load(open(sys.argv[1],'rb')); F=iface(R)
    pickle.dump(F,open(sys.argv[2],'wb'))
    for p in posts:
        fy=[F[(p,lc)][1] for lc in range(8,69)]; fz=[F[(p,lc)][2] for lc in range(8,69)]; fx=[F[(p,lc)][0] for lc in range(8,69)]
        fyI=[F[(p,lc)][1] for lc in range(8,18)]; fzI=[abs(F[(p,lc)][2]) for lc in range(8,18)]
        vu=[F[(p,lc)][1] for lc in range(69,94)]; sv=[F[(p,lc)][1] for lc in range(94,97)]
        print(p, nodes[mem[p]['J']][0], nodes[mem[p]['J']][2], 'Fy %.2f..%.2f |Fz| %.2f |Fx| %.2f | casoI Fy %.2f |Fz| %.2f | VU min %.2f | S %.2f..%.2f'%(min(fy),max(fy),max(map(abs,fz)),max(map(abs,fx)),max(fyI),max(fzI),min(vu),min(sv),max(sv)))
