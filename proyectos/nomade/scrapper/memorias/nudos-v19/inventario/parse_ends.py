# Fuerzas de extremo (bloque de 10 columnas con I/J) de las 14 corridas V19 -> ends/<pos>.pkl {(lc,barra,'I'|'J'): (N,Vy,Vz,T,My,Mz)}
import lzma,csv,glob,os,pickle,sys
D='/home/user/ingenieria/proyectos/nomade/scrapper/datos-risa/V19'
for f in sorted(glob.glob(D+'/*.txt.xz')):
    pos=os.path.basename(f)[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    out=f'ends/{pos}.pkl'
    if os.path.exists(out): continue
    E={};lc=m=None
    with lzma.open(f,'rt',encoding='latin-1') as h:
        for l in h:
            p=l.split(',')
            if len(p)==10 and p[3].strip("'") in ('I','J'):
                r=next(csv.reader([l],quotechar="'"))
                if r[1]!='': lc,m=int(r[1]),r[2]
                E[(lc,m,r[3])]=tuple(map(float,r[4:10]))
    pickle.dump(E,open(out,'wb')); print(pos,len(E),flush=True)
