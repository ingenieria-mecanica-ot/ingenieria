"""Publica ISO 7412 - M20 en la Toolbox local y en la maestra, y actualiza su línea en las dos listas. Autorizado por Fede (tarjeta 30/12/2026 18:54)."""
import hashlib, os, shutil, time
R=r'browser\ISO\bolts and screws\hex bolts - structural\ISO 7412 - M20.SLDPRT'
N=r'C:\ingenieria\agarres-redler-20261230\toolbox\ISO 7412 - M20.SLDPRT'
L=r'C:\SOLIDWORKS Data'; M=r'G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra'
RES=r'C:\ingenieria\respaldo-toolbox-20261230-7412'
h=lambda f: hashlib.sha1(open(f,'rb').read()).hexdigest().upper()
VIEJO='3E315E8F8B51823CB7C132067126B98D9E6ACD1F'
D=[os.path.join(L,R),os.path.join(M,'SOLIDWORKS Data',R)]
for f in D+[RES+r'\local\ISO 7412 - M20.SLDPRT',RES+r'\maestra\ISO 7412 - M20.SLDPRT']: assert h(f)==VIEJO,f
listas={}
for n in ('lista-sha1.csv','piezas-propias.csv'):
    b=open(os.path.join(M,n),'rb').read(); assert h(os.path.join(RES,'maestra',n))==hashlib.sha1(b).hexdigest().upper(); assert b.count(VIEJO.encode())==1; listas[n]=b
for f in D: shutil.copy2(N,f)
s=h(N); assert all(h(f)==s for f in D); st=os.stat(D[1]); mod=time.strftime('%Y-%m-%dT%H:%M:%S',time.localtime(st.st_mtime))
for n,b in listas.items():
    T=b.split(b'\n'); i=next(i for i,l in enumerate(T) if VIEJO.encode() in l); v=T[i]
    T[i]=v.replace(VIEJO.encode(),s.encode()).replace(b'"744629"',f'"{st.st_size}"'.encode()).replace(b'"2026-12-24T14:19:35"',f'"{mod}"'.encode())
    nb=b'\n'.join(T); assert nb!=b and len(T)==len(b.split(b'\n')); open(os.path.join(M,n),'wb').write(nb)
    o=open(os.path.join(M,n),'rb').read(); print(n,'líneas distintas',sum(x!=y for x,y in zip(o.split(b'\n'),b.split(b'\n'))),T[i].decode().strip())
print('sha1',s,'iguales',[h(f)==s for f in D])
