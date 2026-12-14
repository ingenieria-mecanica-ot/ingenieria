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
R5 = H.parents[1] / 'memorias' / 'union-cinta-puente' / 'rev-6'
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
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'K3', 'S6', 'S7', 'S8', 'S8b', 'S8c', 'S10', 'S10P', 'S15',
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
AI = json.load(open(R5 / 'aisc.json', encoding='utf-8'))
def ai(i):
    d_ = AI.get(i, {}).get('dcr'); return pill(d_) if isinstance(d_, (int, float)) else '—'
def tabla(ids):
    cs = sorted([pick(i) for i in ids if i in KV or i in KR], key=lambda c: -c['U'])
    rows = ''.join(f"<tr><td class='mono'>{c['id']}</td><td>{esc(c['titulo'])}</td><td class='small'>{esc(c['ref'])}</td>"
                   f"<td class='n'>{ai(c['id']) if c['tipo'] != 'fatiga' else '—'}</td><td class='n'>{pill(c['U'])}</td>"
                   f"<td class='n'>{fm(c['FS']) if isinstance(c.get('FS'), (int, float)) else '—'}</td><td class='small'>{esc(donde(c))} · {c['run']}</td></tr>"
                   for c in cs)
    return cs, ('<div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Norma</th><th>DCR AISC 360-22 (rige)</th><th>Uso ISO (×ν; rige en fatiga)</th>'
                f'<th>FS limpio</th><th>Combinación · corrida</th></tr>{rows}</table></div>')
AMX = max(((k, v['dcr']) for k, v in AI.items() if isinstance(v['dcr'], (int, float)) and k != 'G6'), key=lambda x: x[1])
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
    'arandela redonda Ø84×6,35 del tubo 120, láser (20; D-85). <a href="piezas-union-cinta-puente.pdf">PDF de las piezas</a>.</p>')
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
                'asiento ½″ de 100×200 en los fijos y ¼″ de 150×200 en los deslizantes (chapa vertical ⅜″) (STEP UCP Fijo y Móvil finales, 11/12), chapa vertical 80×200×½″, calce 20×180×6,35, grapa ½″ 78×64 soldada al suplemento ¾″ 60,5×80 y M20×70 ISO 7412 10.9 (opción B, D-87; bordes a 1,5 d),  cartelas G10 de 65×65 con despunte 10 y chaflán 32,5 y cubrejuntas 50×150 de 6,35, '
                'arandela redonda Ø84×6,35 (opción A, descartada). Agujeros, colisa y filetes no se dibujan: ver los planos.</p>', viewer, count=1, flags=re.S)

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
function cil(x0,x1,y,z,r,lst,mat=mB){[1,-1].forEach(s=>{const g=new THREE.CylinderGeometry(r,r,x1-x0,48);const m=new THREE.Mesh(g,mat);m.rotation.z=Math.PI/2;
 m.position.set(s*(XP-(x0+x1)/2),Y0+y,z);scene.add(m);piezas[lst].push(m);});}
function cartela(sx){[1,-1].forEach(s=>{const sh=new THREE.Shape();sh.moveTo(10,0);sh.lineTo(65,0);sh.lineTo(65,32.5);sh.lineTo(32.5,65);sh.lineTo(0,65);sh.lineTo(0,10);sh.lineTo(10,0);
 const g=new THREE.ExtrudeGeometry(sh,{depth:TP,bevelEnabled:false});const m=new THREE.Mesh(g,mN);
 m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g),new THREE.LineBasicMaterial({color:0x5a2a14})));
 const xd=sx*40; m.scale.set(-s*sx,1,1); m.position.set(s*(XP-xd),Y0,-TP/2); scene.add(m); piezas.comun.push(m);});}
// poste 80×80×6,35 (4 paredes)
caja(1,-40,40,0,HP,-40,-40+TP,mN,'comun');caja(1,-40,40,0,HP,40-TP,40,mN,'comun');caja(1,-40,-40+TP,0,HP,-40+TP,40-TP,mN,'comun');caja(1,40-TP,40,0,HP,-40+TP,40-TP,mN,'comun');
caja(1,-50,50,HP,YA,-100,100,mN,'a94');                        // asiento 100×200×½″ (fijos, STEP final)
caja(1,-50,100,YA-6.35,YA,-100,100,mN,'grapa');                // asiento ¼″ 150×200 (DXF 14/12); poste deslizante 6,35 más largo
caja(1,36.5,100,YA,YA+19.05,-40,40,mN,'grapa');                 // suplemento ¾″ (80), soldado a la grapa
caja(1,20,100,YA+19.05,YA+31.75,-32,32,mN,'grapa');             // grapa ½″ (64)
const mW=new THREE.MeshLambertMaterial({color:0x3a3a3a});           // W10: filetes 8 grapa–suplemento, laterales, de 37,5 a 98
[1,-1].forEach(s=>{[1,-1].forEach(sz=>{const sh=new THREE.Shape();sh.moveTo(0,0);sh.lineTo(8,0);sh.lineTo(0,8);sh.lineTo(0,0);
 const g=new THREE.ExtrudeGeometry(sh,{depth:60.5,bevelEnabled:false});const m=new THREE.Mesh(g,mW);
 m.rotation.y=s>0?-Math.PI/2:Math.PI/2; m.scale.set(1,1,1); m.position.set(s*(XP-37.5),Y0+YA+19.05,32*sz); if(sz<0)m.scale.x=-1;
 scene.add(m);piezas.grapa.push(m);});});
[1,-1].forEach(s=>{const g=new THREE.CylinderGeometry(10,10,75,24);const m=new THREE.Mesh(g,mB);m.position.set(s*(XP-68),Y0+YA+31.75+13-37.5,0);scene.add(m);piezas.grapa.push(m);});
caja(1,52,84,YA+31.75,YA+31.75+13,-16,16,mB,'grapa');caja(1,52,84,HP-16,HP,-16,16,mB,'grapa');
caja(1,XI-T,XI,YA,YA+80,-100,100,mN,'comun');                   // chapa vertical 80×200×½″
caja(1,-9.5,10.5,YA,YA+TP,-90,90,mN,'comun');                    // calce 20×180×6,35
caja(1,-25,25,-60,90,40,40+TP,mN,'comun');caja(1,-25,25,-60,90,-40-TP,-40,mN,'comun');   // cubrejuntas 50×150
cartela(1);cartela(-1);                                          // cartelas 65×65×6,35
// deslizante: 1 M20 en colisa + arandela redonda Ø84×6,35; fijo: 2 M20 a ±60
cil(XI-T-6.35,XI-T,YB,0,42,'desl',mN);  // arandela redonda Ø84×6,35 (D-85)
cil(XI-T-6.35-13,XI+7+18,YB,0,10,'desl');caja(1,XI-T-6.35-13,XI-T-6.35,YB-15,YB+15,-15,15,mB,'desl');caja(1,XI+7,XI+7+18,YB-15,YB+15,-15,15,mB,'desl');
[-60,60].forEach(z=>{cil(XI-T-13,XI+7+18,YB,z,10,'fijo');caja(1,XI-T-13,XI-T,YB-15,YB+15,z-15,z+15,mB,'fijo');caja(1,XI+7,XI+7+18,YB-15,YB+15,z-15,z+15,mB,'fijo');});
const INFO={grapa:'<b>Deslizante, opción B</b> (adoptada, D-87). Sin bulón por el alma: asiento ¼″ y chapa vertical ⅜″; grapa ½″ (80×64) soldada al suplemento ¾″ (63,5×80) con 2 filetes de 8 sobre el asiento ampliado a 148, apretados por 1 M20×70 ISO 7412 10.9 pretensado. Levantamiento a la nariz de la grapa, retroceso al canto del suplemento; la cinta corre libre. Ver la pestaña B.',desl:'<b>Apoyo deslizante, opción A (DESCARTADA, ver la pestaña A)</b> (20 de 22). Asiento 94×200 y chapa vertical 80×200 de ½″ (D-75), calce 20×180×6,35 con doble filete, poste de 190,95. La cinta apoya el ala en el calce y puede correrse a lo largo del puente. Peso → calce y asiento; empuje transversal → contacto del alma contra la chapa vertical; retroceso y levantamiento → 1 M20×60 4.6 sin pretensar en colisa 22×50 a 50 del asiento, con arandela redonda Ø84×6,35 (D-76, D-82, D-85). Uso máximo '+'__UD__'+'.',
 fijo:'<b>Apoyo fijo</b> (2, extremo H sobre la testera: M306 y M308). Las mismas chapas de ½″ y 2 M20 10.9 pretensados a ±60 en agujeros Ø22: frenan el rozamiento de toda la línea (BLC 41 de RISA). Filete asiento–poste de 6 en todo el perímetro (D-69). Uso máximo '+'__UF__'+'.'};
const lbls=[];function lab(t,p,pos,sm){const d=document.createElement('div');d.className='lb'+(sm?' s':'');d.textContent=t;host.appendChild(d);lbls.push({d,p:new THREE.Vector3(...p),pos});}
lab('poste 80×80 (190,95)',[XP,Y0+100,0]);lab('asiento ½″',[XP+60,Y0+YA,110]);lab('chapa vertical ½″',[XP-XI+T,Y0+YA+70,110]);lab('calce',[XP,Y0+YA+3,-100]);
lab('cartela G10',[XP+90,Y0+15,0]);lab('cubrejunta 50×150',[XP,Y0-30,52]);lab('M20 sin pretensar (colisa)',[XP-XI+T+20,Y0+YB,0],'desl');lab('2 M20 pretensados',[XP-XI+T+20,Y0+YB,60],'fijo');lab('grapa ½″ + suplemento ¾″, M20 HV pretensado',[XP-66,Y0+YA+50,60],'grapa');lab('asiento 148',[XP-90,Y0+YA,110],'grapa');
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
GR = json.loads((R5 / 'grapa.json').read_text(encoding='utf-8'))
GK = {c['id']: c for c in GR['checks']}
GEO = GR['geo']
UB = max(c['U'] for c in GR['checks'] if c['id'] != 'G6'); cUB = max((c for c in GR['checks'] if c['id'] != 'G6'), key=lambda c: c['U'])
img = lambda f, alt: f'<figure style="margin:10px 0"><img src="{f}" alt="{alt}" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"><figcaption class="small">{alt}</figcaption></figure>'
g = lambda v: (f'{v:g}').replace('.', ',')
xa0, xe = GEO['asiento']; xs0 = GEO['suplemento'][0]; xg0 = GEO['grapa'][0]; LB = GEO['largo']; XBL = GEO['bulon_x']
eqb = lambda lbl, tex, res='': f"<div class='eqb'><div class='lbl'>{lbl}</div>{tex}{('<div class=small>' + res + '</div>') if res else ''}</div>"
FORM = {
 'G1': r'\[\sigma=\frac{F_{up}\,a}{b_g\,t_g^2/6}\le R_{p0,2}\]',
 'G1b': r'\[\sigma=\frac{F_{up}\,(x_B-x_G)}{(b_g-d_0)\,t_g^2/6}\le R_{p0,2}\]',
 'G2': r'\[N=F_{up}\,\frac{x_E-x_G}{x_E-x_B},\qquad \frac{N}{\nu}\le N_a=\frac{0{,}12\,R_{p0,2}\,A_s}{\nu_a\,\varphi}\]',
 'G3': r'\[V=\frac{\sqrt{\left(F_t+i\,F_{up}\right)^2+\left[\mu_c\,(F_t+F_{up})\right]^2}}{\nu},\quad T=\frac{F_t\,e_z+\mu_c\left[F_t\,(x_B-x_S)+F_{up}\,(x_B-x_G)\right]}{\nu},\quad \frac{V}{T_a}+\frac{T}{T_a\,r_m}\le 1,\quad T_a=\frac{(F-N_a)\,\mu\,n}{\nu_T}\]',
 'G9': r'\[\sigma=\frac{F_t}{t_{ala}\,b}\le R_{p0,2}\]',
 'G11': r'\[\sigma=\frac{F_{up}\,a}{b_g\,t_{ala}^2/6}\le R_{p0,2}\]',
 'G4': r'\[\sigma=\frac{N\,(x_B-40)}{L\,t^2/6}\le R_{p0,2}\]',
 'G7': r'\[\sigma=\frac{F_t\,e_c}{L\,t^2/6}\le R_{p0,2}\]',
 'G8': r'\[\sigma_{max}=\frac{F_{t,I}}{1{,}5}\,\frac{e_c}{L\,t^2/6},\quad \kappa=\frac{\sigma_{min}}{\sigma_{max}}=0\ \Rightarrow\ \sigma_D\ (\text{t.21, K4})\]',
 'G12': r'\[F_x=i\,F_{up},\ F_z=\mu_c\,F_{up},\ T=F_z\,(x_C-x_G);\quad \tau_w=\sqrt{\Big(\tfrac{F_x}{2aL}+\tfrac{T\,z_w}{I_p}\Big)^2+\Big(\tfrac{F_z}{2aL}+\tfrac{T\,L/2}{I_p}\Big)^2},\quad \frac{\tau_w}{\nu}\le\tau_a\ (\text{t.10})\]',
 'G12c': r'\[\tau_w\le\varphi\,0{,}6\,F_{EXX}\]',
 'G12f': r'\[\tau_{w,max}=\frac{\tau_{w,I}}{1{,}5}\le\tau_D\ (\text{t.24, clase C},\ \kappa=-1)\]',
 'G12b': r'\[\sigma_{max}=\frac{F_{up,I}}{1{,}5}\,\frac{x_S-x_G}{b_g\,t_g^2/6},\quad \kappa=0\ \Rightarrow\ \sigma_D\ (\text{t.21, K4})\]',
 'G6': r'\[e=\min(x_E-x_B,\ x_B-x_S,\ b_g/2)\ge 1{,}5\,d=30\ \text{mm}\ (\text{CIRSOC t.J.3.4: }26)\]'}
def bloqueG(i):
    c = GK[i]
    res = f"{esc(c['eq'])} · uso {pill(c['U'])}" + (f" · combinación: {esc(c['comb'])}" if c.get('comb') else '') + (f"<br>{esc(c['nota'])}" if c.get('nota') else '')
    return eqb(f"{c['id']} · {esc(c['titulo'])} · {esc(c['ref'])}", FORM.get(i, ''), res)
grows = ''.join(f"<tr><td class='mono'>{c['id']}</td><td>{esc(c['titulo'])}</td><td class='small'>{esc(c['ref'])}</td><td class='small'>{esc(c.get('comb',''))}</td><td class='n'>{ai(c['id']) if c['id'] not in ('G8', 'G12b', 'G12f') else '—'}</td><td class='n'>{pill(c['U'])}</td></tr>" for c in sorted(GR['checks'], key=lambda c: -c['U']))
grows += ''.join(f"<tr><td class='mono'>{i}</td><td>{t}</td><td class='small'>{esc(AI[i]['ref'])}</td><td class='small'>—</td><td class='n'>{ai(i)}</td><td class='n'>—</td></tr>" for i, t in (('G13', 'Bulón de la grapa: corte si desliza'), ('G14', 'Aplastamiento y desgarro del agujero'), ('G15', 'Punzonado de la grapa bajo la arandela')))
DESL_B = ['S2', 'K2', 'R2', 'S4b', 'S10b', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S12bC', 'F2', 'F12b', 'F5bC', 'F10bC', 'S3', 'S8', 'S8b']
cDB, tDB = tabla(DESL_B)
npz = len(list((R5 / 'fig').glob('grapa-piezas-*.svg')))
PZ = ''.join(img(f'grapa-piezas-{k}.svg', f'Opción B · planos de pieza, lámina {k} de {npz}.') for k in range(1, npz + 1))
HEADER = f"""<header>
{logo}
<p class="averif" role="note"><b>A VERIFICAR</b> · Supuestos cerrados (D-100, 14/12). Abierta la interpretación I-R6h y la revisión independiente de la Rev. 6 (normas §15).</p>
<h1>Unión cinta–puente</h1>
<div class="sub">Scrapper · AISC 360-22 LRFD (rige la estática, D-92) · ISO 5049-1:1994 (cargas, fatiga y control) · Shigley 9.ª ed. (control) · RISA V19_V2 y V19_Roz (rozamiento, 7 posiciones) · STEP UCP del 11/12 y cinta real del 14/12 · memoria Rev. 6 (formato C) · deslizantes: opción B (D-87) · 14/12/2026</div>
</header>"""

TOP = f"""
<div class="decision">
<div class="dcell"><b>Configuración (D-75, D-87)</b><span>22 apoyos con chapa vertical 80×200 de ½″, calce 20×180×6,35 con doble filete, poste 80×80×6,35 de 190,95. Asiento ½″: 100×200 en los fijos (STEP UCP Fijo; el cálculo usa 94, del lado seguro), {g(xe-xa0)}×200 en los deslizantes.</span></div>
<div class="dcell"><b>Deslizantes (20) · opción B</b><span>Grapa ½″ soldada al suplemento ¾″ (una pieza), 1 M20 HV 10.9 pretensado; chapa vertical lisa. Uso ISO máximo {pill(UB)} ({cUB['id']}).</span></div>
<div class="dcell"><b>Fijos (2: M306/M308, extremo H)</b><span>2 M20×50 ISO 7412 10.9 pretensados a ±60. Uso ISO máximo {pill(uF['U'])} ({uF['id']}: {esc(uF['titulo'])}).</span></div>
<div class="dcell key"><b>Fatiga (clase C)</b><span>Máximo {pill(fat['U'])} ({fat['id']}). Todo verifica: ningún uso supera 1.</span></div>
</div>
<div class="box" style="border-left:4px solid var(--accent);margin-top:12px"><b>Memoria Rev. 6 (14/12): AISC 360-22 LRFD rige la estática (D-92), ISO 5049-1 de control y en fatiga.</b> Máximo AISC {pill(AMX[1])} ({AMX[0]}); todo verifica. Bulonería ISO 10.9 a 179 kN, nueva en cada mudanza (D-93). Interpretaciones I-R6a–c, e–g aceptadas (D-100); materiales por D-94: chapas F-24 Fy 235/Fu 360, tubos grado I Fy 205/Fu 310 con 0,93·t. Abierta: I-R6h (tablas ISO de Fe 360 en filetes sobre tubo).<br><b>Estado al 11/12.</b> Fede adoptó la opción B para los deslizantes; la A queda descartada por norma (pestaña Comparación). Verificado con RISA V19_V2 y V19_Roz (7 posiciones), cada verificación con una sola combinación. Revisión independiente de la B hecha e incorporada.
<br><b>Orden de módulos (adoptado, armado real de Fede 14/12):</b> del tensor al motriz 2-2-6 (girado 180°)-2-3-2-3. Empalmes a 355 o más del eje de cada apoyo (mín. 325); ninguna diagonal toca un bulón (en +4219 pasa sobre la cabeza; se aprieta la tuerca, abajo).
<br><b>Abierto:</b> correr en el CAD 3 soportes de rodillos de retorno que caen sobre el asiento (−4219: 21 mm hacia el tensor; +6269: 145 hacia el motriz; +8319: 129 hacia el tensor), I-R6h, IDEA StatiCa del fijo y revisión independiente de la Rev. 6. Sin límite de flecha: se informa para corregir alturas (D-100). <a href="memoria-union-cinta-puente-rev6.pdf">Memoria Rev. 6 (PDF)</a>.</div>
"""

VERIF = f"""
<h2>Verificaciones (AISC 360-22 rige la estática; ISO 5049-1 de control y en fatiga)</h2>
<p>Cargas en la interfaz (×ν, V19_V2): fijo F<sub>v</sub> {fm(V['Fv']['fijo']/1e3, 1)}, F<sub>t</sub> {fm(V['Ft']['fijo']/1e3, 2)} kN; deslizante F<sub>v</sub> {fm(V['Fv']['desl']/1e3, 1)}, F<sub>t</sub> {fm(V['Ft']['desl']/1e3, 2)} kN. ISO 5049-1: esfuerzo ×ν contra R<sub>p0,2</sub> = 235 MPa o la tabla × ν (D-65); fatiga clase C con el caso I ÷ 1,5. CIRSOC 301-2018 con φ, lado a lado. FS limpio = resistencia / esfuerzo sin ν (D-66). En cada fila, la corrida (V2 o Roz) que da el mayor uso; la fatiga sale de V2 (el rozamiento es caso II).</p>
<details open><summary><b>Fijo (2)</b>: máximo {fm(uF['U'])}</summary>{tF}</details>
<details open><summary><b>Deslizante (20), opción B</b>: máximo {fm(max(cDB[0]['U'], UB))} (pieza común; grapa en la tabla de la opción B)</summary>{tDB}</details>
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
<tr><td>D-78</td><td>Tablas ISO por la columna Fe 360; arandelas de 4; S-U18 insignificante. Material: D-94 (chapas U 500-42, tubos U 500-218 grado I).</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-70</td><td>Rozamiento por ISO 5049-1 §3.2.5, corrido en RISA en las 7 posiciones.</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>S-U21</td><td>Fuerza de rozamiento por poste con los máximos de servicio de cada posición, igual en todo el caso II.</td><td><span class="pill p-ok">cerrado (D-100)</span></td></tr>
<tr><td>S-U15</td><td>Holgura arandela–radio de la UPN (bulón a 50 del asiento).</td><td><span class="pill p-warn">medir en el CAD</span></td></tr>
<tr><td>D-84</td><td>Todo con corte térmico (láser): bordes por CIRSOC t.J.3.4 (26).</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>D-83</td><td>Sin fórmula en la ISO: tensión con CIRSOC y Shigley, verificación contra la ISO.</td><td><span class="pill p-ok">vigente</span></td></tr>
<tr><td>—</td><td>IDEA StatiCa del fijo; interpretación I-R6h. Sin límite de flecha (D-100).</td><td><span class="pill p-warn">pendiente</span></td></tr>
</table></div>
"""

GRAPA = f"""
<h2 id="grapa">Opción B · deslizante con grapa abulonada (ADOPTADA, D-87)</h2>
<div class="box" style="border-left:4px solid var(--ok)"><b>Adoptada por Fede el 11/12.</b> En los 20 deslizantes sale el bulón sin pretensar que atravesaba chapa vertical y alma de la UPN. La UPN se retiene con una <b>grapa ½″ {g(xe-xg0)}×{g(GEO['ancho_grapa'])}</b> <b>soldada</b> (2 filetes de 8, W10; Fede 11/12) a un <b>suplemento ¾″ {g(xe-xs0)}×{g(LB)}</b>: una sola pieza guiada por la punta del ala, apretada contra el <b>asiento ½″ {g(xe-xa0)}×200</b> por <b>1 M20 HV 10.9 pretensado</b> a {g(XBL)} del eje del poste (ISO 5049-1 §6.3). Las tres piezas son láser. Chapa vertical lisa, calce, poste, cartelas y cubrejuntas: como antes. Uso ISO máximo {pill(UB)} ({cUB['id']}).</div>
<div class="averif"><b>CONTIENE SUPUESTOS A VERIFICAR</b> · Definidos por Fede y cerrados: S-U28 (caras de rozamiento sin pintura; en los 2 fijos se amola y cepilla el alma de la UPN donde apoya la chapa, ISO §6.3.1), S-U24 (STEP UCP 11/12), S-U25 (la cinta toma el par del levantamiento excéntrico), S-U26 (ISO 7412 10.9 + ISO 4775 + ISO 7416, largos por Shigley), S-U27 (UPN F-24).</div>
<h3>Cómo trabaja</h3>
<ul><li><b>Peso:</b> ala inferior de la UPN sobre el calce y el asiento, como antes.</li><li><b>Empuje transversal:</b> alma contra la chapa vertical lisa (G7, G8).</li>
<li><b>Levantamiento</b> ({fm(GR['Fup']/1e3)} kN ×ν): el ala toca la nariz de la grapa ({g(35.5-xg0)} sobre el ala, {fm(GEO['luz_real'])} de luz sobre la cara inclinada al 8 % del ala, IRAM-IAS U 500-509-2). La nariz apoya en esa cara inclinada y empuja la grapa hacia la punta con 0,08·F<sub>up</sub> (entra en G3 y G12). La grapa hace palanca sobre el canto exterior del suplemento y el bulón la retiene (G1, G1b, G2). El par que queda sobre la UPN lo toma la cinta (S-U25).</li>
<li><b>Retroceso</b> ({fm(GR['Ft']/1e3)} kN ×ν): la punta del ala toca el canto del suplemento (2 de luz); pasa al asiento por rozamiento en la cara suplemento–asiento (G3, G9). No pasa por la chapa vertical ni por el bulón a corte.</li>
<li><b>Deslizamiento:</b> la cinta corre libre a lo largo; su roce contra el canto y la nariz entra en G3.</li><li><b>Filetes W10:</b> mantienen la grapa escuadrada con el suplemento; como cota toman todo lo que llega a la nariz en el plano (G12, G12f) y el extremo del cordón se verifica a fatiga en la grapa (G12b).</li></ul>
<h3>Montaje paso a paso</h3>
<ol><li><b>Taller:</b> asiento P1B soldado al poste como en los fijos; chapa vertical lisa P2B y calce como antes. Caras de contacto del asiento, suplemento y grapa sin pintura ni aceite, óxido cepillado (S-U28).</li>
<li><b>Obra:</b> bajar la cinta desde arriba: ala sobre el calce, alma contra la chapa vertical.</li>
<li>Entrar de costado el conjunto grapa P9 + suplemento P10 (soldados en taller): el canto del suplemento contra la punta del ala (2 de luz) y la nariz sobre el ala.</li>
<li>Pasar el M20 HV de arriba (cabeza sobre la grapa, arandela HV) y poner arandela HV y tuerca bajo el asiento: el eje queda a {g(XBL-40)} de la cara del poste.</li>
<li>Pretensar girando la tuerca desde abajo; arriba solo se sostiene la cabeza. Marca de apriete para la inspección.</li>
<li>Mudanza: aflojar, sacar grapa y suplemento, levantar la cinta. Bulonería HV nueva en cada montaje (criterio del hilo de bulones, a confirmar).</li></ol>
<h3>Corte: HOY y PROPUESTA (formato plano)</h3>
{img('grapa.svg', 'HOY: bulón por el alma, sin pretensar, en colisa. PROPUESTA: grapa ½″ soldada al suplemento ¾″ (W10), apretados por el bulón pretensado; ala de la UPN al 8 %.')}
<h2>Planos de la opción B</h2>
<p class="small">Esquema tipo plano con la geometría del STEP UCP del 10/12 y las piezas nuevas esquemáticas (S-U24). <a href="detalles-grapa.pdf">Detalles (PDF)</a> · <a href="grapa-piezas.pdf">Piezas (PDF)</a>.</p>
{img('detalleB-1.svg', 'Lámina 1 · corte transversal y vista lateral del apoyo deslizante.')}
{img('detalleB-2.svg', 'Lámina 2 · detalle A: cabeza del apoyo ampliada (grapa, suplemento, bulón HV, cotas).')}
{img('detalleB-3.svg', 'Lámina 3 · lista de piezas del deslizante B.')}
{img('detalleB-4.svg', 'Lámina 4 · soldaduras: W10 (2 filetes 8 grapa–suplemento, en taller); las de la cabeza (W6–W9) como antes.')}
<h3>Planos de pieza</h3>
{PZ}
<h2 id="calculo-b">Cálculo desarrollado de la opción B</h2>
<p>Cargas: fuerzas de interfaz cinta–poste que reporta RISA en los 20 deslizantes, corridas V19_V2 y V19_Roz (7 posiciones cada una), casos I a III ({GR.get('n_comb', '')} combinaciones poste × LC). <b>Cada verificación usa la combinación que la gobierna, con levantamiento y retroceso de esa misma combinación</b>, y la informa. ISO 5049-1 rige (D-65): esfuerzo ×ν contra R<sub>p0,2</sub> = 235 MPa; en el bulón y el rozamiento, esfuerzo ×ν ÷ ν contra N<sub>a</sub> y T<sub>a</sub>, que ya traen ν<sub>a</sub> y ν<sub>T</sub> (igual que S15 de los fijos). Coordenadas x desde el eje del poste: x<sub>G</sub> = {g(xg0)} (nariz), x<sub>S</sub> = {g(xs0)} (canto del suplemento), x<sub>B</sub> = {g(XBL)} (bulón), x<sub>E</sub> = {g(xe)} (borde exterior); b = {g(LB)} a lo largo (suplemento) y b<sub>g</sub> = {g(GEO['ancho_grapa'])} (grapa); t<sub>g</sub> = 12,7; d<sub>0</sub> = 22; i = 0,08 (pendiente del ala de la UPN 140, IRAM-IAS U 500-509-2); μ<sub>c</sub> = 0,25 (D-70).</p>
<div class="grid2"><div>{img('grapa-dcl.svg', 'DCL de la grapa: F_up en la nariz, N del bulón y R en el canto exterior del suplemento.')}</div><div>{img('grapa_usos.svg', 'Usos de las verificaciones de la opción B (ISO 5049-1).')}</div></div>
<h3>Grapa</h3>{bloqueG('G1')}{bloqueG('G1b')}
<h3>Bulón M20 HV 10.9 pretensado</h3>{bloqueG('G2')}
<p class="small">Largo del bulón. ISO 5049-1 y CIRSOC 301 no lo fijan; CIRSOC 305 (Comentarios, glosario) pide que el extremo quede al menos al ras de la tuerca. Shigley t.8-7: \\(L>l+H\\); §8-3: lo ideal es que sobresalgan 1 o 2 roscas (2,5 a 5 mm). Deslizante: \\(l\\) = {fm(GEO['grip'], 2)} (grapa 12,7 + suplemento 19,05 + asiento 12,7 + 2 arandelas de 4), \\(H\\) = 18 (tuerca ISO 4775) → \\(L\\) &gt; {fm(GEO['grip']+18, 2)} → <b>M20×{GEO['l']}</b>, sobresale {fm(GEO['sobresale'], 2)}. Fijo: \\(l\\) = {fm(GEO['grip_fijo'], 1)} (chapa 12,7 + alma UPN 7 + 2 arandelas de 4) → \\(L\\) &gt; {fm(GEO['grip_fijo']+18, 1)} → <b>M20×{GEO['l_fijo']}</b>, sobresale {fm(GEO['sobresale_fijo'], 1)} (el M20×60 del CAD sobresale 14,3: largo). Rosca: la tuerca queda entera sobre rosca (Shigley ec. 8-14, \\(L_T\\) = 2d + 6 = 46). Barrido de rosca: tuerca de la misma familia que el bulón, pretensado a 0,7·Rp0,2 (ISO §6.3.1).</p>
<h3>Grapa + suplemento sobre el asiento y contacto del ala</h3>{bloqueG('G3')}{bloqueG('G9')}
<h3>Filetes grapa–suplemento (W10)</h3>{bloqueG('G12')}{bloqueG('G12c')}{bloqueG('G12f')}{bloqueG('G12b')}
<h3>Ala inferior de la UPN (cinta)</h3>{bloqueG('G11')}
<h3>Asiento ampliado</h3>{bloqueG('G4')}
<h3>Chapa vertical lisa</h3>{bloqueG('G7')}{bloqueG('G8')}
<div class="grid2"><div>{img('grapa_t21.svg', 'ISO 5049-1 t.21 (clase C): σD y los puntos verificados del deslizante B.')}</div><div><p class="small">Sin retroceso por la chapa, la tensión en el pie de sus filetes no cambia de signo (κ = 0). Se toma el mayor |F<sub>t</sub>| del caso I de V2 como empuje, en cualquier sentido (cota).</p></div></div>
<h3>Distancias a borde</h3>{bloqueG('G6')}
<h3>Resumen de la grapa</h3>
<div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Norma</th><th>Combinación</th><th>DCR AISC (rige)</th><th>Uso ISO</th></tr>{grows}</table></div>
<h3>Verificaciones del deslizante que no cambian</h3>
<p>Dependen solo de las fuerzas en la punta del poste que da RISA, que son las mismas con A o con B: poste, filetes asiento–poste y poste–TS, cartelas, cubrejuntas, asiento del lado de la chapa y fatiga de la cabeza. En las de la chapa vertical (S12bC, F5bC) los valores de la A quedan como cota: en la B la chapa ya no recibe el retroceso.</p>
{tDB}
<h3>Masa</h3>
<p>≈ {fm(GEO['kg_extra_apoyo'], 1)} kg más por apoyo que la A (asiento 48 más ancho, grapa y suplemento, menos la arandela Ø84): ≈ {fm(20*GEO['kg_extra_apoyo'], 0)} kg en los 20 deslizantes.</p>
"""
FIJOP = f"""
<h2>Apoyo fijo (2: M306/M308, extremo H)</h2>
<div class="box" style="border-left:4px solid var(--accent)">Asiento 100×200 (STEP UCP Fijo final, 11/12; el cálculo usa 94, del lado seguro: menos sección en L) y chapa vertical 80×200 de ½″, calce 20×180×6,35, 2 M20×50 ISO 7412 10.9 pretensados a ±60 en agujeros Ø22, filete asiento–poste de 6 en todo el perímetro (D-69). Uso ISO máximo {pill(uF['U'])} ({uF['id']}).</div>
{img('detalle-3.svg', 'Fijo · corte transversal y vista lateral.')}
{img('detalle-4.svg', 'Fijo · detalle A de la cabeza del apoyo.')}
{img('detalle-5.svg', 'Tabla de soldaduras (fijo y partes comunes).')}
<h3>Planos de pieza (comunes y del fijo)</h3>
{img('pieza-1.svg', 'P1 asiento del fijo 100×200×½″ (P2, con colisa, es de la opción A, descartada).')}
{img('pieza-2.svg', 'P4 chapa vertical del fijo y P5 calce.')}
{img('pieza-3.svg', 'P6 cartela G10 y P7 cubrejunta.')}{img('pieza-4.svg', 'P8 y lista de piezas.')}
<h3>Verificaciones del fijo</h3>
{tF}
"""
_i1 = VERIF.index('<h2>Rozamiento'); _i2 = VERIF.index('<h2>Decisiones')
VERIF_A, ROZ, DEC = VERIF[:_i1], VERIF[_i1:_i2], VERIF[_i2:]
DEC = DEC.replace('<tr><td>D-76</td><td>Bulón del deslizante sin pretensar (§6.2.2 aceptada).</td><td><span class="pill p-ok">vigente</span></td></tr>',
                  '<tr><td>D-87</td><td>Deslizantes: opción B, grapa ½″ soldada al suplemento ¾″ con 1 M20 HV 10.9 pretensado.</td><td><span class="pill p-ok">vigente</span></td></tr>'
                  '<tr><td>D-76, D-82, D-85</td><td>Opción A: bulón 4.6 sin pretensar por el alma, colisa y arandela Ø84.</td><td><span class="pill p-bad">descartada</span></td></tr>'
                  '<tr><td>S-U25</td><td>La cinta toma el par del levantamiento excéntrico de la grapa.</td><td><span class="pill p-ok">definido por Fede</span></td></tr>'
                  '<tr><td>S-U26, S-U27</td><td>Juego ISO 7412 10.9 + ISO 4775 + ISO 7416 con largos por Shigley (M20×70 y M20×50); UPN F-24.</td><td><span class="pill p-ok">cerrado</span></td></tr><tr><td>S-U28</td><td>Caras de rozamiento sin pintura: suplemento–asiento y alma de la UPN en los 2 fijos (amolar y cepillar 200×80, sellar bordes).</td><td><span class="pill p-ok">cerrado</span></td></tr>')
DEC = DEC.replace('<tr><td>S-U15</td><td>Holgura arandela–radio de la UPN (bulón a 50 del asiento).</td><td><span class="pill p-warn">medir en el CAD</span></td></tr>', '')
PORQUE = """
<h2 id="por-que-a">Por qué se descartó la opción A</h2>
<p>La A retenía la UPN con 1 M20 4.6 <b>sin pretensar</b> que atravesaba la chapa vertical y el alma, en colisa. Ese bulón recibe levantamiento y retroceso que cambian de signo (fatiga) en un equipo que vibra en operación. Las normas del proyecto no lo admiten:</p>
<ol><li><b>ISO 5049-1 §6.2.2</b> (rige): los bulones no calibrados se toleran solo en uniones secundarias con poca carga y no se toleran en uniones sometidas a fatiga.</li>
<li><b>CIRSOC 301-2018 J.1.10(d)</b>: en los apoyos de maquinaria en operación, o con cargas móviles que produzcan impacto o inversión de tensiones, pide bulones de alta resistencia pretensados, de deslizamiento crítico, o soldadura.</li>
<li><b>CIRSOC 301-2018 J.3.1(b)</b>: el ajuste sin juego vale solo donde el aflojamiento o la fatiga por vibración no son condición de proyecto.</li>
<li><b>CIRSOC 305, Comentarios C 4.1 y C 4.2</b>: el ajuste sin juego es para cargas estáticas; J.1.10 pide pretensar los apoyos de maquinarias.</li></ol>
<p>Ninguna norma acepta una traba de tuerca en lugar del pretensado. Pretensar ese bulón aprieta el alma y la cinta deja de deslizar (larguero de la cinta 3,29 con todo fijo, V19_V2_Fijo). Para pretensarlo sin trabar la cinta hacía falta un buje o un bulón calibrado con agujero escariado: mecanizado de terceros y tolerancias finas, descartados por Fede. La FEM 2.131/2.132 lo permitiría, pero Fede decidió no aplicarla (rige ISO y después CIRSOC). Registro: DESCARTES.md.</p>
"""
COMP = f"""
<h2 id="comparacion">Comparación: opción A y opción B</h2>
<div class="tbl"><table><tr><th>Criterio</th><th>A · bulón por el alma (descartada)</th><th>B · grapa abulonada (adoptada, D-87)</th></tr>
<tr><td>Norma</td><td><span class="pill p-bad">no cumple</span> ISO 5049-1 §6.2.2; CIRSOC 301 J.1.10(d) y J.3.1(b).</td><td><span class="pill p-ok">cumple</span> todo pretensado (ISO §6.3, CIRSOC J.3.1).</td></tr>
<tr><td>Uso máximo del deslizante</td><td>{fm(uD['U'])} ({uD['id']})</td><td>{fm(UB)} ({cUB['id']})</td></tr>
<tr><td>Aflojamiento por vibración</td><td>Depende de la traba de la tuerca.</td><td>No aplica: bulón pretensado y retroceso por rozamiento.</td></tr>
<tr><td>Piezas láser por deslizante</td><td>Asiento 94, chapa con colisa, arandela Ø84.</td><td>Asiento {g(xe-xa0)}, chapa lisa, grapa ½″, suplemento ¾″.</td></tr>
<tr><td>Soldaduras nuevas</td><td>Ninguna.</td><td>Ninguna.</td></tr>
<tr><td>Bulonería</td><td>2 familias: HV 10.9 (fijos) y 4.6 (deslizantes).</td><td>1 familia ISO 7412 10.9 + tuerca ISO 4775 + arandelas ISO 7416 (CIRSOC 301 §A.3.2); largos por Shigley t.8-7: 50 (fijos) y 75 (deslizantes).</td></tr>
<tr><td>Montaje y mudanza</td><td>Bulón por colisa y alma; tuerca a mano con traba.</td><td>Colocar suplemento y grapa y pretensar 20 bulones (tuerca desde abajo).</td></tr>
<tr><td>Masa</td><td>Base.</td><td>≈ +{fm(GEO['kg_extra_apoyo'], 1)} kg por apoyo (≈ {fm(20*GEO['kg_extra_apoyo'], 0)} kg en los 20).</td></tr>
</table></div>
""" + PORQUE
TABS_OPEN = """
<div class="row" id="tabs" style="margin:22px 0 4px;gap:8px">
<button data-tab="B" class="on">Deslizante · opción B (adoptada)</button><button data-tab="F">Fijo (2)</button><button data-tab="A">Deslizante · opción A (descartada)</button><button data-tab="C">Comparación y por qué se descartó la A</button></div>
<p class="small">Lo que se ve abajo sigue al botón del visor 3D (deslizante B, deslizante A o fijo) y a estas pestañas.</p>
"""
TABS_JS = """<script>{const P2T={grapa:'B',desl:'A',fijo:'F'},T2P={B:'grapa',A:'desl',F:'fijo'};
const show=k=>{document.querySelectorAll('[data-tabpane]').forEach(d=>d.style.display=d.dataset.tabpane===k?'':'none');document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===k));if(window.MathJax&&MathJax.typesetPromise)MathJax.typesetPromise().catch(()=>{});};
document.querySelectorAll('[data-p]').forEach(b=>b.addEventListener('click',()=>show(P2T[b.dataset.p]||'B')));
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{show(b.dataset.tab);const p=T2P[b.dataset.tab];if(p&&typeof setPos==='function')setPos(p);});
show('B');}</script>"""
BANNER_A = '<div class="box" style="border-left:4px solid var(--bad);margin-top:10px"><b>Opción A: DESCARTADA (11/12).</b> Queda como registro. El motivo, por norma, está en la pestaña «Comparación y por qué se descartó la A». Los planos y tablas de abajo son los de la A; el fijo vigente está en su pestaña.</div>'
HIST = ('\n<h2>Historial (revisiones anteriores, sin actualizar)</h2>\n<details><summary>Ver el historial completo del 04/12 al 10/12 '
        '(opciones, decisiones y números de cada revisión; los valores vigentes son los de arriba)</summary>\n' + historial + '\n</details>\n')

PROC = (R5 / 'procedimiento' / 'seccion.html').read_text(encoding='utf-8')
COMO = ('\n<h2 id="como-se-verifico">Cómo se verificó: cargas, DCL, DCE y norma</h2>\n'
        '<p class="box" style="border-left:4px solid var(--warn)">Procedimiento de la memoria Rev. 5. Lo del fijo y las partes comunes sigue vigente; lo del bulón y la chapa del deslizante corresponde a la opción A (descartada). El cálculo del deslizante B está en su pestaña.</p>\n'
        '<p class="small">Generado con <code>rev-5/procedimiento/build.py</code> desde el mismo cálculo (checks_v5*.json). '
        'Cada pieza con su diagrama de cuerpo libre, sus diagramas de esfuerzos, la fórmula, la cláusula y el resultado.</p>\n' + PROC)
new = (t[:i_head] + HEADER + TOP + viewer + TABS_OPEN + '<div data-tabpane="B">' + GRAPA + '</div><div data-tabpane="F">' + FIJOP + ROZ + COMO + '</div><div data-tabpane="A">' + BANNER_A + planos + VERIF_A + '</div><div data-tabpane="C">' + COMP + '</div>' + DEC + TABS_JS + HIST + t[i_wend:i_mesh] + mesh_js + t[i_meshend:i_view] + VIEW + t[i_viewend:])
SRC.write_text(new, encoding='utf-8', newline='')
print('OK', len(t), '->', len(new), '| fijo', fm(uF['U']), uF['id'], '| desl', fm(uD['U']), uD['id'], '| fatiga', fm(fat['U']), fat['id'])
