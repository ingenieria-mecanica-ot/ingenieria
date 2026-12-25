import pickle,sys,numpy as np
o=pickle.load(open(sys.argv[1]+'/v3/t.pkl','rb')); f=lambda v:[round(float(x),1) for x in v]
print('piezas en el eje de los bulones del taco TT-27 (x 983,1 y 1173,1; z 705 y 795):')
for n,p,q,c in o:
    a,b=q.min(0),q.max(0); m=(a+b)/2
    for x in(983.1,1173.1):
        for z in(705,795):
            if abs(m[0]-x)<6 and abs(m[2]-z)<6 and b[1]>100 and a[1]<260: print('  ',n[-44:],(x,z),'y %.1f..%.1f'%(a[1],b[1]),'ancho',f(b-a))
print('pernos de la garra (TE-01), radio y altura; nueva x = hoy - 660:')
for n,p,q,c in o:
    if 'TE-01' in n:
        a,b=q.min(0),q.max(0); m=(a+b)/2
        if m[0]>0 and m[2]>0:
            R=max(r for r,T in c); X,Y=[(T[0,3],T[1,3]) for r,T in c if r==R][0]; print('   x %.1f -> %.1f, y %.1f, diametro %.1f, z %.0f..%.0f, arriba llega a y = %.1f'%(X,X-660,Y,2*R,a[2],b[2],Y+R))
