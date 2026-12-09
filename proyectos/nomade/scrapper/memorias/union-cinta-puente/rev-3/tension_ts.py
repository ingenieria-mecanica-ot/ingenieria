# Unión cinta–puente Rev. 3 — compresión del transversal (TS) 80×80 bajo cada poste, para k_p de CIRSOC 302 cap. 8.
# Cota de la compresión (axil + flexión biaxial, ×ν, LC 8–68) en el transversal 80×80 que recibe cada poste de la cinta:
# máximo en las 5 estaciones de la barra física (el nudo del poste es intermedio).
import lzma,csv,glob,os,json
from pathlib import Path
D=str(Path(__file__).resolve().parents[3]/'datos-risa'/'V19')+'/'
A,S=1769.4,1.550e6/40   # misma sección que calc_rev3.py (r_ext = 2t, S18-1)
res={}
for fp in sorted(glob.glob(D+'*.txt.xz')):
    k=os.path.basename(fp)[23:-7];nodes={};mem={};St={};lc=m=None;i=0;seenIJ=False
    with lzma.open(fp,'rt',encoding='latin-1') as h:
        for i,l in enumerate(h):
            p=l.rstrip('\n').split(',');n=len(p)
            if n==7 and i<1400:
                r=next(csv.reader([l],quotechar="'"))
                try: nodes[r[1]]=tuple(map(float,r[2:5]))
                except: pass
            elif n==11 and "'M" in p[1]:
                r=next(csv.reader([l],quotechar="'"));mem[r[1]]=(r[2],r[3],r[6])
            elif n==10 and p[3] in ('I','J'): seenIJ=True
            elif n==10 and not seenIJ and i>1400:
                r=next(csv.reader([l],quotechar="'"))
                if r[1]!='': lc,m=int(r[1]),r[2]
                if 8<=lc<=68 and mem.get(m,('','',''))[2]=='1_Transversal Puente C80':
                    N,Vy,Vz,T,My,Mz=map(float,r[4:10])
                    f=N*1e3/A+(abs(My)+abs(Mz))*1e6/S
                    if f>St.get(m,(-1e9,))[0]: St[m]=(f,lc,int(r[3]))
    posts=[m for m,v in mem.items() if v[2]=='1_Union Cinta Puente']
    for p in posts:
        x,y,z=nodes[mem[p][0]]
        for t,v in mem.items():
            if v[2]!='1_Transversal Puente C80': continue
            a,b=nodes[v[0]],nodes[v[1]]
            if abs(a[0]-x)<1 and abs(b[0]-x)<1 and abs(a[1]-y)<1 and abs(b[1]-y)<1 and min(a[2],b[2])-1<=z<=max(a[2],b[2])+1:
                if St[t][0]>res.get(p,(-1e9,))[0]: res[p]=(St[t][0],k,t)+St[t][1:]
for p,v in sorted(res.items(),key=lambda x:-x[1][0]): print(p,round(v[0],1),v[1:])
json.dump(res,open(Path(__file__).with_name('ts_compresion.json'),'w'))
