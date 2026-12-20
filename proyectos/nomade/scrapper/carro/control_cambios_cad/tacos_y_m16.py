import pickle,sys,numpy as np
S=sys.argv[1]; o=pickle.load(open(S+'/v3/t.pkl','rb')); f=lambda x:round(float(x),1)
def cil(cs,vert=True):
    r={}
    for R,T in cs:
        if abs(abs(T[1,2])-1)<1e-3: r.setdefault((f(T[0,3]),f(T[2,3])),set()).add(f(2*R))
    return sorted((k,sorted(v)) for k,v in r.items())
for n,p,q,c in o:
    a,b=q.min(0),q.max(0); m=(a+b)/2
    if m[0]<0 or m[2]<0: continue
    if any(k in n for k in('TT-18','TT-26','TT-27','BD-02','BC-02')) and 600<m[2]<900 or ('TT-18' in n and m[2]>0):
        print(n[-30:],'x %.0f..%.0f y %.1f..%.1f z %.0f..%.0f'%(a[0],b[0],a[1],b[1],a[2],b[2])); print('    agujeros verticales (x,z): diametros',[k for k in cil(c) if k[0][0]>0][:16])
    if 'DRS' in n and m[0]>1000 and 600<m[2]<900 and b[1]>130: print(n[:50],'y hasta %.1f'%b[1],'| verticales',[k for k in cil(c) if k[0][0]>1080][:14])
M=[(1250+s*137.4,750+t*32.5) for s in(-1,1) for t in(-1,1)]
print('M16 de arriba en',[(f(x),f(z)) for x,z in M])
for n,p,q,c in o:
    a,b=q.min(0),q.max(0)
    if b[1]<138 or a[1]>260: continue
    h=[(f(x),f(z)) for x,z in M if a[0]-12<x<b[0]+12 and a[2]-12<z<b[2]+12]
    if h and 'DRS' not in n and 'TT-18' not in n: print('  cubre M16:',n[-34:],'y %.1f..%.1f'%(a[1],b[1]),h)
