import sys; sys.path.insert(0,'.')
import calculo as c
n=c.n; kv=(60*n.RPM*40000/1e6)**.3
def P(R,h): return R+3.1*h if h<=.22*R else .67*R+4.6*h
def f(z): return P(z['r'][0],z['H']/z['nu'])
o=sorted(n.C12,key=f)[-3:]
for z in o: print(z['mot'],z['nu'],z['lc'],z['p'],round(z['r'][0],1),round(z['H']/z['nu'],2),'P*kv',round(f(z)*kv,1),round(f(z)*kv/264,2))
for nu in (1.5,1.33):
    z=max((z for z in n.C12 if z['nu']==nu),key=f); print(nu,round(f(z)*kv/264,2))
print({k:v for k,v in n.KFAT.items()}); 
for M in (.5,.77,.8,1.65):
    s=M*1e6/n.W(50.); t_=n.T_PLACA*1e3/2/n.W(50.)
    print(M,'estatico',round((s*s+3*t_*t_)**.5/170,2),{k:round(((n.KFAT[k][0]*s)**2+3*(n.KFAT[k][1]*t_)**2)**.5/244.8,2) for k in ('cambio','punta')})
