"""Planificador con mordida completa (pedido del 22 dic: mantener la penetración para sostener el caudal).
Un carril no se toma hasta tener 2,5 t por delante (1,5 t si su arena está trabando el puente); si le faltan toneladas, la pasada sigue hasta 4 t o 2 m.
Uso: penetracion.py page.html page_mordida.html   (page.html: simulador con R-06 a R-08)"""
import sys
s=open(sys.argv[1]).read()
def one(a,c):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,c)
one("if(pl.flag.has(i)||this.laneSand(i,-30,pl.zr+pl.D)>pl.Vmin)return i;}return -1;}","if(this.llena(i,pl.zr))return i;}return -1;}\n masa(i,z){return this.laneSand(i,-30,z)*this.p.rho/1000;}\n llena(i,zr){const pl=this.plan;return this.masa(i,zr+pl.D)>=(pl.flag.has(i)?1.5:2.5);}")
one("if(pl.flag.size)return true;for(let i=0;i<pl.lanes.length;i++)if(this.laneSand(i,-30,zr+pl.D)>pl.Vmin)return true;return false;}","for(let i=0;i<pl.lanes.length;i++)if(this.llena(i,zr))return true;return false;}")
one("if(pl.prio!=null&&this.laneSand(pl.prio,-30,pl.zr+pl.D)>pl.Vmin)i=pl.prio;","if(pl.prio!=null&&this.llena(pl.prio,pl.zr))i=pl.prio;")
one("pl.target=Math.min(this.zMax,pl.zr+pl.D);pl.plunges++;","pl.target=Math.min(this.zMax,pl.zr+pl.D);while(this.masa(pl.lane,pl.target)<4&&pl.target<Math.min(this.zMax,pl.zr+2*pl.D))pl.target+=.1;pl.plunges++;")
one("if(Math.abs(this.vZ)>1e-3){cmd.vz=0;return cmd;}pl.done.add(pl.lane);","if(Math.abs(this.vZ)>1e-3){cmd.vz=0;return cmd;}pl._end=blocked?'B':this.z>=pl.target-1e-3?'T':'V';pl.done.add(pl.lane);")
open(sys.argv[2],'w').write(s)
