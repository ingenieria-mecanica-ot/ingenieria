// Traza (x, z, fase) y altura de la pila cada 10 s (solo celdas que cambian; celda*11 + altura). Uso, en la carpeta de la página: node traza.js <t recuperadas> salida.json page_mordida.html
const { chromium } = require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const pg=await b.newPage();
await pg.goto('file://'+process.cwd()+'/'+(process.argv[4]||'page.html'),{waitUntil:'load',timeout:120000});await pg.waitForTimeout(3000);
const r=await pg.evaluate((STOP)=>{const RC=RCalc,p=RC.defaults();p.geom=RC.geom(RC.geoFromParams(p));p.empty=true;p.prog=false;p.travelRatio=83;p.refill=true;p.ux=.3333333;p.uz=.3333333;
const s=new RC.Sim(p);s.reset(false);const ev=[],pil=[],G=new Uint8Array(9216);let tp=0;let ph='',mI=0,dX=0,dZ=0,px=s.x,pz=s.z,mmax=0;
while(s.recovered/1000<STOP&&s.time<200*3600){s.step(.5);dX+=Math.abs(s.x-px);dZ+=Math.abs(s.z-pz);px=s.x;pz=s.z;
 if(s.cycles.length===0&&s.time>=tp){tp=s.time+10;const P=s.pile,d=[];for(let k=0;k<96;k++)for(let m=0;m<96;m++){const X=-12+(m+.5)*.25,Z=2+(k+.5)*.25,i=Math.round((X-P.xmin)/P.dx),j=Math.round((Z-P.zmin)/P.dz),h=i<0||j<0||i>P.nx||j>P.nz?0:P.h[i*(P.nz+1)+j],v=h<.05?0:Math.min(10,1+Math.floor(h)),c=k*96+m;if(v!==G[c]){G[c]=v;d.push(c*11+v);}}if(d.length)pil.push([+s.time.toFixed(1),d]);}
 const inv=s.inventory();mmax=Math.max(mmax,inv.redMass);
 const q=s.plan?s.plan.phase:'';if(q!==ph){ev.push([+s.time.toFixed(1),q,+s.x.toFixed(3),+s.z.toFixed(3),s.plan.dir,s.plan.lane,s.plan.slices,+(s.recovered/1000).toFixed(2),Math.round(inv.redMass),Math.round(mmax),s.cycles.length,s.plan._end||'']);ph=q;mmax=0;}
 if(s.plan&&s.plan.finished)break;}
return {t_h:s.time/3600,rec:s.recovered/1000,dX,dZ,pl:s.plan.plunges,lanes:s.plan.lanes,ev,pil};},+process.argv[2]);
fs.writeFileSync(process.argv[3],JSON.stringify(r));console.log(r.t_h,r.rec,r.dX,r.dZ,r.ev.length);await b.close();})();
