import json,sys,numpy as np
def rf(v):
    """flujo de lluvia de una historia abierta: (rango, cuenta)"""
    s=[v[0]]
    for x in v[1:]:
        if x==s[-1]: continue
        if len(s)>1 and (s[-1]-s[-2])*(x-s[-1])>0: s[-1]=x
        else: s.append(x)
    st=[];out=[]
    for x in s:
        st.append(x)
        while len(st)>=3:
            X=abs(st[-1]-st[-2]);Y=abs(st[-2]-st[-3])
            if X<Y: break
            if len(st)==3: out.append((Y,.5)); st.pop(0)
            else: out.append((Y,1.)); l=st.pop(); st.pop(); st.pop(); st.append(l)
    out+=[(abs(a-b),.5) for a,b in zip(st,st[1:])]
    return out
assert sum(c for r,c in rf([0,3,0,3,0]) if r==3)==2
if __name__=='__main__':
    r=json.load(open(sys.argv[1])); ev=r['ev']
    X=[e[2] for e in ev]; Z=[e[3] for e in ev]
    f=48731.15*65/r['rec']; print('factor vida',f)
    for nom,V,L in (('carro x',X,18.04),('puente z',Z,None)):
        o=rf(V); a=np.array(o); b=[0,.5,1,2,4,6,9,12,15,19,30]
        h,_=np.histogram(a[:,0],b,weights=a[:,1]); print(nom,{f'{b[i]}-{b[i+1]}':(round(h[i],1),f'{h[i]*f:.2g}') for i in range(len(h)) if h[i]})
        if L: print(' equivalentes m=3 a carrera completa', f"{(a[:,1]*(a[:,0]/L)**3).sum()*f:.3g}", 'lineal', f"{(a[:,1]*(a[:,0]/L)).sum()*f:.3g}")
