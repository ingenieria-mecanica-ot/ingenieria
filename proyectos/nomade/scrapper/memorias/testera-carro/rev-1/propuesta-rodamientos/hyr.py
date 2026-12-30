LI,LE=669.,831.
def dib(prop):
    k=3.; Z=lambda z:(z-632)*k+20; Y=lambda r:370-r*k; o=''
    def R(a,b,r1,r2,c,st='#1c2b24',ex=''): 
        nonlocal o; a,b=min(a,b),max(a,b); o+=f'<rect x="{Z(a):.1f}" y="{Y(r2):.1f}" width="{(b-a)*k:.1f}" height="{(r2-r1)*k:.1f}" fill="{c}" stroke="{st}" stroke-width="1" {ex}/>'
    G='#b9d3c5'; A='#8fbfa6'; T='#f0b48f'; E='#d9a93a'; B='#5b7fc4'
    R(LI,LI+19.05,80,116,G); R(LE-19.05,LE,80,116,G)
    aj=1. if prop else 0.
    for s,p in ((-1,LI),(1,LE+aj)):
        q=lambda x:p+s*x; mot=s>0
        dep=27.6 if (s<0 or not prop) else 26.6; tip=5.4 if s<0 else (6.4 if prop else 9.4)
        R(q(0),q(12),80,111,A); R(q(-39.6),q(0),70,80,A); R(q(0),q(12),70,80,A); R(q(-dep-2),q(-dep),64,70,A); R(q(-39.6),q(-dep-2),55,70,A)
        R(q(12),q(24),46 if mot else 0,111,T); R(q(tip),q(12),64,70,T)
    if prop: R(LE-.35,LE+1.35,80.5,111,'#d85a30','#d85a30')
    R(645,945,0,30,E);R(645,LE+7.4,0,40,E); R(LI+33,LE-61,40,45,E); R(LI+60,LE-60,45,100,'#d5dad6'); R(LE-60,LE-25.6,40,45,E)
    for a in (LI-5.4,LE-25.6):
        R(a,a+33,60,70,B); R(a,a+33,40,50,B)
        for d in (9,24): o+=f'<circle cx="{Z(a+d):.1f}" cy="{Y(55)}" r="{6.3*k}" fill="#dfe7f5" stroke="#1c2b24"/>'
    R(LI-8.05,LI-5.4,38.3,46,'#444c55'); R(LE+7.4,LE+74,30,45,'#aab2ae'); R(LE+75,945,30,88,B,'#1c2b24','fill-opacity=".45"')
    t=lambda x,y,s,c='#1c2b24',w=400,a='middle',f=17: f'<text x="{x}" y="{y}" text-anchor="{a}" fill="{c}" font-weight="{w}" font-size="{f}">{s}</text>'
    o+=t(Z((LI+LE)/2),Y(72),'rueda')+t(Z((LI+LE)/2),Y(12),'eje')+t(Z(925),Y(60),'KL2')+t(Z(LI+11),Y(20),'')
    o+=t(Z(LI+12),Y(120),'lado de la punta')+t(Z(LE-6),Y(120),'lado del motor')
    red='#b3261e'; gr='#0a6836'
    def fl(x1,y1,x2,y2,c): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="2.5" marker-end="url(#{"r" if c==red else "g"})"/>'
    if not prop:
        for z in (LE+8.4,LE-26.6): R(z-1,z+1,64,70,red,red)
        o+=t(Z(LE+30),Y(108),'2 mm sueltos a',red,700,'start')+t(Z(LE+30),Y(101),'cada lado del aro',red,700,'start')+fl(Z(LE+36),Y(98),Z(LE+10),Y(69),red)
        o+=f'<line x1="{Z(760)}" y1="{Y(26)}" x2="{Z(800)}" y2="{Y(26)}" stroke="{red}" stroke-width="5" marker-end="url(#r)" marker-start="url(#r)"/>'+t(Z(780),Y(30),'se corre 0.4 mm',red,700)
    else:
        o+=t(Z(LE+30),Y(108),'láminas de ajuste',gr,700,'start')+fl(Z(LE+30),Y(105),Z(LE+2),Y(100),gr)
        o+=t(Z(LE+30),Y(88),'aro sujeto por',gr,700,'start')+t(Z(LE+30),Y(81),'los dos lados',gr,700,'start')+fl(Z(LE+30),Y(78),Z(LE+8),Y(66),gr)
        o+=f'<line x1="{Z(774)}" y1="{Y(26)}" x2="{Z(786)}" y2="{Y(26)}" stroke="{gr}" stroke-width="4" marker-end="url(#g)" marker-start="url(#g)"/>'+t(Z(780),Y(30),'se corre 0.14 mm',gr,700)
    return o
m=lambda i,c:f'<marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
h='<html><body style="margin:0;background:#fff;width:1760px;font:18px \'IBM Plex Sans\',Arial;color:#1c2b24"><svg width="0" height="0"><defs>'+m('r','#b3261e')+m('g','#0a6836')+'</defs></svg><div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px">'
for i,(a,x) in enumerate((('HOY','El rodamiento del lado del motor flota: todo el empuje de costado va al de la punta.<br>Hasta que ese toma su juego, el eje empuja al KL2 y al soporte.'),('PROPUESTA','Los dos rodamientos sujetan el eje a lo largo y se reparten el empuje.<br>El soporte, el eje y la rueda no cambian.'))):
    c='#0a6836' if i else '#b3261e'
    h+=f'<div style="border:2px solid {c};border-radius:8px;overflow:hidden"><div style="background:{c};color:#fff;font-weight:700;font-size:24px;padding:8px 16px">{a}</div><svg width="100%" viewBox="0 -28 960 413" style="font-family:Arial">{dib(i)}</svg><div style="padding:4px 16px 14px;line-height:1.45">{x}<br><span style="font-size:14px;color:#55645c">Medio corte por el eje, esquemático. Las láminas y las luces están dibujadas más grandes.</span></div></div>'
open('hyr.html','w').write(h+'</div></body></html>')
