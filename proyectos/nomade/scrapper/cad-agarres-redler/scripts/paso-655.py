tuerca_lado={}
def nube(y,paso=4):
    A=np.array(y.Transform2.ArrayData[:12]); R_=A[:9].reshape(3,3); o=[]
    for F in carasde(y):
        T3=F.GetTessTriangles(True)
        if not T3: continue
        for tr in ((np.array(T3).reshape(-1,3)@R_+A[9:12])*1000).reshape(-1,3,3):
            n=max(1,int(max(np.linalg.norm(tr[i]-tr[i-1]) for i in range(3))/paso)); n=min(n,120)
            a,b=np.meshgrid(np.arange(n+1),np.arange(n+1)); m=(a+b)<=n; o.append(tr[0]+np.outer(a[m]/n,tr[1]-tr[0])+np.outer(b[m]/n,tr[2]-tr[0]))
    return np.vstack(o) if o else np.zeros((0,3))
def llave(L):
    print('##',pos_(L)); C_={}; BX={z.Name2:(cj(z) if z.GetBox(False,False) else None) for z in TODO}; TD=[z for z in TODO if BX[z.Name2] and z.GetBodies2(0)]
    for b in [z for z in TD if re.search('x 95$',z.ReferencedConfiguration) and BX[z.Name2][0]>0]:
        c=cj(b); y0,z0=(c[1]+c[4])/2,(c[2]+c[5])/2; xa,xb=c[0],c[3]; out=[]
        for nom,x1,x2,sg in (('cabeza',xa,xa+12.5,-1),('tuerca',xb-(28 if '90' in b.ReferencedConfiguration else 23.5),xb,1)):    # tuerca: 18 más la punta de hasta 10
            rr=(1e9,''); ax=(1e9,'')
            for z in TD:
                if z.Name2==b.Name2 or re.search(r'7414|7416',z.Name2) and max(abs((BX[z.Name2][1]+BX[z.Name2][4])/2-y0),abs((BX[z.Name2][2]+BX[z.Name2][5])/2-z0))<2: continue
                q=BX[z.Name2]
                if q[0]>x2+130 or q[3]<x1-130 or q[1]>y0+90 or q[4]<y0-90 or q[2]>z0+90 or q[5]<z0-90 or not z.GetBodies2(0): continue
                if z.Name2 not in C_: C_[z.Name2]=nube(z)
                P=C_[z.Name2]; 
                if not len(P): continue
                r_=np.hypot(P[:,1]-y0,P[:,2]-z0); m=(P[:,0]>x1+.5)&(P[:,0]<x2-.5)
                if m.any() and r_[m].min()<rr[0]: rr=(round(float(r_[m].min()),1),N(z).split('/')[-1][-26:])
                m=(r_<25)&((P[:,0]<x1+.5) if sg<0 else (P[:,0]>x2-.5)); 
                if m.any(): d=float((x1-P[m,0].max()) if sg<0 else (P[m,0].min()-x2)); d<ax[0] and (ax:=(round(d,1),N(z).split('/')[-1][-26:]))
            out.append((nom,'radio libre',rr,'axial',ax))
        print(b.Name2.split('/')[-1],b.ReferencedConfiguration[-8:],[round(v) for v in (y0,z0)],out)
t=time.time(); llave(639); print(round(time.time()-t))

r=choques2(K); print('choques agarres',{k[:2]:v for k,v in r.items() if v>.5 and re.search(r'EN\d|EP[12]|7412|7414|7416|471 - 40',str(k[:2])) and not (re.search('7412',str(k[:2])) and re.search('7414',str(k[:2])))})
NUEVO={k[:2]:v for k,v in r.items() if v>.5}
STP=SAL_+r'\step'; os.makedirs(STP,exist_ok=True); sw.SetUserPreferenceIntegerValue(75,214)
for L_ in (639,539):
    print(pos_(L_)); f=STP+rf'\10.04 - Carro Redler - Pistones - cilindros a {L_}.STEP'; K.ClearSelection2(True); print(K.SaveAs3(f,0,1),os.path.getsize(f)//1024,'kB')
print(dC.SetSystemValue3(vC0,1,None)); K.EditRebuild3(); print(largos(),errores(K))
