import math
L=[x.strip() for x in open(r'C:\ingenieria\carro-v9-20261229\paquetes\cad-cambios-pistones\EN7-contorno.dxf',encoding='latin1').read().splitlines()]
P=list(zip(L[::2],L[1::2])); i=[k for k,(a,b) in enumerate(P) if a=='2' and b=='ENTITIES'][0]; E=[]
for a,b in P[i+1:]:
    if a=='0':
        if b=='ENDSEC': break
        E.append({'t':b})
    elif a!='8' : 
        try: E[-1][a]=float(b)
        except ValueError: pass
C=[(e['10'],e['20'],e['40']) for e in E if e['t']=='CIRCLE']; LN=[(e['10'],e['20'],e['11'],e['21']) for e in E if e['t']=='LINE']
V=[complex(a,b) for a,b,_,_ in LN]
if __name__=='__main__':
    print(C)
    z0=complex(-286.276,39.373); M=[complex(x,y)-z0 for x in(-50,50) for y in(-50,50)]; D=[complex(a,b) for a,b,r in C if r<12]
    for esp in (0,1):
        best=min((sum(min(abs((m.conjugate() if esp else m)*r-d) for d in D) for m in M),k) for k in range(36000) for r in [complex(math.cos(math.radians(k/100)),math.sin(math.radians(k/100)))])
        print('espejo' if esp else 'directo',best)
    A=sum(V[i].real*V[(i+1)%len(V)].imag-V[(i+1)%len(V)].real*V[i].imag for i in range(len(V)))/2; print('área contorno',abs(A))
    print([ (round(a,2),round(b,2),round(c,2),round(d,2)) for a,b,c,d in LN if math.hypot(c-a,d-b)>8])
