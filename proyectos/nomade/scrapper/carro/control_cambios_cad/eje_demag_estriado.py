import pickle,sys,collections,math,numpy as np
S=sys.argv[1]; o=pickle.load(open(S+'/demag/k.pkl','rb'))
for n,p,q,c in o: print(n[:30],'vert',len(q),'caja',q.min(0).round(1),q.max(0).round(1))
def eje(nom):
    for n,p,q,c in o:
        if nom in n: yield n,q,c
for nom in('Shaft','Whe'):
    for n,q,c in eje(nom):
        # eje de giro: direccion del cilindro mas repetido
        d=collections.Counter(tuple(abs(T[:3,2]).round(3)) for _,T in c).most_common(1)[0][0]; k=int(np.argmax(d)); u=[i for i in range(3) if i!=k]
        ce=collections.Counter(tuple(T[u,3].round(2)) for _,T in c if abs(T[k,2])>.999).most_common(1)[0][0]
        r=np.hypot(q[:,u[0]]-ce[0],q[:,u[1]]-ce[1]); an=np.degrees(np.arctan2(q[:,u[1]]-ce[1],q[:,u[0]]-ce[0]))%360
        print('==',n,'eje',k,'centro',ce); print('  radios de vertices',collections.Counter(r.round(2)).most_common(16)); print('  cilindros concentricos (diametro, veces)',collections.Counter(round(2*R,3) for R,T in c if abs(T[k,2])>.999 and np.hypot(*(T[u,3]-ce))<.05).most_common(12)); print('  otros cilindros paralelos',collections.Counter((round(2*R,3),round(float(np.hypot(*(T[u,3]-ce))),2)) for R,T in c if abs(T[k,2])>.999 and np.hypot(*(T[u,3]-ce))>=.05).most_common(8))
        for rr in sorted({x for x,m in collections.Counter(r.round(2)).items() if m>=20 and x<30}):
            s=abs(r-rr)<.006; a=np.unique(an[s].round(2)); a=a[np.insert(np.diff(a)>.02,0,True)]; z=q[s][:,k]; g=np.diff(a) if len(a)>1 else np.array([0]); print('  R %.2f: %d angulos, pasos %s, a lo largo %.1f..%.1f'%(rr,len(a),collections.Counter(g.round(2)).most_common(3),z.min(),z.max()))
        print('  escalones a lo largo:',collections.Counter(q[:,k].round(1)).most_common(12))
