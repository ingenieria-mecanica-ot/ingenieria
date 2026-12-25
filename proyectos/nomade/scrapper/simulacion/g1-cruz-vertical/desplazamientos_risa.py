import lzma,csv,sys,numpy as np
sys.path.insert(0,'/home/user/wt-puente/proyectos/nomade/scrapper/memorias/puente/lib')
import risa
f='/mnt/project-files/scrapper/datos-risa-V23/DERECHA-CENTRO - V23 Tensores.txt.xz'
d=risa.corrida('DERECHA-CENTRO (tensores)')
D={}; n9=0
for l in lzma.open(f,'rt',encoding='latin-1',errors='replace'):
    q=next(csv.reader([l.strip()],quotechar="'"))
    if len(q)==9 and q[2].strip("'") in d['N']:
        n9+=1
        try: D.setdefault((int(q[1]),q[2]),[]).append([float(x) for x in q[3:]])
        except ValueError: pass
print(n9,len(D),D.get((8,'N372')))
# control: N = EA/L * alargamiento en barras biapoyadas largas, LC 8
E=200.0 # kN/mm2 aprox 199.948
out=[]
for m,(i,j,s) in d['M'].items():
    if (8,i) not in D or (8,j) not in D or 'C80' not in s: continue
    a,b=np.array(d['N'][i]),np.array(d['N'][j]); L=np.linalg.norm(b-a); u=(b-a)/L
    dl=(np.array(D[(8,j)][-1][:3])-np.array(D[(8,i)][-1][:3]))@u
    out.append((d['E'][(8,m,'I')][0],-dl/L*E*1732,m,s))
o=np.array([x[:2] for x in out]); print(len(o),np.corrcoef(o.T)[0,1],np.polyfit(o[:,1],o[:,0],1)); print(d['M']['M232'],[x for x in out if x[2]=='M232'])
