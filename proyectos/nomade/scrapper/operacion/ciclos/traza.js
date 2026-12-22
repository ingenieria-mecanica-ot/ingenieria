// Traza (x, z, fase) y altura de la pila cada 8 pasadas. Uso, en la carpeta de la página: node traza.js <t recuperadas> salida.json page_mordida.html
const { chromium } = require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const pg=await b.newPage();
await pg.goto('file://'+process.cwd()+'/'+(process.argv[4]||'page.html'),{waitUntil:'load',timeout:120000});await pg.waitForTimeout(3000);
const r=await pg.evaluate((STOP)=>{const RC=RCalc,p=RC.defaults();p.geom=RC.geom(RC.geoFromParams(p));p.empty=true;p.prog=false;p.travelRatio=83;p.refill=true;p.ux=.3333333;p.uz=.3333333;
const s=new RC.Sim(p);s.reset(false);const ev=[],pil=[];let np=0;let ph='',mI=0,dX=0,dZ=0,px=s.x,pz=s.z,mmax=0;
while(s.recovered/1000<STOP&&s.time<200*3600){s.step(.5);dX+=Math.abs(s.x-px);dZ+=Math.abs(s.z-pz);px=s.x;pz=s.z;
 const inv=s.inventory();mmax=Math.max(mmax,inv.redMass);
 const q=s.plan?s.plan.phase:'';if(q!==ph){if(s.cycles.length===0&&((q==='plunge'&&(np++%8===0))||q==='return')){const P=s.pile;let o='';for(let k=0;k<48;k++)for(let m=0;m<48;m++){const X=-12+(m+.5)*.5,Z=2+(k+.5)*.5,i=Math.round((X-P.xmin)/P.dx),j=Math.round((Z-P.zmin)/P.dz);const h=i<0||j<0||i>P.nx||j>P.nz?0:P.h[i*(P.nz+1)+j];o+=h<.05?'.':Math.min(9,Math.floor(h));}pil.push([ev.length,o]);}ev.push([+s.time.toFixed(1),q,+s.x.toFixed(3),+s.z.toFixed(3),s.plan.dir,s.plan.lane,s.plan.slices,+(s.recovered/1000).toFixed(2),Math.round(inv.redMass),Math.round(mmax),s.cycles.length,s.plan._end||'']);ph=q;mmax=0;}
 if(s.plan&&s.plan.finished)break;}
return {t_h:s.time/3600,rec:s.recovered/1000,dX,dZ,pl:s.plan.plunges,lanes:s.plan.lanes,ev,pil};},+process.argv[2]);
fs.writeFileSync(process.argv[3],JSON.stringify(r));console.log(r.t_h,r.rec,r.dX,r.dZ,r.ev.length);await b.close();})();
