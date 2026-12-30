import sys;R='/home/user/ingenieria/proyectos/nomade/scrapper/memorias/testera-carro/rev-1';sys.path.insert(0,R)
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import calculo as c
t=c.t;nt=c.nt
if __name__=='__main__':
    for k in 'X0 S_D S_B S_X S_T S_N S_W YP PX PZ ZK ZG ZGE Z1 Z_RE Z0 YS YI T_LAT T_AL'.split(): print(k,getattr(t,k,None),end='; ')
    print()
    for k in 'ZP ys xm bh tn hn bx bz ZR DB DW TH_ D0 DH TP TN PF P0'.split(): print(k,getattr(c,k),end='; ')
    print(); print(nt.W,nt.XG,nt.RS,nt.RA,nt.MR,nt.ZB,max(z['H']/z['nu'] for z in c.q_),max(z['H'] for z in c.n.F),c.n.gH['H'])
    print({k:round(v,2) for k,v in c.O.items() if k[0] in 'FMEHR'}); print(c.n.L)
