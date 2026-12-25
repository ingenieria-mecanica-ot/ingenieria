# Actualiza EN SU LUGAR el artefacto del carro (versión del commit 4437432, 17/12 23:33) a la V10 final, sin sacar ni mover
# contenido: visor de estructura V10 con Tensores/Pistón, codificación V10 (la V8 queda plegada en su misma sección),
# visor de la unión con los tubos de la V10, textos al día, tabla de motores/vuelco y detalle de componentes.
# Fede, 18/12 23:56: «vuelve a antes de que te pida ACTUALIZAR; ESO TENÍAS QUE HACER, ACTUALIZAR NADA MÁS».
# Uso: python3 artefacto_v10_actualizar.py base.html salida.html  (necesita scratchpad/piezas_v10.json de piezas_v10.py)
import json, re, sys, collections, os
H = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/-home-user/b9f6bf06-58a4-558d-adcd-e89518929e38/scratchpad/'
A = open(sys.argv[1], encoding='utf-8').read()
D = json.load(open(S + 'piezas_v10.json'))
DET = open(os.path.join(H, 'detalle_componentes.html'), encoding='utf-8').read()


def rep(o, n):
    global A
    assert A.count(o) == 1, (o[:80], A.count(o)); A = A.replace(o, n)


MOD = {'A': ['10.04.01.08.01', 'Pórtico de ruedas +Z'], 'B': ['10.04.01.08.02', 'Pórtico de ruedas −Z'], 'C': ['10.04.01.08.03', 'Cara frontal de la torre'],
       'E': ['10.04.01.08.04', 'Canasto y cara trasera de la torre'], 'D': ['suelta', 'Arriostres de la torre y apoyos del agarre superior'], 'F': ['suelta', 'Largueros y puntales']}
SK = {'160X160X4.8': '160', '80X80X4.75': '80', '50X50X3.2': '50'}
DESC = {'160X160X4.8': 'Tubo 160×160×4,8 (pasa a cajón armado, detalle 1)', '80X80X4.75': 'Tubo 80×80×4,75', '50X50X3.2': 'Tubo 50×50×3,2'}
fmt = lambda x, d: f"{x:,.{d}f}".replace(',', 'X').replace('.', ',').replace('X', '.')
r1 = lambda a: [round(c, 1) for c in a]
E5 = {'V': {v: dict(P=[dict(c=p['code'], cad=p['cad'], m=p['mod'], s=SK[p['shp']], a=r1(p['a']), b=r1(p['b']), r='+'.join(p['mems']), L=round(p['L']), cut='recto' if p['recto'] else 'diagonal') for p in D[v]['P']],
                    R=[[r1(a), r1(b)] for a, b in D[v]['R']], V=[dict(lab=x['lab'], shp=x['shp'], a=r1(x['a']), b=r1(x['b'])) for x in D[v]['V']]) for v in 'TP'}, 'MOD': MOD}
kg = {v: sum(p['kg'] for p in D[v]['P']) for v in 'TP'}; npz = {v: len(D[v]['P']) for v in 'TP'}
T = collections.OrderedDict()
for v in 'TP':
    for p in D[v]['P']:
        r = T.setdefault(p['code'], dict(cad=p['cad'], shp=p['shp'], L=round(p['L']), rec=p['recto'], n={'T': 0, 'P': 0}, kg={'T': 0, 'P': 0}, mods=set(), mem=set()))
        r['n'][v] += 1; r['kg'][v] += p['kg']; r['mods'].add(p['mod']); r['mem'].add('+'.join(p['mems']))
T = collections.OrderedDict(sorted(T.items(), key=lambda kv: kv[1]['cad']))
rows = ''.join(f"<tr><td class='mono'>{c}</td><td class='mono'>{r['cad']}</td><td>{DESC[r['shp']]}</td><td class='n'>{fmt(r['L'],0)}</td><td>{'recto' if r['rec'] else 'diagonal'}</td><td class='n'>{r['n']['T'] or '—'}</td><td class='n'>{r['n']['P'] or '—'}</td><td class='n'>{fmt(r['kg']['T'],1) if r['n']['T'] else '—'}</td><td class='n'>{fmt(r['kg']['P'],1) if r['n']['P'] else '—'}</td><td>{', '.join(sorted(r['mods']))}</td><td class='mono small'>{' · '.join(sorted(r['mem'],key=lambda s:int(s.split('+')[0][1:])))}</td></tr>\n" for c, r in T.items())
modrows = ''.join(f"<tr><td><b>{k}</b></td><td class='mono'>{v[0]}</td><td>{v[1]}</td>" + ''.join(f"<td class='n'>{sum(p['mod']==k for p in D[x]['P'])}</td><td class='n'>{round(sum(p['kg'] for p in D[x]['P'] if p['mod']==k))}</td>" for x in 'TP') + "</tr>" for k, v in MOD.items())
E5JS = open(os.path.join(H, 'visor_estructura_v10.js')).read().replace('__DATA__', json.dumps(E5, separators=(',', ':'), ensure_ascii=False))

# ---- 1. sección Estructura: visor y tablas V10 en su lugar; lo de la V8 queda plegado dentro de la misma sección
i_est = A.index('<h2 id="estructura"'); k = A.index('Regulación de altura de la punta: cilindros de montaje'); i_r16 = A.rfind('<h3', 0, k)
OLD1 = A[i_est:i_r16]
a = OLD1.index('<section class="viewer" aria-label="Visor 3D de la estructura V8"'); b = OLD1.index('</section>', a) + 10
OLD1 = OLD1[:a] + OLD1[b:]
OLD1 = re.sub(r'<h2 id="estructura">(.*?)</h2>', r'<h3 style="margin-top:6px">\1</h3>', OLD1, count=1, flags=re.S)
NEW = f'''<h2 id="estructura">Estructura del carro (RISA V10 final, 17/12)</h2>
<p class="averif" role="note"><b>A VERIFICAR</b> · Geometría y secciones de los modelos <span class="mono">Redler_V10 - Tensores</span> y <span class="mono">Redler_V10 - Piston</span> (exportación de texto del 17/12, 23:02). Despiece por script (<span class="mono">carro/piezas_v10.py</span>). Falta documentar en memoria la verificación de barras con el code check de esta corrida.</p>
<section class="viewer" aria-label="Visor 3D de la estructura V10" style="margin-top:14px">
<div class="row"><span class="lbl">Variante</span><button data-e5var="T" class="on">Tensores</button><button data-e5var="P">Pistón</button></div>
<div class="row" id="e5v"><span class="lbl">Vista</span><button data-e5v="gen" class="on">General</button><button data-e5v="fre">Frente (XY)</button><button data-e5v="lat">Lateral (ZY)</button><button data-e5v="pla">Planta (XZ)</button></div>
<div class="row" id="e5c"><span class="lbl">Color</span><button data-e5c="s" class="on">Perfil</button><button data-e5c="m">Módulo</button><button data-e5c="t">Tipo</button><button id="e5lb" style="margin-left:10px">Rótulos</button></div>
<div id="e5" style="position:relative;height:560px;border-radius:6px;background:var(--canvas);overflow:hidden;touch-action:none"><div class="msg" id="e5msg">Cargando…</div></div>
<div id="e5i" class="small" style="font-size:13.5px;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:8px 10px;min-height:44px">Pasá el mouse sobre una pieza para ver su marca, código CAD, perfil, largo, módulo y las barras de RISA que la forman.</div>
<div class="legend" id="e5lg"></div>
</section>
<div class="tbl" style="margin-top:10px"><table><thead><tr><th rowspan="2">Módulo</th><th rowspan="2">Código CAD</th><th rowspan="2">Qué es</th><th colspan="2">Tensores</th><th colspan="2">Pistón</th></tr><tr><th>Piezas</th><th>kg</th><th>Piezas</th><th>kg</th></tr></thead><tbody>{modrows}</tbody></table></div>
<h3 style="margin-top:18px">Codificación de los perfiles (V10 final)</h3>
<p class="small">Un renglón por tipo de pieza; un tipo común a las dos variantes tiene la misma marca y el mismo código. Tensores: {npz['T']} piezas, {fmt(kg['T'],0)} kg de tubo. Pistón: {npz['P']} piezas, {fmt(kg['P'],0)} kg (sin el módulo superior de la torre). {len(T)} tipos entre las dos.</p>
<div class="tbl"><table><thead><tr><th>Marca</th><th>Código CAD</th><th>Perfil</th><th>Largo [mm]</th><th>Corte</th><th>Cant. Tensores</th><th>Cant. Pistón</th><th>kg Tensores</th><th>kg Pistón</th><th>Módulo</th><th>Barras de RISA</th></tr></thead><tbody>
{rows}</tbody></table></div>
<h3 style="margin-top:18px">Vínculos de la regulación (V10 final)</h3>
<div class="tbl"><table class="small"><thead><tr><th>Barra RISA</th><th>Variante</th><th>Pieza</th><th>En RISA</th><th>Axial (×ν), todas las combinaciones</th></tr></thead><tbody>
<tr><td class="mono">M104 · M105</td><td>Tensores</td><td>Tensor G-6313 1″ × 6″ (cortos)</td><td>Barra Ø16,6 articulada (pasar a Ø22,3)</td><td>Tracción 13,3 a 31,1 kN (III-5a)</td></tr>
<tr><td class="mono">M131 · M132</td><td>Tensores</td><td>Tensor G-6313 1″ × 18″ (largos; propuesto en lugar de ¾″ × 18″)</td><td>Barra Ø16,6 articulada (pasar a Ø22,3)</td><td>Tracción 2,3 a 10,2 kN (III-5a)</td></tr>
<tr><td class="mono">M131 · M132</td><td>Pistón</td><td>Cilindro Moro 70008, trabado en servicio</td><td>Barra Ø38,1 articulada</td><td>Tracción 19,1 a 43,3 kN (III-5a)</td></tr>
</tbody></table></div>
<details class="hist" style="margin-top:12px"><summary>Despiece y codificación anteriores (V8, 16/12)</summary>
{OLD1}
</details>
'''
A = A[:i_est] + NEW + A[i_r16:]

# ---- 2. visor único de la unión, datos para el CAD y testera: textos al día (mismo lugar)
rep('<td><code>Redler_V9 - Tensores.r3d</code></td><td><code>Redler_V9 - Piston.r3d</code></td>', '<td><code>Redler_V10 - Tensores.r3d</code> (final, 17/12)</td><td><code>Redler_V10 - Piston.r3d</code> (final, 17/12)</td>')
i = A.index('<h3 id="jvis"'); k = A.index('<p class="small"><b>Recomendación:</b>', i); e = A.index('</p>', k) + 4
A = A[:k] + '<p class="small"><b>Corrida V10 final (17/12), esfuerzo axial de RISA (×ν):</b> los 4 tensores trabajan a tracción en las 68 combinaciones. M104/M105 (cortos): 13,3 a 31,1 kN, máximo en III-5a (uso 0,73 en el code check, barra Ø16,6). M131/M132 (largos): 2,3 a 10,2 kN. En la variante Pistón, cada cilindro: 19,1 a 43,3 kN de tracción, máximo en III-5a. <b>Recomendación:</b> tensores, con pretensado por encima de la mayor compresión que pueda aparecer fuera del modelo (choque, vibración). Los largos bajan a 2,3 kN: poco margen. Los cortos llevan 31,1/1,2 = 25,9 kN sin ν, más que la carga de trabajo del ¾″ (23,1 kN): van de 1″ y en RISA conviene pasarlos a barra Ø22,3. El cilindro tira 43,3/1,2 = 36,1 kN sin ν en servicio: lo toma la traba mecánica (D-CR1), no el aceite.</p>' + A[e:]
rep('>1 cilindro Moro 70008 por lado · pivote abajo<', '>Pistón (V10): 1 cilindro Moro 70008 por lado · pivote abajo<')
rep('>4 tensores arriba (2 por lado) · pivote abajo<', '>Tensores (V10): 4 tensores, 2 por lado · pivote abajo<')
rep('Largo (M131/M132): ¾″ × 18″', 'Largo (M131/M132): 1″ × 18″ (propuesto; antes ¾″ × 18″)')
rep('670–1096 mm; perno Ø16; abertura 24; WLL 2,36 t', '750–1168 mm; perno Ø22; abertura 31; WLL 4,54 t')
rep('Tensor largo: M131/M132 tienen uso 0,17; el ¾″ × 18″ cubre 865 mm (±27).', 'Tensor largo: M131/M132 tienen uso 0,17; el ¾″ × 18″ alcanzaba, pero el 1″ × 18″ (750–1168) también cubre 865 mm (±27) y deja una sola oreja (PL 1″, Ø23) y un solo perno en toda la unión.')
rep('<td>Propuesta: <b>cajón de 4 chapas de 4,75 mm, 160 × 160 exterior</b>', '<td><b>Cajón armado que embute los bloques DRS</b> (detalle 1 abajo; reemplaza al tubo 160 × 160 × 4,8 de la V10). Propuesta anterior (17/12): <b>cajón de 4 chapas de 4,75 mm, 160 × 160 exterior</b>')

# ---- 3. después de la testera (antes de la unión Rev. 1): motores y vuelco con la V10, y detalle de componentes
i_tc = A.index('<h3 id="tcad"'); k = A.index('Unión propuesta con regulación (Rev. 1', i_tc); i_r1 = A.rfind('<h3', 0, k)
MV = '''<h3 id="contrapeso-v10" style="margin:22px 0 8px">Contrapeso, vuelco y motores con la V10 final</h3>
<p class="small">Reacciones de rueda de las dos corridas V10 finales (exportación de texto, tabla de reacciones por combinación). Script <span class="mono">carro/motores_v10.py</span>. Orden de magnitud: falta la memoria.</p>
<div class="tbl"><table class="small"><thead><tr><th>Chequeo</th><th>Tensores</th><th>Pistón</th><th>Criterio</th></tr></thead><tbody>
<tr><td>Rueda menos cargada, vuelco VU-III5a (lado del contrapeso, z = −750)</td><td class="n">1,07 kN</td><td class="n">0,70 kN</td><td>Sin despegue con 35 kN de contrapeso: no se puede bajar.</td></tr>
<tr><td>Fuerza de traslación, casos I y II sin la excavación (carro quieto al excavar)</td><td class="n">5,20 kN</td><td class="n">5,17 kN</td><td>|ΣF<sub>X</sub>|/ν + 0,03 ΣP/ν (ISO 5049-1 §3.2.5 b)</td></tr>
<tr><td>Potencia por motor (2 motores, η 0,7, 20 m/min)</td><td class="n">1,24 kW</td><td class="n">1,23 kW</td><td>Motor de 1,5 kW (IEC 90L)</td></tr>
<tr><td>Con la excavación adentro (lado seguro)</td><td class="n">7,42 kN · 1,77 kW</td><td class="n">7,39 kN · 1,76 kW</td><td>Pediría 2,2 kW (IEC 100L)</td></tr>
<tr><td>Adherencia, 2 motrices en z = +750</td><td class="n">μ 0,071</td><td class="n">μ 0,070</td><td>≤ 0,25 (ISO 5049-1 §3.3.4). Un motor por testera pide 0,27–0,44: no verifica.</td></tr>
</tbody></table></div>
'''
A = A[:i_r1] + MV + DET + '\n' + A[i_r1:]

# ---- 4. encabezado, script del visor de estructura, tubos del visor de la unión
A = re.sub(r'<div class="sub">.*?</div>', '<div class="sub">Puente cinta · redler de cangilones R01 (4,4 m, 45 kN) · 4 × Demag DRS-M 200 · RISA-3D V10 final (Tensores y Pistón) · ISO 5049-1 + CIRSOC · 18/12/2026</div>', A, count=1, flags=re.S)
i = A.index('const E5='); s = A.rfind('<script>', 0, i); e = A.index('</script>', i)
A = A[:s] + '<script>\n' + E5JS + '\n' + A[e:]
seen = {}
for v in 'TP':
    for p in D[v]['P']:
        k = (tuple(round(c) for c in p['a']), tuple(round(c) for c in p['b']))
        if k in seen: seen[k][4] += v
        else: seen[k] = [f't{len(seen)}', r1(p['a']), r1(p['b']), int(SK[p['shp']]), v]
tag = '<script id="jdata" type="application/json">'
i = A.index(tag) + len(tag); e = A.index('</script>', i)
Q = json.loads(A[i:e]); Q['tubes'] = list(seen.values()); A = A[:i] + json.dumps(Q, ensure_ascii=False) + A[e:]
rep("a:[s*640,ANC[1],ANC[0]]", "a:[s*612.5,3700,-350]")
rep("a:[s*640,4000,-750]", "a:[s*612.5,4400,-350]")
rep("for(const n of ACT)if(TB[n])TB[n].visible=md=='rev1';", "for(const t of Q.tubes)TB[t[0]].visible=md=='rev1'||t[4].includes(md=='ten'?'T':'P');")
open(sys.argv[2], 'w', encoding='utf-8').write(A); print('ok', len(A))
