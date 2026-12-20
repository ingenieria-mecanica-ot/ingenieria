"""Inserta (o reemplaza) en el artefacto del carro la sección «Dimensionamiento aproximado con RISA V10» desde dim_v10.json,
y marca en el selector de la unión regulable cuál opción mecánica queda y cuáles se descartan (Fede, 18/12).
Uso: python3 art_dim_v10.py ../artefactos/carro-redler/index.html [V14]
Con V14 lee dim_v14.json (python3 dim_v10.py V14) y titula la sección con esa corrida."""
import json, os, re, sys, html
H = os.path.dirname(os.path.abspath(__file__))
f = sys.argv[1]; A = open(f, encoding='utf-8').read()
V = sys.argv[2] if len(sys.argv) > 2 else 'V10'
d = json.load(open(os.path.join(H, f'dim_{V.lower()}.json'), encoding='utf-8'))
FE = {'V10': 'V10 final (Tensores y Pistón, exportación .txt del 17/12)', 'V14': 'V14 (Tensores y Pistón, con los pesos del CAD; exportación .txt del 20/12)'}[V]
c = lambda x, n=2: '—' if x is None else (f'{x:.{n}f}'.replace('.', ',') if isinstance(x, (int, float)) else html.escape(re.sub(r'(?<![\d.])(?!10\.9|8\.8)(\d+)\.(\d)', r'\1,\2', str(x))))
TIT = {'1': 'Sujeción, apoyo y unión motor–testera', '2': 'Eje estriado tipo F para la rueda Demag', '3': 'Antivuelco', '4': 'Testera',
       '5': 'Bridas de unión de la estructura', '6': 'Cartelas (pies de columnas y diagonales sobre la testera)',
       '7': 'Placas de enganche con los 4 bulones del fabricante y perno pivote', '8': 'Unión tensor–estructura', '9': 'Unión pistón–estructura',
       '10': 'Estructura en general (code check de RISA)'}
o = ['<!--DIM-V10-->', f'<h2 id="dimv10">Dimensionamiento aproximado con RISA {V}</h2>',
     '<div class="averif"><b>CONTIENE SUPUESTOS A VERIFICAR.</b> Dimensionamiento aproximado para cerrar el CAD; las memorias formales se hacen en su hilo. '
     f'Esfuerzos de RISA {FE}, tal como salen, sin modelos propios. Punta del redler apoyada = 0 (D-CR7). '
     'Cada chequeo usa una sola combinación: la que lo gobierna. ISO 5049-1 rige: valor de RISA (×ν) contra la resistencia sin dividir; '
     'bulones pretensados por §6.3 (μ = 0,3 sin granallar, νT 1,4 / 1,25 / 1,1, F = 155 kN M20 y 99 kN M16, Na de la tabla 16). '
     'Supuestos: material del perno pivote (Rp0,2 ≥ 225 MPa) y del eje (Rp0,2 ≥ 235 MPa); Rp0,2 640 MPa del bulón 8.8 y alto de chavetero DIN 6885 sin leer la norma; '
     'reparto elástico del grupo de 4 bulones con la fuerza perpendicular al brazo (conservador, sin efecto palanca); anillo del ojo por método simplificado; '
     'colisos de la traba fuera de la tabla 12 de la ISO.</div>',
     '<p class="small"><b>Hallazgo que cambia el diseño:</b> en el agarre inferior (pivote) el ojo queda a 200 mm del centro de los 4 M20 del fabricante y la torsión F·e '
     'hace deslizar la unión; en el superior tampoco alcanza el rozamiento (usos en la tabla 7). <b>Propuesta, en los dos agarres y en las dos opciones:</b> dos topes PL ¾″ × 150 soldados a la placa de enganche, apoyados con laina '
     'contra dos cantos opuestos de la placa ⅝″ del fabricante. Toman el corte y la torsión por contacto y los M20 quedan para la tracción. '
     'La torsión igual llega a la placa del fabricante y a su soldadura al redler: hay que pasarle estas fuerzas.</p>']
items = {}
for r in d['filas']: items.setdefault(r['item'], []).append(r)
for k in ['7', '8', '9', '1', '2', '3', '4', '5', '6', '10']:
    rows = items.get(k, [])
    if not rows: continue
    peor = max((r['uso'] or 0) for r in rows)
    o.append(f'<details{" open" if peor > 1 or k in ("7",) else ""}><summary><b>{k}. {TIT[k]}</b> · uso máximo {c(peor)}'
             f'{" · <b style=color:#e24b4a>NO VERIFICA sin la propuesta</b>" if peor > 1 else ""}</summary>')
    o.append('<div class="tw"><table class="tbl small"><thead><tr><th>Chequeo</th><th>Variante</th><th>Combinación</th><th>RISA ×ν</th><th>Sin ν</th>'
             '<th>Resistencia</th><th>Unidad</th><th>Uso</th><th>Estado</th><th>Origen</th><th>Nota</th></tr></thead><tbody>')
    for r in rows:
        st = r['estado']; col = '#e24b4a' if 'NO' in st or 'DESPEGA' in st or 'falta' in st else '#1d9e75'
        o.append(f'<tr><td>{c(r["chequeo"])}</td><td>{c(r["var"])}</td><td>{c(r["comb"])}</td><td>{c(r["dem_nu"],1)}</td><td>{c(r["dem"],1)}</td>'
                 f'<td>{c(r["cap"],1)}</td><td>{c(r["unidad"])}</td><td>{c(r["uso"])}</td><td style="color:{col}"><b>{c(st)}</b></td>'
                 f'<td>{c(r["ref"])}</td><td>{c(r["nota"])}</td></tr>')
    o.append('</tbody></table></div></details>')
p = d['peso']
if V == 'V14': o.append('<details open><summary><b>11. Peso y puente con este carro</b></summary>'
         f'<p class="small">Acero de tubo del carro: Tensores {p["T"]["tubo"]} kg y Pistón {p["P"]["tubo"]} kg; con la testera de cajón {p["T"]["con_cajon"]} y {p["P"]["con_cajon"]} kg, más los 2 motorreductores ({p["T"]["motores"]} kg). '
         'El puente se corrió con este carro (RISA V22, 14 modelos, 20/12): ninguna barra pasa de 1. La más cargada es el HEB120 del riel (M428), 0,794 con Tensores y 0,789 con Pistón (V19: +5 % de compresión y +7 % de flexión). '
         'Dentro del modelo del puente la viga transversal 80×80 del carro llega a 0,905 con Tensores y 0,576 con Pistón. Flecha del puente 18,5 mm; rueda del puente más cargada 152 kN ×ν. Tablas: <span class="mono">carro/resultados_v14_v22/</span>.</p></details>')
else: o.append('<details open><summary><b>11. Peso y recálculo del puente</b></summary>'
         f'<p class="small">El modelo integrado del puente (RISA V19_V2) tiene el carro con <b>{d["integrado_kg"]} kg</b> de tubo (tubos 120×120×6,35, 80×80×6,35 y 50×50×4,75, mismos ejes que la V10). '
         f'Con la V10 final: Tensores {p["T"]["tubo"]} kg de tubo y Pistón {p["P"]["tubo"]} kg; con la testera de cajón armado que embute el bloque DRS, {p["T"]["con_cajon"]} y {p["P"]["con_cajon"]} kg; '
         f'más los 2 motorreductores Lentax ({p["T"]["motores"]} kg), que el integrado no tiene. '
         f'Diferencia: +{(p["T"]["con_cajon"] + p["T"]["motores"] - d["integrado_kg"]) * 9.81 / 1000:.1f} kN (Tensores) y +{(p["P"]["con_cajon"] + p["P"]["motores"] - d["integrado_kg"]) * 9.81 / 1000:.1f} kN (Pistón), '
         'contra unos 87 kN de carro, redler (45 kN) y contrapeso (35 kN). El cambio es chico (2–3 %), pero el reparto entre ruedas y la rigidez del carro cambian: '
         '<b>queda pendiente recorrer el puente con este carro</b> (pedido de Fede, 17/12), corrida que solo puede hacer Fede.</p></details>')
o.append('<!--/DIM-V10-->')
sec = '\n'.join(o)
if '<!--DIM-V10-->' in A:
    A = re.sub(r'<!--DIM-V10-->.*?<!--/DIM-V10-->', lambda m: sec, A, flags=re.S)
else:
    k = A.index('Detalle de componentes para el CAD (V10 final)'); k = A.rfind('<h', 0, k)
    A = A[:k] + sec + '\n' + A[k:]
# selector de la unión regulable: una sola opción mecánica, el resto descartadas (Fede, 18/12)
if 'Descartadas 18/12' not in A and 'lbl">Antecedentes<' in A:
  old = A[A.index('<div class="row"><span class="lbl">Antecedentes</span><span class="small">(pivote en el agarre superior)</span>'):]
  old = old[:old.index('</div>') + 6]
  b = dict(re.findall(r'(<button data-jo="(\w+)">[^<]*</button>)', old)[i][::-1] for i in range(len(re.findall(r'<button data-jo="(\w+)">', old))))
  nuevo = ('<div class="row"><span class="lbl">Mecánica</span><span class="small">(alternativa: colisos en arco y tornillo de empuje)</span>' + b['5A'] + '</div>'
         '<div class="row"><span class="lbl">Descartadas 18/12</span><span class="small">(pivote arriba; ver DESCARTES)</span>'
         + ''.join(b[k] for k in ('rev1', '5E', '5Ep', '5F', '5H', '5B', '5C')) + '</div>')
  A = A.replace(old, nuevo)
open(f, 'w', encoding='utf-8').write(A)
print('ok', len(A))
