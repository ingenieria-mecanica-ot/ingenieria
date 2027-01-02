import sys; sys.path[:0]=['/home/user/ingenieria/proyectos/nomade/scrapper/carro','/tmp/claude-0/-home-user/b9f6bf06-58a4-558d-adcd-e89518929e38/scratchpad/v8r']
import numpy as np, base64, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from altura_punta import cuadro, TOSCA
from enl import D,V
fig,(a,b)=plt.subplots(1,2,figsize=(13,6.4),gridspec_kw=dict(width_ratios=[1,1.15]))
pr=next(iter(D['protos'].values())); kf=[k for k in pr if k!='v'][0]
for i in D['inst']:
    p=D['protos'][i['n']]; v=V(i)[:,[2,1]]*[-1,1]
    f=p.get('f') or p.get('i') or p.get(kf); f=np.frombuffer(base64.b64decode(f),'<u4').reshape(-1,3) if isinstance(f,str) else np.array(f).reshape(-1,3)
    red='10.06' in i['n'] or '10.06' in i['p']
    a.add_collection(PolyCollection(v[f],facecolor='#8fa6b8' if red else '#c9ccd0',edgecolor='none',zorder=1 if red else 2))
a.axhspan(TOSCA-260,TOSCA,color='#cbb58c',zorder=0); a.text(-3300,TOSCA-190,'tosca',fontsize=12)
a.plot([-900,900],[-100,-100],color='#1f4e9c',lw=2,zorder=5); a.text(1000,-60,'cabeza del riel\ndel carro',color='#1f4e9c',fontsize=11)
a.annotate('',(1500,TOSCA),(1500,-100),arrowprops=dict(arrowstyle='<->')); a.text(1540,-1500,'2609 mm\n(CAD con durmientes)',fontsize=11)
a.annotate('luz de la punta',(-3375,TOSCA+40),(-4300,-1000),fontsize=12,arrowprops=dict(arrowstyle='->'),ha='left')
a.set_xlim(-4400,2700);a.set_ylim(TOSCA-260,2700);a.set_aspect('equal');a.axis('off')
# shortcut: usa la malla del CAD V8 (módulo enl, carpeta del hilo); rehacerla si cambia el STEP
K=[('sin_carga','Sin cargas'),('S1','Peso y arena'),('servicio','Trabajo,\npeor caso'),('choque','Choque\ncontra la pila')]
for j,(L,c,t) in enumerate([(639,'#2e8b57','Carrera 100 y vástago prolongado 105: abierto 639 mm')]):
    q=cuadro(L)['Centro']
    for n,(k,_) in enumerate(K):
        y=q[k]; b.bar(n+j,y,.36,color=c,label=t if n==0 else None); b.text(n+j,y+(3 if y>0 else -3),f'{y:.0f}',ha='center',va='bottom' if y>0 else 'top',fontsize=12)
b.axhline(0,color='#8a6d3b',lw=3);
b.set_xticks(range(4),[t for _,t in K],fontsize=11); b.set_ylabel('Luz entre la punta y el piso [mm]'); b.set_title('Cilindro abierto del todo, redler en el centro del puente',fontsize=12.5); b.legend(frameon=False,fontsize=11,loc='upper right'); b.set_ylim(0,125)
for s in('top','right'): b.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=130)
