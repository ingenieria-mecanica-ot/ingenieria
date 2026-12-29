# PROVISORIO: efecto en el soporte de trabar el eje hueco contra el eje (dz) con el eje corriéndose a lo largo
import sys; sys.path.insert(0, ".")
import calculo as c, numpy as np, itertools
t=c.t; c._a=c.bh*t.S_T; c._n=2*c.tn*c.hn; L5=[0,1,2,3,4]; CEf=c.eje_()
for zf in (t.PZ[0],t.PZ[0]-17.5):
    C,Lf=c.soporte(zf)
    def res(k,e,d):
        q=np.linalg.solve(C[np.ix_(L5,L5)]+k*CEf[np.ix_(L5,L5)],(C@e)[L5]-d); p=e.copy(); p[L5]-=q; return q,p
    d=np.zeros(5); d[2]=1.; q,p=res(1.,c.ext(0,0),d); print('kz solo C22 N/mm',round(1/C[2,2]),'por 1 mm:',q.round(0))
    for dz in (0,.1,.3,.5,.8):
        c.O.clear(); Fr=Fz=0
        for k in (1.,3.,10.):
            for s_,sd,sh_,g_,sz in itertools.product((1,-1),(1,-1),(1,-1),c.GAP,(1,-1)):
                f=lambda v:np.r_[v[:2],0.,v[2:]]
                d=f(sd*c.D0+sh_*c.DH+g_)+np.array([0,0,sz*dz,0,0])
                q,p=res(k,c.ext(c.nt.W*1e3,s_*c.TP*1e3),d); Fr=max(Fr,np.hypot(q[0],q[1])/1e3); Fz=max(Fz,abs(q[2])/1e3)
                d2=1.5*f(sd*c.D0+sh_*c.DH)+f(g_)+np.array([0,0,sz*dz,0,0]); c.toma(res(k,c.ext(1.5*c.nt.W*1e3,s_*1.2*c.TP*1e3),d2)[1],'E',Lf)
        print('dz',dz,'Frad',round(Fr,1),'Fz',round(Fz,1),{k:round(v,1) for k,v in c.O.items() if k in('Epata','Echapa','Efila','Eplegado','Ecara','Ecord')})
print('F24*.9',.9*c.F24)
