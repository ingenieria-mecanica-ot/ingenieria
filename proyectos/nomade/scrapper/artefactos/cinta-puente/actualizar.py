"""Actualiza el artefacto «Unión cinta–puente» (VYvm9CEEt2EKNXKhw4MJRD) al estado vigente (11/12/2026).
Uso: python actualizar.py  (lee y reescribe index.html de esta carpeta; deja una copia index.prev.html).
- Arriba: estado, visor 3D, planos, verificaciones, rozamiento y registro, todo generado de rev-5 (checks_v5*.json).
- Visor 3D: puente (STEP 10.03) tal cual; cinta (STEP FLB Rev. L) subida a la cota del diseño final (UPN a 210 sobre el TS);
  las piezas de la unión se arman paramétricas con las medidas de los STEP UCP del 10/12 20:59 y D-75/D-76 (las mismas de
  rev-4/detalles/detalles.py y piezas.py). Sin agujeros ni colisa (simplificación declarada).
- Abajo, en «Historial», todo lo anterior sin tocar."""
import json, re, shutil
from pathlib import Path
import openpyxl

H = Path(__file__).resolve().parent
R5 = H.parents[1] / 'memorias' / 'union-cinta-puente' / 'rev-5'
SRC = H / 'index.html'
BASE = H / 'index.base.html'          # versión publicada 1796992773-c0e2 (entrada fija: el script se puede volver a correr)
if not BASE.exists():
    shutil.copy(SRC, BASE)
t = BASE.read_text(encoding='utf-8')

# ------------------------------------------------------------------ datos
V = json.loads((R5 / 'checks_v5.json').read_text(encoding='utf-8'))
RZ = json.loads((R5 / 'checks_v5_roz.json').read_text(encoding='utf-8'))
KV = {c['id']: c for c in V['checks']}; KR = {c['id']: c for c in RZ['checks']}
def pick(i):                     # misma regla que build.py: la fatiga de V2; lo demás, la corrida que da el mayor uso
    v, r = KV.get(i), KR.get(i)
    if r is None or (v is not None and (v['tipo'] == 'fatiga' or v['U'] >= r['U'])):
        return dict(v, run='V19_V2')
    return dict(r, run='V19_Roz')
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10', 'S10P', 'S15',
        'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A', 'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
DESL = ['S2', 'K2', 'S4b', 'S10b', 'S13', 'S13b', 'S13t', 'S14', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC',
        'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC']
fm = lambda v, n=2: f'{v:.{n}f}'.replace('.', ',')
def pill(u):
    return f'<span class="pill {"p-ok" if u < 0.9 else ("p-warn" if u <= 1 else "p-bad")}">{fm(u)}</span>'
esc = lambda s: (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def donde(c):
    n = (c['nota'] or '') + ' ' + (c['eq'] or '')
    m = re.search(r'(M\d+), LC (\d+), corrida ([A-Z][A-Z \-]+?)(?: 35)?(?=[,).]|$)', n)
    if m:
        return f'{m.group(1)}, LC {m.group(2)}, {m.group(3).strip()}'
    m = re.search(r'\b(M\d+)\b(?:, (est\. \d))?', n)
    return (m.group(1) + (', ' + m.group(2) if m.group(2) else '')) if m else ''
def tabla(ids):
    cs = sorted([pick(i) for i in ids if i in KV or i in KR], key=lambda c: -c['U'])
    rows = ''.join(f"<tr><td class='mono'>{c['id']}</td><td>{esc(c['titulo'])}</td><td class='small'>{esc(c['ref'])}</td>"
                   f"<td class='n'>{pill(c['U'])}</td><td class='n'>{fm(c['Uc']) if isinstance(c.get('Uc'), (int, float)) else '—'}</td>"
                   f"<td class='n'>{fm(c['FS']) if isinstance(c.get('FS'), (int, float)) else '—'}</td><td class='small'>{esc(donde(c))} · {c['run']}</td></tr>"
                   for c in cs)
    return cs, ('<div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Norma</th><th>Uso ISO (×ν)</th><th>Uso CIRSOC (φ)</th>'
                f'<th>FS limpio</th><th>Combinación · corrida</th></tr>{rows}</table></div>')
cF, tF = tabla(FIJO); cD, tD = tabla(DESL)
uF, uD = cF[0], cD[0]
fat = max([c for c in cF + cD if c['tipo'] == 'fatiga'], key=lambda c: c['U'])

# rozamiento por posición (planillas de cargas_rozamiento.py)
POS = [('CENTRADO', 'CENTRADO'), ('DERECHA', 'DERECHA'), ('DERECHA-CENTRO', 'DERECHA-CENTRO'), ('IZQUIERDA', 'IZQUIERDA'),
       ('IZQUIERDA-CENTRO', 'IZQUIERDA-CENTRO'), ('RUEDA-DER_CENTRO-IZQUIERDO', 'RUEDA DER – CENTRO IZQUIERDO'),
       ('RUEDA-IZQ_CENTRO-DERECHO', 'RUEDA IZQ – CENTRO DERECHO')]
roz = []
for tag, nom in POS:
    ws = openpyxl.load_workbook(R5 / 'rozamiento_por_posicion' / f'rozamiento_{tag}_barras.xlsx').active
    F = [float(r[2]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    assert len(F) == 20, (tag, len(F))
    roz.append((nom, sum(F), max(F)))
roz_rows = ''.join(f"<tr><td>{n}</td><td class='n'>{fm(s)}</td><td class='n'>{fm(s/2)}</td><td class='n'>{fm(m, 3)}</td></tr>" for n, s, m in roz)

# ------------------------------------------------------------------ cortes del archivo actual
i_body = t.index('<body>'); i_head = t.index('<header>'); i_hend = t.index('</header>') + len('</header>')
i_3d = t.index('<h2>Modelo 3D (geometría de los STEP)</h2>')
i_est = t.index('<h2>Estado actual (10/12)')
i_pl = t.index('<h3>Planos de detalle (esquema tipo plano, para terminar el CAD)</h3>')
i_dis = t.index('<h3>Diseño que verifica: deslizantes del tubo 120×120×6,35, fijos de ½″ (D-71, D-72)</h3>')
i_three = t.index('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>')
i_wend = t.rindex('</div>', 0, i_three)
i_mesh = t.index('<script>const U6MESH=')
i_meshend = t.index('</script>', i_mesh) + len('</script>')
i_view = t.index("<script>{\nconst host=document.getElementById('v');")
i_viewend = t.index('</script>', i_view) + len('</script>')
assert i_head < i_hend < i_3d < i_est < i_pl < i_dis < i_wend < i_three < i_mesh < i_view
logo = re.search(r'<div class="marca">.*?</div>', t[i_head:i_hend], re.S).group(0)
planos = t[i_pl:i_dis]
viewer_old = t[i_3d:i_est]
historial = t[i_hend:i_3d] + t[i_est:i_pl] + t[i_dis:i_wend]

# planos: textos al día
planos = planos.replace(
    re.search(r'<p class="small">Corte transversal y vista lateral.*?</p>', planos, re.S).group(0),
    '<p class="small">Corte transversal y vista lateral de cada apoyo, detalle A de la cabeza ampliada con la tabla de piezas, y tabla de '
    'soldaduras W1–W9. Geometría de los STEP UCP Fijo y Móvil del 10/12 (20:59) con la configuración decidida: <b>½″ en los 22 apoyos</b> '
    '(asiento 94×200, chapa vertical 80×200), calce 20×180×6,35 con doble filete, poste de 190,95 (la UPN apoya a 210 sobre el TS), '
    'bulones a 50 del asiento (D-75, D-76). Filetes acotados con símbolo ISO 2553 (D-74). Cotas en mm desde bordes de pieza. '
    'Holgura arandela–radio de la UPN a medir en el CAD (S-U15). <a href="detalles-union-cinta-puente.pdf">Láminas en PDF</a>.</p>')
planos = planos.replace(
    re.search(r'<p class="small">Vista de frente y de canto de cada placa.*?</p>', planos, re.S).group(0),
    '<p class="small">Vista de frente y de canto de cada placa, cotas desde bordes, agujeros y colisa acotados, material, origen y cantidad '
    'por puente: P1 asiento 94×200×½″ (22), P2 chapa vertical del deslizante 80×200×½″ con colisa 22×50 (20), P4 chapa vertical del fijo '
    '80×200×½″ con 2 Ø22 a ±60 (2), P5 calce 20×180×6,35 (22), P6 cartela G10 65×65×6,35 con despunte 10 y chaflán 32,5 (44), P7 cubrejunta 50×150×6,35 (44), P8 '
    'arandela-placa 80×40×6,35 del tubo 120 (20; D-82). <a href="piezas-union-cinta-puente.pdf">PDF de las piezas</a>.</p>')
planos = planos.replace('<h3>Planos de detalle (esquema tipo plano, para terminar el CAD)</h3>', '<h2>Planos de detalle y de piezas (para el CAD)</h2>')

# visor: leyenda, texto y casillas
viewer = viewer_old.replace('<h2>Modelo 3D (geometría de los STEP)</h2>', '<h2>Modelo 3D de la unión (configuración final)</h2>')
viewer = re.sub(r'(<button data-v="union">[^<]*</button>)', r'\1<button data-v="corte">Corte por la unión</button>', viewer, count=1)
viewer = viewer.replace('<button data-p="desl" class="on">Deslizante (20)</button><button data-p="fijo">Fijo, en la punta (2)</button>',
                        '<button data-p="desl">Deslizante, opción A (descartada)</button><button data-p="grapa" class="on">Deslizante, opción B (adoptada)</button><button data-p="fijo">Fijo, extremo H (2: M306/M308)</button>')
viewer = re.sub(r'<div class="legend">.*?</div>',
                '<div class="legend"><span><i class="sw" style="background:#9aa3ab"></i>puente (STEP 10.03)</span>'
                '<span><i class="sw" style="background:#8fa9c4"></i>cinta (STEP FLB Rev. L)</span>'
                '<span><i class="sw" style="background:#d85a30"></i>piezas de la unión (D-75)</span>'
                '<span><i class="sw" style="background:#2b5fa8"></i>M20 10.9</span>'
                '<span><i class="sw" style="background:#E24B4A;opacity:.5"></i>franja del carro (supuesta)</span></div>', viewer, count=1, flags=re.S)
viewer = re.sub(r'<p class="small" style="margin-top:6px">Sección del puente.*?</p>',
                '<p class="small" style="margin-top:6px">Sección del puente en un poste, con las dos líneas de la cinta. Puente: STEP 10.03. '
                'Cinta: STEP FLB Rev. L, subida 27 mm para que la UPN apoye a 210 sobre el TS como en el diseño final (D-73). '
                'Piezas de la unión armadas con las medidas de los STEP UCP del 10/12 (20:59) y D-75/D-76: poste 80×80×6,35 de 190,95, '
                'asiento 94×200×½″, chapa vertical 80×200×½″, calce 20×180×6,35, cartelas G10 de 65×65 con despunte 10 y chaflán 32,5 y cubrejuntas 50×150 de 6,35, '
                'arandela-placa 80×40×6,35 (deslizante). Agujeros, colisa y filetes no se dibujan: ver los planos.</p>', viewer, count=1, flags=re.S)

# ------------------------------------------------------------------ malla: sin las piezas viejas; cinta subida 27 mm
mesh = json.loads(t[i_mesh + len('<script>const U6MESH='):t.index('</script>', i_mesh)].strip().rstrip(';'))
DY = 27
cinta = mesh['cinta']
for k in range(1, len(cinta), 3):
    cinta[k] += DY
mesh_js = '<script>const U6MESH=' + json.dumps({'puente': mesh['puente'], 'cinta': cinta}, separators=(',', ':')) + ';</script>'

VIEW = r"""<script>{ const host=document.getElementById('v'); if(host){
const W=()=>host.clientWidth,H=()=>host.clientHeight;
const scene=new THREE.Scene();const cam=new THREE.PerspectiveCamera(35,W()/H(),1,20000);
const ren=new THREE.WebGLRenderer({antialias:true,alpha:true});ren.setPixelRatio(Math.min(2,window.devicePixelRatio));ren.setSize(W(),H());host.appendChild(ren.domElement);
scene.add(new THREE.HemisphereLight(0xffffff,0x8a8f94,0.85));const dl=new THREE.DirectionalLight(0xffffff,0.55);dl.position.set(800,1500,1200);scene.add(dl);
const grp={};const COL={puente:0x9aa3ab,cinta:0x8fa9c4};
for(const k in U6MESH){const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(U6MESH[k],3));geo.computeVertexNormals();
 const me=new THREE.Mesh(geo,new THREE.MeshLambertMaterial({color:COL[k],side:THREE.DoubleSide,transparent:k==='cinta',opacity:k==='cinta'?0.75:1}));grp[k]=me;scene.add(me);
 if(k!=='cinta'){me.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,30),new THREE.LineBasicMaterial({color:0x5d6670})));}}
// ---- piezas de la unión (mm). Coordenadas del dibujo: xd a lo largo del TS (chapa vertical en xd<0), y sobre la cara superior del TS, z a lo largo de la cinta.
const Y0=-285, XP=528, HP=190.95, T=12.7, TP=6.35, XI=-24.5, YA=HP+T, YB=YA+50;
const mN=new THREE.MeshLambertMaterial({color:0xd85a30,side:THREE.DoubleSide}), mB=new THREE.MeshLambertMaterial({color:0x2b5fa8});
const piezas={desl:[],fijo:[],comun:[],a94:[],grapa:[]};
function caja(sg,x0,x1,y0,y1,z0,z1,mat,lst){[1,-1].forEach(s=>{const g=new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0);const m=new THREE.Mesh(g,mat);
 m.position.set(s*(XP-(x0+x1)/2),Y0+(y0+y1)/2,(z0+z1)/2);m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g),new THREE.LineBasicMaterial({color:0x5a2a14})));scene.add(m);piezas[lst].push(m);});}
function cil(x0,x1,y,z,r,lst){[1,-1].forEach(s=>{const g=new THREE.CylinderGeometry(r,r,x1-x0,24);const m=new THREE.Mesh(g,mB);m.rotation.z=Math.PI/2;
 m.position.set(s*(XP-(x0+x1)/2),Y0+y,z);scene.add(m);piezas[lst].push(m);});}
function cartela(sx){[1,-1].forEach(s=>{const sh=new THREE.Shape();sh.moveTo(10,0);sh.lineTo(65,0);sh.lineTo(65,32.5);sh.lineTo(32.5,65);sh.lineTo(0,65);sh.lineTo(0,10);sh.lineTo(10,0);
 const g=new THREE.ExtrudeGeometry(sh,{depth:TP,bevelEnabled:false});const m=new THREE.Mesh(g,mN);
 m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g),new THREE.LineBasicMaterial({color:0x5a2a14})));
 const xd=sx*40; m.scale.set(-s*sx,1,1); m.position.set(s*(XP-xd),Y0,-TP/2); scene.add(m); piezas.comun.push(m);});}
// poste 80×80×6,35 (4 paredes)
caja(1,-40,40,0,HP,-40,-40+TP,mN,'comun');caja(1,-40,40,0,HP,40-TP,40,mN,'comun');caja(1,-40,-40+TP,0,HP,-40+TP,40-TP,mN,'comun');caja(1,40-TP,40,0,HP,-40+TP,40-TP,mN,'comun');
caja(1,-50,50,HP,YA,-100,100,mN,'a94');                      // asiento del fijo 100 (STEP 11/12 17:31)                        // asiento 94×200×½″ (opción A y fijos)
caja(1,-50,98,HP,YA,-100,100,mN,'grapa');                      // opción B: asiento 142 (STEP UCP Móvil 11/12)
caja(1,37.5,98,YA,YA+19.05,-40,40,mN,'grapa');                 // suplemento ¾″ sin soldar
caja(1,20,98,YA+19.05,YA+31.75,-32,32,mN,'grapa');             // grapa ½″
[1,-1].forEach(s=>{const g=new THREE.CylinderGeometry(10,10,75,24);const m=new THREE.Mesh(g,mB);m.position.set(s*(XP-68),Y0+YA+31.75+13-37.5,0);scene.add(m);piezas.grapa.push(m);});
caja(1,52,84,YA+31.75,YA+31.75+13,-16,16,mB,'grapa');caja(1,52,84,HP-16,HP,-16,16,mB,'grapa');
caja(1,XI-T,XI,YA,YA+80,-100,100,mN,'comun');                   // chapa vertical 80×200×½″
caja(1,-9.5,10.5,YA,YA+TP,-90,90,mN,'comun');                    // calce 20×180×6,35
caja(1,-25,25,-60,90,40,40+TP,mN,'comun');caja(1,-25,25,-60,90,-40-TP,-40,mN,'comun');   // cubrejuntas 50×150
cartela(1);cartela(-1);                                          // cartelas 65×65×6,35
// deslizante: 1 M20 en colisa + arandela-placa 80×40×6,35; fijo: 2 M20 a ±60
caja(1,XI-T-6.35,XI-T,YB-20,YB+20,-40,40,mN,'desl');
cil(XI-T-6.35-13,XI+7+18,YB,0,10,'desl');caja(1,XI-T-6.35-13,XI-T-6.35,YB-15,YB+15,-15,15,mB,'desl');caja(1,XI+7,XI+7+18,YB-15,YB+15,-15,15,mB,'desl');
[-60,60].forEach(z=>{cil(XI-T-13,XI+7+18,YB,z,10,'fijo');caja(1,XI-T-13,XI-T,YB-15,YB+15,z-15,z+15,mB,'fijo');caja(1,XI+7,XI+7+18,YB-15,YB+15,z-15,z+15,mB,'fijo');});
const INFO={grapa:'<b>Deslizante, opción B</b> (adoptada, D-85). Sin bulón por el alma: grapa ½″ (78×64) soldada a un suplemento ¾″ (60,5×80) sobre el asiento ampliado a 148, apretados por 1 M20×75 ISO 7412 10.9 pretensado. Levantamiento a la nariz de la grapa, retroceso al canto del suplemento; la cinta corre libre. Ver la pestaña B.',desl:'<b>Apoyo deslizante</b> (20 de 22). Asiento 94×200 y chapa vertical 80×200 de ½″ (D-75), calce 20×180×6,35 con doble filete, poste de 190,95. La cinta apoya el ala en el calce y puede correrse a lo largo del puente. Peso → calce y asiento; empuje transversal → contacto del alma contra la chapa vertical; retroceso y levantamiento → 1 M20×60 4.6 sin pretensar en colisa 22×50 a 50 del asiento, con arandela-placa 80×40×6,35 (D-76, D-82). Uso máximo '+'__UD__'+'.',
 fijo:'<b>Apoyo fijo</b> (2, extremo H sobre la testera: M306 y M308). Las mismas chapas de ½″ y 2 M20 10.9 pretensados a ±60 en agujeros Ø22: frenan el rozamiento de toda la línea (BLC 41 de RISA). Filete asiento–poste de 6 en todo el perímetro (D-69). Uso máximo '+'__UF__'+'.'};
const lbls=[];function lab(t,p,pos,sm){const d=document.createElement('div');d.className='lb'+(sm?' s':'');d.textContent=t;host.appendChild(d);lbls.push({d,p:new THREE.Vector3(...p),pos});}
lab('poste 80×80 (190,95)',[XP,Y0+100,0]);lab('asiento ½″',[XP+60,Y0+YA,110]);lab('chapa vertical ½″',[XP-XI+T,Y0+YA+70,110]);lab('calce',[XP,Y0+YA+3,-100]);
lab('cartela G10',[XP+90,Y0+15,0]);lab('cubrejunta 50×150',[XP,Y0-30,52]);lab('M20 sin pretensar (colisa)',[XP-XI+T+20,Y0+YB,0],'desl');lab('2 M20 pretensados',[XP-XI+T+20,Y0+YB,60],'fijo');lab('grapa ½″ + suplemento ¾″, M20 HV pretensado',[XP-68,Y0+YA+50,60],'grapa');lab('asiento 148',[XP-90,Y0+YA,110],'grapa');
lab('UPN 140 de la cinta',[525,-10+27,-260],null,1);lab('TS 80×80',[300,-325,40],null,1);lab('HEB 120 (riel)',[750,-270,-200],null,1);lab('unión de la otra línea',[-560,-120,0],null,1);
let POS='desl';function setPos(o){POS=o;piezas.desl.forEach(m=>m.visible=o==='desl');piezas.fijo.forEach(m=>m.visible=o==='fijo');piezas.a94.forEach(m=>m.visible=o!=='grapa');piezas.grapa.forEach(m=>m.visible=o==='grapa');
 document.querySelectorAll('[data-p]').forEach(x=>x.classList.toggle('on',x.dataset.p===o));lbls.forEach(l=>{if(l.pos)l.hide=(l.pos!==o)});const i=document.getElementById('info');if(i)i.innerHTML=INFO[o];}
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>setPos(b.dataset.p));
const gal=new THREE.Mesh(new THREE.BoxGeometry(158,300,640),new THREE.MeshLambertMaterial({color:0xE24B4A,transparent:true,opacity:.15,depthWrite:false}));
gal.position.set(750,1262-1300,0);scene.add(gal);const gal2=gal.clone();gal2.position.x=-750;scene.add(gal2);
const tgt=new THREE.Vector3(0,-150,0);let th=0.75,ph=1.1,r=3000;
const V={iso:[0.75,1.1,3000,0,-150,0],union:[-0.75,1.2,700,520,-140,0],front:[0.0001,Math.PI/2,2900,0,-100,0],corte:[0.0001,Math.PI/2,520,545,-120,0],top:[0.0001,0.02,2900,0,-150,0]};
function place(){cam.position.set(tgt.x+r*Math.sin(ph)*Math.sin(th),tgt.y+r*Math.cos(ph),tgt.z+r*Math.sin(ph)*Math.cos(th));cam.lookAt(tgt);}
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{const v=V[b.dataset.v];[th,ph,r]=v;ren.clippingPlanes=b.dataset.v==='corte'?[new THREE.Plane(new THREE.Vector3(0,0,-1),0)]:[];tgt.set(v[3],v[4],v[5]);document.querySelectorAll('[data-v]').forEach(x=>x.classList.toggle('on',x===b));place();});
document.getElementById('tc').onchange=e=>{if(grp.cinta)grp.cinta.visible=e.target.checked};
document.getElementById('tp').onchange=e=>{if(grp.puente)grp.puente.visible=e.target.checked};
document.getElementById('tg').onchange=e=>{gal.visible=gal2.visible=e.target.checked};
let drag=null;host.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,b:e.button};host.setPointerCapture(e.pointerId)});
host.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;
 if(drag.b===2||e.shiftKey){const k=r/800;const Rr=new THREE.Vector3().setFromMatrixColumn(cam.matrix,0),U=new THREE.Vector3().setFromMatrixColumn(cam.matrix,1);tgt.addScaledVector(Rr,-dx*k).addScaledVector(U,dy*k);}
 else{th-=dx*0.008;ph=Math.min(Math.PI-0.02,Math.max(0.02,ph-dy*0.008));}place();});
host.addEventListener('pointerup',()=>drag=null);host.addEventListener('contextmenu',e=>e.preventDefault());
host.addEventListener('wheel',e=>{e.preventDefault();r=Math.min(8000,Math.max(150,r*(1+e.deltaY*0.001)));place();},{passive:false});
new ResizeObserver(()=>{cam.aspect=W()/H();cam.updateProjectionMatrix();ren.setSize(W(),H());}).observe(host);
setPos('grapa');place();
(function loop(){requestAnimationFrame(loop);ren.render(scene,cam);lbls.forEach(l=>{const p=l.p.clone().project(cam);const vis=p.z<1&&!l.hide;l.d.style.display=vis?'':'none';if(vis){l.d.style.left=((p.x+1)/2*W())+'px';l.d.style.top=((1-p.y)/2*H())+'px';}});})();
}}</script>""".replace("'+'__UD__'+'", fm(uD['U'])).replace("'+'__UF__'+'", fm(uF['U']))

# ------------------------------------------------------------------ parte nueva de arriba
HEADER = f"""<header>
{logo}
<p class="averif" role="note"><b>CONTIENE SUPUESTOS A VERIFICAR</b> · S-U21 (fuerza de rozamiento por poste), S-U22 (caras de rozamiento sin pintura), S-U25 (pintura del alma de la UPN en los fijos), S-025 (curvas t.21). Memoria Rev. 5 a verificar hasta la revisión del responsable (normas §15.1).</p>
<h1>Unión cinta–puente</h1>
<div class="sub">Scrapper · ISO 5049-1:1994 (rige) · CIRSOC 301-2018 y Shigley 9.ª ed. (control) · RISA V19_V2 y V19_Roz (rozamiento, 7 posiciones) · STEP UCP Fijo y Móvil del 11/12 (17:31) · deslizantes: opción B (D-85) · memoria Rev. 5 · 11/12/2026</div>
</header>"""

GR = json.loads((R5 / 'grapa.json').read_text(encoding='utf-8'))
TOP = f"""
<div class="decision">
<div class="dcell"><b>Configuración final (D-75, D-85; STEP 11/12)</b><span>22 apoyos con chapa vertical 80×200 de ½″, calce 20×180×6,35 con doble filete, poste 80×80×6,35 de 190,95. Asiento ½″: 100×200 en los fijos, 148×200 en los deslizantes.</span></div>
<div class="dcell"><b>Deslizantes (20) · opción B</b><span>Grapa ½″ 78×64 soldada (W10) al suplemento ¾″ 60,5×80, 1 M20×75 ISO 7412 10.9 pretensado a 68; chapa vertical lisa. Uso máximo {pill(max(c['U'] for c in GR['checks']))} (G1b).</span></div>
<div class="dcell"><b>Fijos (2: M306/M308, extremo H)</b><span>2 M20×50 ISO 7412 10.9 pretensados a ±60. Uso máximo {pill(uF['U'])} ({uF['id']}: {esc(uF['titulo'])}).</span></div>
<div class="dcell key"><b>Fatiga (clase C)</b><span>Máximo {pill(fat['U'])} ({fat['id']}). Todo verifica: ningún uso supera 1.</span></div>
</div>

<div class="box" style="border-left:4px solid var(--accent);margin-top:12px"><b>Estado al 11/12.</b> Verificado con RISA V19_V2 (7 posiciones) y con el rozamiento cinta–puente cargado en RISA en las 7 posiciones (V19_Roz, BLC 41). Cada verificación usa una sola combinación y se informa cuál. Deslizantes con la opción B (D-85; la A, descartada por norma, queda en su pestaña). Fijos: asiento 100 del STEP final; sus verificaciones usan el asiento de 94 (cota: el de 100 tiene más inercia). Supuestos S-U11, S-U14 y S-U17 definidos por Fede (D-77); S-U12 resuelto por equilibrio; S-U18, S-U19 y S-U20 cerrados (D-78); S-U15, S-U16 y S-027 no aplican con la B.
<br><b>Abierto:</b> S-U21; S-U22 (caras sin pintura); S-U25 (pintura del alma de la UPN en los 2 fijos); límite de flecha; IDEA StatiCa del fijo; revisión de Fede. <a href="memoria-union-cinta-puente-rev5.pdf">Memoria Rev. 5 (PDF)</a> · <a href="#como-se-verifico">Cómo se verificó (cargas, DCL, DCE y norma)</a>.</div>
"""

VERIF = f"""
<h2>Verificaciones (ISO 5049-1 rige; CIRSOC 301 y Shigley de control)</h2>
<p>Cargas en la interfaz (×ν, V19_V2): fijo F<sub>v</sub> {fm(V['Fv']['fijo']/1e3, 1)}, F<sub>t</sub> {fm(V['Ft']['fijo']/1e3, 2)} kN; deslizante F<sub>v</sub> {fm(V['Fv']['desl']/1e3, 1)}, F<sub>t</sub> {fm(V['Ft']['desl']/1e3, 2)} kN. ISO 5049-1: esfuerzo ×ν contra R<sub>p0,2</sub> = 235 MPa o la tabla × ν (D-65); fatiga clase C con el caso I ÷ 1,5. CIRSOC 301-2018 con φ, lado a lado. FS limpio = resistencia / esfuerzo sin ν (D-66). En cada fila, la corrida (V2 o Roz) que da el mayor uso; la fatiga sale de V2 (el rozamiento es caso II).</p>
<details open><summary><b>Fijo (2)</b>: máximo {fm(uF['U'])}</summary>{tF}</details>
<details open><summary><b>Deslizante (20)</b>: máximo {fm(uD['U'])}</summary>{tD}</details>
<p class="small">S10 cuenta el filete solo en las caras planas del poste (cota); con el filete 6 en todo el perímetro (D-69), S10P = {fm(pick('S10P')['U'])}. Shigley 9.ª ed. como control en la memoria (sección de soldaduras y chapas).</p>

<h2>Rozamiento cinta–puente (ISO 5049-1 §3.2.5)</h2>
<p>μ = 0,25 en cada apoyo deslizante, como carga del caso II. Corrido en RISA como BLC 41 «Rozamiento»: en cada poste deslizante, F = 0,25·(N + |F<sub>t</sub>|) con N y |F<sub>t</sub>| máximos de servicio de esa posición (LC 94–96), como un par ±F a cada lado de la liberación del poste. Se suma con +1,33 a las 36 combinaciones del caso II (LC 18–53) y con −1,33 en sus copias (LC 97–132). La cinta lleva la suma de cada línea a su fijo. La regla de la fuerza por poste es una cota (S-U21, a confirmar).</p>
<div class="tbl"><table><tr><th>Posición del carro</th><th>Σ F (20 postes) [kN]</th><th>Por línea, al fijo [kN]</th><th>Máx. por poste [kN]</th></tr>{roz_rows}</table></div>
<p class="small">Servicio, sin ν. Modelos generados con <code>rev-5/generar_r3d_roz.py</code> y resueltos en RISA por Fede (10–11/12); cargas cotejadas poste por poste contra las planillas. Con el rozamiento, el filete asiento–poste del fijo pasa de {fm(KV['S10']['U'])} a {fm(KR['S10']['U'])} y los bulones del fijo de {fm(KV['S15']['U'])} a {fm(KR['S15']['U'])}.</p>

<h2>Decisiones, supuestos y pendientes</h2>
<div class="tbl"><table><tr><th>Registro</th><th>Contenido</th><th>Estado</th></tr>
<tr><td>D-75</td><td>½″ en los 22 apoyos (asiento y chapa vertical); calce de 6,35; poste de 190,95.</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-76</td><td>Bulón del deslizante sin pretensar (§6.2.2 aceptada).</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-77</td><td>Supuestos de cálculo S-U11 (contacto repartido), S-U14, S-U16 (retroceso por el bulón), S-U17 (ancho 200).</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-78</td><td>Material F-24 (IRAM-IAS U 500-503 t.1), tablas ISO por la columna Fe 360; arandelas de 4; S-U18 insignificante.</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-70</td><td>Rozamiento por ISO 5049-1 §3.2.5, corrido en RISA en las 7 posiciones.</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>S-U21</td><td>Fuerza de rozamiento por poste con los máximos de servicio de cada posición, igual en todo el caso II.</td><td><span class="pill p-warn">a confirmar</span></td></tr>
<tr><td>S-U15</td><td>Holgura arandela–radio de la UPN (bulón a 50 del asiento).</td><td><span class="pill p-warn">medir en el CAD</span></td></tr>
<tr><td>D-84</td><td>Todo con corte térmico (láser): bordes por CIRSOC t.J.3.4 (26).</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-83</td><td>Sin fórmula en la ISO: tensión con CIRSOC y Shigley, verificación contra la ISO.</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>—</td><td>Límite de flecha del puente y de la punta del redler; IDEA StatiCa del fijo.</td><td><span class="pill p-warn">pendiente</span></td></tr>
</table></div>
"""

GR = json.loads((R5 / 'grapa.json').read_text(encoding='utf-8'))
grows = ''.join(f"<tr><td class='mono'>{c['id']}</td><td>{esc(c['titulo'])}</td><td class='small'>{esc(c['ref'])}</td><td class='small'>{esc(c['eq'])}</td><td class='n'>{pill(c['U'])}</td></tr>" for c in GR['checks'])
UB = max(c['U'] for c in GR['checks'] if c['id'] != 'G6')
img = lambda f, alt: f'<figure style="margin:10px 0"><img src="{f}" alt="{alt}" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"><figcaption class="small">{alt}</figcaption></figure>'
GRAPA = f"""
<h2 id="grapa">Opción B · deslizante con grapa abulonada (adoptada, D-85)</h2>
<div class="box" style="border-left:4px solid var(--warn)"><b>Adoptada por Fede (D-85, 11/12).</b> Saca el bulón sin pretensar que atraviesa chapa vertical y alma de la UPN (el que choca con ISO 5049-1 §6.2.2 y CIRSOC 301 J.3.1(b) por fatiga y vibración). La UPN se retiene con una grapa de ½″ soldada a un suplemento de ¾″ (<b>una sola pieza</b>, 2 filetes 5 laterales, W10), sobre el asiento ampliado a 148, todo apretado por 1 M20×75 ISO 7412 10.9 <b>pretensado</b> (misma familia ISO 7412 que los fijos, ISO §6.3). Fijos, chapa vertical, calce, poste, cartelas y cubrejuntas: sin cambios.</div>
<h3>Cómo trabaja</h3>
<ul><li><b>Peso:</b> igual que hoy, por el calce al asiento.</li><li><b>Empuje transversal:</b> igual que hoy, alma contra la chapa vertical.</li>
<li><b>Levantamiento</b> ({fm(GR['Fup']/1e3)} kN ×ν): el ala inferior de la UPN toca la arista interior de la nariz de la grapa (17,5 sobre el ala). Luz: <b>3,9</b>, porque la cara interior del ala tiene pendiente 8 % (IRAM-IAS U 500-509-2, UPN 140: 7,6 en la punta, 12,4 junto al alma). El contacto en la arista es el que se usa en G1b y G2 (brazo máximo).</li>
<li><b>Retroceso</b> ({fm(GR['Ft']/1e3)} kN ×ν): la punta del ala toca el canto del suplemento (2 de luz); el suplemento lo pasa al asiento por rozamiento (apretado por el bulón). La punta del ala es de 7,6 con redondeo r<sub>2</sub> = 5: G9 toma solo la cara plana de 2,6.</li>
<li><b>Diseño final: STEP «UCP - Movil» y «UCP - Fijo» de Fede (11/12 17:31).</b> Deslizante: asiento ½″ de −50 a +98 (148), grapa ½″ 78×64 de 20 a 98, suplemento ¾″ 60,5×80 de 37,5 a 98 (borde exterior a 1,5 d del agujero, Fede 11/12 18:04) (a 2 de la punta del ala con el alma contra la chapa; 4,5 en la posición del CAD de la cinta), bulón en 68: la arandela de la tuerca queda a 4,5 del pie del filete W6. Fijo: asiento 100×200 (de −50 a +50), chapa vertical con 2 Ø22 a ±60 (30 al borde superior = 1,5 d), 2 M20×50.</li></li>
<li><b>Medidas reales de la UPN</b> (malla del STEP FLB Rev. L subida 27, la del visor): alma de −27 a −20 del eje del poste (2,5 de luz a la chapa vertical en el CAD), ala inferior de −27 a +33, apoyada en el calce a 6,35; espesor del ala 8,6 bajo la arista de la nariz (x = 20) y 8,0 en x = 28, con el redondeo de la punta de 28 a 33. Con eso: luz nariz–ala 4,1 en el CAD (3,9 con el alma contra la chapa) y luz punta del ala–suplemento 4,5 en el CAD (2 con el alma contra la chapa). El ala superior llega a x = 33: el bulón (68) y la llave quedan afuera. No hay otra parte de la cinta entre x = 33 y 170 hasta 260 sobre el asiento en el tramo del visor (±107 a lo largo de la cinta).</li>
<li><b>Deslizamiento:</b> la cinta corre libre a lo largo; nada aprieta el alma. <b>Montaje:</b> se baja la cinta desde arriba y después cada grapa (soldada a su suplemento) se coloca deslizándola en horizontal desde el lado de adentro de la cinta (por arriba no entra: el ala superior de la UPN tapa la nariz); el bulón entra desde arriba a 68 del eje, fuera del ala superior (que llega a 33); para la mudanza se sacan.</li></ul>
<h3>Planos de detalle de la opción B (formato plano)</h3>
{img('detalle-B-1.svg', 'Deslizante B: corte transversal y vista lateral.')}
{img('detalle-B-2.svg', 'Deslizante B: detalle A de la cabeza y lista de piezas.')}
<p class="small"><a href="detalles-B-union-cinta-puente.pdf">Láminas de la opción B en PDF</a>. Soldaduras: las mismas W1–W9 del deslizante de hoy, más W10 (2 filetes 5 × 60,5) que une la grapa y el suplemento en una pieza para que no giren entre sí; el conjunto se coloca deslizándola en horizontal desde el lado de adentro de la cinta (por arriba no entra: el ala superior de la UPN tapa la nariz).</p>
<h3>Corte: HOY y PROPUESTA (formato plano)</h3>
{img('grapa.svg', 'HOY: bulón por el alma, sin pretensar, en colisa. PROPUESTA: grapa ½″ soldada al suplemento ¾″, apretados por el bulón pretensado.')}
<h3>DCL de la grapa (palanca)</h3>
<div class="grid2"><div>{img('grapa-dcl.svg', 'La grapa gira sobre el borde exterior del suplemento: el bulón toma N = F_up·78/30.')}</div><div>
<p>Con la nariz empujada hacia arriba por el ala, la grapa apoya en el borde exterior del suplemento (98 del eje del poste) y el bulón (68) la retiene: \\(N=F_{{up}}\\,(98-20)/(98-68)\\) = {fm(GR['checks'][2]['eq'].split('= ')[-1].split(' kN')[0].replace('.', ','),) if False else ''}{GR['checks'][2]['eq'].split(' ≤')[0].split('= ')[-1].replace('.', ',')}. El bulón está pretensado a 0,7·R<sub>p0,2</sub>·A<sub>s</sub> ≈ 154 kN: la tracción exterior es chica frente al pretensado (ISO §6.3.2, N<sub>a</sub> = 44,1 kN como en S15).</p></div></div>
<h3>Verificaciones (ISO 5049-1 rige; tensiones con Shigley y CIRSOC, D-83)</h3>
<div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Norma</th><th>Cuenta</th><th>Uso</th></tr>{grows}</table></div>
<p class="small">Máximo {fm(UB)}. G6 es la distancia a borde: 30 = 1,5 d (Shigley §8-12, criterio adoptado D-87; CIRSOC t.J.3.4 pide 26 con corte láser). Lo demás del deslizante (chapa vertical, asiento del lado de la chapa, filetes de la cabeza, poste) no cambia y queda como en la opción A.</p>
<h3>Cálculo desarrollado de la opción B</h3>
<p class="small">Método (D-83): la tensión actuante con Shigley / CIRSOC cuando la ISO no da la fórmula; la verificación contra la ISO 5049-1 (admisibles ×ν, D-65). Cargas de RISA tal cual (V19_V2 y V19_Roz, la peor): levantamiento F<sub>up</sub> = {fm(GR['Fup']/1e3)} kN y retroceso F<sub>t</sub> = {fm(GR['Ft']/1e3)} kN, ×ν. El retroceso real por poste es menor (≤ 1,4 kN; chapa vertical del lado de afuera, confirmado por Fede): se usa el máximo |F<sub>t</sub>| como cota.</p>
{''.join(f"<div class='eqb'><div class='lbl'><span>{c['id']} · {esc(c['titulo'])}</span><span>{pill(c['U'])}</span></div><div class='mono' style='white-space:normal'>{esc(c['eq'])}</div><div class='ref'>{esc(c['ref'])}{(' · ' + esc(c['nota'])) if c.get('nota') else ''}</div></div>" for c in GR['checks'])}
<p class="small">Lo que no cambia frente a la A (filetes de la cabeza W6–W9, asiento del lado de la chapa, poste, cartelas, cubrejuntas): en B la chapa vertical ya no recibe el retroceso ni el levantamiento por el bulón, y el levantamiento entra al asiento a 20 del eje del poste (nariz de la grapa) en lugar de a 31 (bulón por el alma). Los valores de la A quedan como cota superior.</p>
{img('fig_t21.svg', 'ISO 5049-1 t.21 (clase C): curvas K3/K4 con los puntos verificados; la estrella es G8, la chapa vertical del deslizante en la opción B (solo empuje, κ = 0).')}
<h3>Supuestos de la opción B</h3>
<ul><li><b>Rozamiento del suplemento</b> (G3): μ = 0,30 (ISO t.12) exige caras de contacto de asiento, suplemento y grapa sin pintura, como en los fijos. Condición de taller y de pintura.</li>
<li><b>S-U23 · Bulonería</b>: ISO 7412 10.9 + tuerca ISO 4775 (m 18) + arandelas ISO 7416 (4), como en el STEP (familia de CIRSOC 301 J.3). Largos por Shigley (t.8-7 y §8-3, 1–2 roscas afuera): M20×75 en los deslizantes (4,55) y M20×50 en los fijos (4,3). ISO 5049-1 y CIRSOC 301 no fijan el largo. Rec. CIRSOC 305 (Comentarios, glosario y C 8.2, leídos 11/12): «suficiente acoplamiento de la rosca» = el extremo del bulón sale de la tuerca o queda al menos a ras; se puede girar la tuerca o la cabeza mientras la otra se sostiene (C 8.2.1); el pretensado por llave calibrada exige calibración (C 8.2.2). El pretensado mínimo de la 305 es 0,7·R<sub>m</sub>; rige la ISO 5049-1 §6.3.1: 0,7·R<sub>p0,2</sub> = 154 kN (caso normal), con llave calibrada.</li>
<li><b>Palanca de la grapa</b> (G1b, G2): apoyo en el borde exterior del suplemento y carga en la punta de la nariz: cota.</li>
<li><b>S-U24 · Luz tuerca–filete W6</b>: STEP con bulones (11/12): 3,4 mm de la tuerca y 4,5 de la arandela al pie de W6. Se pretensa girando la cabeza desde arriba y la tuerca se sostiene con llave fija.</li>
<li><b>S-U06 · Material de la UPN</b>: F-24 (Fede 11/12), en G9 y G13.</li>
<li><b>Combinaciones</b>: G2 y G3 con F_up y F_t de la misma combinación, sin ν, al pie de la letra de la ISO §6.3.1–6.3.2; las demás con la envolvente ×ν (F_up y F_t pueden venir de combinaciones distintas: cota del lado seguro).</li>
<li><b>Ya no aplican</b>: S-U15 (arandela–radio de la UPN), S-U16 (retroceso por el bulón) y S-027 / D-82 (arandela-placa).</li></ul>
<h3>Piezas (planos)</h3>
{img('grapa-piezas.svg', 'P1B asiento ampliado 148×200×½″ (reemplaza a P1 en los deslizantes), P9 grapa 78×64×½″ y P10 suplemento 60,5×80×¾″, las tres láser; P9 y P10 soldadas entre sí (W10).')}
{img('grapa-piezas-2.svg', 'P10 suplemento 60,5×80×¾″, soldado a la grapa P9 (W10).')}
<h3>Bulonería</h3>
<ul><li>Deslizantes: M20×75 ISO 7412 10.9, tuerca ISO 4775 y 2 arandelas ISO 7416, pretensado a 0,7·R<sub>p0,2</sub>; cabeza arriba, tuerca bajo el asiento. Largo por Shigley t.8-7: L &gt; l + H = {fm(GR['geo']['grip'], 2)} + 18 = {fm(GR['geo']['grip']+18, 2)}, y §8-3: 1–2 roscas afuera → M20×75 (sobresale {fm(GR['geo']['sobresale'], 2)}).</li>
<li>Fijos: <b>M20×50</b> ISO 7412 10.9 (el M20×60 del STEP sobresalía 14,3). Largo por Shigley t.8-7: L &gt; l + H = 27,7 + 18 = 45,7, y §8-3: 1–2 roscas afuera → 50 (4,3). ISO 5049-1 y CIRSOC 301 no fijan el largo.</li>
<li>Barrido de rosca: la ISO 5049-1 §6.3.1 lo pide considerar solo en el caso excepcional σ<sub>F</sub> = 0,8·R<sub>p0,2</sub>; acá caso normal (0,7) con tuerca de la misma familia.</li>
<li>Peso agregado por deslizante frente a la A: ≈ {fm(GR['geo']['kg_extra_apoyo'], 1)} kg (asiento más ancho, grapa y suplemento, menos la arandela-placa); ≈ {fm(20*GR['geo']['kg_extra_apoyo'], 0)} kg por puente.</li>
</ul>
<h3>Pros y contras</h3>
<div class="grid2"><div class="box" style="border-left:4px solid var(--ok)"><b>A favor</b><ul>
<li>Cumple ISO 5049-1 y CIRSOC 301 sin apartamientos: todo bulón pretensado (§6.3, J.3.1).</li>
<li>No hay rosca que se afloje: sin doble tuerca, fijador ni chaveta; inspección simple (marca de apriete).</li>
<li>Una sola familia de bulonería (ISO 7412 10.9), la misma de los fijos.</li>
<li>Salen la colisa, la arandela-placa y el bulón 4.6. Una sola soldadura nueva, entre chapas gruesas: W10 une grapa y suplemento en una pieza; el conjunto se aprieta con el bulón.</li>
<li>El retroceso no pasa por un bulón: lo toma el canto del suplemento, apretado contra el asiento. Usos bajos (máx. {fm(UB)}).</li></ul></div>
<div class="box" style="border-left:4px solid var(--bad)"><b>En contra</b><ul>
<li>Más material: asiento 148 en vez de 94, grapa ½″ y suplemento ¾″ (≈ 2 kg por apoyo, ≈ 40 kg por puente); una pieza láser más por apoyo (chapa ¾″).</li>
<li>20 juegos HV pretensados más: apriete controlado en montaje y en cada mudanza.</li>
<li>Dos largos de bulón (60 y 75). Caras del suplemento sin pintura para el rozamiento.</li>
<li>Más pasos en el montaje: colocar y pretensar 20 grapas después de bajar la cinta.</li>
<li>Distancia a borde 30 = 1,5 d en todas las piezas (D-87): respetar la cota.</li></ul></div></div>
"""
COMP = f"""
<h2 id="comparacion">Comparación: opción A y opción B</h2>
<div class="tbl"><table><tr><th>Criterio</th><th>A · bulón por el alma (D-76, D-82)</th><th>B · grapa abulonada</th></tr>
<tr><td>Norma</td><td><span class="pill p-warn">apartamiento</span> ISO 5049-1 §6.2.2 (no calibrado en fatiga) y CIRSOC J.3.1(b) (sin pretensar con vibración); arandela de 6,35 contra J.3.2 (8). Aceptado por Fede.</td><td><span class="pill p-ok">cumple</span> todo pretensado (§6.3, J.3.1); sin apartamientos.</td></tr>
<tr><td>Uso máximo del deslizante</td><td>{fm(uD['U'])} ({uD['id']})</td><td>{fm(max(uD['U'], UB))} (G1b, grapa)</td></tr>
<tr><td>Aflojamiento por vibración</td><td>Bulón sin pretensar: depende de la traba de la tuerca.</td><td>No aplica: bulón pretensado y retroceso por contacto con un canto soldado.</td></tr>
<tr><td>Piezas por deslizante</td><td>Asiento 94 (láser), chapa con colisa (láser), arandela-placa (láser), bulón 4.6 + tuerca + arandela.</td><td>Asiento 148 (láser), chapa sin colisa (láser), grapa ½″ (láser), suplemento ¾″ (láser, sin soldar), juego HV.</td></tr>
<tr><td>Corte láser</td><td>3 piezas por apoyo.</td><td>4 piezas por apoyo; sin soldaduras nuevas.</td></tr>
<tr><td>Bulonería</td><td>2 familias: ISO 7412 10.9 (fijos) y 4.6 común (deslizantes).</td><td>1 familia: ISO 7412 10.9 (M20×50 en los fijos y M20×75 en los deslizantes).</td></tr>
<tr><td>Montaje y mudanza</td><td>Bajar la cinta y pasar 20 bulones por colisa y alma; tuerca a mano.</td><td>Bajar la cinta, colocar 20 grapas y pretensar 20 bulones.</td></tr>
<tr><td>Costo</td><td>Menor.</td><td>Mayor: ≈ 40 kg de chapa por puente, 20 piezas láser más, juegos HV y apriete controlado. Sin precios para cuantificar.</td></tr>
</table></div>
<p><b>Decisión (D-85, Fede 11/12):</b> B. <b>Por qué se descartó la A:</b> el bulón sin pretensar que atraviesa chapa y alma recibe levantamiento y retroceso alternados (fatiga) en una unión con vibración. ISO 5049-1 §6.2.2 no tolera bulones no calibrados en uniones con fatiga; CIRSOC 301 J.1.10(d) exige uniones pretensadas, de deslizamiento crítico o soldadas en apoyos de maquinaria con inversión de signo; J.3.1(a) pide pretensar con vibraciones; la Recomendación CIRSOC 305 (Comentarios C 4.1 y C 4.2) no admite el ajuste sin juego con cargas no estáticas. Ninguna traba de tuerca lo resuelve, el bulón calibrado (escariado) y el buje quedaron descartados por taller y costo, y pretensarlo traba el deslizamiento. La FEM 2.131/2.132 lo admitiría, pero se decidió no aplicarla (D-86: rige ISO y luego CIRSOC).</p>
"""
TABS_OPEN = """
<div class="row" id="tabs" style="margin:22px 0 4px;gap:8px">
<button data-tab="A">Opción A · bulón por el alma (descartada)</button><button data-tab="B" class="on">Opción B · grapa abulonada (adoptada)</button><button data-tab="C">Comparación y pros / contras</button></div>
"""
TABS_JS = """<script>{document.querySelectorAll('[data-p]').forEach(b=>b.addEventListener('click',()=>{const k=b.dataset.p==='grapa'?'B':'A';document.querySelector('[data-tab="'+k+'"]').click();}));const show=k=>{document.querySelectorAll('[data-tabpane]').forEach(d=>d.style.display=d.dataset.tabpane===k?'':'none');document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===k));if(window.MathJax&&MathJax.typesetPromise)MathJax.typesetPromise().catch(()=>{});};document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>show(b.dataset.tab));show('B');}</script>"""
HIST = ('\n<h2>Historial (revisiones anteriores, sin actualizar)</h2>\n<details><summary>Ver el historial completo del 04/12 al 10/12 '
        '(opciones, decisiones y números de cada revisión; los valores vigentes son los de arriba)</summary>\n' + historial + '\n</details>\n')

PROC = (R5 / 'procedimiento' / 'seccion.html').read_text(encoding='utf-8')
COMO = ('\n<h2 id="como-se-verifico">Cómo se verificó: cargas, DCL, DCE y norma</h2>\n'
        '<p class="small">Generado con <code>rev-5/procedimiento/build.py</code> desde el mismo cálculo (checks_v5*.json). '
        'Cada pieza con su diagrama de cuerpo libre, sus diagramas de esfuerzos, la fórmula, la cláusula y el resultado.</p>\n' + PROC)
new = (t[:i_head] + HEADER + TOP + viewer + TABS_OPEN + '<div data-tabpane="A">' + planos + VERIF + COMO + '</div><div data-tabpane="B">' + GRAPA + '</div><div data-tabpane="C">' + COMP + '</div>' + TABS_JS + HIST + t[i_wend:i_mesh] + mesh_js + t[i_meshend:i_view] + VIEW + t[i_viewend:])
SRC.write_text(new, encoding='utf-8', newline='')
print('OK', len(t), '->', len(new), '| fijo', fm(uF['U']), uF['id'], '| desl', fm(uD['U']), uD['id'], '| fatiga', fm(fat['U']), fat['id'])
