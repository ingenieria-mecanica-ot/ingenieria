"""Lee un contorno DXF (LINE) y lo devuelve como rectas y arcos: leer(ruta) -> (circulos, lazo)."""
import math
def ent(f):
    L=[x.strip() for x in open(f,encoding='latin1')]; s=False; E=[]
    for c,v in zip(L[::2],L[1::2]):
        if (c,v)==('2','ENTITIES'): s=True; continue
        if not s: continue
        if c=='0':
            if v=='ENDSEC': break
            E.append((v,{}))
        elif E and c.isdigit():
            try: E[-1][1].setdefault(int(c),[]).append(float(v))
            except ValueError: pass
    return E
if __name__=='__main__':
    import glob,collections,sys
    for f in sorted(glob.glob(sys.argv[1]+'/*.dxf')):
        E=ent(f); print('##',f.replace('\\','/').split('/')[-1],dict(collections.Counter(e[0] for e in E)))
        for t,d in E:
            if t in('CIRCLE','ARC'): print('  ',t,d.get(10),d.get(20),'R',d.get(40),d.get(50),d.get(51))
        V=[(d[10][0],d[20][0]) for t,d in E if t=='VERTEX'] or [p for t,d in E if t=='LWPOLYLINE' for p in zip(d[10],d[20])] or [(d[10][0],d[20][0]) for t,d in E if t=='LINE']
        n=len(V); out=[]
        for i in range(n):
            a,b=V[i],V[(i+1)%n]; l=math.dist(a,b)
            if l>4: out.append('(%.2f,%.2f)-(%.2f,%.2f)'%(*a,*b))
        print('  vértices',n,'rectas>4mm:',' '.join(out)[:900])
