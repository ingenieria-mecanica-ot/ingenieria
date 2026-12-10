"""Artefacto Unión cinta–puente: sección "Estado actual" (10/12) desde checks_v2.json, y el resto pasado a un historial plegado.
Uso: python artefacto_estado.py  -> reescribe artefactos/cinta-puente/index.html (fuente del artefacto)"""
import json, re
from pathlib import Path
HERE = Path(__file__).parent
IDX = HERE.parents[2] / 'artefactos' / 'cinta-puente' / 'index.html'
D = json.load(open(HERE / 'checks_v2.json', encoding='utf-8'))
C = {c['id']: c for c in D['checks']}
f2 = lambda x: '—' if x is None else f'{x:.2f}'.replace('.', ',')
kN = lambda x: f'{x/1e3:.1f}'.replace('.', ',')
def pill(u):
    return f'<span class="pill {"p-ok" if u <= 0.9 else ("p-warn" if u <= 1.0 else "p-bad")}">{f2(u)}</span>'

# diseño final: qué verificaciones le corresponden a cada tipo de apoyo
DESL = ['S2', 'S4b', 'S10b', 'S13', 'S13b', 'S14', 'S9bB', 'S9cbB', 'S9ebB', 'S9fbB', 'S9gbB', 'S11bB', 'S12bB', 'F2', 'F12b', 'F5bB', 'F6bB', 'F10bB']
FIJO = ['S1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10', 'S15', 'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A',
        'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
def tabla(ids):
    rows = ''.join(f"<tr><td>{C[i]['id']}</td><td>{C[i]['titulo']}</td><td>{C[i]['ref']}</td><td class='n'>{pill(C[i]['U'])}</td>"
                   f"<td class='n'>{f2(C[i]['Uc'])}</td><td class='n'>{f2(C[i]['FS'])}</td></tr>" for i in ids if i in C)
    return ('<div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Norma</th><th>Uso ISO (×ν)</th>'
            '<th>Uso CIRSOC (φ)</th><th>FS limpio</th></tr>' + rows + '</table></div>')
umax = lambda ids: max(C[i]['U'] for i in ids if i in C)
gov = lambda ids: max((C[i] for i in ids if i in C), key=lambda c: c['U'])
gD, gF = gov(DESL), gov(FIJO)

html = f"""
<h2>Estado actual (10/12) · RISA V19_V2 (35 kN, D-67) · memoria Rev. 4 (borrador, no se emite)</h2>
<div class="box" style="border-left:4px solid var(--warn)"><b>CONTIENE SUPUESTOS A VERIFICAR:</b> S-U09 (F<sub>EXX</sub> = 480 MPa, solo la columna CIRSOC de soldaduras), S-U10 cerrado (radio de esquina del tubo 120: ½″ exterior y ¼″ interior, dato de Fede), S-U11 (contacto UPN–chapa repartido), S-U12 (peso de la cinta a 36 mm de la chapa vertical; M<sub>z</sub> mitad por lado), S-U01/S-U02/S-025/S-027 (tablas de fatiga y arandela). Revisión independiente hecha e incorporada; el rozamiento del fijo y el modelo de IDEA siguen pendientes.</div>

<h3>Diseño que verifica</h3>
<div class="tbl"><table><tr><th>Pieza</th><th>Deslizante (20)</th><th>Fijo (2, extremo H = M306/M308)</th><th>De dónde sale</th></tr>
<tr><td>Poste</td><td colspan="2">Tubo 80×80×6,35, 197 sobre el TS, sin diagonal 50×50</td><td>Tubo 80×80</td></tr>
<tr><td>Cartelas (G10)</td><td colspan="2">2 × triángulo 65 × 65 × 6,35, filete 5 doble</td><td>Tubo 120×120</td></tr>
<tr><td>Cubrejuntas</td><td colspan="2">2 × 50 × 150 × 6,35 (60 sobre el TS, 90 sobre el poste), filete 5</td><td>Tubo 120×120</td></tr>
<tr><td>Asiento + chapa vertical</td><td><b>2 chapas de 6,35 del tubo, soldadas</b>: asiento 94 × 200 y chapa vertical 80 × 200, filetes 5 + 5; asiento–poste filete 5 en los 4 lados</td><td><b>Asiento 100 × 200 × ½″ + chapa vertical 80 × 200 × ½″</b> (como el CAD de hoy); filete asiento–poste en 4 lados, calidad especial</td><td>Desl.: tubo 120×120 · Fijo: chapa ½″ láser</td></tr>
<tr><td>Bulón</td><td>M20 10.9 sin pretensar en colisa + arandela-placa 8 mm</td><td>2 M20 10.9 pretensados, caras sin pintura</td><td>Comercial · arandela: chapa 8 (mínimo de norma)</td></tr>
</table></div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin-top:10px">
 <div class="card rec"><div class="hd"><b>Deslizante · 2 chapas del tubo</b>{pill(gD['U'])}</div><div id="v25a" style="height:260px;background:var(--canvas);border-radius:6px;cursor:grab;touch-action:none"></div><p class="small">Gobierna: {gD['id']} · {gD['titulo']}.</p></div>
 <div class="card rec"><div class="hd"><b>Fijo · ½″</b>{pill(gF['U'])}</div><div id="v25b" style="height:260px;background:var(--canvas);border-radius:6px;cursor:grab;touch-action:none"></div><p class="small">Gobierna: {gF['id']} · {gF['titulo']}.</p></div>
</div>
<p class="small">Esquema con las medidas del STEP UCP del 9/12 (asiento del deslizante 94). Gris: poste. Verde: cartelas y cubrejuntas. Naranja: asiento y chapa vertical (2 chapas de 6,35 en el deslizante, 2 de ½″ en el fijo). Azul: alma de la cinta. Arrastrá para rotar.</p>

<h3>Verificaciones del diseño (V19_V2)</h3>
<p>Cargas en la interfaz (×ν): fijo F<sub>v</sub> {kN(D['Fv']['fijo'])}, F<sub>t</sub> {kN(D['Ft']['fijo'])}, H {kN(D['Hf'])} kN; deslizantes F<sub>v</sub> {kN(D['Fv']['desl'])}, F<sub>t</sub> {kN(D['Ft']['desl'])} kN, levantamiento {kN(D['Fup'])} kN. ISO 5049-1 rige (×ν contra R<sub>p</sub>; fatiga clase C, caso I ÷ 1,5); CIRSOC 301-2018 de control con φ; FS limpio = ν / uso ISO (D-66).</p>
<details open><summary><b>Deslizante (20)</b>: máximo {f2(umax(DESL))}</summary>{tabla(DESL)}</details>
<details><summary><b>Fijo (2)</b>: máximo {f2(umax(FIJO))}</summary>{tabla(FIJO)}</details>
<p class="small">Cada verificación usa <b>una sola combinación</b> (corrida, poste, LC): todos los esfuerzos que intervienen salen de esa misma combinación; la tabla dice cuál gobierna. Detalle y ecuaciones: <code>rev-4/calc.py</code>, <code>rev-4/checks_v2.json</code> y la memoria Rev. 4 (borrador).</p>

<h3>Descartado</h3>
<div class="tbl"><table><tr><th>Opción</th><th>Por qué</th><th>Uso</th></tr>
<tr><td>Deslizante con una L cortada de la esquina del tubo</td><td>La UPN no apoya bien en el radio interior de la esquina (Fede) y el filete asiento–poste entra solo en 3 lados</td><td class="n">—</td></tr>
<tr><td>Fijo con 2 chapas de 6,35</td><td>Pata horizontal en el voladizo (interacción σ–τ); fatiga de la chapa vertical</td><td class="n">{pill(C['S9gB']['U'])} {pill(C['F6B']['U'])}</td></tr>
<tr><td>Fijo con una L del tubo</td><td>Pata horizontal en el voladizo; filete asiento–poste en 3 lados</td><td class="n">{pill(C['S9gB']['U'])} {pill(C['S10L']['U'])}</td></tr>
<tr><td>Fijo con dos L anidadas</td><td>Voladizo (σ–τ) y filete asiento–poste en 3 lados (no cambia con 2 L)</td><td class="n">{pill(C['S9gB']['U']/2)} {pill(C['S10L']['U'])}</td></tr>
<tr><td>Chapa vertical 5/8″ en el fijo</td><td>Innecesaria: la ½″ verifica (D-62 anulada)</td><td class="n">—</td></tr>
<tr><td>Fijos en el centro (CAD del 9/12)</td><td>No es lo que modela RISA (no se puede verificar sin re-correr) y carga la unión central</td><td class="n">—</td></tr>
</table></div>


<h3>Mi opinión</h3>
<ol>
<li><b>De acuerdo con las 2 chapas soldadas del tubo en los 20 deslizantes.</b> Con el radio real (½″ exterior) la cara plana da 94,6, así que el asiento sale de 94 y el filete asiento–poste va en los 4 lados (7 mm de reborde). Máximo {f2(umax(DESL))}: la fatiga del pie del filete de la chapa vertical ({f2(C['F6bB']['U'])}), con el rango real de F<sub>t</sub> poste por poste. Pide calidad especial en ese filete.</li>
<li><b>Fijos: ½″.</b> En 6,35 no verifican por el peso de la cinta sobre el voladizo ({f2(C['S9gB']['U'])}), sea L o 2 chapas. Son 2 piezas.</li>
<li><b>El rozamiento sí importa en el fijo, aunque la cinta se mueva poco.</b> RISA V2 da el corrimiento entre la cinta y el poste en cada deslizante: hasta 6,9 mm, con un rango de 3,8 mm en el caso I y 2,5 mm en servicio (los del extremo opuesto al fijo). Los postes son muy rígidos (≈ 60 kN/mm): con 0,03 mm ya hay 2 kN, así que no absorben ese corrimiento y la chapa desliza. Al deslizar, cada apoyo transmite μ·N sin importar cuánto se mueve, y la cinta lo lleva al fijo. Orden de magnitud (×ν, misma combinación): ΣN de los 10 deslizantes de una línea ≈ 37 kN → con μ = 0,3 (acero sobre acero, a confirmar) ≈ 11 kN en el fijo, contra 1,3 kN de RISA. Propuesta simple: una placa de UHMW o PTFE entre el ala de la UPN y el asiento de los deslizantes (μ ≈ 0,1 o menos, a confirmar con el fabricante): baja a ≈ 3,7 kN. Con ese dato se verifica el fijo.</li>
<li><b>Lo más exigido de la unión sigue siendo el filete asiento–poste del fijo</b> (S10 {f2(C['S10']['U'])} ISO, {f2(C['S10']['Uc'])} CIRSOC con F<sub>EXX</sub> supuesto): confirmar el electrodo y calidad especial.</li>
<li><b>Corregir el CAD:</b> 4 fijos del centro a móviles y 2 fijos en el extremo H (Z = +10 369). Siguen abiertos: IDEA del fijo (licencia) y la holgura de la banda de retorno con la cartela interior (26 mm).</li>
</ol>
<script>
(function(){{
 function view(id,L){{
  var el=document.getElementById(id); if(!el||!window.THREE) return;
  var W=el.clientWidth,H=el.clientHeight,r=new THREE.WebGLRenderer({{antialias:true,alpha:true}});r.setSize(W,H);el.appendChild(r.domElement);
  var sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(35,W/H,1,5000);
  sc.add(new THREE.AmbientLight(0xffffff,.65));var dl=new THREE.DirectionalLight(0xffffff,.6);dl.position.set(300,500,400);sc.add(dl);
  function box(x0,x1,y0,y1,z0,z1,c,o){{var g=new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),m=new THREE.MeshLambertMaterial({{color:c,transparent:!!o,opacity:o||1}});var b=new THREE.Mesh(g,m);b.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);sc.add(b);}}
  var g=0x9aa3ab,o=0xd85a30,bl=0x8fa9c4,gr=0x5a9e6f,tp=6.35;
  box(-150,150,-40,40,-40,40,g,.35);                                   // TS
  box(-40,40,40,237.3,-40,-40+tp,g);box(-40,40,40,237.3,40-tp,40,g);box(-40,-40+tp,40,237.3,-40,40,g);box(40-tp,40,40,237.3,-40,40,g);
  box(-3.2,3.2,40,105,40,105,gr);box(-3.2,3.2,40,105,-105,-40,gr);       // cartelas
  box(40,46.4,-20,130,-25,25,gr);box(-46.4,-40,-20,130,-25,25,gr);       // cubrejuntas
  var t=L?6.35:12.7, za=L?-47:-49.9, zb=L?47:49.9;
  box(-100,100,237.3,237.3+t,za,zb,o);
  box(-100,100,237.3+t,237.3+t+80,37.2-t,37.2,o);
  box(-110,110,237.3+t+5,237.3+t+80,37.2-t-7,37.2-t,bl,.55);
  var a=0.9,b=0.4,R=620;function place(){{cam.position.set(R*Math.sin(a)*Math.cos(b),150+R*Math.sin(b),R*Math.cos(a)*Math.cos(b));cam.lookAt(0,170,0);r.render(sc,cam);}}place();
  var d=null;el.addEventListener('pointerdown',function(e){{d=[e.clientX,e.clientY];el.setPointerCapture(e.pointerId);}});
  el.addEventListener('pointermove',function(e){{if(!d)return;a-=(e.clientX-d[0])*0.01;b=Math.max(-1.4,Math.min(1.4,b+(e.clientY-d[1])*0.01));d=[e.clientX,e.clientY];place();}});
  el.addEventListener('pointerup',function(){{d=null;}});
 }}
 function go(){{view('v25a',true);view('v25b',false);}}
 if(document.readyState==='complete')go();else window.addEventListener('load',go);
}})();
</script>
"""
t = IDX.read_text(encoding='utf-8')
if '<h2>Estado actual (10/12)' in t:                       # re-generación: reemplaza la sección anterior
    a = t.index('<h2>Estado actual (10/12)'); b = t.index('<details class="hist2"')
    t = t[:a] + html + '\n' + t[b:]
else:
    a = t.index('<h2>0 · Rev. 24'); b = t.index('<h2>Pendientes')
    b = t.index('<details class="hist">', b)                 # el historial viejo ya existente queda dentro del nuevo
    t = (t[:a] + html + '\n<details class="hist2" style="margin-top:18px"><summary><b>Historial: Rev. 15 a 24 y verificación con V19 (superados por el estado actual)</b></summary>\n'
         + t[a:b] + '</details>\n' + t[b:])
IDX.write_text(t, encoding='utf-8')
print('ok', len(html), 'desl', f2(umax(DESL)), gD['id'], 'fijo', f2(umax(FIJO)), gF['id'])
