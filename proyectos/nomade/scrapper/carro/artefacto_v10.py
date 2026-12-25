# Rehace el artefacto del carro con la V10 final (17/12): vigente arriba, antecedentes en <details>. Uso único: ya aplicado el 18/12.
import json,re,collections
S='/tmp/claude-0/-home-user/b9f6bf06-58a4-558d-adcd-e89518929e38/scratchpad/'
F='/home/user/ingenieria/proyectos/nomade/scrapper/artefactos/carro-redler/index.html'
A=open(F,encoding='utf-8').read()
D=json.load(open(S+'piezas_v10.json'))
MOD={'A':['10.04.01.08.01','Pórtico de ruedas +Z'],'B':['10.04.01.08.02','Pórtico de ruedas −Z'],'C':['10.04.01.08.03','Cara frontal de la torre'],'E':['10.04.01.08.04','Canasto y cara trasera de la torre'],'D':['suelta','Arriostres de la torre y apoyos del agarre superior'],'F':['suelta','Largueros y puntales']}
SK={'160X160X4.8':'160','80X80X4.75':'80','50X50X3.2':'50'}
DESC={'160X160X4.8':'Tubo 160×160×4,8','80X80X4.75':'Tubo 80×80×4,75','50X50X3.2':'Tubo 50×50×3,2'}
fmt=lambda x,d: f"{x:,.{d}f}".replace(',','X').replace('.',',').replace('X','.')
r1=lambda a:[round(c,1) for c in a]
E5={'V':{v:dict(P=[dict(c=p['code'],cad=p['cad'],m=p['mod'],s=SK[p['shp']],a=r1(p['a']),b=r1(p['b']),r='+'.join(p['mems']),L=round(p['L']),cut='recto' if p['recto'] else 'diagonal') for p in D[v]['P']],
             R=[[r1(a),r1(b)] for a,b in D[v]['R']],V=[dict(lab=x['lab'],shp=x['shp'],a=r1(x['a']),b=r1(x['b'])) for x in D[v]['V']]) for v in 'TP'},'MOD':MOD}
kg={v:sum(p['kg'] for p in D[v]['P']) for v in 'TP'}; npz={v:len(D[v]['P']) for v in 'TP'}
# ---- tablas
T=collections.OrderedDict()
for v in 'TP':
    for p in D[v]['P']:
        r=T.setdefault(p['code'],dict(cad=p['cad'],shp=p['shp'],L=round(p['L']),rec=p['recto'],n={'T':0,'P':0},kg={'T':0,'P':0},mods=set(),mem=set()))
        r['n'][v]+=1;r['kg'][v]+=p['kg'];r['mods'].add(p['mod']);r['mem'].add('+'.join(p['mems']))
T=collections.OrderedDict(sorted(T.items(),key=lambda kv:kv[1]['cad']))
rows=''.join(f"<tr><td class='mono'>{c}</td><td class='mono'>{r['cad']}</td><td>{DESC[r['shp']]}</td><td class='n'>{fmt(r['L'],0)}</td><td>{'recto' if r['rec'] else 'diagonal'}</td><td class='n'>{r['n']['T'] or '—'}</td><td class='n'>{r['n']['P'] or '—'}</td><td class='n'>{fmt(r['kg']['T'],1) if r['n']['T'] else '—'}</td><td class='n'>{fmt(r['kg']['P'],1) if r['n']['P'] else '—'}</td><td>{', '.join(sorted(r['mods']))}</td><td class='mono small'>{' · '.join(sorted(r['mem'],key=lambda s:int(s.split('+')[0][1:])))}</td></tr>\n" for c,r in T.items())
modrows=''.join(f"<tr><td><b>{k}</b></td><td class='mono'>{v[0]}</td><td>{v[1]}</td>"+''.join(f"<td class='n'>{sum(p['mod']==k for p in D[x]['P'])}</td><td class='n'>{round(sum(p['kg'] for p in D[x]['P'] if p['mod']==k))}</td>" for x in 'TP')+"</tr>" for k,v in MOD.items())
# ---- cortes del documento
def h3start(txt):
    k=A.index(txt); return A.rfind('<h3',0,k)
i_est=A.index('<h2 id="estructura"'); i_r16=h3start('Regulación de altura de la punta: cilindros de montaje'); i_ant=A.index('<h2 id="antecedentes"')
i_uni=A.index('<h2>Uniones carro–redler</h2>'); i_vu=A.index('<h3 id="jvis"'); i_jc=A.index('<h3 id="jcad"'); i_tc=A.index('<h3 id="tcad"')
i_r1=A.rfind('<h3',0,A.index('Unión propuesta con regulación (Rev. 1',i_tc))
e_scr=A.index('\n<script>',i_r1); i_end=A.rfind('</div>',i_r1,e_scr)
assert i_est<i_r16<i_ant<i_uni<i_vu<i_jc<i_tc<i_r1<i_end
OLD1=A[i_est:i_r16]; OLD2=A[i_r16:i_ant]; OLD3=A[i_ant:i_uni]; OLD4=A[i_uni:i_vu]; VU=A[i_vu:i_jc]; JC=A[i_jc:i_tc]; TC=A[i_tc:i_r1]; OLD5=A[i_r1:i_end]
# viejo visor V8 fuera de OLD1 (su lugar lo toma el visor nuevo)
a=OLD1.index('<section class="viewer" aria-label="Visor 3D de la estructura V8"'); b=OLD1.index('</section>',a)+10
OLD1=OLD1[:a]+'<p class="small"><i>El visor de la V8 se reemplazó por el de la V10 final (sección «Estructura del carro»).</i></p>'+OLD1[b:]
OLD1=OLD1.replace('<h2 id="estructura">','<h2 id="estructura-v8">',1)
# paquete CAD sale de TC
a=TC.index('<div class="box small"><b>Paquete para el CAD'); b=TC.index('</div>',a)+6; PAQ=TC[a:b]; TC=TC[:a]+TC[b:]
# visor único: textos al día con la V10 final
VU=VU.replace('<td><code>Redler_V9 - Tensores.r3d</code></td><td><code>Redler_V9 - Piston.r3d</code></td>','<td><code>Redler_V10 - Tensores.r3d</code> (final, 17/12)</td><td><code>Redler_V10 - Piston.r3d</code> (final, 17/12)</td>')
old_rec=VU[VU.index('<p class="small"><b>Recomendación:</b>'):]; old_rec=old_rec[:old_rec.index('</p>')+4]
VU=VU.replace(old_rec,'<p class="small"><b>Corrida V10 final (17/12), esfuerzo axial de RISA (×ν):</b> los 4 tensores trabajan a tracción en las 68 combinaciones. M104/M105 (cortos): 13,3 a 31,1 kN, máximo en III-5a (uso 0,73 en el code check, barra Ø16,6). M131/M132 (largos): 2,3 a 10,2 kN. En la variante Pistón, cada cilindro: 19,1 a 43,3 kN de tracción, máximo en III-5a. <b>Recomendación:</b> tensores, con pretensado por encima de la mayor compresión que pueda aparecer fuera del modelo (choque, vibración). Ojo: los largos bajan a 2,3 kN, poco margen. Los cortos llevan 31,1/1,2 = 25,9 kN sin ν, más que la carga de trabajo del ¾″ (23,1 kN): van de 1″ (tabla de abajo) y en RISA conviene pasarlos a barra Ø22,3. El cilindro tira 43,3/1,2 = 36,1 kN sin ν en servicio: lo toma la traba mecánica (D-CR1), no el aceite.</p>')
VU=VU.replace('>1 cilindro Moro 70008 por lado · pivote abajo<','>Pistón (V10): 1 cilindro Moro 70008 por lado · pivote abajo<').replace('>4 tensores arriba (2 por lado) · pivote abajo<','>Tensores (V10): 4 tensores, 2 por lado · pivote abajo<')
VU=VU.replace('<h3 id="jvis" style="margin:22px 0 8px">Unión regulable: visor único</h3>','<h3 id="jvis" style="margin:22px 0 8px">Visor de la unión regulable</h3>')
JC=JC.replace('<h3 id="jcad" style="margin:22px 0 8px">Unión regulable: datos para el CAD (cilindro y tensores)</h3>','<h3 id="jcad" style="margin:22px 0 8px">Datos para el CAD: cilindro y tensores</h3>')
TC=TC.replace('<h3 id="tcad" style="margin:22px 0 8px">Testera del carro y accionamiento: datos para el CAD</h3>','')
TC=TC.replace('<b>Estado:</b> propuesta esquemática (17/12), sin calcular.','<b>Estado:</b> propuesta esquemática (17–18/12), sin calcular.').replace('cajón, bulones)','cajón, ménsula de reacción, bulones)')
TC=TC.replace('<td>Propuesta: <b>cajón de 4 chapas de 4,75 mm, 160 × 160 exterior</b>','<td><b>Cajón 160 × 160 × 4,8</b> (V10 final de Fede; propuesta 17/12: 4 chapas de 4,75 mm)')
E5JS=open('/home/user/ingenieria/proyectos/nomade/scrapper/carro/visor_estructura_v10.js').read().replace('__DATA__',json.dumps(E5,separators=(',',':'),ensure_ascii=False))
NEW=f'''<h2 id="estado">Estado vigente (18/12/2026)</h2>
<div class="decision">
<div class="dcell"><b>Estructura</b><span>RISA V10 final (Fede, 17/12), en dos variantes: <b>Tensores</b> ({npz['T']} piezas, {fmt(kg['T'],0)} kg de tubo) y <b>Pistón</b> ({npz['P']} piezas, {fmt(kg['P'],0)} kg; sin el módulo superior de la torre). Perfiles: 160×160×4,8 (vigas de ruedas), 80×80×4,75 y 50×50×3,2.</span></div>
<div class="dcell" style="border-left-color:var(--warn)"><b>Regulación de la punta</b><span>Pivota en el agarre inferior y se regula en el superior: 4 tensores G-6313 (2 por lado) o 2 cilindros Moro 70008 trabados en servicio (D-CR1).</span></div>
<div class="dcell" style="border-left-color:var(--muted)"><b>Accionamiento</b><span>2 × Lentax F2T3, i = 44,23, con motor IEC 90L de 1,5 kW, con patas y eje hueco. Las dos ruedas motrices van en la testera del lado del redler (z = +750).</span></div>
<div class="dcell" style="border-left-color:var(--bad)"><b>Contrapeso</b><span>35 kN. Con la V10 final ninguna rueda despega: la menos cargada queda con 1,07 kN (Tensores) y 0,70 kN (Pistón) en VU-III5a. No admite reducción.</span></div>
</div>
<p class="small"><b>Siguiente:</b> armar el carro en SolidWorks con el «Paquete para el CAD»; cargar este redler en el modelo integrado y recorrer el puente; después, verificación integral de todo el proyecto (resistencia y fatiga). Lo anterior al 17/12 está al final, en «Antecedentes», y no rige.</p>

<h2 id="estructura">Estructura del carro (RISA V10 final, 17/12)</h2>
<p class="averif" role="note"><b>A VERIFICAR</b> · Geometría y secciones de los modelos <span class="mono">Redler_V10 - Tensores</span> y <span class="mono">Redler_V10 - Piston</span> de Fede (exportación de texto del 17/12, 23:02). Despiece por script (<span class="mono">carro/piezas_v10.py</span>). Falta documentar en memoria la verificación de barras con el code check de esta corrida.</p>
<section class="viewer" aria-label="Visor 3D de la estructura V10" style="margin-top:14px">
<div class="row"><span class="lbl">Variante</span><button data-e5var="T" class="on">Tensores</button><button data-e5var="P">Pistón</button></div>
<div class="row" id="e5v"><span class="lbl">Vista</span><button data-e5v="gen" class="on">General</button><button data-e5v="fre">Frente (XY)</button><button data-e5v="lat">Lateral (ZY)</button><button data-e5v="pla">Planta (XZ)</button></div>
<div class="row" id="e5c"><span class="lbl">Color</span><button data-e5c="s" class="on">Perfil</button><button data-e5c="m">Módulo</button><button data-e5c="t">Tipo</button><button id="e5lb" style="margin-left:10px">Rótulos</button></div>
<div id="e5" style="position:relative;height:560px;border-radius:6px;background:var(--canvas);overflow:hidden;touch-action:none"><div class="msg" id="e5msg">Cargando…</div></div>
<div id="e5i" class="small" style="font-size:13.5px;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:8px 10px;min-height:44px">Pasá el mouse sobre una pieza para ver su marca, código CAD, perfil, largo, módulo y las barras de RISA que la forman.</div>
<div class="legend" id="e5lg"></div>
</section>

<h3 style="margin-top:18px">Nomenclatura</h3>
<div class="grid2">
<div class="box"><ul>
<li><b>Pieza:</b> un tubo entero, como sale de la sierra. En RISA puede estar partido en varias barras.</li>
<li><b>Tipo:</b> mismo perfil, mismo largo y mismo corte (recto o diagonal). Se numera una sola vez para las dos variantes: un tipo común tiene la misma marca y el mismo código.</li>
<li><b>Marca corta</b> (planos y visor): perfil + número. <span class="mono">T160</span> tubo 160×160×4,8, <span class="mono">T80</span> tubo 80×80×4,75, <span class="mono">T50</span> tubo 50×50×3,2.</li>
<li><b>Código CAD:</b> <span class="mono">10.04.01.01.NN</span>, familia «Perfiles» del Bastidor (10.04.01), en el orden de la tabla.</li>
</ul></div>
<div class="box"><ul>
<li><b>Ejes del modelo:</b> X a lo largo del puente, Y vertical, Z transversal. +Z es el lado del redler y −Z el del contrapeso. Ruedas en x = ±1250 y z = ±750.</li>
<li><b>Largos:</b> entre nudos de ejes de RISA. El largo de corte sale del CAD.</li>
<li><b>Canasto:</b> soldado al carro (módulo .08.04 con la cara trasera de la torre). El conjunto Contrapeso (10.04.03) queda para las losas, las chapas de ajuste y la traba.</li>
<li><b>Tensores y cilindros</b> no son tubos: van en la tabla de vínculos de la regulación.</li>
</ul></div>
</div>
<div class="tbl" style="margin-top:10px"><table><thead><tr><th rowspan="2">Módulo</th><th rowspan="2">Código CAD</th><th rowspan="2">Qué es</th><th colspan="2">Tensores</th><th colspan="2">Pistón</th></tr><tr><th>Piezas</th><th>kg</th><th>Piezas</th><th>kg</th></tr></thead><tbody>{modrows}</tbody></table></div>
<p class="small">Los módulos se sueldan en taller. Las piezas «sueltas» se sueldan al armar el conjunto, porque unen módulos entre sí.</p>

<h3 style="margin-top:18px">Codificación de los perfiles (V10 final)</h3>
<p class="small">Un renglón por tipo de pieza. Tensores: {npz['T']} piezas, {fmt(kg['T'],0)} kg de tubo. Pistón: {npz['P']} piezas, {fmt(kg['P'],0)} kg. {len(T)} tipos entre las dos variantes.</p>
<div class="tbl"><table><thead><tr><th>Marca</th><th>Código CAD</th><th>Perfil</th><th>Largo [mm]</th><th>Corte</th><th>Cant. Tensores</th><th>Cant. Pistón</th><th>kg Tensores</th><th>kg Pistón</th><th>Módulo</th><th>Barras de RISA</th></tr></thead><tbody>
{rows}</tbody></table></div>
<h3 style="margin-top:18px">Vínculos de la regulación</h3>
<div class="tbl"><table class="small"><thead><tr><th>Barra RISA</th><th>Variante</th><th>Pieza</th><th>En RISA</th><th>Axial (×ν), todas las combinaciones</th></tr></thead><tbody>
<tr><td class="mono">M104 · M105</td><td>Tensores</td><td>Tensor G-6313 1″ × 6″ (cortos)</td><td>Barra Ø16,6 articulada</td><td>Tracción 13,3 a 31,1 kN (III-5a)</td></tr>
<tr><td class="mono">M131 · M132</td><td>Tensores</td><td>Tensor G-6313 ¾″ × 18″ (largos)</td><td>Barra Ø16,6 articulada</td><td>Tracción 2,3 a 10,2 kN (III-5a)</td></tr>
<tr><td class="mono">M131 · M132</td><td>Pistón</td><td>Cilindro Moro 70008, trabado en servicio</td><td>Barra Ø38,1 articulada</td><td>Tracción 19,1 a 43,3 kN (III-5a)</td></tr>
</tbody></table></div>

<h2 id="union">Unión regulable con el redler</h2>
{VU}{JC}
<h2 id="testera">Testera del carro y accionamiento</h2>
{TC}
<h2 id="contrapeso-v10">Contrapeso, vuelco y motores con la V10 final</h2>
<p class="small">Reacciones de rueda de las dos corridas V10 finales (exportación de texto, tabla de reacciones por combinación). Script <span class="mono">carro/motores_v10.py</span>. Orden de magnitud: falta la memoria.</p>
<div class="tbl"><table class="small"><thead><tr><th>Chequeo</th><th>Tensores</th><th>Pistón</th><th>Criterio</th></tr></thead><tbody>
<tr><td>Rueda menos cargada, vuelco VU-III5a (lado del contrapeso, z = −750)</td><td class="n">1,07 kN</td><td class="n">0,70 kN</td><td>Sin despegue con 35 kN de contrapeso: no se puede bajar.</td></tr>
<tr><td>Fuerza de traslación, casos I y II sin la excavación (carro quieto al excavar)</td><td class="n">5,20 kN</td><td class="n">5,17 kN</td><td>|ΣF<sub>X</sub>|/ν + 0,03 ΣP/ν (ISO 5049-1 §3.2.5 b)</td></tr>
<tr><td>Potencia por motor (2 motores, η 0,7, 20 m/min)</td><td class="n">1,24 kW</td><td class="n">1,23 kW</td><td>Motor de 1,5 kW (IEC 90L)</td></tr>
<tr><td>Con la excavación adentro (lado seguro)</td><td class="n">7,42 kN · 1,77 kW</td><td class="n">7,39 kN · 1,76 kW</td><td>Pediría 2,2 kW (IEC 100L)</td></tr>
<tr><td>Adherencia, 2 motrices en z = +750</td><td class="n">μ 0,071</td><td class="n">μ 0,070</td><td>≤ 0,25 (ISO 5049-1 §3.3.4). Un motor por testera pide 0,27–0,44: no verifica.</td></tr>
</tbody></table></div>

<h2 id="cad">Paquete para el CAD y pendientes</h2>
{PAQ}
<div class="box small"><b>Pendientes del proyecto:</b> (1) cargar este redler (carro V10 final) en el modelo integrado y recorrer el puente; (2) verificación integral de todo el proyecto, resistencia y fatiga; (3) memoria de barras del carro con el code check de la V10 final; (4) pasar M104/M105 a barra Ø22,3 (tensor 1″) en RISA.</div>

<h2 id="antecedentes-hist" style="margin-top:28px">Antecedentes (no rigen)</h2>
<p class="averif" role="note"><b>VIGENCIA</b> · Todo lo que sigue es anterior a la V10 final del 17/12: estructuras V5 a V8, opciones de regulación con pivote arriba, unión Rev. 1, testera de noviembre, contrapeso y vuelco con el modelo integrado. Se conserva como registro; no se usa para diseñar.</p>
<details class="hist"><summary>Abrir los antecedentes (estructura V8, regulación 16–17/12, uniones y testera de noviembre, contrapeso del 2/12, vuelco con el modelo integrado)</summary>
{OLD1}{OLD2}{OLD4}{OLD5}{OLD3}
</details>
'''
A=A[:i_est]+NEW+A[i_end:]
# header
A=re.sub(r'<div class="sub">.*?</div>','<div class="sub">Puente cinta · redler de cangilones R01 (4,4 m, 45 kN) · 4 × Demag DRS-M 200 · RISA-3D V10 final (Tensores y Pistón) · ISO 5049-1 + CIRSOC · 18/12/2026</div>',A,count=1,flags=re.S)
# visor de estructura: reemplazar script viejo
i=A.index('const E5='); s=A.rfind('<script>',0,i); e=A.index('</script>',i)
A=A[:s]+'<script>\n'+E5JS+'\n'+A[e:]
# jdata: tubos de la V10 final, con la variante
seen={}
for v in 'TP':
    for p in D[v]['P']:
        k=(tuple(round(c) for c in p['a']),tuple(round(c) for c in p['b']))
        if k in seen: seen[k][4]+=v
        else: seen[k]=[f't{len(seen)}',r1(p['a']),r1(p['b']),int(SK[p['shp']]),v]
i=A.index('<script id="jdata" type="application/json">')+len('<script id="jdata" type="application/json">'); e=A.index('</script>',i)
Q=json.loads(A[i:e]); Q['tubes']=list(seen.values()); A=A[:i]+json.dumps(Q,ensure_ascii=False)+A[e:]
def rep(o,n):
    global A
    assert A.count(o)==1,(o[:70],A.count(o)); A=A.replace(o,n)
rep("a:[s*640,ANC[1],ANC[0]]","a:[s*612.5,3700,-350]")
rep("a:[s*640,4000,-750]","a:[s*612.5,4400,-350]")
rep("for(const n of ACT)if(TB[n])TB[n].visible=md=='rev1';","for(const t of Q.tubes)TB[t[0]].visible=md=='rev1'||t[4].includes(md=='ten'?'T':'P');")
open(F,'w',encoding='utf-8').write(A); print('ok',len(A))
