"""Bridas BR1-G, bases BR1-UT y placas del cilindro EN7/EN11 con otros espesores, solo resistencia. PRELIMINAR: esfuerzos RISA V15."""
import sys,json,pickle; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'lib'))
import bridas as b, pivotes as P, extras as E, calc_nudos as C, numpy as np
D=pickle.load(open(C.AQ.parent/'datos/P.pkl','rb')); G=json.loads((C.AQ.parent/'datos/uniones.json').read_text()); M=C.Modelo(D,G)
F={(uc,m,lc):dict(b.fuerzas(M,uc,m,n,c,lc),cs=C.caso(lc)) for uc,L in b.U.items() for m,n,c in L for lc in D['LC'] if C.caso(lc)}
T0=dict(b.TUT)
for tp,dt in ((15.88,0),(12.7,6.35),(9.53,6.35)):
    b.TP=tp; b.TUT={k:v-dt for k,v in T0.items()}
    for uc in b.U:
        o={}
        for (u,m,lc),f in F.items():
            if u==uc:
                for k,v in b.verificar(uc,f).items(): o[k]=max(o.get(k,0),float(v))
        print(tp,uc,'base',b.TUT[uc],[(k[:34],round(v,2)) for k,v in sorted(o.items(),key=lambda x:-x[1]) if k[0]!='_'][:4],'flex',round(o['flexión de la placa en la esquina del tubo'],2),'aplast',round(o['aplastamiento y desgarro en la placa'],2),'rosca',round(o['barrido de la rosca en la base'],3))
print('Fu F36',C.B.FU_F36,'rosca kN Le',[ (t,round(.6*C.B.FU_F36*.875*np.pi*16*min(t-4,16)/1e3)) for t in (28.58,22.23,19.05,15.88,12.7)],'bulon kN',round(620*b.AB/1e3))
N=max(abs(E.D['S'][v][i,0,0]) for v in ('M131','M132') for i,l in enumerate(E.D['LC']) if C.caso(l)); print('N cil',N)
for t in (15.88,12.7,9.53):
    print(t,'EN7',{n[:22]:round(float(u),2) for n,u in P.oreja(N,28,29,[(t,21.5)],21.5).items()})
    print(t,'EN11 con EN13',{n[:22]:round(float(u),2) for n,u in P.oreja(N,28,29,[(t,14.5),(9.53,14.5)],14.5).items()})
# CP2, fondo del canasto: todo el peso de las losas por los dos bordes largos, brazo 20 mm (luz medida en el STEP V8: 10 mm)
q = 1.5 * 35.2e3 / 2 / 1100
for t in (6.35, 4.76): print('CP2', t, 'flexión', round(q * 20 / (.9 * 235 * t ** 2 / 4), 2))
