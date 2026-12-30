import sys; sys.path.insert(0,'.')
import calculo as c
d={}
for z in c.n.C12:
    k=(bool(z['mot']),z['nu'],z['m'] if z['mot'] else '-'); s=z['H']/z['nu']
    if k not in d or s>d[k]['H']/d[k]['nu']: d[k]=z
for k,z in sorted(d.items(),key=str): print(k,'H serv',round(z['H']/z['nu'],2),'N serv',round(z['N']/z['nu'],1),z['p'],z['lc'])
