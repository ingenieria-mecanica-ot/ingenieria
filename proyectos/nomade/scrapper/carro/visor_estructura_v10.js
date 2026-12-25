(()=>{const E5=__DATA__;
const $=id=>document.getElementById(id);const box=$('e5'),info=$('e5i'),msg=$('e5msg');
try{
const R=new THREE.WebGLRenderer({antialias:true,alpha:true});R.setPixelRatio(Math.min(2,devicePixelRatio));box.prepend(R.domElement);
const sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(36,1,.02,100),ctl=new THREE.OrbitControls(cam,R.domElement);ctl.enableDamping=true;
sc.add(new THREE.HemisphereLight(0xffffff,0x667788,1.0));const dl=new THREE.DirectionalLight(0xffffff,.8);dl.position.set(4,8,5);sc.add(dl);
const v3=a=>new THREE.Vector3(a[0]/1000,a[1]/1000,a[2]/1000);
const SC={'160':0xb0372b,'80':0x2f6f9f,'50':0x4f9a4a},SN={'160':'tubo 160×160×4,8','80':'tubo 80×80×4,75','50':'tubo 50×50×3,2'};
const MC={A:0x2f6f9f,B:0x0a6836,C:0x80c342,E:0xc98a2b,D:0x7a5aa6,F:0xd85a30};
const codes=[...new Set([...E5.V.T.P,...E5.V.P.P].map(p=>p.c))].sort();const TC=c=>new THREE.Color().setHSL((codes.indexOf(c)*0.137)%1,.55,.5);
const grp=new THREE.Group();sc.add(grp);let mode='s',vr='T',lbOn=false,labs=[];const pick=[];
const lnm=new THREE.LineDashedMaterial({color:0x999999,dashSize:.05,gapSize:.03});
const cyl=(a,b,r,col)=>{const L=a.distanceTo(b),m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,L,16),new THREE.MeshStandardMaterial({color:col,roughness:.4,metalness:.3}));m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());return m};
const build=()=>{grp.clear();pick.length=0;labs.forEach(l=>l.d.remove());labs=[];const D=E5.V[vr];
 for(const r of D.R){const g=new THREE.BufferGeometry().setFromPoints([v3(r[0]),v3(r[1])]);const l=new THREE.Line(g,lnm);l.computeLineDistances();grp.add(l)}
 for(const [p,t] of [[[0,2759,1676],'Redler 45 kN'],[[0,1850,-1500],'Contrapeso 35 kN']]){const s=new THREE.Mesh(new THREE.SphereGeometry(.06,16,12),new THREE.MeshStandardMaterial({color:0xb0372b}));s.position.copy(v3(p));s.userData={t};grp.add(s);pick.push(s)}
 for(const p of D.P){const A=v3(p.a),B=v3(p.b),L=A.distanceTo(B),w=+p.s/1000;
  const col=mode=='s'?SC[p.s]:mode=='m'?MC[p.m]:TC(p.c);
  const me=new THREE.Mesh(new THREE.BoxGeometry(w,w,L),new THREE.MeshStandardMaterial({color:col,roughness:.6}));me.position.copy(A).add(B).multiplyScalar(.5);me.lookAt(B);
  me.userData={t:`${p.c} · ${p.cad} · ${SN[p.s]} · L ${p.L.toLocaleString('es-AR')} mm · ${p.cut} · ${E5.MOD[p.m][1]} · RISA ${p.r}`};grp.add(me);pick.push(me);
  if(lbOn){const d=document.createElement('div');d.className='lb s';d.textContent=p.c;box.appendChild(d);labs.push({d,p:me.position.clone()})}}
 for(const v of D.V){const A=v3(v.a),B=v3(v.b);let m;
  if(v.shp=='D38.1'){const C=A.clone().lerp(B,.55);m=new THREE.Group();m.add(cyl(A,C,.032,0xd9a400),cyl(C,B,.019,0xb9c2c8))}
  else{m=new THREE.Group();const M=A.clone().lerp(B,.5),u=B.clone().sub(A).normalize().multiplyScalar(.1);m.add(cyl(A,B,.009,0xb9c2c8),cyl(M.clone().sub(u),M.clone().add(u),.02,0x2e7d32))}
  m.traverse(o=>{o.userData={t:`${v.lab} · ${v.shp=='D38.1'?'cilindro Moro 70008 (en RISA: vástago Ø38,1, articulado)':'tensor G-6313 (en RISA: barra Ø16,6, articulada)'}`};pick.push(o)});grp.add(m);
  if(lbOn){const d=document.createElement('div');d.className='lb q';d.textContent=v.lab;box.appendChild(d);labs.push({d,p:A.clone().lerp(B,.5)})}}
 legend()};
const legend=()=>{const lg=$('e5lg');const sw=(c,t)=>`<span><i class="sw" style="background:#${new THREE.Color(c).getHexString()}"></i>${t}</span>`;
 lg.innerHTML=(mode=='s'?Object.keys(SC).map(k=>sw(SC[k],SN[k])).join(''):mode=='m'?Object.entries(E5.MOD).map(([k,v])=>sw(MC[k],k+' · '+v[1])).join(''):'cada color es un tipo de pieza; activá «Rótulos» para ver la marca ')
 +(vr=='T'?sw(0x2e7d32,'4 tensores G-6313 (M104, M105, M131, M132)'):sw(0xd9a400,'2 cilindros Moro 70008 (M131, M132)'))+sw(0x999999,'rígidos de RISA (redler, bloques de rueda)')};
const VW={gen:[[4.2,4.6,4.4],[0,2.6,-.35]],fre:[[0,2.6,8.5],[0,2.6,-.35]],lat:[[8.5,2.6,-.35],[0,2.6,-.35]],pla:[[0,10,-.34],[0,2.6,-.35]]};
const go=v=>{const [p,t]=VW[v];cam.position.set(...p);ctl.target.set(...t);ctl.update();document.querySelectorAll('[data-e5v]').forEach(b=>b.classList.toggle('on',b.dataset.e5v==v))};
document.querySelectorAll('[data-e5v]').forEach(b=>b.onclick=()=>go(b.dataset.e5v));
document.querySelectorAll('[data-e5c]').forEach(b=>b.onclick=()=>{mode=b.dataset.e5c;document.querySelectorAll('[data-e5c]').forEach(x=>x.classList.toggle('on',x==b));build()});
document.querySelectorAll('[data-e5var]').forEach(b=>b.onclick=()=>{vr=b.dataset.e5var;document.querySelectorAll('[data-e5var]').forEach(x=>x.classList.toggle('on',x==b));build()});
$('e5lb').onclick=()=>{lbOn=!lbOn;$('e5lb').classList.toggle('on',lbOn);build()};
const ray=new THREE.Raycaster(),mv=new THREE.Vector2();
R.domElement.addEventListener('pointermove',e=>{const r=R.domElement.getBoundingClientRect();mv.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(mv,cam);const h=ray.intersectObjects(pick,false)[0];if(h&&h.object.userData.t)info.textContent=h.object.userData.t});
const rs=()=>{const w=box.clientWidth,h=box.clientHeight;if(!w)return;R.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix()};new ResizeObserver(rs).observe(box);rs();
build();go('gen');msg.style.display='none';
const tmp=new THREE.Vector3();
const loop=()=>{ctl.update();R.render(sc,cam);const w=box.clientWidth,h=box.clientHeight;for(const L of labs){tmp.copy(L.p).project(cam);const ok=tmp.z<1&&Math.abs(tmp.x)<1.05&&Math.abs(tmp.y)<1.05;L.d.style.display=ok?'':'none';if(ok){L.d.style.left=((tmp.x+1)/2*w+6)+'px';L.d.style.top=((1-tmp.y)/2*h-8)+'px'}}requestAnimationFrame(loop)};loop();
}catch(err){msg.textContent='No se pudo iniciar el visor 3D: '+err.message}})();
