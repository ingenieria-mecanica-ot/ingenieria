# control del archivo de cambios: tabla contra JSON, pesos, y encuentros con la V3
import json,re,sys
S=sys.argv[1]; j=json.load(open(S+'/testera.json',encoding='utf-8')); md=open(S+'/cambios.md',encoding='utf-8').read()
num=lambda x: float(x.replace('.','').replace(',','.')) if ',' in x else float(x)
T={}
for l in md.split('\n'):
    c=[x.strip() for x in l.strip('|').split('|')]
    if re.match(r'TT-\w+$',c[0]) and len(c)>=8: T[c[0]]=(int(c[2]),*map(num,c[3:7]),c[7])
J={p['codigo']:p for p in j['piezas']}; print('codigos tabla/JSON',len(T),len(J),'solo en uno:',set(T)^set(J))
for k in sorted(set(T)&set(J)):
    p=J[k]; a=(p['cant'],p['t'],p['ancho'],p['largo'],p['kg']); w=p['cant']*p['t']*p['ancho']*p['largo']*7.85e-6
    e=[] if all(abs(x-y)<.11 for x,y in zip(a,T[k][:5])) else ['tabla distinta de JSON %s'%(T[k][:5],)]
    if abs(w-p['kg'])>.15: e.append('kg %.1f, t*a*l da %.1f'%(p['kg'],w))
    print(' ',k,a,p['estado'].encode('ascii','replace').decode(),e or 'OK')
print('suma %.1f dice %.1f | total %.1f | x_fin %s garra %s nervios %s'%(sum(p['kg'] for p in j['piezas']),j['chapas_kg'],j['total_kg'],j['x_fin'],j['x_garra'],j['x_nervios']))
lat=1427.6; f=j['x_fin']; print('extremo: interior en %.2f, lateral del bloque termina en %.1f, hueco %.2f'%(f-J['TT-10']['t'],lat,f-J['TT-10']['t']-lat))
L=J['TT-18']['largo']; print('TT-18 %.1f TT-24 %.1f TT-25 %.1f; entre extremos %.1f'%(L,J['TT-24']['largo'],J['TT-25']['largo'],2*(f-J['TT-10']['t'])))
print('a verificar:',[k for k,p in J.items() if 'verificar' in p['estado']]); print('=== texto'); print(md.encode('ascii','replace').decode())
