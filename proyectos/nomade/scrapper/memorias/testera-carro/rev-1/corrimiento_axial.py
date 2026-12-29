# corrimiento axial del 22216 fijo: dos hileras a 8.2 grados, NSK E728 d=7.7e-5 Q^.9/Lwe^.8 (Q en N)
from math import *
from scipy.optimize import fsolve, least_squares
A=radians(8.2); L=12.**.8/7.7e-5
def eq(x,Fr,Fa,G):
    dr,da=x; r=a=0
    for s in(1,-1):
        for i in range(21):
            p=2*pi*i/21; d=max((dr*cos(p)-G/2)*cos(A)+s*da*sin(A),0); Q=(d*L)**(1/.9); r+=Q*cos(A)*cos(p); a+=s*Q*sin(A)
    return ((r-Fr)/1e3,(a-Fa)/1e3)
for Fr in (10e3,20e3,30e3,40e3):
  for G in (.0,.06,.12):
    o=[]
    for Fa in (2e3,4e3,8.1e3,10.8e3):
        best=None
        for g in ((G/2+.02,.05),(G/2+.05,.3),(G/2,.6)):
            s=least_squares(eq,g,args=(Fr,Fa,G),xtol=1e-12,ftol=1e-12)
            if best is None or s.cost<best.cost: best=s
        o.append((round(best.x[1],3),'%.0e'%best.cost))
    print(int(Fr),G,o)
