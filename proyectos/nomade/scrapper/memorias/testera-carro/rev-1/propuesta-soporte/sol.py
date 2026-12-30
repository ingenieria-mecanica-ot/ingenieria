from fe import *
def tens(M,P):    # P (6,k) -> por lamina vm superficie y esfuerzos
    o=[]
    for nm,ce,A,t_,sm,sf,Rm in M['S']:
        a=np.einsum('eak,kq->eaq',sm,P); b=np.einsum('eak,kq->eaq',sf,P); o.append((nm,ce,A,a,b))
    return o
vm=lambda s:np.sqrt(s[:,0]**2+s[:,1]**2-s[:,0]*s[:,1]+3*s[:,2]**2)
pr=lambda s:abs((s[:,0]+s[:,1])/2)+np.hypot((s[:,0]-s[:,1])/2,s[:,2])
def zonas(ce,hoy=False):
    x,y=ce[:,0],ce[:,1]; r=np.hypot(x,y); der=np.where(y>-100,1e9,170+(y+100)/80*70-x)
    return {'pie cordon':(y>-174)&(y<-168)&(x>-166)&(der>8),'pie(x en nervios)':(y>-174)&(y<-168)&((abs(x+155)<14)|(abs(x-85)<14))&(der>8),
     'bajo agujero':(y>-165)&(y<-100)&(abs(x)<90)&(r<125),'tiras':(y>-90)&(y<52)&(abs(x)>70),'junto a supl':(y>=40)&(y<62)&(abs(x)>70)}
def casos():
    TP,TN,W=c.TP*1e3,c.TN*1e3,nt.W*1e3; D0,DH=c.D0,c.DH
    for k,s_,sd,sh_,sz in itertools.product((1.,3.),(1,-1),(1,-1),(1,-1),(1,-1)):
        yield 'serv',k,c.ext(W,s_*TN),f5(sd*D0+sh_*DH,sz*.5)
        yield 'pat dz.5',k,c.ext(W,s_*TP),f5(sd*D0+sh_*DH,sz*.5)
        yield 'III 1.2',k,c.ext(1.2*W,s_*1.2*TP),f5(1.2*(sd*D0+sh_*DH),0.)
        yield 'III 1.2 + dz.5',k,c.ext(1.2*W,s_*1.2*TP),f5(1.2*(sd*D0+sh_*DH),sz*.5)
        yield 'II',k,c.ext(1.33*W,s_*1.33*TN),f5(1.33*(sd*D0+sh_*DH),sz*.53)
        yield 'R1 rango sin dz',k,c.ext(0,s_*2*TN),f5(sd*D0+sh_*2*DH,0.)
        yield 'R2 rango dz1',k,c.ext(0,s_*2*TN),f5(sd*D0+sh_*2*DH,sz*1.)
        yield 'dz1 solo',k,np.zeros(6),f5(np.zeros(4),1.)
def corre(M,rot,hoy=False):
    print('==',rot,'nudos',len(M['N']),'k_z libre',round(1/M['C'][2,2]/1e3,2)); G={}
    for nm,k,e,d in casos():
        q,p=res(M['C'],k,e,d); g=G.setdefault(nm,dict(F=0,Fz=0,Mrod=0,Mboca=0,P=[]))
        g['F']=max(g['F'],np.hypot(q[0],q[1])/1e3); g['Fz']=max(g['Fz'],abs(q[2])/1e3)
        for n,z in (('Mrod',c.ZR),('Mboca',t.Z1)): g[n]=max(g[n],np.hypot(q[3]-(t.ZK-z)*q[1],q[4]+(t.ZK-z)*q[0])/1e6)
        g['P'].append(p)
    for nm,g in G.items():
        P=np.array(g.pop('P')).T; r={}
        for n,ce,A,a,b in tens(M,P):
            if n=='cara':
                f=np.maximum(vm(a+b),vm(a-b)); pp=np.maximum(pr(a+b),pr(a-b)); 
                for zn,m in zonas(ce).items(): r[zn]=(round(float(f[m].max())),round(float(pp[m].max())))
                m=zonas(ce)['pie cordon']; 
                if nm=='dz1 solo': 
                    j=0; x=ce[m][:,0]; sy=abs(b[m][:,1,0]); o=np.argsort(x); bins=np.linspace(-170,100,10); prof=[round(float(np.average(sy[(x>=u)&(x<w)]))) for u,w in zip(bins,bins[1:]) if ((x>=u)&(x<w)).any()]
            elif n=='hor': m=ce[:,2]>M['zf']+8; r['hor']=(round(float(np.maximum(vm(a+b),vm(a-b))[(ce[:,2]<905)&m].max())),)
            else: m=ce[:,2]>M['zf']+8; r['nerv']=(round(float(vm(a)[m&(ce[:,2]<940)].max())),)
        B=np.array([M['bul'](P[:,i]) for i in range(P.shape[1])]); r['bulon V,N kN; Mx kNm']=tuple(np.round((np.hypot(B[...,0],B[...,1]).max()/1e3,abs(B[...,2]).max()/1e3,abs(B[...,3]).max()/1e6),2).tolist())
        print(f'{nm:16}',{a:round(float(b),2) for a,b in g.items()},r)
    print('  perfil sy pie cordon por mm de dz, x=-170..100:',prof)
if __name__=='__main__':
    corre(modelo(6.35,'supl'),'propuesta supl')
