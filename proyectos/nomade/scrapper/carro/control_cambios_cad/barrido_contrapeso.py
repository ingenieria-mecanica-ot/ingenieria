# control positivo del barrido y obstaculos mas cercanos en cualquier punto del puente
import pickle,sys,collections,numpy as np
S=sys.argv[1]; P=[(n,'/'.join(p[1:3]),q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+'/pte/p.pkl','rb'))]
ya,yb=-447,2567
def cerca(t0,t1,l0,l1):
    c=collections.Counter(); ex=collections.defaultdict(lambda:[9e9,-9e9,9e9,-9e9,9e9])
    for n,p,a,b in P:
        if b[1]<ya or a[1]>yb: continue
        for s in(-1,1):
            t=sorted((s*a[0],s*b[0]))
            if t[1]>t0 and t[0]<t1 and b[2]>l0 and a[2]<l1:
                k=(s,p.split('/')[0][:26],n[-30:]); c[k]+=1; e=ex[k]; e[0]=min(e[0],t[0]); e[1]=max(e[1],t[1]); e[2]=min(e[2],a[2]); e[3]=max(e[3],b[2]); e[4]=min(e[4],min(abs(a[2]),abs(b[2])))
    return c,ex
c,_=cerca(600,860,-9715,9715); print('control positivo, transversal 600..860:',sum(c.values()),'cajas;',[k[2] for k,_ in c.most_common(5)])
c,e=cerca(860,2300,-9715,9715); print('recorrido +-9715, transversal 860..2300:',sum(c.values())); [print('   ',k,v,[round(x) for x in e[k]]) for k,v in c.most_common(8)]
c,e=cerca(860,2300,-12000,12000); print('todo el largo, transversal 860..2300:',sum(c.values())); [print('   ',k,v,'transv %d..%d, empieza a %d del centro'%(e[k][0],e[k][1],e[k][4])) for k,v in sorted(c.items(),key=lambda q:e[q[0]][4])[:12]]
for s in(-1,1):
    m=[(s*(a if s>0 else b)[0],n[-30:],p[:30]) for n,p,a,b in P if not(b[1]<ya or a[1]>yb) and b[2]>-9715 and a[2]<9715 and s*(a if s>0 else b)[0]>1110]; print('lado',s,'primer obstaculo mas alla de 1110:',min(m)[:3] if m else 'ninguno')
