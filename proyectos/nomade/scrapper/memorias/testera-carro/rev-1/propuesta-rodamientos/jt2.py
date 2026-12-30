import sys; sys.path.insert(0,'/tmp/rv')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from par2 import eq,P
    from g import *
from math import hypot
n=c.n; L=n.L; kv=3.673; ph=.518; mot=[z for z in n.C12 if z['mot']]
# casos representativos: mayor H, mayor H/N, mayor N
sel={}
for z in mot:
    k=(round(z['H']/z['nu']*2)/2,round(z['N']/z['nu']/4)); 
    if k not in sel or z['H']/z['nu']>sel[k]['H']/sel[k]['nu']: sel[k]=z
sel={(z['p'],z['lc'],z['m']):z for z in sel.values()}
if len(sel)>26: sel=dict(sorted(sel.items(),key=lambda q:-q[1]['H']/q[1]['nu'])[:26])
G=float(sys.argv[1]); d=G/.1441; print('L',L,'casos',len(sel)); W1=c.n.KFAT
res_={}
for dr in (float(sys.argv[2]),):
    mS=mU2=mU1=0
    for key,z in sel.items():
        nu=z['nu']; N=z['N']/nu; H=z['H']/nu; Lx=max(z['Lo']/nu,2*n.T_PLACA/200)/2; tl=H*100/L; X=z['r'][0]-hypot(N/2+tl,Lx)
        for sg in (1,-1):
            for e in (0.,1.):       # sin y con la carga del soporte sobre el eje
                F2=hypot(N*(1-ph)+sg*tl+e*max(X,0),Lx); F1=hypot(N*ph-sg*tl+e*4.7,Lx)
                F1=max(F1,1.); F2=max(F2,1.)
                x,S,a,b=eq(F1*1e3,F2*1e3,G,d+dr,sg*H*1e3)
                hm=lambda h:(2*abs(h)+1.95)/3
                if abs(S)>mS: mS=abs(S); w=(key[0],key[1],round(N,1),round(H*sg,2),round(F1,1),round(F2,1),round(x,3))
                mU2=max(mU2,P(F2,abs(a))*kv/264); mU1=max(mU1,P(F1,abs(b))*kv/264)
    Mb=.34+1.31*mS/7.9; s=Mb*1e6/n.W(50.); tt=n.T_PLACA*1e3/2/n.W(50.); f=max(((n.KFAT[k][0]*s)**2+3*(n.KFAT[k][1]*tt)**2)**.5/244.8 for k in ('punta','cambio'))
    print(f'G {G} residual {d+dr:.2f}: soporte max {mS:.2f} kN {w} | vida motor {mU2:.2f} punta {mU1:.2f} | M boca {Mb:.2f} fatiga punta {f:.2f} | pie, oblicuidad {190*mS/7.24:.0f}/136 = {190*mS/7.24/136:.2f}',flush=True)
