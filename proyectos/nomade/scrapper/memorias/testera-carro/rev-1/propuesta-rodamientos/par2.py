import sys; sys.path.insert(0,'/tmp/rv')
from par import *
KS=20e3; P=lambda R,h:R+3.1*h if h<=.22*R else .67*R+4.6*h     # KS: soporte, pendiente de h4.py
def eq(F1,F2,G,r,H,x0=0.):
    d0=G/2/tan(A); s=d0-r/2; f=lambda x: fa(round(s+x,8),F2,G)-fa(round(s-x,8),F1,G)+KS*(x-x0)-H
    x=brentq(f,-1.2,1.2,xtol=1e-6); return x,KS*(x-x0)/1e3,fa(round(s+x,8),F2,G)/1e3,fa(round(s-x,8),F1,G)/1e3
for F1,F2 in ((20e3,43.5e3),(20e3,30e3),(30e3,20e3)):
  for r in (0.,.1,.2,.3,.832):
    o=[]
    for H in (0,1.95e3,-1.95e3,7.9e3,-7.9e3):
        x,S,a,b=eq(F1,F2,.12,r,float(H)); o.append(f'H{H/1e3:+.1f}: x{x:+.2f} sop{S:+.1f} ext{a:.1f} int{b:.1f} U {P(F2/1e3,abs(a))*3.673/264:.2f}/{P(F1/1e3,abs(b))*3.673/264:.2f}')
    print(int(F1/1e3),F2/1e3,'r',r,' | '.join(o))
