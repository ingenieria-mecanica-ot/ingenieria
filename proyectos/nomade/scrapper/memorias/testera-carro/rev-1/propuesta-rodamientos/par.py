"""Par de 22216 con el juego axial quitado: da_int+da_ext = 2*da0 - r (da0: juego axial libre a cada lado). Fr en cada uno; H externo hacia el motor."""
from math import *
from scipy.optimize import brentq
import functools
A=radians(8.2); L=12.**.8/7.7e-5; C=[cos(2*pi*i/21) for i in range(21)]
@functools.lru_cache(None)
def fa(da,Fr,G):
    def R(dr): return sum((max((dr*q-G/2)*cos(A)+s*da*sin(A),0)*L)**(1/.9)*cos(A)*q for s in (1,-1) for q in C)
    dr=brentq(lambda d:R(d)-Fr,-1,2); return sum(s*(max((dr*q-G/2)*cos(A)+s*da*sin(A),0)*L)**(1/.9)*sin(A) for s in (1,-1) for q in C)
def par(F1,F2,G,r,H):                      # F2: lado motor. x: corrimiento del eje hacia el motor desde el medio
    d0=G/2/tan(A); s=d0-r/2                 # posiciones medias: int a -s (tapa interior), ext a +s
    f=lambda x: fa(round(s+x,9),F2,G)-fa(round(s-x,9),F1,G)-H
    x=brentq(f,-1.2,1.2,xtol=1e-7); return x,fa(round(s+x,9),F2,G)/1e3,fa(round(s-x,9),F1,G)/1e3
if __name__=='__main__':
    P=lambda R,h:R+3.1*h if h<=.22*R else .67*R+4.6*h
    for G in (.08,.12):
        for F1,F2 in ((43.5e3,43.5e3),(25e3,43.5e3),(20e3,20e3)):
            for r in (0.,.1,.3,.6):
                o=[]
                for H in (0.,3.7e3,-3.7e3): x,a,b=par(F1,F2,G,r,H); o.append((round(x,3),round(a,1),round(b,1),round(P(F2/1e3,abs(a))*3.673/264,2)))
                print(G,F1/1e3,F2/1e3,'r',r,'[x,Fa ext,Fa int,uso vida ext] H=0,+3.7,-3.7',o)
