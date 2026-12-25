# Render de uso de los cilindros. uso: escena.py <vista> <escala%> <muestras> [L entre pernos mm] [salida]
# Geometría: STEP 10.03 Scrapper 3 y 10.04 Pistones 2. Cilindro 80/36/220, horquillas y bomba: esquemáticos.
import bpy,json,base64,sys,math,numpy as np
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view as wc
vista,esc,mu=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=float(sys.argv[4]) if len(sys.argv)>4 else 633.5; sal=sys.argv[5] if len(sys.argv)>5 else vista
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
B=np.diag([.001,.001,.001,1.])@np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
C=np.array([[0,0,1,0],[0,1,0,1216],[-1,0,0,2600],[0,0,0,1.]])
BC=B@C
# mecanismo (y,z del carro, mm)
PIV,TOR,RED=np.array([800.,750.]),np.array([1441.,-254.8]),np.array([1871.,210.])
def gira(p,t): c,s=math.cos(t),math.sin(t); d=p-PIV; return PIV+np.array([c*d[0]-s*d[1],s*d[0]+c*d[1]])
lo,hi=-.1,.1
f=lambda t:np.linalg.norm(gira(RED,t)-TOR)-L
assert f(lo)*f(hi)<0
for _ in range(60):
    m=(lo+hi)/2
    if f(lo)*f(m)<=0: hi=m
    else: lo=m
TH=(lo+hi)/2; Q=gira(RED,TH); assert abs(np.linalg.norm(Q-TOR)-L)<1e-6
G=np.eye(4); c,s=math.cos(TH),math.sin(TH); G[1:3,1:3]=[[c,-s],[s,c]]; G[1:3,3]=PIV-G[1:3,1:3]@PIV
tip=np.array([-2399.,3400.]); print('L',L,'giro',round(math.degrees(TH),3),'dy punta',round(gira(tip,TH)[0]-tip[0],1))
def srgb(h): return [((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in (int(h[i:i+2],16)/255 for i in(0,2,4))]+[1]
def mat(h,r,me=0):
    m=bpy.data.materials.new(h); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=srgb(h); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me; return m
MT={'puente':mat('0A6836',.45),'cinta':mat('8E979E',.5),'carro':mat('E3A51A',.42),'redler':mat('7B848B',.45),'testera':mat('2F4858',.4),'riel':mat('8A6A55',.5),'dur':mat('E4DFD2',.85),
    'suelo':mat('C4AE8C',.95),'cil':mat('1257B8',.3),'cromo':mat('E6E9EC',.12,1),'negro':mat('15171A',.5),'acero':mat('A9AFB4',.3,.8),'esfera':mat('FFFFFF',.4)}
ms={}
def malla(n,V,F,mt,suave=False):
    m=bpy.data.meshes.new(n); m.vertices.add(len(V)); m.vertices.foreach_set('co',np.asarray(V,np.float32).ravel())
    F=np.asarray(F,np.int32); m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); m.update(calc_edges=True)
    m.polygons.foreach_set('use_smooth',np.full(len(F),suave)); m.materials.append(MT[mt]); return m
def pon(m,M):
    o=bpy.data.objects.new(m.name,m); o.matrix_world=Matrix(M.tolist()); S.collection.objects.link(o); return o
FUERA=('70008','EP1_','EN13_','EN15_')
def carga(f,car):
    d=json.load(open(f))
    for i in d['inst']:
        n,p=i['n'],i['p']; s=p+'/'+n; P=d['protos'][n]
        if not P['nt'] or any(k in n for k in FUERA): continue
        if car: q='redler' if '10.06' in s else 'testera' if '10.04.02' in s else 'carro'
        else: q='riel' if 'A75' in s else 'dur' if 'URMI' in s.upper() else 'cinta' if ('CT MOVIL' in s or 'Colectora' in s) else 'testera' if 'Testera' in s else 'puente'
        mov=car and ('10.06' in s or 'Enganches Redler' in p)
        k=(f,n,q)
        if k not in ms: ms[k]=malla(n[-40:],np.frombuffer(base64.b64decode(P['v']),'<f4').reshape(-1,3),np.frombuffer(base64.b64decode(P['f']),'<u4').reshape(-1,3),q)
        M=np.vstack([np.array(i['m']).reshape(3,4),[0,0,0,1]]); pon(ms[k],(BC@G if mov else BC if car else B)@M)
if '--sin-puente' not in sys.argv: carga('S3.json',0)
carga('P2.json',1)
W=lambda x,y,z:Vector((BC@np.array([x,y,z,1.]))[:3])      # carro mm -> Blender m
def cilx(a,b,r,mt,v=40):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=(b-a).length,location=(a+b)/2); o=bpy.context.object
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); o.data.materials.append(MT[mt]); bpy.ops.object.shade_smooth_by_angle(); return o
def prisma(pts,x0,x1,mt):   # polígono (y,z) convexo del carro extruido en x
    n=len(pts); V=[W(x,*p)[:] for x in(x0,x1) for p in pts]; F=[(0,i,i+1) for i in range(1,n-1)]+[(n,n+i+1,n+i) for i in range(1,n-1)]
    for i in range(n): j=(i+1)%n; F+=[(i,n+i,n+j),(i,n+j,j)]
    o=pon(malla('prisma',V,F,mt),np.eye(4)); b=o.modifiers.new('b','BEVEL'); b.width=.002; b.limit_method='ANGLE'; return o
def hull(P):
    P=sorted(map(tuple,P)); 
    def h(P):
        r=[]
        for p in P:
            while len(r)>1 and (r[-1][0]-r[-2][0])*(p[1]-r[-2][1])-(r[-1][1]-r[-2][1])*(p[0]-r[-2][0])<=0: r.pop()
            r.append(p)
        return r[:-1]
    return h(P)+h(P[::-1])
u=(Q-TOR)/L; w=np.array([-u[1],u[0]]); 
if w[0]<0: w=-w
def disco(c,r,n=48): return [tuple(c+r*np.array([math.cos(a),math.sin(a)])) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
def caja(t0,t1,h,x0,x1,mt): return prisma([tuple(TOR+u*t+w*k*h) for t,k in((t0,-1),(t1,-1),(t1,1),(t0,1))],x0,x1,mt)
puertos=[]
for sg in(1,-1):
    X=612.5*sg; at=lambda t,dx=0,h=0:W(X+dx,*(TOR+u*t+w*h))
    e=57.5
    # cuerpo ISO 6020/2 esquemático: 449 del perno trasero a la cara del vástago
    for a,b in((20,46),(-46,-20)): prisma(hull(disco(TOR,28)+[tuple(TOR+u*42+w*k*40) for k in(-1,1)]),X+a,X+b,'cil')
    caja(40,88,e,X-e,X+e,'cil'); caja(385,449,e,X-e,X+e,'cil'); cilx(at(88),at(385),.0475,'cil')
    for i in(-42,42):
        for j in(-42,42): cilx(at(30,i,j),at(459,i,j),.006,'acero',16); cilx(at(449,i,j),at(460,i,j),.011,'acero',6)
    cilx(at(445),at(L-55),.018,'cromo'); cilx(at(L-75),at(L-30),.026,'cil')
    prisma(disco(Q,42),X-14,X+14,'cil')
    cilx(at(0,-66),at(0,66),.014,'acero'); cilx(at(L,-60),at(L,60),.020,'acero')
    for h in(-74,66): cilx(at(0,h),at(0,h+8),.024,'acero',6); cilx(at(L,h),at(L,h+8),.031,'acero',6)
    # ramas de la horquilla del redler (esquemáticas, nudo_superior_horquilla)
    base=[(1840,300),(2100,300),(2100,332),(1840,332)]
    rot=lambda P:[tuple(gira(np.array(p),TH)) for p in P]
    pol=hull(disco(Q,50)+rot(base)); prisma(pol,X-39.5,X-15.5,'carro'); prisma(pol,X+15.5,X+39.5,'carro')
    cilx(W(X-60*1,*PIV),W(X+60,*PIV),.020,'acero')
    # bloqueo (válvula) sobre el cilindro y puertos
    caja(190,290,1,X-30,X+30,'acero'); b=caja(185,295,0.1,X-1,X+1,'acero'); 
    prisma([tuple(TOR+u*t+w*h) for t,h in((190,48),(290,48),(290,98),(190,98))],X-32,X+32,'acero')
    cilx(at(64,0,57),at(64,0,75),.011,'acero'); cilx(at(417,0,57),at(417,0,75),.011,'acero')
    def cano(P,r=.006,mt='acero'):
        cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; sp=cu.splines.new('POLY' if r<.0065 else 'NURBS'); sp.points.add(len(P)-1)
        for q,p in zip(sp.points,P): q.co=(*p,1)
        if r>=.0065: sp.order_u=3; sp.use_endpoint_u=True; sp.resolution_u=20
        cu.materials.append(MT[mt]); o=bpy.data.objects.new('c',cu); S.collection.objects.link(o)
    cano([at(64,0,75),at(64,0,84),at(190,0,84)]); cano([at(417,0,75),at(417,0,84),at(290,0,84)])
    puertos.append((sg,[at(215,0,98),at(265,0,98)]))
# bomba de mano
exec(open('bomba.py').read())
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-1.518)); bpy.context.object.data.materials.append(MT['suelo'])
w_=bpy.data.worlds.new('w'); S.world=w_; w_.use_nodes=True; w_.node_tree.nodes['Background'].inputs[0].default_value=(.80,.87,.95,1); w_.node_tree.nodes['Background'].inputs[1].default_value=.9
s_=bpy.data.lights.new('sol','SUN'); s_.energy=3.2; s_.angle=.05; so=bpy.data.objects.new('sol',s_); so.rotation_euler=(.75,.35,.35); S.collection.objects.link(so)
co=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(co); S.camera=co; co.data.clip_end=500; co.data.clip_start=.02
exec(open('vistas.py').read()); v=VISTAS[vista]
co.location=v['de']; co.rotation_euler=(Vector(v['a'])-Vector(v['de'])).to_track_quat('-Z','Y').to_euler(); co.data.lens=v['mm']
R=S.render; R.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=mu; S.cycles.use_denoising=True; S.cycles.max_bounces=5
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.25
R.resolution_x,R.resolution_y=v.get('res',(2400,1350)); R.resolution_percentage=esc; R.filepath=f'{__import__("os").getcwd()}/r/{sal}.png'
bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
json.dump({k:[wc(S,co,Vector(p)).x,1-wc(S,co,Vector(p)).y] for k,p in v['marcas'].items()},open(f'r/{sal}.json','w'))
