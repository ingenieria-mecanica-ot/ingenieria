import sys,io,contextlib,itertools; sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): import calculo as c
from math import hypot
n,nt=c.n,c.nt; L=n.L; ks=c.KS[1.]; kv=c.kv; cl=float(sys.argv[1])
def sol(F1,F2,e,H,u0,ks=ks):
    a,b=-1.5,1.5
    for _ in range(26):
        m=(a+b)/2; a,b=(m,b) if c.fax(m-e/2,F2,cl)+c.fax(m+e/2,F1,cl)+ks*(m-u0)-H<0 else (a,m)
    return m,ks*(m-u0)/1e3,c.fax(m-e/2,F2,cl)/1e3,c.fax(m+e/2,F1,cl)/1e3
P0=float(sys.argv[2])
for z,l in ((max(c._m,key=c._H),'II'),(max(c._mI,key=c._H),'I')):
  m=z['nu'];N,H=z['N']/m,z['H']/m;Lx=max(z['Lo']/m,2*c.TN/200)/2
  for er in (-.15,-.1,.1,.15):
    o={}
    for modo in ("neutro 0","apoyado"):
      us=(0.,) if modo[0]=='n' else tuple(sol(*((500.,500.) if modo[1]=='j' else (8e3,8e3)),er,x*P0,0.,0.)[0] for x in (1,-1))
      w=[0,0,0]
      for sg,e_,u0 in itertools.product((1,-1),(0.,1.),us):
        F=(hypot(N/2-sg*H*100/L+e_*nt.MR*1e3/L,Lx)*1e3,hypot(N/2+sg*H*100/L+e_*(c.FSV+nt.MR*1e3/L),Lx)*1e3)
        u,S,a,b=sol(*F,er,sg*H*1e3,u0); w=[max(w[0],abs(S)),max(w[1],c._P(F[1]/1e3,abs(a))*kv/264),max(w[2],c._P(F[0]/1e3,abs(b))*kv/264)]
      o[modo]=(round(max(us),3),*[round(float(x),2) for x in w])
    print(cl,l,'err',er,list(o.values()))
