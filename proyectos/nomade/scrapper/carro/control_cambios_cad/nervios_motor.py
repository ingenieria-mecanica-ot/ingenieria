import pickle,sys,collections,numpy as np
S=sys.argv[1]; DY=1192.2; f=lambda v:[round(float(x)) for x in v]
C=[(n,'/'.join(p[1:]),q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+'/v3/ts.pkl','rb'))]; P=[(n,'/'.join(p[1:3]),q.min(0),q.max(0)) for n,p,q,_ in pickle.load(open(S+'/pte/p.pkl','rb'))]
def carro(nom,x0,x1,y0,y1,z0,z1):
    A,B=np.array([x0,y0,z0]),np.array([x1,y1,z1]); r=[(n[-26:],f(np.minimum(B,b)-np.maximum(A,a))) for n,p,a,b in C if (np.minimum(B,b)-np.maximum(A,a)>.5).all()]
    print(' ',nom,'contra el carro:',r or 'libre')
def puente(nom,y0,y1,z0,z1,L=9063+1437):
    r=collections.Counter(); m={}
    for n,p,a,b in P:
        if b[1]<y0+DY+.5 or a[1]>y1+DY-.5: continue
        for s in(-1,1):
            t=sorted((s*a[0],s*b[0])); d=min(abs(a[2]),abs(b[2])) if a[2]*b[2]>0 else 0
            if t[1]>z0+.5 and t[0]<z1-.5 and d<L: r[s,n[-26:]]+=1; m[s,n[-26:]]=min(m.get((s,n[-26:]),9e9),d)
    print(' ',nom,'contra el puente (hasta %d mm del centro):'%L,[(k,v,'desde %d'%m[k]) for k,v in r.most_common(4)] or 'libre')
print('A) nervios arriba en +-157, con TT-15 y TT-23 de 320 de ancho (x 1090..1410)'); carro('TT-23 de 320',1090,1410,-147,70,837,860); carro('nervio +157',1403.8,1410.2,-131,-31,860,1100)
print('B) nervios debajo del asiento, en +-110, TT-23 alargada 100 mm hacia abajo'); 
for s in(-1,1): carro('nervio %+d'%(110*s),1250+110*s-3.2,1250+110*s+3.2,-247,-147,860,1100)
carro('TT-23 alargada',1130,1370,-247,-147,837,860); puente('TT-23 alargada',-247,-147,837,860); puente('nervios',-247,-147,860,1100); puente('asiento actual',-147,-131,860,1180)
print('C) igual, 75 mm'); puente('TT-23 +75',-222,-147,837,860); puente('garra (labio) hoy',-204,-179,785,867)
M=[(a,b) for n,p,a,b in C if 'LENTAX F2T3' in n and a[0]>0 and a[2]>500][0]; print('motor: fondo y %.1f contra cara superior del asiento -131,3'%M[0][1])
