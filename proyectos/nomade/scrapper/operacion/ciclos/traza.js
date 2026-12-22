// Traza (x, z, fase) del vaciado con los requisitos R-06 a R-09. Uso: node traza.js page.html <t recuperadas> salida.json
const { chromium } = require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const pg=await b.newPage();
await pg.goto('file://'+process.cwd()+'/page.html',{waitUntil:'load',timeout:120000});await pg.waitForTimeout(3000);
const r=await pg.evaluate((STOP)=>{const RC=RCalc,p=RC.defaults();p.geom=RC.geom(RC.geoFromParams(p));p.empty=true;p.prog=false;p.travelRatio=83;p.refill=true;p.ux=.3333333;p.uz=.3333333;
const s=new RC.Sim(p);s.reset(false);const ev=[];let ph='',mI=0,dX=0,dZ=0,px=s.x,pz=s.z,mmax=0;
while(s.recovered/1000<STOP&&s.time<200*3600){s.step(.5);dX+=Math.abs(s.x-px);dZ+=Math.abs(s.z-pz);px=s.x;pz=s.z;
 const inv=s.inventory();mmax=Math.max(mmax,inv.redMass);
 const q=s.plan?s.plan.phase:'';if(q!==ph){ev.push([+s.time.toFixed(1),q,+s.x.toFixed(3),+s.z.toFixed(3),s.plan.dir,s.plan.lane,s.plan.slices,+(s.recovered/1000).toFixed(2),Math.round(inv.redMass),Math.round(mmax),s.cycles.length]);ph=q;mmax=0;}
 if(s.plan&&s.plan.finished)break;}
return {t_h:s.time/3600,rec:s.recovered/1000,dX,dZ,pl:s.plan.plunges,lanes:s.plan.lanes,ev};},+process.argv[2]);
fs.writeFileSync(process.argv[3],JSON.stringify(r));console.log(r.t_h,r.rec,r.dX,r.dZ,r.ev.length);await b.close();})();
