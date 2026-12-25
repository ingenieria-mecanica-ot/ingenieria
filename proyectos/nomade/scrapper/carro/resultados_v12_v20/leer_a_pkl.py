# un reporte: opcionalmente lo copia de Drive, lo lee y guarda el .pkl
import sys,os,csv,pickle,shutil
from lector import leer
f,loc,out,bs=sys.argv[1:5]
if f!=loc and not (os.path.exists(loc) and os.path.getsize(loc)==os.path.getsize(f)):
    shutil.copyfile(f,loc+'.p'); os.replace(loc+'.p',loc)
b=set()
if bs!='-':
    c,p=bs.rsplit('|',1); b={r[p] for r in csv.DictReader(open(c,encoding='utf-8'),delimiter=';')}
R=leer(loc,b); pickle.dump(R,open(out+'.p','wb')); os.replace(out+'.p',out); print(os.path.basename(out),{k:len(v) for k,v in R.items()},flush=True)
