import pickle,sys,json,collections,math,numpy as np
S=sys.argv[1]; o=pickle.load(open(S+'/v3/t.pkl','rb')); B=[(n,'/'.join(p[1:]),q.min(0),q.max(0)) for n,p,q,_ in o]
G=[b for b in B if 'Testera' in b[1] and any(k in b[0] for k in('TT-11','TT-12','TT-13','TE-01'))]; print('garra completa hoy',len(G),collections.Counter(b[0][-5:] for b in G))
r=collections.defaultdict(set)
for n,p,a,b in G:
    s=np.sign(a[0]+b[0]); A,Z=a+[-660*s,0,0],b+[-660*s,0,0]
    if 'TE-01' in n: A,Z=A-[17,17,0],Z+[17,17,0]        # el perno solo trae los vertices de la costura: se le da el diametro entero
    for m,q,c,e in B:
        if any(m is g[0] and c is g[2] for g in G): continue
        ov=np.minimum(Z,e)-np.maximum(A,c)
        if (ov>.5).all(): r[m[-34:],q.split('/')[0][-24:]].add((n[-5:],tuple(int(round(float(x))) for x in ov)))
print('cajas que pisan la garra nueva:'); [print('  ',k,sorted(v)[:4]) for k,v in r.items()]
# puntas: largo total 2880, chapa de extremo 9,525 por dentro de x = 1440; lateral del bloque y diafragma de la V3
ext=1440-9.525; lat=1427.6; print('cara interior del extremo %.2f; lateral TT-16 termina en %.1f; hueco %.2f mm; diafragma TT-05 4,8'%(ext,lat,ext-lat)); print('largo que entra entre extremos (TT-18, TT-24, TT-25): %.2f'%(2*ext))
print('si el extremo hace de diafragma: cara exterior en %.1f, largo total %.1f, TT-18/24/25 %.1f'%(lat+9.525,2*(lat+9.525),2*lat))
# M16 de arriba con 1/4 + 1/4: apoyo mas cercano y tension con chapas sueltas o trabajando juntas (T de III-5a)
x=1250+137.4; print('M16 en x=%.1f: al diafragma/lateral %.1f mm; en z a la cara interna del alma %.1f mm'%(x,lat-x,83-32.5))
for T in(10.,):
    for e in(32.5,40.2):
        b=2*e+30; print('T %.0f kN, apoyo a %.1f mm: dos chapas sueltas %.0f MPa; juntas 12,7 %.0f MPa'%(T,e,6*T*1e3*e/(b*2*6.35**2),6*T*1e3*e/(b*12.7**2)))
t=json.load(open(S+'/v3/Tensores.json',encoding='utf-8')); print('motores',[p['centro_mm'] for p in t['piezas'] if 'LENTAX' in p['ruta']])
