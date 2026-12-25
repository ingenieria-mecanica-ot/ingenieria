const { chromium } = require('playwright');
const fs=require('fs');
const TR=+process.argv[8]||0, CR=+process.argv[9]||0, STOP=+process.argv[10]||1e9; const SRC=process.argv[2], AX=+process.argv[3], AZ=+process.argv[4], UX=+process.argv[5], UZ=+process.argv[6], HMAX=+process.argv[7]||10;
(async()=>{
  let html=fs.readFileSync(SRC,'utf8');
  const n1=html.split('acceleration(this.vX,vXcmd,.08)').length-1, n2=html.split('acceleration(this.vZ,vZcmd,.04)').length-1;
  html=html.replace('acceleration(this.vX,vXcmd,.08)',`acceleration(this.vX,vXcmd,${AX})`).replace('acceleration(this.vZ,vZcmd,.04)',`acceleration(this.vZ,vZcmd,${AZ})`);
  // La ley de frenado del simulador supone 0,08 y 0,04 m/s2. Con otra rampa hay que cambiarla también: si no, el equipo frena tarde y oscila en cada paso.
  for(const [v,A] of [['.08',AX],['.04',AZ]]){const q=`Math.sqrt(2*${v}*Math.abs(r))`;if(html.split(q).length!==2)throw Error('ley de frenado '+v);html=html.replace(q,`Math.sqrt(2*${(.8*A).toFixed(4)}*Math.abs(r))`);}
  if(process.env.VZ) html=html.replace("const CHASSIS_VMAX=40/60","const CHASSIS_VMAX="+process.env.VZ); fs.writeFileSync("page.html",html);
  const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(String(e).slice(0,200)));
  await pg.goto('file://'+process.cwd()+'/page.html',{waitUntil:'load',timeout:120000});
  await pg.waitForTimeout(3000);
  const r=await pg.evaluate(({UX,UZ,HMAX,TR,CR,STOP})=>{
    if(typeof RCalc==='undefined') return {err:'no RCalc'};
    const RC=RCalc; const p=RC.defaults(); p.geom=RC.geom(RC.geoFromParams(p));
    p.empty=true; p.prog=false; if(TR) p.travelRatio=TR; if(CR) p.chassisRatio=CR; p.refill=true; p.ux=UX; p.uz=UZ;
    const s=new RC.Sim(p); s.reset(false);
    let tX=0,tZ=0,tZdig=0,tBoth=0,tIdle=0,dt=0.5,nX=0,nZ=0,prevX=0,prevZ=0,distX=0,distZ=0,vzmax=0,vxmax=0;
    const T=HMAX*3600;
    while(s.time<T){ s.step(dt); const vx=Math.abs(s.vX),vz=Math.abs(s.vZ);
      const mx=vx>1e-4,mz=vz>1e-4; if(mx)tX+=dt; if(mz)tZ+=dt; if(mz&&s.vZ>0)tZdig+=dt; if(mx&&mz)tBoth+=dt; if(!mx&&!mz)tIdle+=dt;
      if(mx&&!prevX)nX++; if(mz&&!prevZ)nZ++; prevX=mx;prevZ=mz; distX+=vx*dt; distZ+=vz*dt; vzmax=Math.max(vzmax,vz); vxmax=Math.max(vxmax,vx);
      if(s.plan&&s.plan.finished)break; if(s.recovered/1000>=STOP)break; }
    const pi=s.planInfo?s.planInfo():{};
    return {time_h:s.time/3600,rec_t:s.recovered/1000,loader:s.loader,tX_h:tX/3600,tZ_h:tZ/3600,tZdig_h:tZdig/3600,tBoth_h:tBoth/3600,tIdle_h:tIdle/3600,startsX:nX,startsZ:nZ,distX_m:distX,distZ_m:distZ,vxmax,vzmax,plunges:s.plan&&s.plan.plunges,times:s.plan&&s.plan.times,finished:s.plan&&s.plan.finished,note:s.plan&&s.plan.note,lanes:s.plan&&s.plan.lanes.length,D:s.plan&&s.plan.D,rho:p.rho};
  },{UX,UZ,HMAX,TR,CR,STOP});
  console.log(JSON.stringify({n1,n2,r,errs:errs.slice(0,3)}));
  await b.close();
})();
