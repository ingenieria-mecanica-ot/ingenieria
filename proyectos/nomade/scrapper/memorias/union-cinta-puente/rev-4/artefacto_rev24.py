"""Genera la sección "Rev. 24" del artefacto Unión cinta–puente desde checks_v2.json (calc.py). Salida: rev24.html"""
import json
from pathlib import Path
HERE = Path(__file__).parent
D = json.load(open(HERE / 'checks_v2.json', encoding='utf-8'))
C = {c['id']: c for c in D['checks']}
f2 = lambda x: '—' if x is None else f'{x:.2f}'.replace('.', ',')
def pill(u):
    cls = 'p-ok' if u <= 0.9 else ('p-warn' if u <= 1.0 else 'p-bad')
    return f'<span class="pill {cls}">{f2(u)}</span>'
def row(c, label=None):
    return (f"<tr><td>{c['id']}</td><td>{label or c['titulo']}</td><td>{c['ref']}</td><td class='n'>{pill(c['U'])}</td>"
            f"<td class='n'>{f2(c['Uc'])}</td><td class='n'>{f2(c['FS'])}</td></tr>")
HEAD = "<tr><th>ID</th><th>Verificación</th><th>Norma</th><th>Uso ISO (×ν)</th><th>Uso CIRSOC (φ)</th><th>FS limpio</th></tr>"

def U(k): return C[k]['U']
def cell(u, nota=''): return f"<td class='n'>{pill(u)}{nota}</td>"
# columnas: HOY ½″ (A), 2 chapas 6,35 soldadas (B), 1 L del tubo, 2 L anidadas. Asiento de las L = pata horizontal de 6,35:
# 1 L = mismos valores que B (S9, S9c); 2 L = la mitad (dos chapas iguales que se reparten el momento y la torsión: cota lineal).
def filas(sx):
    h = lambda k: U(k)/2
    return [('Asiento + pata (L): flexión vertical del voladizo', U('S9'+sx+'A'), U('S9'+sx+'B'), U('S9'+sx+'B'), h('S9'+sx+'B')),
            ('L: torsión de cada voladizo (M_y + peso excéntrico)', U('S9c'+sx+'A'), U('S9c'+sx+'B'), U('S9c'+sx+'B'), h('S9c'+sx+'B')),
            ('L: momento longitudinal del poste (M_z)', U('S9d'+sx+'A'), U('S9d'+sx+'B'), U('S9d'+sx+'B'), h('S9d'+sx+'B')),
            ('Asiento: faja transversal sobre el poste', U('S9e'+sx+'A'), U('S9e'+sx+'B'), U('S9e'+sx+'B'), h('S9e'+sx+'B')),
            ('Pata horizontal: flexión local en el voladizo', U('S9f'+sx+'A'), U('S9f'+sx+'B'), U('S9f'+sx+'B'), h('S9f'+sx+'B')),
            ('Voladizo: interacción σ–τ (von Mises, cota)', U('S9g'+sx+'A'), U('S9g'+sx+'B'), U('S9g'+sx+'B'), h('S9g'+sx+'B')),
            ('Filete asiento–poste (A: 4 lados; L: 3 lados)', U('S10'+sx), U('S10'+sx+'L'), U('S10'+sx+'L'), U('S10'+sx+'L')),
            ('Chapa / pata vertical: flexión', U('S11'+sx+'A'), U('S11'+sx+'B'), U('S11'+sx+'L1'), U('S11'+sx+'L2')),
            ('Fatiga: chapa / pata vertical en la raíz', U('F6'+sx+'A'), U('F6'+sx+'B'), U('F6'+sx+'L1'), U('F6'+sx+'L2')),
            ('Filetes chapa–asiento (estática)', U('S12'+sx+'A'), U('S12'+sx+'B'), None, None),
            ('Fatiga: filete y asiento al pie de la chapa', max(U('F5'+sx+'A'), U('F10'+sx+'A')), max(U('F5'+sx+'B'), U('F10'+sx+'B')), None, None)]
def tabla(sx, tit):
    out = [f"<tr><th>{tit}</th><th>HOY ½″ (2 chapas)</th><th>2 chapas 6,35</th><th>1 L del tubo</th><th>2 L anidadas</th></tr>"]
    for lab, *us in filas(sx):
        out.append('<tr><td>' + lab + '</td>' + ''.join(cell(u) if u is not None else "<td class='n'>no hay</td>" for u in us) + '</tr>')
    return '<div class="tbl"><table>' + ''.join(out) + '</table></div>'
mx = lambda sx, i: max(r[i] for r in filas(sx) if r[i] is not None)
comunes = [c for c in D['checks'] if c['opc'] is None]

html = f"""
<h2>0 · Rev. 24 (09/12, noche): RISA V19_V2 (35 kN, finales, D-67) · todo del tubo 120×120×6,35 · memoria Rev. 4 (en curso)</h2>
<div class="box" style="border-left:4px solid var(--warn)"><b>CONTIENE SUPUESTOS A VERIFICAR:</b> S-U09 (F<sub>EXX</sub> = 480 MPa: solo la columna CIRSOC de soldaduras), S-U10 (cara plana del tubo 120 del taller: diseñada con el radio máximo de norma 3t, 81,9 mm), S-U11 (contacto UPN–chapa repartido: resultante a 42,5 en las 2 chapas y a 40 en la L), S-U12 (peso de la cinta a 36 mm de la esquina de la L; M<sub>z</sub> mitad a cada lado del poste), la curva K3 de la t.21 como cota del metal base en la esquina de la L (Rev. 23) y los de la Rev. 22. Sin revisión independiente: todo queda <b>a verificar</b>.</div>
<div class="box" style="border-left:4px solid var(--ok);margin-top:10px"><b>Resultado con las corridas finales (V19_V2).</b> La Rev. 23 usaba RISA V19; con V2 el empuje transversal baja (fijo {D['Ft']['fijo']/1e3:.2f} kN, deslizantes {D['Ft']['desl']/1e3:.2f} kN ×ν) y los resultados mejoran:
<ul style="margin:6px 0 0 18px">
<li><b>Deslizantes (20): una sola L de 6,35 de la esquina del tubo verifica</b>, también en los 4 móviles del centro: máximo {f2(mx('b',3))} (interacción σ–τ en la raíz del voladizo, con cotas que suman máximos de combinaciones distintas). Las 2 chapas de 6,35 soldadas dan lo mismo en el asiento y peor en la raíz (fatiga del pie del filete): la L es mejor.</li>
<li><b>Fijos (2): del tubo no verifican</b>. Con una L: {f2(mx('',3))}; con dos L anidadas: {f2(mx('',4))}. Gobiernan la flexión local de la pata horizontal en los voladizos (el fijo lleva {D['Fv']['fijo']/1e3:.1f} kN de peso) y el filete asiento–poste, que en la L queda en 3 lados (bajo la esquina redondeada no entra el filete): {f2(U('S10L'))}. <b>Recomendación: los 2 fijos con asiento 100 × 200 y chapa vertical de ½″, como el CAD de hoy</b> (máximo {f2(mx('',1))}: el filete asiento–poste en 4 lados).</li>
<li><b>Resultado práctico:</b> 20 de los 22 apoyos salen del tubo 120×120×6,35 (L + cartelas + cubrejuntas); los 2 fijos llevan 2 chapas de ½″. La arandela-placa sigue en 8 mm (mínimo de norma).</li>
<li>Revisión independiente (agente revisor, 10/12): encontró la flexión local de la pata horizontal, el filete en 3 lados, la carga en 180 de calce y la interacción σ–τ; ya están incorporados. Lo que sigue <b>a verificar</b>: S15 (posible ν doble, conservador), mínimo de filete de la tabla J.2.4, cotas y ancho real de la L medidos en el CAD.</li>
<li>Cartelas G10 (65 × 65) y cubrejuntas (50 × 150): del tubo, verifican con V2. Arandela-placa: 8 mm por norma.</li>
</ul></div>
<p class="small">La disposición de fijos sigue la Rev. 23: 2 fijos en el extremo H (M306/M308 de RISA), los 4 del centro del CAD pasan a móviles. Estos números valen solo para esa disposición.</p>
<h3>Qué cambió desde la Rev. 22</h3>
<ul>
<li><b>Cargas:</b> RISA V19_V2, 7 corridas × LC 8–96 (copia en <code>datos-risa/V19_V2</code>). En la interfaz: peso F<sub>v</sub> del fijo {D['Fv']['fijo']/1e3:.1f} kN y de los deslizantes {D['Fv']['desl']/1e3:.1f} kN; empuje transversal F<sub>t</sub> {D['Ft']['fijo']/1e3:.2f} y {D['Ft']['desl']/1e3:.2f} kN; longitudinal del fijo {D['Hf']/1e3:.2f} kN; levantamiento máximo {D['Fup']/1e3:.2f} kN (todo ×ν). Sin salientes, la fuerza de la cinta entra solo por el poste.</li>
<li><b>Geometría (STEP UCP del 9/12):</b> poste de 197,3 sobre el TS; asiento 100 × 200; chapa vertical 80 × 200 con el bulón a 40; cartelas 65 × 65 (antes 100 × 90); cubrejuntas 50 × 150 (60 sobre el TS y 90 sobre el poste).</li>
<li><b>Cara plana del tubo 120×120×6,35:</b> IRAM-IAS U 500-2592:2005 §4.10.7 deja un radio exterior de hasta 3t, así que la cara plana garantizada es 120 − 6t = <b>81,9 mm</b> (con r = 2t, como el 80×80 del STEP, serían 94,6). Por eso el asiento del tubo es de 81 y no de 100.</li>
<li><b>Lado a lado (D-66):</b> ISO 5049-1 rige; CIRSOC 301-2018 de control: F.1 (φ<sub>b</sub> = 0,90), F.11.1 (chapa: M<sub>n</sub> = F<sub>y</sub>Z ≤ 1,5M<sub>y</sub>), tabla J.2.5 (filete: φ = 0,60, F<sub>nw</sub> = 0,6F<sub>EXX</sub>). FS limpio = ν / uso ISO.</li>
</ul>

<h3>Asiento y chapa vertical por opción (uso ISO, ×ν o fatiga clase C)</h3>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px">
 <div class="card"><div class="hd"><b>HOY · ½″ (asiento 100, chapa 80)</b><span class="pill p-ok">Verifica en los 22</span></div><div id="v24a" style="height:260px;background:var(--canvas);border-radius:6px;cursor:grab;touch-action:none"></div></div>
 <div class="card rec"><div class="hd"><b>PROPUESTA · 6,35 del tubo (deslizantes)</b><span class="pill p-ok">1 L: {f2(mx('b',3))}</span></div><div id="v24b" style="height:260px;background:var(--canvas);border-radius:6px;cursor:grab;touch-action:none"></div></div>
</div>
<p class="small">Esquema con las medidas del STEP UCP del 9/12. Gris: poste. Naranja: asiento y chapa vertical (las piezas que cambian; en la propuesta, la L de 6,35). Azul: alma de la cinta. Arrastrá para rotar. La geometría de la L con la cinta corrida está en la Rev. 23.</p>
{tabla('', 'Fijo (2)')}
{tabla('b', 'Deslizante (20)')}
<p class="small">Asiento de la L: pata horizontal de 6,35, mismos valores que las 2 chapas; con 2 L anidadas cada una toma la mitad (supone que trabajan juntas: soldadas en sus bordes, a confirmar). “No hay”: la L no tiene soldadura entre asiento y chapa. Cada verificación, con su columna CIRSOC 301 (φ) y el FS limpio, en <code>rev-4/checks_v2.json</code> (script <code>rev-4/calc.py</code>).</p>
<h3>Lo que no depende de la opción (V2)</h3>
<div class="tbl"><table>{HEAD}{''.join(row(c) for c in comunes)}</table></div>
<p class="small">El filete asiento–poste del fijo (S10, 0,85 ISO) sigue siendo lo más exigido de la unión: va con calidad especial (Rev. 22). La columna CIRSOC de soldaduras depende de S-U09.</p>


<script>
(function(){{
 function view(id,t,bas){{
  var el=document.getElementById(id); if(!el||!window.THREE) return;
  var W=el.clientWidth,H=el.clientHeight,r=new THREE.WebGLRenderer({{antialias:true,alpha:true}});r.setSize(W,H);el.appendChild(r.domElement);
  var sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(35,W/H,1,5000);
  sc.add(new THREE.AmbientLight(0xffffff,.65));var dl=new THREE.DirectionalLight(0xffffff,.6);dl.position.set(300,500,400);sc.add(dl);
  function box(x0,x1,y0,y1,z0,z1,c,o){{var g=new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),m=new THREE.MeshLambertMaterial({{color:c,transparent:!!o,opacity:o||1}});var b=new THREE.Mesh(g,m);b.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);sc.add(b);return b;}}
  // poste (hueco esquemático: 4 paredes), asiento, chapa vertical, alma de la cinta
  var g=0x9aa3ab,o=0xd85a30,bl=0x8fa9c4,tp=6.35;
  box(-40,40,40,237.3,-40,-40+tp,g);box(-40,40,40,237.3,40-tp,40,g);box(-40,-40+tp,40,237.3,-40,40,g);box(40-tp,40,40,237.3,-40,40,g);
  var za=(bas>90)?-49.9:-40, zb=za+bas;
  box(-100,100,237.3,237.3+t,za,zb,o);
  var zc=37.2-t; box(-100,100,237.3+t,237.3+t+80,zc,37.2,o);
  box(-110,110,237.3+t+5,237.3+t+80,zc-7,zc,bl,.55);
  var a=0.9,b=0.45,R=520;function place(){{cam.position.set(R*Math.sin(a)*Math.cos(b),180+R*Math.sin(b),R*Math.cos(a)*Math.cos(b));cam.lookAt(0,200,0);r.render(sc,cam);}}place();
  var d=null;el.addEventListener('pointerdown',function(e){{d=[e.clientX,e.clientY];el.setPointerCapture(e.pointerId);}});
  el.addEventListener('pointermove',function(e){{if(!d)return;a-=(e.clientX-d[0])*0.01;b=Math.max(-1.4,Math.min(1.4,b+(e.clientY-d[1])*0.01));d=[e.clientX,e.clientY];place();}});
  el.addEventListener('pointerup',function(){{d=null;}});
 }}
 function go(){{view('v24a',12.7,99.8);view('v24b',6.35,81);}}
 if(document.readyState==='complete')go();else window.addEventListener('load',go);
}})();
</script>
"""
(HERE / 'rev24.html').write_text(html, encoding='utf-8')
print('ok', len(html))
