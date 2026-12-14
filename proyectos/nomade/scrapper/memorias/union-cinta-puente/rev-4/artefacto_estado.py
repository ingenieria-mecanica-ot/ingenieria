"""Artefacto Unión cinta–puente: sección "Estado actual" (10/12) desde checks_v2.json, y el resto pasado a un historial plegado.
Uso: python artefacto_estado.py  -> reescribe artefactos/cinta-puente/index.html (fuente del artefacto)"""
import json, re
from pathlib import Path
HERE = Path(__file__).parent
IDX = HERE.parents[2] / 'artefactos' / 'cinta-puente' / 'index.html'
D = json.load(open(HERE / 'checks_v2.json', encoding='utf-8'))
C = {c['id']: c for c in D['checks']}
CR = {c['id']: c for c in json.load(open(HERE / 'checks_v2_roz.json', encoding='utf-8'))['checks']}   # corrida RISA con el caso Rozamiento (V19_Roz)
CM = {i: max(c, CR.get(i, c), key=lambda x: x['U']) for i, c in C.items()}   # la peor de V2 y V19_Roz, cada una con su combinación
f2 = lambda x: '—' if x is None else f'{x:.2f}'.replace('.', ',')
kN = lambda x: f'{x/1e3:.1f}'.replace('.', ',')
def pill(u):
    return f'<span class="pill {"p-ok" if u <= 0.9 else ("p-warn" if u <= 1.0 else "p-bad")}">{f2(u)}</span>'

# diseño final: qué verificaciones le corresponden a cada tipo de apoyo
DESL = ['S2', 'K2', 'S4b', 'S10b', 'S13', 'S14', 'R2', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC', 'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC']
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10P', 'S15', 'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A', 'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']   # D-72: chapas de ½″; sin R* (a mano, reemplazadas por V19_Roz)
def tabla(ids):
    C = CM
    rows = ''.join(f"<tr><td>{C[i]['id']}</td><td>{C[i]['titulo']}</td><td>{C[i]['ref']}</td><td class='n'>{pill(C[i]['U'])}</td>"
                   f"<td class='n'>{f2(C[i]['Uc'])}</td><td class='n'>{f2(C[i]['FS'])}</td></tr>" for i in ids if i in C)
    return ('<div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Norma</th><th>Uso ISO (×ν)</th>'
            '<th>Uso CIRSOC (φ)</th><th>FS limpio</th></tr>' + rows + '</table></div>')
umax = lambda ids: max(CM[i]['U'] for i in ids if i in CM)
gov = lambda ids: max((CM[i] for i in ids if i in CM), key=lambda c: c['U'])
gD, gF = gov(DESL), gov(FIJO)

from cambios_step import html_cambios
# usos HOY (STEP 10/12: 120 de largo, chapa 90, calce 40 a 43 de la chapa, bulones ±30) -> PROPUESTA (200, 80, calce 20 a 10 de W8, ±60);
# calculados con calc.py modificado en esas medidas (V19_V2 y V19_Roz, la peor), 10/12
CAMBIOS = html_cambios({'S15': (1.20, 0.61), 'F6bC': (1.68, 0.90), 'F6bC90': (1.01, 0.90), 'S9gbC': (1.50, 0.69)})
html = f"""
<h2>Estado actual (10/12) · RISA V19_V2 (35 kN, D-67) · memoria Rev. 4 (borrador, no se emite)</h2>
<div class="box" style="border-left:4px solid var(--warn)"><b>CONTIENE SUPUESTOS A VERIFICAR:</b> S-U11 (contacto UPN–chapa repartido), S-U12 (M<sub>z</sub> mitad por lado), S-U14 (calce de 20 a 10 mm del pie de W8: peso a 28,2 mm del eje de la chapa del deslizante y 31,35 en el fijo), S-U15 (bulón del deslizante a 46,35 sobre el asiento, radio de la UPN de catálogo), S-U01/S-U02/S-025/S-027 (tablas de fatiga y arandela). Revisión independiente hecha e incorporada; el rozamiento ya está corrido en RISA (V19_Roz); IDEA del fijo sigue pendiente. Cerrados: S-U09 (electrodo E70 del taller) y S-U10 (radios del tubo).</div>

{CAMBIOS}
<h3>Planos de detalle (esquema tipo plano, para terminar el CAD)</h3>
<p class="small">Corte transversal y vista lateral de cada apoyo, detalle A de la cabeza ampliada con la tabla de piezas, y tabla de soldaduras. Filetes dibujados en su rincón y acotados con símbolo ISO 2553 (D-74: z = cateto en mm; círculo = todo alrededor; la norma no está en la biblioteca, a verificar). Poste del fijo de 190,95: la UPN apoya a 210 sobre el TS en los 22, igual que en el CAD de hoy (D-73). Cotas en mm desde bordes de pieza. Geometría del STEP UCP del 9/12 con D-69 a D-72; es <b>esquemática</b> donde el CAD todavía no la tiene (calce, asiento de 94). Bulón del deslizante a 46,35 sobre el asiento para librar el radio de raíz del ala de la UPN (S-U15, confirmar en el CAD). <a href="detalles-union-cinta-puente.pdf">Descargar las láminas en PDF</a>.</p>
<details open><summary><b>Apoyo deslizante (20)</b></summary>
<figure style="margin:10px 0"><figcaption class="small"><b>Deslizante: corte transversal y vista lateral</b></figcaption><img src="detalle-1.svg" alt="Deslizante: corte transversal y vista lateral" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
<figure style="margin:10px 0"><figcaption class="small"><b>Deslizante: detalle A (cabeza ampliada) y piezas</b></figcaption><img src="detalle-2.svg" alt="Deslizante: detalle A (cabeza ampliada) y piezas" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
</details>
<details open><summary><b>Apoyo fijo (2, extremo H: M306/M308)</b></summary>
<figure style="margin:10px 0"><figcaption class="small"><b>Fijo: corte transversal y vista lateral</b></figcaption><img src="detalle-3.svg" alt="Fijo: corte transversal y vista lateral" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
<figure style="margin:10px 0"><figcaption class="small"><b>Fijo: detalle A (cabeza ampliada) y piezas</b></figcaption><img src="detalle-4.svg" alt="Fijo: detalle A (cabeza ampliada) y piezas" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
</details>
<details open><summary><b>Soldaduras y notas</b></summary>
<figure style="margin:10px 0"><figcaption class="small"><b>Tabla de soldaduras W1–W9 y notas</b></figcaption><img src="detalle-5.svg" alt="Tabla de soldaduras W1–W9 y notas" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
</details>
<details open><summary><b>Piezas (placas): plano de cada una</b></summary>
<p class="small">Vista de frente y de canto de cada placa, cotas desde bordes, agujeros y colisa acotados, escala, material, origen y cantidad por puente. Deslizante 6,35 × 200 × 80 del tubo 120 (elegido el 10 dic); fijo ½″ de 200 con 2 Ø22 a ±60; calce 20 × 180 a 10 de W8 con doble filete (D-75). Cartela y cubrejunta medidas del STEP UCP del 10 dic. <a href="piezas-union-cinta-puente.pdf">PDF de las piezas</a>.</p>
<figure style="margin:10px 0"><figcaption class="small"><b>P1 asiento y P2 chapa vertical del deslizante</b></figcaption><img src="pieza-1.svg" alt="P1 asiento y P2 chapa vertical del deslizante" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
<figure style="margin:10px 0"><figcaption class="small"><b>P3 asiento y P4 chapa vertical del fijo; P5 calce; P6 cartela</b></figcaption><img src="pieza-2.svg" alt="P3 asiento y P4 chapa vertical del fijo; P5 calce; P6 cartela" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
<figure style="margin:10px 0"><figcaption class="small"><b>P7 cubrejunta, P8 arandela-placa y lista de piezas</b></figcaption><img src="pieza-3.svg" alt="P7 cubrejunta, P8 arandela-placa y lista de piezas" style="width:100%;border:1px solid var(--line);border-radius:6px;background:#fff"></figure>
</details>

<h3>Diseño que verifica: deslizantes del tubo 120×120×6,35, fijos de ½″ (D-71, D-72)</h3>
<div class="tbl"><table><tr><th>Pieza</th><th>Deslizante (20)</th><th>Fijo (2, extremo H = M306/M308)</th><th>De dónde sale</th></tr>
<tr><td>Poste</td><td colspan="2">Tubo 80×80×6,35, 197 sobre el TS, sin diagonal 50×50</td><td>Tubo 80×80</td></tr>
<tr><td>Cartelas (G10)</td><td colspan="2">2 × 65 × 65 × 6,35 con despunte 10 y chaflán 32,5 (STEP), filete 5 doble</td><td>Tubo 120×120</td></tr>
<tr><td>Cubrejuntas</td><td colspan="2">2 × 50 × 150 × 6,35 (60 sobre el TS, 90 sobre el poste), filete 5</td><td>Tubo 120×120</td></tr>
<tr><td>Asiento</td><td>94 × 200 × 6,35</td><td><b>100 × 200 × ½″</b> (CAD de hoy) + calce</td><td>Desliz.: tubo 120×120 · fijo: chapa ½″</td></tr>
<tr><td>Chapa vertical</td><td>80 × 200 × 6,35, filetes 5 + 5</td><td><b>80 × 200 × ½″</b>, filetes 8 afuera + 5 adentro</td><td>Desliz.: tubo 120×120 · fijo: chapa ½″</td></tr>
<tr><td>Calce (nuevo)</td><td>20 × 180 × 6,35 bajo el ala de la UPN, a 10 mm del pie del filete W8, soldado al asiento a los dos cantos (W9 doble, D-75): levanta la UPN 6,35 (libra el filete) y apoya el peso a 28 mm de la chapa</td><td>Igual (D-73, D-75)</td><td>Tubo 120×120</td></tr>
<tr><td>Filete asiento–poste</td><td>5, en los 4 lados (el asiento de 94 deja 7 mm por lado)</td><td>6, en todo el perímetro, esquinas incluidas (D-69)</td><td>—</td></tr>
<tr><td>Bulón</td><td><b>1</b> M20 10.9 centrado, sin pretensar, en colisa + arandela-placa 8 mm (D-71)</td><td>2 M20 10.9 a ±60, pretensados, caras sin pintura</td><td>Comercial · arandela: chapa 8 (mínimo de norma)</td></tr>
</table></div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin-top:10px">
 <div class="card rec"><div class="hd"><b>Deslizante · 2 chapas del tubo + calce</b>{pill(gD['U'])}</div><div id="v25a" style="height:260px;background:var(--canvas);border-radius:6px;cursor:grab;touch-action:none"></div><p class="small">Gobierna: {gD['id']} · {gD['titulo']}.</p></div>
 <div class="card rec"><div class="hd"><b>Fijo · chapas de ½″ + calce</b>{pill(gF['U'])}</div><div id="v25b" style="height:260px;background:var(--canvas);border-radius:6px;cursor:grab;touch-action:none"></div><p class="small">Gobierna: {gF['id']} · {gF['titulo']}.</p></div>
</div>
<p class="small">Esquema con las medidas del STEP UCP del 9/12 (asiento del deslizante 94). Gris: poste. Verde: cartelas y cubrejuntas. Naranja: asiento y chapa vertical (6,35 en el deslizante, ½″ en el fijo). Verde oscuro: calce de 6,35 bajo el ala de la UPN (en todos, D-73). Azul: alma de la cinta. Arrastrá para rotar.</p>

<h3>Verificaciones del diseño (V19_V2 y V19_Roz)</h3>
<p>Cargas en la interfaz (×ν): fijo F<sub>v</sub> {kN(D['Fv']['fijo'])}, F<sub>t</sub> {kN(D['Ft']['fijo'])}, H {kN(D['Hf'])} kN; deslizantes F<sub>v</sub> {kN(D['Fv']['desl'])}, F<sub>t</sub> {kN(D['Ft']['desl'])} kN, levantamiento {kN(D['Fup'])} kN. ISO 5049-1 rige (×ν contra R<sub>p</sub>; fatiga clase C, caso I ÷ 1,5); CIRSOC 301-2018 de control con φ; FS limpio = ν / uso ISO (D-66).</p>
<details open><summary><b>Deslizante (20)</b>: máximo {f2(umax(DESL))}</summary>{tabla(DESL)}</details>
<details><summary><b>Fijo (2)</b>: máximo {f2(umax(FIJO))}</summary>{tabla(FIJO)}</details>
<p class="small">Cada verificación usa <b>una sola combinación</b> (corrida, poste, LC): todos los esfuerzos que intervienen salen de esa misma combinación; la tabla muestra la peor de las dos corridas (V19_V2 sin rozamiento y V19_Roz con él), cada una con su propia combinación. La fatiga sale de V19_V2 (el rozamiento es caso II, no entra). Detalle y ecuaciones: <code>rev-4/calc.py</code>, <code>rev-4/checks_v2.json</code> y la memoria Rev. 4 (borrador).</p>

<h3>Descartado</h3>
<div class="tbl"><table><tr><th>Opción</th><th>Por qué</th><th>Uso</th></tr>
<tr><td>Fijo con chapas simples de 6,35 (2 chapas o L)</td><td>Flexión local del asiento en el voladizo (peso de la cinta del fijo)</td><td class="n">{pill(C['S9gB']['U'])}</td></tr>
<tr><td>L cortada de la esquina del tubo</td><td>La UPN no apoya en el radio interior; filete asiento–poste en 3 lados</td><td class="n">{pill(C['S10L']['U'])}</td></tr>
<tr><td>UPN apoyada directo sobre el asiento (sin calce)</td><td>El talón de la UPN choca con el filete 5 de la chapa vertical; el peso queda lejos de la chapa</td><td class="n">—</td></tr>
<tr><td>Material deslizante (UHMW / PTFE)</td><td>No se puede implementar (Fede, 10/12). Además no hace falta: con μ = 0,25 de la ISO el fijo verifica</td><td class="n">—</td></tr>
<tr><td>Todos los apoyos deslizantes</td><td>La cinta queda sin restricción longitudinal (solo el rozamiento la sostendría) y RISA no lo modela</td><td class="n">—</td></tr>
<tr><td>Fijos en el centro (CAD del 9/12)</td><td>RISA no lo modela y carga la unión central</td><td class="n">—</td></tr>
<tr><td>Fijo con chapas simples de 6,35 y calce</td><td>Flexión del voladizo del asiento y fatiga del pie de la chapa vertical (Fede 10/12 preguntó)</td><td class="n">{pill(1.22)}</td></tr>
<tr><td>Fijo con chapas dobles de 6,35</td><td>Verifica, pero soldar dos chapas superpuestas es más trabajo que cortar una de ½″ (Fede, 10/12, D-72)</td><td class="n">{pill(CM['S9gC']['U'])}</td></tr>
<tr><td>1 bulón en los fijos</td><td>Sin par para tomar M<sub>z</sub> (RISA da momento en el fijo); en los deslizantes sí alcanza 1 (D-71)</td><td class="n">—</td></tr>
<tr><td>Placas más cortas (180)</td><td>La fatiga del pie del filete de la chapa vertical del deslizante (F6bC) sube de 0,90 a 1,00</td><td class="n">—</td></tr>
<tr><td>Chapa vertical 5/8″</td><td>Innecesaria (D-62 anulada)</td><td class="n">—</td></tr>
</table></div>

<h3>Rozamiento cinta–puente (ISO 5049-1 §3.2.5)</h3>
<p>La ISO fija μ = 0,25 para "partes estructurales con rozamiento por deslizamiento" y lo trata como carga adicional (caso II). RISA V2 muestra que la cinta sí desliza sobre los deslizantes (corrimiento cinta–poste de hasta 6,9 mm; rango 3,8 mm en el caso I y 2,5 mm en servicio), y los postes son demasiado rígidos para absorberlo. Cada deslizante toma 0,25·N y la cinta lleva la suma al fijo de su línea. <b>Corrido en RISA (V19_Roz, 10/12):</b> caso 41 "Rozamiento" (par ±0,25·N a cada lado de la liberación de los 20 deslizantes), ×1,33 en las 36 combinaciones de caso II y en los dos sentidos (LC 18–53 y 97–132), posición RUEDA DER – CENTRO IZQUIERDO. A cada fijo le llegan ≈ 8,2 kN ×ν. Fijo con el rozamiento de RISA: filete asiento–poste {pill(CR['S10']['U'])} (CIRSOC {f2(CR['S10']['Uc'])}; con filete 5 daba {f2(CR['S10']['U']*6/5)} / {f2(CR['S10']['Uc']*6/5)}, por eso pasa a 6, D-69; con el filete 6 en todo el perímetro, esquinas incluidas, baja a {f2(CR['S10P']['U'])} / {f2(CR['S10P']['Uc'])}), bulones {pill(CR['S15']['U'])}, cubrejuntas {pill(CR['S4']['U'])}, poste en la base {pill(CR['S1']['U'])}. La cuenta a mano anterior quedaba corta (0,64 en el filete): RISA lleva más momento al asiento. No entra en fatiga (la ISO §7 usa solo las cargas principales).</p>

<h3>Mi opinión</h3>
<ol>
<li><b>Deslizantes del tubo con calce y 1 bulón; fijos de ½″ con 2 bulones.</b> El calce de 6,35 bajo el ala de la UPN resuelve lo constructivo (la UPN ya no choca con el filete) y lleva el peso al lado de la chapa vertical. En los 2 fijos se corta chapa de ½″ en vez de soldar dos de 6,35 (D-72). RISA da el extremo del deslizante articulado (M<sub>z</sub> = 0): el bulón solo toma el levantamiento, por eso alcanza 1 (D-71).</li>
<li><b>Deslizantes:</b> máximo {f2(umax(DESL))}, que es la fatiga del pie del filete de la chapa vertical ({f2(C['F6bC']['U'])}). Si se quiere más margen, la chapa vertical doble también en los deslizantes lo baja a la mitad; no es necesario.</li>
<li><b>Fijos:</b> máximo {f2(umax(FIJO))} ({gF['id']}), con el rozamiento incluido. Electrodo E70 del taller (F<sub>EXX</sub> 480, del lado seguro).</li>
<li><b>El rozamiento solo cambia el filete del fijo:</b> con el μ = 0,25 de la ISO (caso II) corrido en RISA, el filete asiento–poste del fijo pasa de 5 a 6 (D-69) y queda en {f2(CR['S10']['U'])} ISO / {f2(CR['S10']['Uc'])} CIRSOC. No hace falta material deslizante.</li>
<li><b>No a todos deslizantes:</b> la cinta necesita un punto fijo longitudinal; sin él solo la sostiene el rozamiento, que no es confiable ni lo modela RISA.</li>
<li><b>Para cerrar:</b> en el CAD, 2 fijos en el extremo H y los del centro a móviles; dibujar el calce (20 × 180 × 6,35) en los deslizantes, pasar los deslizantes a 1 bulón centrado y confirmar que el ala de la UPN apoya sobre él (S-U14); IDEA del fijo cuando vuelva la licencia; holgura de la banda de retorno con la cartela interior (26 mm).</li>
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
  var t=L?6.35:12.7, za=L?-47:-60, zb=L?47:40, zc=L?37.2:40, hc=6.35;
  box(-100,100,237.3,237.3+t,za,zb,o);
  box(-100,100,237.3+t,237.3+t+80,zc-t,zc,o);
  box(-90,90,237.3+t,237.3+t+6.35,zc-t-5-1-20,zc-t-5-1,0x2f6b45);
  box(-110,110,237.3+t+hc,237.3+t+80,zc-t-7,zc-t,bl,.55);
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
