"""Planificador de penetración completa. Uso: parche.py page.html salida.html <t por pasada pedidas> <fraccion>.
Cada pasada avanza hasta que el frente del puente o el carro tocan arena. Antes de elegir un carril se calcula hasta dónde puede llegar y cuánta arena toma:
si es menos que lo pedido, el carril se posterga; si ninguno llega, se elige el que más toma (nunca una punta si hay otra opción)."""
import sys
s=open(sys.argv[1]).read(); M=sys.argv[3]; F=sys.argv[4]
def one(a,c):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,c)
one("if(pl.flag.has(i)||this.laneSand(i,-30,pl.zr+pl.D)>pl.Vmin)return i;}return -1;}","""if(this.toma(i,pl.zr+pl.D)>=pl.M)return i;}return -1;}
 toma(i,zc){const pl=this.plan,x=this.x;this.x=pl.lanes[i];const z1=Math.min(this.zMax,zc);let z=Math.max(0,Math.min(z1,this.laneFront(i)-(this.g.tailZ+TAKE)-.1));if(!isFinite(z))z=z1;while(z<z1&&this.frontCheck(z+.03,false).ok)z+=.1;this.x=x;return this.laneSand(i,-30,Math.min(z,z1))*this.p.rho/1000;}
 mejor(){let b=0;for(let i=0;i<this.plan.lanes.length;i++)b=Math.max(b,this.toma(i,this.zMax));return b;}""")
one("if(pl.flag.size)return true;for(let i=0;i<pl.lanes.length;i++)if(this.laneSand(i,-30,zr+pl.D)>pl.Vmin)return true;return false;}","for(let i=0;i<pl.lanes.length;i++)if(this.toma(i,zr+pl.D)>=pl.M)return true;return false;}")
one("if(pl.prio!=null&&this.laneSand(pl.prio,-30,pl.zr+pl.D)>pl.Vmin)i=pl.prio;pl.prio=null;","pl.prio=null;")
one("finished:false,reach0:this.reachableV(),Vmin:.04};","finished:false,reach0:this.reachableV(),Vmin:.04,M:%s};"%M)
one("pl.sliceM=this.recovered;let zr=adv;","pl.sliceM=this.recovered;let zr=adv;const mj=this.mejor();if(mj<.3){this.planFinish('Vaciado completo: sin mordida útil al alcance.');return cmd;}pl.M=Math.min(%s,%s*mj);"%(M,F))
one("if(Math.abs(this.vZ)>1e-3){cmd.vz=0;return cmd;}pl.done.add(pl.lane);","if(Math.abs(this.vZ)>1e-3){cmd.vz=0;return cmd;}pl._end=blocked?zb.part:this.z>=pl.target-1e-3?'T':'V';pl.done.add(pl.lane);")
open(sys.argv[2],'w').write(s)
