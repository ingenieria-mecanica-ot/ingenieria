import sys; sys.path.insert(0,'/tmp/rvu')
from sol import *
from ext import pandeo
def fila(tag,D,h=5.,**kw):
    M=modelo(6.35,'supl',h=h,**kw); yb0=kw.get('yb0',60.); TN,D0,DH=c.TN*1e3,c.D0,c.DH; o={}
    for dz in D:
        P=[]
        for k,s_,sd,sh_,sz in itertools.product((1.,3.),(1,-1),(1,-1),(1,-1),(1,-1)):
            P.append(res(M['C'],k,c.ext(0,s_*2*TN),f5(sd*D0+sh_*2*DH,sz*2*dz))[1])
        n,ce,A,a,b=tens(M,np.array(P).T)[0]; pp=np.maximum(pr(a+b),pr(a-b)); x,y=ce.T[:2]; z=abs(x)>70; r=np.hypot(x,y)
        o[dz]=[round(float(pp[m].max())) for m in (z&((r<128)|((y>0)&(abs(x)<128)))&(y<yb0-8),z&(y>-90)&(y<yb0-8),z&(y>=yb0-20)&(y<yb0+2),(y>-174)&(y<-168)&(x>-166)&(x<90))]
    print(tag,o,flush=True)
print('rango caso I: [canto del agujero, tiras, borde suplemento, pie cordon] segun semicorrimiento')
fila('final',(.5,),yb0=72.,ybol=95.,ytop=118.); 
