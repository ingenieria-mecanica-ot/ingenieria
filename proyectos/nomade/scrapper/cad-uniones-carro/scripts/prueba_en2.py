import math
def sub(doc,nombre):
    f=doc.FirstFeature()
    while f:
        f=como('IFeature',f); g=f.GetFirstSubFeature()
        while g:
            g=como('IFeature',g)
            if g.Name==nombre: return g
            g=g.GetNextSubFeature()
        f=f.GetNextFeature()
def oper2(doc,n): return oper(doc,n) or sub(doc,n)
def ptosM(n): return [como('ISketchPoint',q) for q in como('ISketch',oper(m,n).GetSpecificFeature2()).GetSketchPoints2()]
E2=[c for c in cs if c.Name2.endswith('EN2-1')][0]; o=E2.Transform2.ArrayData; Iz,Iy=o[11]*1000,o[10]*1000; print('I',Iz,Iy)
s_=lambda x,y:(-(x+Iz),y+Iy)    # coordenadas de la pieza EN2 -> croquis del ensamble en Right
m.ClearSelection2(True); planos(m)[2].Select2(False,0); m.SketchManager.InsertSketch(True); k=Croquis(m); T=mxs(m); print('ejes',T(0,0,1),T(0,1,0))
PM=ptosM('Croquis maestro'); O=[p for p in PM if abs(p.X)+abs(p.Y)<1e-9][0]; PI=[p for p in PM if abs(p.X*1000+Iz)<.01 or abs(p.X*1000-Iz)<.01][0]; print('PI',PI.X,PI.Y)
def rect(x0,y0,x1,y1):
    v=[s_(x0,y0),s_(x0,y1),s_(x1,y1),s_(x1,y0)]; L=k.contorno([k.linea(v[i],v[(i+1)%4],True) for i in range(4)])
    for i in(0,2): k.rel('sgVERTICAL2D',L[i])
    for i in(1,3): k.rel('sgHORIZONTAL2D',L[i])
    return L
lob=k.circulo(s_(-Iz,-Iy),50); k.rel('sgCOINCIDENT',k.cen(lob),O)
def centrado(R):
    dg=k.linea((k.ini(R[0]).X*1000,k.ini(R[0]).Y*1000),(k.ini(R[2]).X*1000,k.ini(R[2]).Y*1000),True); k.rel('sgMERGEPOINTS',k.ini(dg),k.ini(R[0])); k.rel('sgMERGEPOINTS',k.fin(dg),k.ini(R[2])); return dg
AN=rect(-100,-100,100,100); da=centrado(AN); k.rel('sgATMIDDLE',PI,da); k.rel('sgSAMELENGTH',AN[0],AN[1])
BU=rect(-50,-50,50,50); db=centrado(BU); k.rel('sgATMIDDLE',PI,db); k.rel('sgSAMELENGTH',BU[0],BU[1])
TO=rect(116,-50,135.05,50); print('tope real EN5?')
et=k.linea(s_(0,0),s_(116,0),True); k.rel('sgMERGEPOINTS',k.ini(et),PI) if False else k.rel('sgCOINCIDENT',k.ini(et),PI); k.rel('sgATMIDDLE',k.fin(et),TO[0]); k.rel('sgHORIZONTAL2D',et)
print('estado',k.estado())
k.cota('Lobulo',100,(60,-60),lob); k.cota('Anclaje',200,(-118,330),AN[1]); k.cota('EntreBulones',100,(-118,265),BU[1]); k.cota('TopeDesdeAnclaje',116,(-180,210),et); k.cota('TopeAlto',100,(-280,200),TO[0]); k.cota('TopeEspesor',19.05,(-245,130),TO[1])
print('estado',k.estado()); m.SketchManager.AddToDB=False; UM=cp.cerrar_croquis(m,'Maestro union pivote'); print(UM.Name); m.ForceRebuild3(False)
# geometría exacta de EN2 en coordenadas de la pieza
Cx,Cy=-Iz,-Iy; Vt=[((85,-100),20),((112,-60),20),((150,-60),15.875),((150,60),15.875),((112,60),20),((85,100),20),((-130,100),25),((Cx-50,0),40)]
u=lambda p,q:((q[0]-p[0])/math.dist(p,q),(q[1]-p[1])/math.dist(p,q))
gx,gy=85-Cx,-100-Cy; dd=math.hypot(gx,gy); al=math.atan2(gy,gx)-math.acos(50/dd); Tq=(Cx+50*math.cos(al),Cy+50*math.sin(al)); lobI=(Cx-50,Cy); print('tangencia',Tq)
def filete(A,P,B,r):
    a_,b_=u(P,A),u(P,B); half=math.acos(a_[0]*b_[0]+a_[1]*b_[1])/2; d=r/math.tan(half); h=(a_[0]+b_[0],a_[1]+b_[1]); n=math.hypot(*h); e=r/math.sin(half)
    s=1 if (P[0]-A[0])*(B[1]-P[1])-(P[1]-A[1])*(B[0]-P[0])>0 else -1
    return (P[0]+a_[0]*d,P[1]+a_[1]*d),(P[0]+h[0]/n*e,P[1]+h[1]/n*e),(P[0]+b_[0]*d,P[1]+b_[1]*d),s
cad=[Tq]+[v for v,_ in Vt]+[lobI]; F=[filete(cad[i],cad[i+1],cad[i+2],Vt[i][1]) for i in range(8)]
for x in F: print([tuple(round(z,2) for z in y) if isinstance(y,tuple) else y for y in x])
importlib.reload(croquis_ctx); from croquis_ctx import *
M=[como('ISketchSegment',q) for q in como('ISketch',UM.GetSpecificFeature2()).GetSketchSegments()]; k=Croquis(m)
par=lambda q:tuple(round(v,1) for p in(k.ini(q),k.fin(q)) for v in(-p.X*1000-Iz,p.Y*1000-Iy))   # en ejes de la pieza
lob=[q for q in M if q.GetType()==1][0]; ln={par(q):q for q in M if q.GetType()==0}
def bus(x0,y0,x1,y1): return ln.get((x0,y0,x1,y1)) or ln[(x1,y1,x0,y0)]
aSup,aInf,aIzq=bus(-100.,100.,100.,100.),bus(-100.,-100.,100.,-100.),bus(-100.,-100.,-100.,100.)
bDer=bus(50.,-50.,50.,50.); tInt=bus(116.,-50.,116.,50.); tSup=[q for p_,q in ln.items() if p_[1]==p_[3]==50. and max(p_[0],p_[2])>130][0]; tExt=[q for p_,q in ln.items() if p_[0]==p_[2] and p_[0]>130][0]
PI=[p for p in ptosM('Croquis maestro') if abs(p.X*1000+Iz)<.01][0]
pm=editar(E2,'Contorno'); vv=vol(pm); k=Croquis(m)
S=[]; act=Tq
for i,(p,c,q,s) in enumerate(F): S+=[k.linea(act,p),k.arco(c,p,q,s)]; act=q
S+=[k.linea(act,lobI),k.arco((Cx,Cy),lobI,Tq,1)]
S=k.contorno(S); print('lados',len(S),k.estado())
R_=k.rel
R_('sgCORADIAL',S[17],lob)
for i in range(18): R_('sgTANGENT',S[i],S[(i+1)%18])
#  0 lóbulo-G, 2 G-H, 4 H-A, 6 A-B, 8 B-C, 10 C-D, 12 D-E, 14 E-F, 16 F-lóbulo
R_('sgCOLINEAR',S[12],aSup); R_('sgHORIZONTAL2D',S[4]); R_('sgHORIZONTAL2D',S[8]); R_('sgVERTICAL2D',S[6]); R_('sgVERTICAL2D',S[16])
for i in(9,11,): R_('sgSAMELENGTH',S[i],S[3])
R_('sgSAMELENGTH',S[1],S[3]); R_('sgSAMELENGTH',S[7],S[5])
def vert(p,*l):
    q=k.punto(p); [R_('sgCOINCIDENT',q,x) for x in l]; return q
g_,h_,c_,d_,e_,f_=vert((85,-100),S[0],S[2]),vert((112,-60),S[2],S[4]),vert((112,60),S[8],S[10]),vert((85,100),S[10],S[12]),vert((-130,100),S[12],S[14]),vert((Cx-50,0),S[14],S[16])
R_('sgCOINCIDENT',g_,aInf); R_('sgVERTICALPOINTS2D',g_,d_); R_('sgVERTICALPOINTS2D',h_,c_); R_('sgHORIZONTALPOINTS2D',f_,PI)
ej=k.linea((0,0),(150,0),True); R_('sgCOINCIDENT',k.ini(ej),PI); R_('sgHORIZONTAL2D',ej); R_('sgATMIDDLE',k.fin(ej),S[6]); print('antes de cotas',k.estado())
k.cota('RadioQuiebre',20,(135,-85),S[3]); k.cota('RadioSalida',15.875,(165,70),S[7]); k.cota('RadioEsquina',25,(-150,110),S[13]); k.cota('RadioCuello',40,(-190,10),S[15])
k.cota('BordeTope',10,(170,56),tSup,S[8],metodo=V); k.cota('SalidaTope',14.95,(143,75),tExt,S[6],metodo=H)
k.cota('ArranqueTope',4,(114,30),c_,tInt,metodo=H); k.cota('BordeBulones',35,(65,115),bDer,d_,metodo=H); k.cota('BordeAnclaje',30,(-115,125),aIzq,e_,metodo=H)
print('estado',k.estado())
m.SketchManager.AddToDB=False; m.SketchManager.InsertSketch(True); a.EditAssembly(); print('reconstruye',m.ForceRebuild3(False)); salud(pm); salud(m); print('vol',vv,vol(pm))
def posicion(comp,croq,destinos):
    """Quita las cotas al origen de un croquis de posiciones y apoya cada punto en su punto del maestro."""
    pm=como('IModelDoc2',comp.GetModelDoc2()); m.ClearSelection2(True); comp.Select4(False,None,False); a.EditPart2(True,False,0)
    g=sub(pm,croq); m.ClearSelection2(True)
    dd=g.GetFirstDisplayDimension(); N=[]
    while dd: dd=como('IDisplayDimension',dd); N.append(como('IDimension',dd.GetDimension2(0)).FullName); dd=g.GetNextDisplayDimension(dd)
    g2=como('IFeature',comp.FeatureByName(croq)) if comp.FeatureByName(croq) else g; print('sel',g2.Select2(False,0)); m.EditSketch(); sk=cp.croquis_activo(m); print(croq,'activo',sk is not None,N)
    rm=como('ISketchRelationManager',sk.RelationManager)
    P=[como('ISketchPoint',q) for q in sk.GetSketchPoints2()]; print('puntos',[(round(q.X*1000,2),round(q.Y*1000,2),q.Type) for q in P]); return pm,sk,rm,P,N
r=posicion(E2,'Posiciones Bulones',None)
for q in r[2].GetRelations(0) or (): q=como('ISketchRelation',q); print(q.GetRelationType(),q.GetEntitiesCount(),end='; ')
A=r[1].ModelToSketchTransform.ArrayData; print([round(x,4) for x in A[:12]])
def atar_puntos(r,refs):
    pm,sk,rm,P,N=r; k=Croquis(m)
    print('borra',[rm.DeleteRelation(como('ISketchRelation',q)) for q in rm.GetRelations(0) if como('ISketchRelation',q).GetRelationType()==1], 'estado',k.estado())
    for q in (como('ISketchPoint',x) for x in sk.GetSketchPoints2()):
        xy=(round(q.X*1000,1),round(q.Y*1000,1)); k.rel('sgCOINCIDENT',q,refs[xy])
    print('estado',k.estado()); m.SketchManager.AddToDB=False; m.SketchManager.InsertSketch(True); a.EditAssembly()
cor={}
for q in [q for p_,q in ln.items() if max(map(abs,p_))==50.]:
    for p in (k.ini(q),k.fin(q)): cor[(round(-p.X*1000-Iz,1),round(p.Y*1000-Iy,1))]=p
print(sorted(cor)); atar_puntos(r,cor)
r=posicion(E2,'Posiciones Pivote',None); O=[p for p in ptosM('Croquis maestro') if abs(p.X)+abs(p.Y)<1e-9][0]
atar_puntos(r,{(round(q.X*1000,1),round(q.Y*1000,1)):O for q in r[3]})
print('reconstruye',m.ForceRebuild3(False)); salud(pm); salud(m); print('vol',vol(pm))
v0=vol(pm); p0=ptos(pm)
def seg2(n,v):
    o=cota(m,n+'@Maestro union pivote',v); print('---',n,o,'a',v,'vol',vol(pm)); salud(pm); salud(m)
    print('   ',ptos(pm)[:4],[(round(q.X*1000,1),round(q.Y*1000,1)) for q in map(lambda q:como('ISketchPoint',q),como('ISketch',sub(pm,'Posiciones Bulones').GetSpecificFeature2()).GetSketchPoints2())]); cota(m,n+'@Maestro union pivote',o)
seg2('Lobulo',110); seg2('EntreBulones',110); seg2('Anclaje',220); seg2('TopeAlto',110)
print('vuelve igual',ptos(pm)==p0,abs(vol(pm)-v0)<.5)
for g in('Izquierdo','Derecho'): m.ShowConfiguration2(g); print(g,m.ForceRebuild3(False),vol(pm)); salud(m); salud(pm)
print('guardar',pm.Save3(1,0,0),m.Save3(1,0,0)); sw.CloseAllDocuments(True)
VJ=r'C:\ingenieria\carro-uniones-20261228\_control\antes-prueba\V_Actual'; CC=r'C:\ingenieria\carro-uniones-20261228\_control'
def captura(p,out):
    d,e,w=sw.OpenDoc6(p,1,3,'',0,0); ocultar(); q=como('IModelDoc2',d); oper(q,'Contorno').Select2(False,0); q.EditSketch(); q.ShowNamedView2('',1); q.ViewZoomtofit2(); q.ClearSelection2(True); ocultar()
    print(out,q.SaveBMP(CC+'\\'+out+'.bmp',1300,950),vis()); q.SketchManager.InsertSketch(True); sw.CloseAllDocuments(True)
for n,r_ in(('EN2',r'\10.04.05\10.04.05.01 - Enganche inferior\10.04.05.01 - EN2.SLDPRT'),('TT15',r'\10.04.02\10.04.02.03 - Soporte Motor\10.04.02.03 - TT15.SLDPRT'),('TT3',r'\10.04.02\10.04.02.01 - Cajón\10.04.02.01 - TT3.SLDPRT')):
    captura(VJ+r_,'antes_'+n); captura(RAIZ+r_,'despues_'+n)
