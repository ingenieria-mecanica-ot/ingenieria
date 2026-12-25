"""Reordena el artefacto «Carro del redler» (regla de Fede, 20 dic): un tema una vez, en su lugar,
sin lo superado (lo histórico queda en la historia de git del repo).
Corta por los elementos de primer nivel de div.wrap (el cuerpo es plano) y rearma en orden.
Uso: python artefacto_reordenar.py ../artefactos/carro-redler/index.html
"""
import json, re, sys, os
F = sys.argv[1]
A = open(F, encoding='utf-8').read()
H = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(H, 'testera_final.json'), encoding='utf-8'))


def at(txt, start=0):
    """Posición del elemento de primer nivel que contiene el texto (su '<' inicial)."""
    i = A.index(txt, start)
    return A.rfind('\n<', 0, i + 1) + 1 if not A.startswith('<', i) else i


def blk(a, b):
    return A[at(a):at(b)]


fin = A.rfind('</div>', 0, A.index('<script>\n/* Contrapeso regulable'))
P = {  # tramos que quedan (texto de inicio, texto de inicio del siguiente tramo)
    'header': A[at('<header>'):at('<h2 id="estructura"')],
    'estructura': blk('<h2 id="estructura"', '<details class="hist"'),
    'rev19': blk('<h2 id="rev19"', '<h2 id="detalle"'),
    'cil': blk('Cilindro Moro 70008 (63,5', 'Grados de libertad a liberar en RISA'),
    'jcad': blk('<h3 id="jcad"', '<h3 id="tcad"'),
    'union': blk('<h3 id="d-union"', '<h3 id="d-canasto"'),
    'eje': blk('<h3 id="d-eje"', '<h3 id="d-accion"'),
    'motor': blk('<h3 id="d-accion"', '<h3 id="d-garra"'),
    'contrapeso': blk('<h2 id="contrapeso"', '<h2 id="regulacion"'),
    'canasto': blk('<h3 id="d-canasto"', '<h3 id="jprop"'),
    'cpv10': blk('<h3 id="contrapeso-v10"', '<h2 id="dimv10"'),
    'r01': blk('<h2>Uniones carro–redler', '<h3 id="jvis"'),
    'vuelco': blk('<h2>Vuelco y reacciones de rueda', '<h2 id="contrapeso"'),
    'vuelco7': A[at('Vuelco con el puente flexible (modelo integrado'):fin],
    'dim': blk('<h2 id="dimv10"', '<h2 id="rev19"'),
    'reco': blk('<h2>Recomendaciones sobre el redler', '<h2>Testera del carro: DRS 200'),
}
for k, v in P.items():
    assert len(v) > 200, k
tail = A[fin:]
tail_ok = tail  # se filtra al final, cuando se conoce el cuerpo nuevo
c = lambda v: str(v).replace('.', ',')
filas = ''.join(f"<tr><td class=\"mono\">{p['codigo']}</td><td>{p['pieza']}</td><td class=\"n\">{p['cant']}</td><td class=\"n\">{c(p['t'])}</td><td class=\"n\">{c(p['ancho'])} × {c(p['largo'])}</td><td class=\"n\">{c(p['kg'])}</td><td>{p['estado']}</td></tr>" for p in T['piezas'])
ESTADO = f'''<h2 id="estado">Estado del carro (20/12)</h2>
<p class="averif" role="note"><b>A VERIFICAR</b> · Nada de esta página está cerrado: la verificación integral (resistencia y fatiga) la hace el responsable con las corridas finales de RISA.</p>
<div class="tbl"><table><thead><tr><th>Tema</th><th>Dónde está</th><th>Qué falta</th></tr></thead><tbody>
<tr><td>Estructura y regulación</td><td>CAD V3 (Tensores y Pistón), RISA V14 armado con los pesos del CAD</td><td>Elegir Tensores o Pistón; correr RISA</td></tr>
<tr><td>Testera</td><td>Propuesta: {c(round(2 * T['x_fin'], 1))} mm, garras entre ruedas, {T['total_kg']:.0f} kg con motores (hoy 604)</td><td>Cálculo de espesores; pasar al CAD</td></tr>
<tr><td>Tolva</td><td>⅛″ soldada con planchuelas, ≈ 42 kg (hoy 73)</td><td>Pasar al CAD</td></tr>
<tr><td>Eje estriado</td><td>Cubo del DRS ≈ Ø50 × 36 (medido del STEP), Lentax Ø50</td><td>Norma del estriado del cubo (Demag)</td></tr>
<tr><td>Puente con el carro nuevo</td><td>RISA V22 (14 modelos) armados, HEB120 F-24</td><td>Correr RISA (necesita al responsable en la PC)</td></tr>
</tbody></table></div>
<p class="small">Cambios para el CAD: <span class="mono">carro/CAMBIOS-CAD.md</span> del repo. Pesos medidos del CAD V3: estructura 740 kg (Tensores) / 641 kg (Pistón), testeras 979 kg, contrapeso 3593 kg.</p>
'''
TESTERA = f'''<h2 id="testera">Testera del carro (propuesta 20/12)</h2>
<p class="averif" role="note"><b>A VERIFICAR</b> · Geometría HOY medida del STEP V3; espesores marcados «a verificar» sin calcular todavía. Fuente: <span class="mono">carro/testera_final.py</span>.</p>
<div class="tbl"><table><thead><tr><th></th><th>HOY (CAD V3)</th><th>PROPUESTA</th></tr></thead><tbody>
<tr><td>Largo</td><td>3400 (puntas en x = ±1700)</td><td>{c(round(2 * T['x_fin'], 1))}: la chapa de extremo ⅜″ apoya contra el lateral del bloque y hace de diafragma</td></tr>
<tr><td>Garras antivuelco</td><td>En las puntas, x 1440–1700, PL 1″</td><td>Entre columna y rueda, x {T['x_garra'][0]:.0f}–{T['x_garra'][1]:.0f}, PL ⅝″ (labio: σ 140 MPa, uso 0,59 con la fuerza de la V19)</td></tr>
<tr><td>Ala superior</td><td>PL ½″ × 180 en todo el largo (60 kg)</td><td>PL ¼″ entre x = ±950 e insertos de ½″ soldados a tope en las puntas (bloque y taco de diagonal enteros encima); taco de columna 28,6 para compensar el escalón</td></tr>
<tr><td>Fijación del bloque DRS (variante B)</td><td>Pernos laterales Ø35</td><td>4 M16 arriba y pernos laterales Ø35 con holgura y suplementos; apriete: M16 primero, laterales después</td></tr>
<tr><td>Nervios internos</td><td>Diafragmas a los lados de cada bloque</td><td>Además en x = 0 y bajo cada taco de columna (x = ±612,5)</td></tr>
<tr><td>Soporte del motor</td><td>Base 22,3, placa ⅝″</td><td>Base ½″, placa ⅜″ y nervio ¼″ entre ambas</td></tr>
<tr><td>Peso (lado motores, con 2 motores de 55 kg)</td><td>604 kg</td><td>{T['total_kg']:.0f} kg</td></tr>
</tbody></table></div>
<h3>Piezas de la testera (lado motores)</h3>
<div class="tbl"><table><thead><tr><th>Código</th><th>Pieza</th><th>Cant.</th><th>t (mm)</th><th>Ancho × largo (mm)</th><th>kg</th><th>Estado</th></tr></thead><tbody>{filas}</tbody></table></div>
'''
TOLVA = '''<h2 id="tolva">Tolva del carro (20/12)</h2>
<div class="tbl"><table><thead><tr><th></th><th>HOY</th><th>PROPUESTA</th></tr></thead><tbody>
<tr><td>Paredes TV1, TV2, TV3</td><td>PL ¼″</td><td>PL ⅛″, mismo contorno, soldada (sin plegados)</td></tr>
<tr><td>Rigidez de bordes</td><td>—</td><td>Planchuela 1″ × ⅛″ de canto por afuera, bordes superior e inferior</td></tr>
<tr><td>Orejas TV4</td><td>PL ⅜″</td><td>Igual, con plaquita ⅛″ entre oreja y pared</td></tr>
<tr><td>Peso</td><td>73 kg</td><td>≈ 42 kg</td></tr>
</tbody></table></div>
<p class="small">Soldado: puntear todo primero; esquinas por afuera con filete de 3 mm en tramos salteados; planchuelas salteadas.</p>
'''
hdr = P['header'].replace('RISA-3D V10 final (Tensores y Pistón) · ISO 5049-1 + CIRSOC · 18/12/2026', 'CAD V3 y RISA V14 (Tensores y Pistón) · ISO 5049-1 + CIRSOC · 20/12/2026')
rev = P['rev19'].replace('Revisión de los CAD del 19/12 (Tensores y Pistones) con la RISA V12', 'Regulación de la punta: Tensores o Pistón (CAD 19/12, RISA V12)')
est = P['estructura'].replace('Estructura del carro (RISA V10 final, 17/12)', 'Estructura del carro (RISA V10 final, 17/12; V14 con los pesos del CAD)')
out = (A[:at('<header>')] + hdr + ESTADO + est + rev + P['cil'] + P['jcad'] + P['union'] + TESTERA
       + P['motor'] + P['eje'] + TOLVA + P['contrapeso'] + P['canasto'] + P['cpv10'] + P['r01']
       + P['vuelco'] + P['vuelco7'] + P['dim'] + P['reco'])
# fuera los scripts de visores que se fueron: todos los id que leen faltan en el cuerpo nuevo
cuerpo = re.sub(r'<script.*?</script>', '', out, flags=re.S)
def vivo(m):
    ids = {a or b for a, b in re.findall(r"\$\('([\w-]+)'\)|getElementById\('([\w-]+)'\)", m.group(0))}
    return m.group(0) if not ids or any(f'id="{i}"' in cuerpo for i in ids) else ''
out += re.sub(r'<script>(?:(?!</script>).)*?</script>', vivo, tail_ok, flags=re.S)
for a, b in (('>5. Unión regulable con el redler<', '>Enganches de la unión regulable<'), ('>3. Motorreductor y ménsula de reacción (2)<', '>Motorreductor y ménsula de reacción (2)<'),
             ("const box=$('v'),vmsg=$('vmsg'),info=$('info');", "const nd=()=>document.createElement('div');const box=$('v')||nd(),vmsg=$('vmsg')||nd(),info=$('info')||nd();  /* visor general V5 retirado: la gráfica de vuelco sigue */"),
        ('>2. Eje estriado (2, fabricación propia)<', '>Eje estriado (2, fabricación propia)<'), ('>6. Canasto y contrapeso (35 kN)<', '>Canasto y contrapeso (35 kN)<')):
    assert out.count(a) == 1, a
    out = out.replace(a, b)
open(F, 'w', encoding='utf-8').write(out)
print(len(A), '->', len(out))
