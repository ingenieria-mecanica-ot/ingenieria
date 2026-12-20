"""Visor 3D del mecanismo completo del carro (STEP de Fede, 19 dic) con la simulación de la regulación.

Inserta (o reemplaza) en artefactos/carro-redler/index.html el bloque entre
<!--MEC:INI--> y <!--MEC:FIN-->. Geometría: artefactos/carro-redler/mec_mesh.json
(de scratchpad cad20/mesh2.py y mesh3.py: STEP 10.04 Tensores, 10.04 Pistones y 10.03 Scrapper 3).

Cinemática medida en el STEP (plano y-z del carro, mm):
  pivote (perno EN-P3, agarre inferior) y=800, z=750
  punta del redler (punto más bajo) y=-2608, z=3375
  barra diagonal (cilindro o tensor inferior): anclaje fijo (1439,8; -254,8), perno móvil (1870,2; 269,0)
  tensor horizontal (solo Tensores): anclaje fijo (2140,2; -255,0), perno móvil (2113,2; 433,0)
Uso: python visor_mecanismo.py <index.html>
"""
import sys, json, re, os
K = dict(PIV=[800, 750], TIP=[-2608, 3375], DF=[1439.8, -254.8], DM=[1870.2, 269.0], HF=[2140.2, -255.0], HM=[2113.2, 433.0],
         CYL=[520, 723], TEN=[641, 914])
_C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datos-cad19', 'contornos_nudo.json')))
K.update(NUEVA=_C['en30_nueva'], AGUJ=_C['en30'][1], G5E=_C['g5_espejo'])   # PROPUESTA de los nudos (planos_nudos.py)
FRAG = r'''<!--MEC:INI-->
<h3 id="mec3d">Mecanismo completo con los STEP del 19/12: simulación de la regulación</h3>
<p class="small">Geometría tal cual los STEP <code>10.04 - Carro Redler - Tensores</code>, <code>10.04 - Carro Redler - Pistones</code> y el puente <code>10.03 - Scrapper 3</code> (riel y cinta, para ver los huelgos). El redler gira alrededor del perno del agarre inferior (EN-P3); la barra que regula (cilindro o tensores) cambia de largo. Las longitudes son entre centros de perno, medidas en el STEP. Límites: cilindro Moro 70008 520–723 mm (Fabricante); tensor Green Pin G-6313 1¼″×12″ 641–914 mm (catálogo, cotas b y c).</p>
<section class="viewer" aria-label="Visor 3D del mecanismo del carro">
<div class="row"><span class="lbl">Opción</span><button data-mo="T" class="on">Tensores</button><button data-mo="P">Pistones</button></div>
<div class="row"><span class="lbl">Vista</span><button data-mv="gen" class="on">General</button><button data-mv="lat">De costado</button><button data-mv="reg">Regulación de cerca</button><button data-mv="pie">Agarre inferior</button></div>
<div class="row"><span class="lbl">Mostrar</span><button id="mePte" class="on">Puente y cinta</button><button id="meRed" class="on">Redler</button><button id="mePlay">▶ Animar</button></div>
<div class="row"><span class="lbl">Nudos del pórtico</span><button data-mn="hoy" class="on">HOY</button><button data-mn="prop">PROPUESTA (EN-30 agrandada + G5 espejada)</button></div>
<div class="row"><span class="lbl">Punta</span><input type="range" id="meS" min="-120" max="120" step="1" value="0" style="flex:1"><span id="meSv" style="min-width:9em;text-align:right">0 mm</span></div>
<div id="vme" style="position:relative;height:560px;border-radius:6px;background:var(--canvas);overflow:hidden;touch-action:none"><div class="msg" id="vmemsg">Cargando los STEP…</div></div>
<div class="legend"><span><i class="sw" style="background:#7d8792"></i>estructura del carro</span><span><i class="sw" style="background:#2e7d32"></i>testera</span><span><i class="sw" style="background:#c000c0"></i>placas de enganche</span><span><i class="sw" style="background:#ff8800"></i>tensores</span><span><i class="sw" style="background:#cc0000"></i>cilindro</span><span><i class="sw" style="background:#d6d6d6"></i>redler (gira)</span><span><i class="sw" style="background:#9fb3c8"></i>puente y cinta</span><span><i class="sw" style="background:#00b050"></i>propuesta</span></div>
<table class="tbl small" style="margin-top:8px"><thead><tr><th>Barra (por lado)</th><th>Largo entre pernos (mm)</th><th>Cambio (mm)</th><th>Margen para acortar / alargar (mm)</th></tr></thead><tbody id="meTab"></tbody></table>
</section>
<script>
window.addEventListener('load',()=>{
const $=id=>document.getElementById(id);const box=$('vme'),msg=$('vmemsg');const K=__K__;
try{const T=THREE;const R=new T.WebGLRenderer({antialias:true,alpha:true});R.setPixelRatio(Math.min(2,devicePixelRatio));box.prepend(R.domElement);
const sc=new T.Scene();const cam=new T.PerspectiveCamera(32,1,0.01,80);const ctl=new T.OrbitControls(cam,R.domElement);ctl.enableDamping=true;
sc.add(new T.HemisphereLight(0xffffff,0x667788,1.0));const dl=new T.DirectionalLight(0xffffff,.7);dl.position.set(6,8,5);sc.add(dl);const dl2=new T.DirectionalLight(0xffffff,.3);dl2.position.set(-5,2,-6);sc.add(dl2);
const C=(n,g)=>{if(g=='red')return /EN-/.test(n)?0xc000c0:0xd6d6d6;if(g=='pte')return 0x9fb3c8;if(g=='cta')return 0xb8c4cf;if(/G6313/.test(n))return 0xff8800;if(/Camisa/.test(n))return 0xcc0000;if(/Vastago/.test(n))return 0xe0e0e0;if(/DRS/.test(n))return 0xc9a227;if(/LENTAX|Lentax/.test(n))return 0x4a7fb5;if(/Contrapeso/.test(n))return 0xb0a594;if(/Testera/.test(n))return 0x2e7d32;if(/Enganche/.test(n))return 0xc000c0;if(/Cartela/.test(n))return 0x00a0c0;if(/Bridas/.test(n))return 0x8d6e63;if(/Tolva/.test(n))return 0xb0b070;if(/Ejes/.test(n))return 0x333333;return 0x7d8792};
const mats={};const mat=c=>mats[c]||(mats[c]=new T.MeshStandardMaterial({color:c,roughness:.6,metalness:.15,side:T.DoubleSide}));
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
const S=new T.Group();S.scale.setScalar(0.001);sc.add(S);
const piv=new T.Vector3(0,K.PIV[0],K.PIV[1]);
const G={T:new T.Group(),P:new T.Group(),S:new T.Group()};for(const k in G)S.add(G[k]);G.P.visible=false;
const rot={T:new T.Group(),P:new T.Group()};const reds=[];const hoyN=[],propN=[];const links={T:[],P:[]};
fetch('mec_mesh.json').then(r=>r.json()).then(M=>{
 const geo={};const gget=n=>{if(geo[n])return geo[n];const p=M.protos[n];const vi=new Int16Array(b64(p.v)),f=p.w==2?new Uint16Array(b64(p.f)):new Uint32Array(b64(p.f));const a=new Float32Array(vi.length);for(let i=0;i<vi.length;i++)a[i]=vi[i]/2;const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(a,3));g.setIndex(new T.BufferAttribute(f,1));g.computeVertexNormals();return geo[n]=g};
 const mk=it=>{const [n,g,m]=it;const e=new T.Mesh(gget(n),mat(C(n,g)));e.userData.n=n;e.matrixAutoUpdate=false;e.matrix.set(m[0],m[1],m[2],m[3],m[4],m[5],m[6],m[7],m[8],m[9],m[10],m[11],0,0,0,1);return e};
 for(const o of ['T','P']){const rg=rot[o];G[o].add(rg);
  for(const it of M[o]){const e=mk(it);const g=it[1];
   if(g=='red'){rg.add(e);if(!/EN-/.test(it[0]))reds.push(e)}
   else if(g=='fix')G[o].add(e);
   else{const cy=new T.Vector3().setFromMatrixPosition(e.matrix).y;const w=new T.Group();w.add(e);G[o].add(w);links[o].push({w,g,e})}}}
 for(const it of M.S)G.S.add(mk(it));
 // clasifica cada barra por su eje (horizontal o diagonal) según el largo en y
 S.updateMatrixWorld(true);for(const o of ['T','P'])for(const L of links[o]){const b=new T.Box3().setFromObject(L.e);L.hor=(b.max.y-b.min.y)<0.15}
 // nudos: HOY (EN-30 y G1 de abajo del STEP) / PROPUESTA (chapas extruidas de los contornos de planos_nudos.py)
 for(const o of ['T','P'])G[o].traverse(e=>{if(e.isMesh&&/EN-30|Cartelas_G1/.test(e.userData.n||'')){const b=new T.Box3().setFromObject(e);if(b.max.y<0.9)hoyN.push(e)}});
 const ext=(pts,t,x0,hole)=>{const sh=new T.Shape(pts.map(p=>new T.Vector2(p[1],p[0])));if(hole){const h=new T.Path(hole.map(p=>new T.Vector2(p[1],p[0])));sh.holes.push(h)}
  const g=new T.ExtrudeGeometry(sh,{depth:t,bevelEnabled:false,curveSegments:24});const e=new T.Mesh(g,mat(0x00b050));e.matrixAutoUpdate=false;e.matrix.set(0,0,1,x0,0,1,0,0,1,0,0,0,0,0,0,1);return e};
 for(const sx of [1,-1]){propN.push(ext(K.NUEVA,22.2,sx>0?600.9:-623.1,K.AGUJ),ext(K.G5E,6.35,sx>0?609.3:-615.7))}
 for(const e of propN){e.visible=false;S.add(e)}
 msg.style.display='none';set(0);go('gen');
}).catch(e=>{msg.textContent='No se pudo cargar la geometría: '+e.message});
const Q=(p,a)=>{const dy=p[0]-K.PIV[0],dz=p[1]-K.PIV[1];return [K.PIV[0]+dy*Math.cos(a)-dz*Math.sin(a),K.PIV[1]+dy*Math.sin(a)+dz*Math.cos(a)]};
const ang=d=>{let a=0;for(let i=0;i<20;i++){const y=Q(K.TIP,a)[0]-K.TIP[0]-d;const yp=(Q(K.TIP,a+1e-6)[0]-Q(K.TIP,a)[0])/1e-6;a-=y/yp}return a};
const len=(F,M)=>Math.hypot(M[0]-F[0],M[1]-F[1]);
let op='T';
function set(d){const a=ang(d);for(const o of ['T','P']){const rg=rot[o];rg.matrixAutoUpdate=false;rg.matrix.makeTranslation(piv.x,piv.y,piv.z).multiply(new T.Matrix4().makeRotationX(a)).multiply(new T.Matrix4().makeTranslation(-piv.x,-piv.y,-piv.z));rg.matrixWorldNeedsUpdate=true;
  for(const L of links[o]){const F=L.hor?K.HF:K.DF,M0=L.hor?K.HM:K.DM,M1=Q(M0,a);const b0=Math.atan2(M0[1]-F[1],M0[0]-F[0]),b1=Math.atan2(M1[1]-F[1],M1[0]-F[0]);const dL=len(F,M1)-len(F,M0);
   const fp=new T.Vector3(0,F[0],F[1]);const m=new T.Matrix4().makeTranslation(fp.x,fp.y,fp.z).multiply(new T.Matrix4().makeRotationX(b1-b0)).multiply(new T.Matrix4().makeTranslation(-fp.x,-fp.y,-fp.z));
   if(L.g=='vas'||L.g=='tenB'){const u=new T.Vector3(0,Math.cos(b1),Math.sin(b1)).multiplyScalar(dL);m.premultiply(new T.Matrix4().makeTranslation(u.x,u.y,u.z))}
   L.w.matrixAutoUpdate=false;L.w.matrix.copy(m);L.w.matrixWorldNeedsUpdate=true}}
 const rows=[];const deg=a*180/Math.PI;
 const add=(nom,F,M0,lim)=>{const L0=len(F,M0),L1=len(F,Q(M0,a));rows.push(`<tr><td>${nom}</td><td>${L1.toFixed(1)}</td><td>${(L1-L0>=0?'+':'')+(L1-L0).toFixed(1)}</td><td style="color:${(L1<lim[0]||L1>lim[1])?'#c0392b':'inherit'}">${(L1-lim[0]).toFixed(0)} / ${(lim[1]-L1).toFixed(0)}${(L1<lim[0]||L1>lim[1])?' — fuera de carrera':''}</td></tr>`)};
 if(op=='T'){add('Tensor inferior (diagonal)',K.DF,K.DM,K.TEN);add('Tensor superior (horizontal)',K.HF,K.HM,K.TEN)}else add('Cilindro Moro 70008',K.DF,K.DM,K.CYL);
 $('meTab').innerHTML=rows.join('');$('meSv').textContent=`${d>0?'+':''}${d} mm · ${deg.toFixed(2)}°`}
$('meS').oninput=e=>set(+e.target.value);
const VW={gen:[[7.5,4.2,7.0],[0,0.4,1.0]],lat:[[9.5,0.6,1.2],[0,0.4,1.2]],reg:[[3.4,2.3,1.1],[0.65,1.75,0.1]],pie:[[2.2,1.4,1.9],[0.62,0.8,0.75]]};
const go=v=>{const [p,t]=VW[v];cam.position.set(...p);ctl.target.set(...t);ctl.update();document.querySelectorAll('[data-mv]').forEach(b=>b.classList.toggle('on',b.dataset.mv==v))};
document.querySelectorAll('[data-mv]').forEach(b=>b.onclick=()=>go(b.dataset.mv));
document.querySelectorAll('[data-mo]').forEach(b=>b.onclick=()=>{op=b.dataset.mo;G.T.visible=op=='T';G.P.visible=op=='P';document.querySelectorAll('[data-mo]').forEach(x=>x.classList.toggle('on',x==b));set(+$('meS').value)});
$('mePte').onclick=()=>{const on=!$('mePte').classList.contains('on');$('mePte').classList.toggle('on',on);G.S.visible=on};
document.querySelectorAll('[data-mn]').forEach(b=>b.onclick=()=>{const p=b.dataset.mn=='prop';for(const e of hoyN)e.visible=!p;for(const e of propN)e.visible=p;document.querySelectorAll('[data-mn]').forEach(x=>x.classList.toggle('on',x==b));if(p)go('pie')});
$('meRed').onclick=()=>{const on=!$('meRed').classList.contains('on');$('meRed').classList.toggle('on',on);for(const c of reds)c.visible=on};
let play=false,t0=0;$('mePlay').onclick=()=>{play=!play;$('mePlay').classList.toggle('on',play);t0=performance.now()};
const rs=()=>{const w=box.clientWidth,h=box.clientHeight;R.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix()};new ResizeObserver(rs).observe(box);rs();
(function loop(t){requestAnimationFrame(loop);if(play){const d=Math.round(65*Math.sin((t-t0)/1500));$('meS').value=d;set(d)}ctl.update();R.render(sc,cam)})();
}catch(e){msg.textContent='Visor no disponible: '+e.message}});
</script>
<!--MEC:FIN-->'''
if __name__ == '__main__':
    f = sys.argv[1]; A = open(f, encoding='utf-8').read()
    frag = FRAG.replace('__K__', json.dumps(K))
    if '<!--MEC:INI-->' in A:
        A = re.sub(r'<!--MEC:INI-->.*?<!--MEC:FIN-->', lambda m: frag, A, flags=re.S)
    else:
        anchor = '<h2 id="detalle">'
        assert A.count(anchor) == 1
        A = A.replace(anchor, frag + '\n' + anchor)
    open(f, 'w', encoding='utf-8').write(A); print('ok', len(A))
