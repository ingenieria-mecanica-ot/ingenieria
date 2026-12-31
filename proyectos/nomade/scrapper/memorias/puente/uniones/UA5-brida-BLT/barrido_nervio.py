"""Barrido del nervio BLT-G3 (UA-5) con RISA V28 Pistón: espesor, alto, largo, recorte, cateto y acero.
Requiere en PUENTE_CACHE los V28_Piston_<posición>.pkl, armados con risa._parse sobre los .txt.xz de RISA/V_Actual/V28_Piston.
Uso: python3 barrido_nervio.py "(6.35,60,120,15,6,220.,310.)" …"""
import sys,os,itertools,importlib.util,json
os.environ['PUENTE_VERSION']='V28'
from pathlib import Path
P=str(Path(__file__).resolve().parents[2])
sys.path[:0]=[P+'/lib',P,P+'/uniones/UA5-brida-BLT']
import risa; risa.AMBAS=[p+' (pistón)' for p in risa.POS]
import fatiga as F; F.VARS=('V28_Piston',)
import fatiga_uniones as FU
def run(a):
    t,H,L,c,h,Fy,Fu=a
    m=FU.modulo('UA5'); n=m.NV; n.update(t=t,H=H,L=L,c=c,h=h); n.update(Lp=H-c,Lz=L-c,ec=(H+c)/2,hr=L-(L-n['fin'])/(H-n['fin'])*max(c-n['fin'],0))
    m.RIB['abajo']=('G3',n['hr']); m0=m.modulo
    m.modulo=lambda b,tt,hr,tr:m0(b,tt,hr,t if hr==n['hr'] else tr)
    G,_=m.evaluar(); r={k:v['todas']['dcr'] for k,v in G.items()}
    q=G['nerv_metal']['todas']['dem']
    r['nerv_metal']=q/min(.75*.6*Fu*t,.6*Fy*t)                 # J4-3 y J4-4
    r['nerv_trac']=q/min(.9*Fy*t,.75*Fu*t)                     # J4-1 y J4-2, como tracción
    FU.modulo=lambda u,_m=m:_m
    _,b=FU.tarea(('UA5','V28_Piston'))
    keep=('nerv','flex_G')
    e={k:round(v,2) for k,v in r.items() if k.startswith(keep)}; f={k:round(v['U'],2) for k,v in b.items() if 'ervio' in k or 'Placa' in k}
    return a,e,f,round(max(v for k,v in r.items() if k.startswith(keep)),2),round(max(f.values()),2),{k:round(v,2) for k,v in r.items() if v>.8}
if __name__=='__main__':
    from multiprocessing import get_context
    T=(220.,310.);F24=(235.,360.)
    C=[eval(x) for x in sys.argv[1:]] or [(12.7,60,120,15,6)+F24,(6.35,60,120,15,6)+T,(6.35,60,120,15,5)+T,(6.35,60,140,15,6)+T,(6.35,60,160,15,6)+T]
    with get_context('spawn').Pool(4,maxtasksperchild=1) as p:
        for a,e,f,x,y,o in p.imap(run,C,1): print(a,'RES',x,e,'\n   FAT',y,list(f.values()),'\n  >.8',o,flush=True)
