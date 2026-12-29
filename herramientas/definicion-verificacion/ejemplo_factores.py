"""Uso de una barra del puente con espesor nominal o 0,93 y esquinas vivas o redondeadas. Correr en proyectos/nomade/scrapper/memorias/puente/barras, con PUENTE_V22 y PUENTE_V23."""
import sys,json;sys.path.insert(0,'.')
import calc as c, numpy as np
from math import pi,sqrt
r=json.load(open('datos.json'))['res']
def sec(b,t,R):
    ro,ri=(2*t,t) if R else (0,0)
    k=lambda h,q:(h**2-(4-pi)*q**2)
    A=k(b,ro)-k(b-2*t,ri)
    def I(h,q):
        a=(1-pi/4)*q*q; # 4 esquinas: Ix = h^4/12 - 4*(Iprop + a*y^2)
        y=h/2-q+q*(5/6-pi/4)/(1-pi/4)
        # numerico
        n=2000;yy=(np.arange(n)+.5)/n*q if q else np.zeros(1)
        w=q-np.sqrt(np.maximum(q*q-yy**2,0)) if q else np.zeros(1)
        return h**4/12-4*np.sum(w*(h/2-q+yy)**2)*(q/n)
    return A,I(b,ro)-I(b-2*t,ri),c.z_tubo(b,t,ro,ri)
print('iram 80x3.2 (957, 92.65e4, 27300):',sec(80,3.2,1))
for g in ('1_Refuerzo Puente C80','1_Montante C50','1_Columas C80','1_Pratt C80','1_Cruces C50'):
    u=r[g]['U'];sh=c.B.SHAPE[g];b,tn=c.B.PERFIL[sh];N,_,_,_,My,Mz=u['f'];out=[]
    for t,R in((tn,0),(tn,1),(.93*tn,0),(.93*tn,1)):
        A,I,Z=sec(b,t,R);lam=u['Lc']/sqrt(I/A);P=.9*c.Fn(lam)*A/1e3;M=.9*c.FY*Z/1e6
        out.append(round(float(c.h1(N,My,Mz,P,M,M)[0]),3))
    print(g,sh,b,tn,u['uc'],round(u['U'],3),u['caso'],'nomviva,nomred,93viva,93red',out,'Pn',round(P/.9,1),'M',round(M,2),'lam',round(lam,1),'FS sin nu',round(P/.9/(N/c.B.NU[u['caso']]),2))
for b,t in((160,4.75),(120,6.35),(100,4.75),(80,4.75),(80,6.35),(50,3.2),(50,4.75)):
    a=[sec(b,x,R) for x,R in((t,0),(t,1),(.93*t,0),(.93*t,1))];f=lambda i,j,k:round((a[i][k]/a[j][k]-1)*100,1)
    print(b,t,'nomviva/nomred A,I,Z',[f(0,1,k) for k in(0,1,2)],'93viva/93red',[f(2,3,k) for k in(0,1,2)],'93viva/nomred',[f(2,1,k) for k in(0,1,2)],'masa nomred/93viva',round(a[1][0]/a[2][0],3))
for e,d in((3.2,.20),(4.75,.22),(4.75,.30),(6.35,.30),(6.35,.38)):print(e,d,round(1-d/e,3))
