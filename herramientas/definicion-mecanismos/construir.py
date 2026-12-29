"""Arma index.html y reglas.md desde reglas.json. La página usa el estilo, los dibujos y el guardado de respuestas de ../definicion-verificacion. Uso: python3 construir.py [carpeta]; con ../definicion-piezas arma la de piezas generales."""
import json, re, sys
from pathlib import Path
M = Path(__file__).resolve().parent; A = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else M; V = M.parent / 'definicion-verificacion'; RAIZ = M.parents[1]
svg = (RAIZ / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_text(); svg = svg[svg.index('<svg'):]
j = json.loads((A / 'reglas.json').read_text()); esq = (A / 'esquemas.js').read_text(); npt = len(j['definir'])
j['celdas'] = [[a, b.replace('%%NPT%%', str(npt)), c] for a, b, c in j['celdas']]
for c in j['casos']: assert re.search(rf'^{c["id"]}:', esq, re.M) and all(len(x) == 5 for x in c['c']), c['id']
for t in j['temas']: assert all(len(r) == 4 and r[0] in ('fede', 'ok', 'norma') for r in t['r']), t['id']
b = (V / 'plantilla.html').read_text()
i, k, z = b.index("\n['flujo',"), b.index('if(!D.length)S.shift();'), b.index('</body>')
h = b[:i + 1] + (M / 'secciones.js').read_text() + b[k:z] + b[z:]
for x, y in [("'φ'", "'Límite y cita'"), ("ver('cartela');TEN.arranca('tubo');", f"ver('{j['casos'][0]['id']}');TEN.arranca('eje');"), ("norma:['Ya vigente'", "norma:['Norma o libro'"), ("['ok','Aprobadas'],['norma','Ya vigentes']", "['norma','Norma o libro']"),
             ("ok:['Resuelto','p-ok']", "ok:['Con procedimiento','p-ok']"), ('<b>Fatiga</b>', '<b>Fatiga y desgaste</b>'), ('Barra o apoyo', 'Pieza vecina'), ('</i>Cordón</span>', '</i>Zona crítica</span>'), ('<span><i style="background:var(--ink)"></i>Bulón</span>', ''), ("pasos:'Cálculo'", "pasos:'El orden'"), ("quien:'Quién verifica'", "quien:'Con qué'")]:
    assert h.count(x) == 1, (x, h.count(x)); h = h.replace(x, y)
viejo = (V / 'esquemas.js').read_text()
h = (h.replace('%%LOGO%%', svg).replace('%%TITULO%%', j['titulo'].split(':')[0]).replace('%%ESQUEMAS%%', viejo[:viejo.index('const ESQ=')] + esq).replace('%%TENSIONES%%', (V / 'tensiones.js').read_text())
     .replace('%%DATOS%%', json.dumps(j, ensure_ascii=False).replace('</', '<\\/')))
assert '%%' not in h; (A / 'index.html').write_text(h)
m = [f"# {j['titulo']}", f"\nGenerado por `construir.py` desde `reglas.json` ({j['fecha']}). No editar a mano.\n", j['idea'], '\n## El orden'] + [f'{n}. **{e[0]}.** {e[1]} Para pasar: {e[2].lower()}.' for n, e in enumerate(j['pasos'], 1)]
m += ['\n## Con qué se calcula cada pieza', '| Pieza | Se dimensiona con | Se controla con | Por qué |', '|---|---|---|---|'] + ['| ' + ' | '.join(e) + ' |' for e in j['quien']]
if 'clases' in j: m += ['\n## Clase de servicio (CMAA 70-2015, 4.8.2, tablas 4.13.3-3 y 4.11.1-2)', '| Clase | Horas | Sm | Kwl mínimo | Kc |', '|---|---|---|---|---|'] + ['| ' + ' | '.join(e) + ' |' for e in j['clases']]
for c in j['casos']: m += [f"\n## {c['t']}", f"- Reconocer: {c['rec']}", f"- Fuerzas: {c['rep']}", f"- Dimensionar: {c['dim']}"] + [f"- {x[1] or 'Además'}. {x[2]}: {x[3]} ({x[4]})" for x in c['c']] + [f"- Fatiga y desgaste: {c['fat']}", f"- Ejemplo: {c['ej']}", f"- Cuidado: {c['ojo']}"]
for t in j['temas']: m += [f"\n## {t['t']}"] + [f"- **{t['id']}-{n}** {r[1]} Motivo: {r[2]} Fuente: {r[3]}." for n, r in enumerate(t['r'], 1)]
comun = json.loads((V / 'reglas.json').read_text())
for t in comun['temas']:
    if t['id'] in ('MEM', 'ESQ'): m += [f"\n## {t['t']} (común a las tres skills)"] + [f"- **{t['id']}-{n}** {r[1]} Motivo: {r[2]} Fuente: {r[3]}." for n, r in enumerate(t['r'], 1)]
m += ['\n## Lectura de tensiones (' + comun['tensiones']['fuente'] + ')'] + [f'- {x}' for x in comun['tensiones']['r']]
m += ['\n## Las cuentas'] + [f'- **{x[0]}.** $' + x[1] + f'$. {x[2]}' for x in j['formulas']]
m += ['\n## Se para y se pregunta'] + [f'- {x}' for x in j['parar']]
m += (['\n## Por definir: hasta que haya respuesta, se usa la propuesta y se declara como supuesto'] if npt else []) + [f'- **{d[0]}. {d[2]}.** {d[3]} Propuesta: {d[4]}' for d in j['definir']]
(RAIZ / 'plugin/skills' / j['skill'] / 'reglas.md').write_text('\n'.join(m) + '\n'); print(len(j['casos']), 'casos,', npt, 'por definir,', len(h) // 1024, 'KB')
