"""Cartelas G del carro con otro espesor de chapa: resistencia y fatiga. NO USAR para afinar: anula los momentos de punta de las diagonales. RISA V15, tubos 50x50x3.2.
Uso: python3 cartelas.py 4.76"""
import sys,json,pickle,time; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'lib'))
import calc_nudos as C, fatiga_carro as FC
dt=C.AQ.parent/'datos'; t=float(sys.argv[1]); t0=time.time()
D=pickle.load(open(dt/'P.pkl','rb')); G=json.loads((dt/'uniones.json').read_text()); G['ramas']=[]
for g in G['cartelas']: g['t']=t
M=C.Modelo(D,G); K={g['id']:C.armar_cartela(M,g) for g in G['cartelas']}
e=lambda g,l,cs:C.eval_cartela(M,*K[g['id']],g,l,cs)
R=C.correr(M,e,G['cartelas']); p={g['id']:g['pieza'] for g in G['cartelas']}
if t==4.76: print(list(R.items())[:2], len(R))
o={}
for (i,q),r in R.items():
    k=p[i]; u=float(r[0]); 
    if u>o.get(k,{}).get('r',(0,))[0]: o.setdefault(k,{})['r']=(round(u,2),q)
for g in G['cartelas']:
    for q,r in FC.fat(e,g).items():
        u=float(r['U']); k=g['pieza']
        if u>o.setdefault(k,{}).get('f',(0,))[0]: o[k]['f']=(round(u,2),q)
for k,v in sorted(o.items(),key=lambda x:int(x[0][1:])): print(t,k,v)
print('s',round(time.time()-t0))
