# Barrido del carro V3 a lo largo del puente: rectangulos transversales (z, y) de cada solido. Son cajas: lo que aparece hay que mirarlo.
import pickle,sys,collections,numpy as np
S,v=sys.argv[1:3]; DY=1192.2; L=9063
P=[(n,'/'.join(p[1:3]),q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+'/pte/p.pkl','rb'))]
C=[(n,'/'.join(p[1:]),q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+f'/v3/{v}.pkl','rb'))]
print('##',v,'solidos del carro',len(C))
Pa=np.array([[a[0],b[0],a[1],b[1],a[2],b[2]] for _,_,a,b in P])
for lado in(1,-1):
    r=collections.defaultdict(lambda:[0,0.,0.,9e9])
    for n,p,a,b in C:
        z0,z1=sorted((lado*a[2],lado*b[2])); y0,y1=a[1]+DY,b[1]+DY
        dz=np.minimum(Pa[:,1],z1)-np.maximum(Pa[:,0],z0); dy=np.minimum(Pa[:,3],y1)-np.maximum(Pa[:,2],y0)
        en=(Pa[:,5]>a[0]-L)&(Pa[:,4]<b[0]+L)&(dz>1)&(dy>1)
        for i in np.nonzero(en)[0]:
            d=0 if Pa[i,4]*Pa[i,5]<0 else min(abs(Pa[i,4]),abs(Pa[i,5])); k=(p.split('/')[0].split(' - ')[-1][:22],n[-24:],P[i][1].split('/')[0][:20],P[i][0][-26:]); e=r[k]; e[0]+=1; e[1]=max(e[1],dz[i]); e[2]=max(e[2],dy[i]); e[3]=min(e[3],d)
    print('-- sentido',lado,'pares de piezas que se pisan en corte:',len(r))
    g=collections.defaultdict(list)
    for k,e in r.items(): g[k[0],k[2]].append((k,e))
    for k,l in sorted(g.items(),key=lambda q:-len(q[1]))[:9]:
        print('  ',k,len(l),'pares'); [print('        ',a[1],'x',a[3],'| solape z %.0f y %.0f, desde %d del centro'%(e[1],e[2],e[3])) for a,e in sorted(l,key=lambda q:-min(q[1][1],q[1][2]))[:4]]
