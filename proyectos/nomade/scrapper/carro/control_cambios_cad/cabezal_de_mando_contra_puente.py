import pickle,sys,collections,numpy as np
S=sys.argv[1]; DY=1192.2
C=[(n,'/'.join(p[1:]),q) for n,p,q,_ in pickle.load(open(S+'/v3/t.pkl','rb'))]; P=[(n,'/'.join(p[1:3]),q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+'/pte/p.pkl','rb'))]
def hull(p):
    p=sorted(set(map(tuple,np.round(p,1))))
    def h(p):
        r=[]
        for q in p:
            while len(r)>1 and (r[-1][0]-r[-2][0])*(q[1]-r[-2][1])-(r[-1][1]-r[-2][1])*(q[0]-r[-2][0])<=0: r.pop()
            r.append(q)
        return r
    return h(p)[:-1]+h(p[::-1])[:-1]
def corta(H,z0,z1,y0,y1):              # contorno convexo contra rectangulo: recorte de Sutherland-Hodgman, devuelve alto y ancho del solape
    Q=H
    for k,v,s in((0,z0,1),(0,z1,-1),(1,y0,1),(1,y1,-1)):
        R=[]
        for i in range(len(Q)):
            a,b=Q[i-1],Q[i]; da,db=s*(a[k]-v),s*(b[k]-v)
            if (da>=0)!=(db>=0): t=da/(da-db); R.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
            if db>=0: R.append(b)
        Q=R
        if not Q: return None
    q=np.array(Q); d=np.ptp(q,axis=0); return d if min(d)>1 else None
vis=set()
for n,p,q in C:
    if not any(k in n for k in('artela brida mando','ateral mando plegado')) or n in vis: continue
    vis.add(n); H=hull(q[:,[2,1]]); print('==',n[:50],'contorno (z, y del carro):',[(round(a),round(b)) for a,b in H][:12])
    r=collections.defaultdict(lambda:[0,0,0,[9e9,-9e9,9e9,-9e9]])
    for m,g,a,b in P:
        if b[2]<-7013-600 or a[2]>9063+600: continue
        for l in(1,-1):
            z0,z1=sorted((l*a[0],l*b[0])); d=corta(H,z0,z1,a[1]-DY,b[1]-DY)
            if d is not None:
                e=r[l,g.split('/')[0][:20],m[-30:]]; e[0]+=1; e[1]=max(e[1],d[0]); e[2]=max(e[2],d[1]); w=e[3]; w[0]=min(w[0],z0); w[1]=max(w[1],z1); w[2]=min(w[2],a[1]-DY); w[3]=max(w[3],b[1]-DY)
    print('   piezas del puente que corta el contorno:',len(r)); [print('    ',k,e[0],'solape z %.0f y %.0f'%(e[1],e[2]),'| pieza z %.0f..%.0f y %.0f..%.0f'%tuple(e[3])) for k,e in sorted(r.items(),key=lambda x:-min(x[1][1],x[1][2]))[:9]]
B=[(a,b) for n,g,a,b in P if 'KBP M12x110' in g]; print('bulones del riel M12: punta mas alta a y %.1f del carro (la caja del bloque empieza en -90)'%(max(b[1] for a,b in B)-DY))
