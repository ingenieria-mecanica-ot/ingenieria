import sys,io,contextlib,itertools; sys.path.insert(0,'.')
import os; os.chdir('/home/user/ingenieria/proyectos/nomade/scrapper/memorias/testera-carro/rev-1')
with contextlib.redirect_stdout(io.StringIO()): import calculo as c
from math import hypot
n,nt=c.n,c.nt; L=n.L; ks=c.KS[1.]; kv=c.kv
def sol(F1,F2,cl,s,H,ks,u0=0.):
    f=lambda u:max(c.fax(u-s/2,F2,cl),0.) if u>s/2 else 0.
    g=lambda u:min(c.fax(u+s/2,F1,cl),0.) if u<-s/2 else 0.
    a,b=-1.6,1.6
    for _ in range(24):
        m=(a+b)/2; a,b=(m,b) if f(m)+g(m)+ks*(m-u0)-H<0 else (a,m)
    return m,ks*(m-u0)/1e3,f(m)/1e3,-g(m)/1e3
def F(z,sg,H,e):
    m=z['nu'];N=z['N']/m;Lx=max(z['Lo']/m,2*c.TN/200)/2
    return hypot(N/2-sg*H*100/L+e*nt.MR*1e3/L,Lx)*1e3,hypot(N/2+sg*H*100/L+e*(c.FSV+nt.MR*1e3/L),Lx)*1e3
s=float(sys.argv[1]); zII=max(c._m,key=c._H); zI=max(c._mI,key=c._H)
for lab,z in (('II',zII),('I',zI)):
  o={}
  for cen in ('centrado','extremo'):
    w=[0,0,0,0]
    H=c._H(z)
    for sg,e,cl in itertools.product((1,-1),(0.,1.),(.06,.12)):
      for u0 in ((0.,) if cen=='centrado' else (-s/2-.12,s/2+.12)):   # al apretar, eje contra un tope con 1 kN
        u,Fz,A2,A1=sol(*F(z,sg,H,e),cl,s,sg*H*1e3,ks,u0); f1,f2=F(z,sg,H,e)
        w=[max(w[0],abs(Fz)),max(w[1],c._P(f2/1e3,A2)*kv/264),max(w[2],c._P(f1/1e3,A1)*kv/264),max(w[3],abs(u))]
    M=.363+.182*w[0]; o[cen]=(round(w[0],2),'Mboca %.2f'%M,'fat punta %.2f'%(c.fpunta('punta',M)/244.8),'vida m %.2f p %.2f'%(w[1],w[2]),'u %.2f'%w[3])
  print('s',s,lab,o)
