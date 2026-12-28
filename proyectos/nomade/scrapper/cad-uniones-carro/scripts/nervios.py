import pickle,json,numpy as np,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
K=r'C:\ingenieria\carro-uniones-20261228\_control'
MESH,INST=pickle.load(open(K+r'\malla.pkl','rb')); INV=json.load(open(K+r'\inv.json',encoding='utf-8'))
cod=lambda p:p.split('\\')[-1][:-7].split(' - ')[-1]
for k in ('N1','N2','N3','N4','N5','N6','N7','TT15','G10'):
    v=next(v for q,v in INV.items() if cod(q)==k); c=v['croquis'][0]
    print(k,[x[2][0] for x in c['seg'] if not x[1]],c['cotas'],v['cfg'])
for conf,L in INST.items():
    print(conf,collections.Counter(cod(x[1]) for x in L if cod(x[1])[0] in 'N' ))
    for x in L:
        if cod(x[1]) in('N3','N4','G10','N1','G15'):
            a=x[3]; print('  ',x[0],'X',np.round(a[0:3],2),'Y',np.round(a[3:6],2),'Z',np.round(a[6:9],2),'o',np.round(np.array(a[9:12])*1000,1),'det',round(np.linalg.det(np.array(a[:9]).reshape(3,3))))
