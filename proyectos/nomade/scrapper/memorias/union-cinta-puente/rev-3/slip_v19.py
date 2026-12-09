# Unión cinta–puente Rev. 3 — deslizamiento cinta–puente en cada apoyo (desplazamientos de nudos V19, LC 8 y 94).
import lzma,csv,glob,os,numpy as np,json
from pathlib import Path
D=str(Path(__file__).resolve().parents[3]/'datos-risa'/'V19')+'/'
def load(fp):
    nodes={};mem={};disp={};seen=0
    with lzma.open(fp,'rt',encoding='latin-1') as h:
        for i,l in enumerate(h):
            p=l.rstrip('\n').split(',');n=len(p)
            if n==7 and i<1400:
                r=next(csv.reader([l],quotechar="'"))
                try: nodes[r[1]]=tuple(map(float,r[2:5]))
                except: pass
            elif n==11 and "'M" in p[1]:
                r=next(csv.reader([l],quotechar="'")); mem[r[1]]=(r[2],r[3],r[6])
            elif n==9 and i>1400:
                r=next(csv.reader([l],quotechar="'"))
                if r[0]=='1' and disp=={} and seen==0: seen=1
                if r[1].isdigit() and r[2].startswith('N'):
                    try: v=tuple(float(x) for x in r[3:9])
                    except: continue
                    if r[6]!='' and len(r)>6: pass
                    disp.setdefault(int(r[1]),{})[r[2]]=v
    return nodes,mem,disp
out={}
for fp in sorted(glob.glob(D+'*.txt.xz')):
    k=os.path.basename(fp).replace('Scrapper_V19_Integrado_','').replace('.txt.xz','')
    nodes,mem,disp=load(fp)
    posts=[m for m,v in mem.items() if v[2]=='1_Union Cinta Puente']
    res={}
    for lc in (8,94):
        d=disp[lc]
        # el bloque de reacciones también tiene 9 columnas: quedarse con la última aparición (desplazamientos)
        res[lc]={m:(nodes[mem[m][1]][0],nodes[mem[m][1]][2],d[mem[m][1]][0]-d[mem[m][0]][0],d[mem[m][0]][0]) for m in posts}
    out[k]=res
    print(k,len(posts))
json.dump(out,open(Path(__file__).with_name('slip_v19.json'),'w'))
