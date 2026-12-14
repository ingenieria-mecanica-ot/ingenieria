import pickle,numpy as np,collections,csv
nodes=pickle.load(open('nodes.pkl','rb'))
def tipo(d):
    x,y,z=d['c']; m=set(k.split('_')[-1] if '_' in k else k for k in d['mem']); pl=set(d['pl'])
    az=abs(z)
    if any('BSR' in p for p in pl) and 'R' in m and y<0: return 'K','Refuerzo 80×80 sobre brida BSR'
    if any(p.startswith('BLT') for p in pl) and 'CBLT' in m and len(m)==1: return 'J','Extremo del cordón 120×120 sobre brida lateral BLT'
    if any(p.startswith('BS') for p in pl) and 'CT' in m and y<0: return 'I','Pie de columna de extremo sobre bridas BLT/BS (nervios N1)'
    if y>800 and az>10600: return 'H','Punta en voladizo del riel HEB (transversal TS + saliente 50×50)'
    if y>800 and az>10000: return 'G','Extremo superior sobre el riel HEB (columna CT, Pratt, refuerzo, G7/G9/G6)'
    if y>800 and az<200: return 'L','Junta central superior: soldaduras (columna CUP, G1, G9, R-ALA, llaves ES/HS)'
    if y<-800 and az<200: return 'M','Junta central inferior: soldaduras (columna CUP, G2, G9, chapas EI/HI en cordón ranurado)'
    if y>800 and m=={'M'}: return 'C','Montante 50×50 bajo el riel HEB, a mitad de vano (paso de la rueda del carro)'
    if y>800 and abs(x)>500: return 'B','Nudo superior tipo sobre el riel HEB (G8, G4, G5, R-AL, R-ALA L500)'
    if y<-800 and abs(x)>500: return 'A','Nudo inferior tipo sobre el cordón 120×120 (G8, G3, G5)'
    if abs(y)<100 and abs(x)>500: return 'D','Cruce de diagonales Pratt con montante (media altura)'
    if abs(x)<100 and abs(y)>800: return 'E','Cruce de diagonales horizontales 50×50 (techo y piso)'
    if abs(x)<100 and abs(y)<100: return 'F','Cruce de diagonales verticales en planos transversales (50×50; 80×80 en extremos)'
    return '?','?'
rows=[]
for d in nodes:
    t,desc=tipo(d); x,y,z=np.round(d['c']).astype(int)
    rows.append([t,desc,x,y,z,' + '.join(f'{k.split("_")[-1]}×{v}' if v>1 else k.split('_')[-1] for k,v in sorted(d['mem'].items())),' + '.join(sorted(set(b.split('_')[0] for b in d['thru']))),' + '.join(f'{k.split("_")[-1]}×{v}' if v>1 else k.split('_')[-1] for k,v in sorted(d['pl'].items()))])
rows.sort(key=lambda r:(r[0],r[4],r[2],r[3]))
w=csv.writer(open('inventario_nudos_step.csv','w',newline='',encoding='utf-8'))
w.writerow(['tipo','descripcion','x_transv_mm','y_vert_mm','z_largo_mm','extremos de barra que llegan','barra continua que pasa','chapas a menos de 250-300 mm'])
w.writerows(rows)
c=collections.Counter((r[0],r[1]) for r in rows)
for k,v in sorted(c.items()): print(k[0],v,k[1])
print(sum(c.values()))
