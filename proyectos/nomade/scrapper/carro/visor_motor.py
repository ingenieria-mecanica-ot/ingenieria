"""Visor 3D de la unión motor–testera (sección 3 del detalle). Lo inserta detalle_componentes.html().
Geometría: drs_mesh.json (STEP Demag), lentax_mesh.json (STEP Lentax F2T3 90 PH_HB3, de scratchpad/mesh/lentax_mesh.py)
y las piezas propias con las medidas de detalle_componentes.py / planos_carro.py (mm)."""
from detalle_componentes import TF, TW, HW, BF, BI, ZC, L_TEST, X_RUEDA
from planos_carro import W_ALMA, W_RESP, W_ASI, V_PATA, TPL, TCA, EJE

G = dict(TF=TF, TW=TW, HW=HW, BF=BF, BI=BI, ZC=ZC, L=L_TEST, XR=X_RUEDA, WA=W_ALMA, WR=W_RESP, WS=W_ASI, VP=V_PATA, TPL=TPL, TCA=TCA,
         x0=EJE['x0'], x1=EJE['x1'], x2=EJE['x2'], x3=EJE['x3'])

HTML = '''<section class="viewer" aria-label="Visor 3D de la unión motor–testera">
<div class="row"><span class="lbl">Vista</span><button data-mtv="det" class="on">Motor de cerca</button><button data-mtv="arr">Desde arriba</button><button data-mtv="gen">Testera completa</button><button data-mtv="lat">De costado (eje)</button></div>
<div class="row"><span class="lbl">Mostrar</span><button id="mtCaj" class="on">Cajón transparente</button><button id="mtPte">Puente y riel</button></div>
<div id="vmt" style="position:relative;height:520px;border-radius:6px;background:var(--canvas);overflow:hidden;touch-action:none"><div class="msg" id="vmtmsg">Cargando los STEP de Demag y Lentax…</div></div>
<div class="legend"><span><i class="sw" style="background:#b9c2c8"></i>bloque DRS 200 (STEP Demag)</span><span><i class="sw" style="background:#4a7fb5"></i>Lentax F2T3 90 con patas (STEP Lentax)</span><span><i class="sw" style="background:#c9a227"></i>eje motriz (estriado más oscuro)</span><span><i class="sw" style="background:#0a6836"></i>ménsula: respaldo, asiento y cartelas</span><span><i class="sw" style="background:#d85a30"></i>cajón de la testera</span><span><i class="sw" style="background:#9aa3aa"></i>puente y riel (STEP 10.03)</span></div>
</section>
<script>
window.addEventListener('load',()=>{
const $=id=>document.getElementById(id);const box=$('vmt'),msg=$('vmtmsg');const G=%s;
try{const T=THREE;const R=new T.WebGLRenderer({antialias:true,alpha:true});R.setPixelRatio(Math.min(2,devicePixelRatio));box.prepend(R.domElement);
const sc=new T.Scene();const cam=new T.PerspectiveCamera(34,1,0.005,60);const ctl=new T.OrbitControls(cam,R.domElement);ctl.enableDamping=true;
sc.add(new T.HemisphereLight(0xffffff,0x667788,1.0));const dl=new T.DirectionalLight(0xffffff,.75);dl.position.set(5,7,4);sc.add(dl);const dl2=new T.DirectionalLight(0xffffff,.35);dl2.position.set(-4,2,-5);sc.add(dl2);
const M=(c,o={})=>new T.MeshStandardMaterial(Object.assign({color:c,roughness:.55,side:T.DoubleSide},o));
const mCaj=M(0xd85a30,{transparent:true,opacity:.35,depthWrite:false}),mMen=M(0x0a6836),mEje=M(0xc9a227,{metalness:.4,roughness:.35}),mEst=M(0x8a6d12,{metalness:.4,roughness:.4}),mLx=M(0x4a7fb5,{roughness:.5}),mH=M(0xb9c2c8,{metalness:.2}),mW=M(0x6f7780,{metalness:.4});
const m=v=>v/1000;
// caja en coordenadas de testera: x a lo largo del riel, y vertical, z transversal (m)
const caja=(x0,x1,y0,y1,z0,z1,mt,g)=>{const e=new T.Mesh(new T.BoxGeometry(x1-x0,y1-y0,Math.abs(z1-z0)),mt);e.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);g.add(e);return e};
const pte=new T.Group();pte.visible=false;sc.add(pte);
for(const zs of [1,-1]){
 const zc=zs*(.75+m(G.ZC)),yInf=2.3+m(138)-m(G.HW)-m(G.TW),yAs=2.3+m(138);const L2=m(G.L)/2,z0=zc-m(G.BF)/2,z1=zc+m(G.BF)/2;
 caja(-L2,L2,yAs,yAs+m(G.TF),z0,z1,mCaj,sc);
 for(const s of [-1,1]){const zw=zc+s*(m(G.BI)/2+m(G.TW)/2);caja(-L2,L2,yAs-m(G.HW),yAs,zw-m(G.TW)/2,zw+m(G.TW)/2,mCaj,sc)}
 const xa=m(G.XR)-.18;for(const [a,b] of [[-L2,-m(G.XR)-.18],[-xa,xa],[m(G.XR)+.18,L2]])caja(a,b,yInf,yInf+m(G.TW),z0,z1,mCaj,sc);
 for(const xs of [-1,1])caja(xs*L2-(xs>0?m(12.7):0),xs*L2+(xs<0?m(12.7):0),yInf,yAs+m(G.TF),z0,z1,mCaj,sc);
}
// ménsula y eje en la testera z = +750 (motrices); w = axial desde el plano de la rueda hacia afuera del carro, v = vertical desde el eje de la rueda
const W=w=>.75+m(w),V=v=>2.3+m(v);
for(const xs of [-1,1]){const x0=xs*m(G.XR);
 caja(x0-.16,x0+.16,V(G.VP-G.TPL),V(70),W(G.WR),W(G.WA),mMen,sc);
 caja(x0-.16,x0+.16,V(G.VP-G.TPL),V(G.VP),W(G.WS),W(G.WR),mMen,sc);
 const sh=new T.Shape();sh.moveTo(0,0);sh.lineTo(m(180),0);sh.lineTo(0,m(100));sh.lineTo(0,0);
 for(const s of [-1,1]){const g=new T.ExtrudeGeometry(sh,{depth:m(G.TCA),bevelEnabled:false});const e=new T.Mesh(g,mMen);
  e.rotation.y=-Math.PI/2;e.position.set(x0+s*.16+(s<0?m(G.TCA):0),V(G.VP),W(G.WR));sc.add(e)}
 const cyl=(a,b,r,mt)=>{const e=new T.Mesh(new T.CylinderGeometry(r,r,m(b-a),40),mt);e.rotation.x=Math.PI/2;e.position.set(x0,2.3,W((a+b)/2));sc.add(e)};
 cyl(G.x0,G.x1,m(25),mEst);cyl(G.x1,G.x3,m(25),mEje);
}
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
const geo=(mm,k)=>{const vi=new Int16Array(b64(mm.v)),fi=new Uint32Array(b64(mm.f));const p=new Float32Array(vi.length);for(let i=0;i<vi.length;i++)p[i]=vi[i]/k;const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(fi,1));g.computeVertexNormals();return g};
Promise.all(['drs_mesh.json','lentax_mesh.json'].map(f=>fetch(f).then(r=>r.json()))).then(([D,L])=>{
 const gd={dh:geo(D.drv_h,10000),dw:geo(D.drv_w,10000),nh:geo(D.nd_h,10000),nw:geo(D.nd_w,10000)};
 for(const zs of [1,-1])for(const xs of [-1,1])for(const [k,mt] of (zs>0?[['dh',mH],['dw',mW]]:[['nh',mH],['nw',mW]])){const e=new T.Mesh(gd[k],mt);e.position.set(xs*m(G.XR),2.2,zs*.75);if(zs>0)e.rotation.y=Math.PI;sc.add(e)}
 const gl=geo(L,L.k*1000);
 // STEP Lentax (x eje hueco, y horizontal, z vertical; eje hueco en z = -160, cara del cubo en x = 222) -> testera: X = -y, Y = 2,3 + (z + 160), Z = 0,75 + (x2 + 222 - x); el motor apunta hacia afuera del carro
 for(const xs of [-1,1]){const e=new T.Mesh(gl,mLx);e.matrixAutoUpdate=false;e.matrix.set(0,-1,0,xs*m(G.XR), 0,0,1,2.3+.16, -1,0,0,.75+m(G.x2)+.222, 0,0,0,1);sc.add(e)}
 msg.style.display='none';
 if(window.PT)PT.add(T,{B:pte}).catch(()=>{});
}).catch(e=>{msg.textContent='No se pudieron cargar los STEP: '+e.message});
const VW={det:[[2.4,2.8,1.95],[1.25,2.25,1.0]],arr:[[1.25,4.2,1.0],[1.25,2.3,1.0]],gen:[[0,3.4,3.4],[0,2.3,.75]],lat:[[3.2,2.35,1.0],[1.25,2.3,1.0]]};
const go=v=>{const [p,t]=VW[v];cam.position.set(...p);ctl.target.set(...t);ctl.update();document.querySelectorAll('[data-mtv]').forEach(b=>b.classList.toggle('on',b.dataset.mtv==v))};
document.querySelectorAll('[data-mtv]').forEach(b=>b.onclick=()=>go(b.dataset.mtv));
$('mtCaj').onclick=()=>{const on=!$('mtCaj').classList.contains('on');$('mtCaj').classList.toggle('on',on);mCaj.opacity=on?.35:1;mCaj.transparent=on;mCaj.depthWrite=!on;mCaj.needsUpdate=true};
$('mtPte').onclick=()=>{pte.visible=!pte.visible;$('mtPte').classList.toggle('on',pte.visible)};
const rs=()=>{const w=box.clientWidth,h=box.clientHeight;if(!w)return;R.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix()};new ResizeObserver(rs).observe(box);rs();go('det');
const loop=()=>{ctl.update();R.render(sc,cam);requestAnimationFrame(loop)};loop();
}catch(err){msg.textContent='No se pudo iniciar el visor 3D: '+err.message}});
</script>'''


def html():
    import json
    return HTML % json.dumps({k: round(v, 3) for k, v in G.items()})
