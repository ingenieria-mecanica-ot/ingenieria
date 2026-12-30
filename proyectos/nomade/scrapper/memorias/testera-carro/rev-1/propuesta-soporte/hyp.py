def corte(prop,X):
    # corte lateral, escala 0.9 px/mm; z hacia la derecha, y hacia arriba
    f=1.05; z0=X; oy=165; Z=lambda z:z0+(z-790)*f; Y=lambda y:oy-y*f; s=''
    r=lambda z,y,z2,y2,c,e='':f'<rect x="{Z(z):.1f}" y="{Y(y2):.1f}" width="{(z2-z)*f:.1f}" height="{(y2-y)*f:.1f}" fill="{c}" stroke="#1c2b24" stroke-width="1" {e}/>'
    s+=r(812,-82,831,138,'#b9d3c5')+r(831,-82,835.8,138,'#8fbfa6')+r(790,138,840,144.3,'#8fbfa6')+r(790,-88.3,840,-82,'#8fbfa6')
    t=6.35 if prop else 12.7; a=835.8+(6.35 if prop else 4.8)
    if prop: s+=r(835.8,72,a,118,'#f0b48f'); by=[95]; top=118
    else: s+=r(835.8,-77,a,77,'#f0b48f'); by=[55,-55]; top=85
    fl=24 if prop else 0   # deformada exagerada
    pts=[(a,top)]
    import math
    def dz(y): 
        if not prop or y>72: return 0
        u=(72-y)/252; return fl*(3*u*u-2*u**3)
    ys=[top]+[72-i*(252/20) for i in range(21)]+[-222.7]
    L=[(a+dz(max(y,-180)),y) for y in ys]; R=[(q+t,y) for q,y in L]
    P=lambda l:' '.join(f'{Z(q):.1f},{Y(y):.1f}' for q,y in l)
    if prop: s+=f'<polygon points="{P([(a,top),(a,-222.7),(a+t,-222.7),(a+t,top)])}" fill="none" stroke="#7a8a82" stroke-dasharray="5 4"/>'
    s+=f'<polygon points="{P(L+R[::-1])}" fill="#0a6836" stroke="#1c2b24"/>'
    s+=r(a+t+fl,-192.7,1121.4+fl,-180,'#0a6836')+f'<polygon points="{P([(a+t+fl,-192.7),(a+t+fl,-222.7),(944+fl,-222.7),(1121+fl,-207.7),(1121+fl,-192.7)])}" fill="#4a946c" stroke="#1c2b24"/>'
    s+=r(780,-24,1121+fl,24,'#d9a93a')+r(906+fl,-152,1116+fl,110,'#4a72b8','fill-opacity=".45"')+r(900+fl,-180,1121+fl,-152,'#4a72b8','fill-opacity=".45"')
    for y in by: s+=r(a+t,y-13,a+t+13,y+13,'#444c55')+r(812,y-8,a+t,y+8,'#6d7680')
    s+=f'<line x1="{Z(1020)}" y1="{Y(-3)}" x2="{Z(1090)}" y2="{Y(-3)}" stroke="#b3261e" stroke-width="4" marker-end="url(#f)" marker-start="url(#f)"/>'
    s+=f'<text x="{Z(1055)}" y="{Y(42)}" text-anchor="middle" fill="#b3261e" font-weight="700">el eje se corre 0.5 mm</text>'
    s+=f'<text x="{Z(1010)}" y="{Y(-115)}" text-anchor="middle" fill="#1d3768">KL2 apretado al eje</text>'
    return s
F=[('HOY','No verifica','Cara de 12.7, tomada con 4 bulones.<br>Es muy rígida: el eje no puede correrse<br>y la chapa trabaja a <b>377 MPa</b> con solo 0.3 mm<br>(el límite es 211.5).'),
   ('PROPUESTA','Verifica','Cara de 6.35, tomada solo arriba con 2 bulones.<br>Se flexiona y acompaña al eje:<br><b>157 MPa</b> con 0.5 mm y la rueda patinando<br>(uso 0.74; 0.78 a fatiga).')]
h='''<html><body style="margin:0;background:#fff;font:20px 'IBM Plex Sans',Arial;color:#1c2b24;width:1500px"><svg width="0" height="0"><defs><marker id="f" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#b3261e"/></marker></defs></svg><div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px">'''
for i,(a,v,tx) in enumerate(F):
    c='#0a6836' if i else '#b3261e'
    h+=f'''<div style="border:2px solid {c};border-radius:8px;overflow:hidden"><div style="background:{c};color:#fff;font-weight:700;font-size:26px;padding:8px 16px">{a} · {v}</div>
<img src="s3{'hp'[i]}d.png" style="width:100%;display:block"><svg width="100%" height="410" viewBox="0 0 720 410" style="font:16px Arial">{corte(i,130)}</svg><div style="padding:4px 16px 0;font-size:15px;color:#55645c">{"Corte de costado. Flexión dibujada unas 50 veces mayor; en punteado, la chapa sin flexionar." if i else "Corte de costado."}</div><div style="padding:8px 16px 14px;line-height:1.4">{tx}</div></div>'''
open('hyp.html','w').write(h+'</div></body></html>')
