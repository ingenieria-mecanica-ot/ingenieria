"""Arma index.html y el reglas.md de las skills verificacion-uniones y verificacion-piezas desde reglas.json, que es la fuente unica. Uso: python3 construir.py"""
import json, re
from pathlib import Path
A = Path(__file__).resolve().parent; RAIZ = A.parents[1]; svg = (RAIZ / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_text(); svg = svg[svg.index('<svg'):]
j = json.loads((A / 'reglas.json').read_text()); esq = (A / 'esquemas.js').read_text()
ids = {f"{t['id']}-{i}" for t in j['temas'] for i, _ in enumerate(t['r'], 1)}; npt = len(j['definir'])
for e in j['errores']: assert e[3] in ids, e
for s in j['superpone']: assert s[3] in ids or 1 <= int(s[3].split()[-1]) <= npt, s
for c in j['casos']: assert re.search(rf'^{c["id"]}:', esq, re.M) and all(len(x) == 5 for x in c['c']), c['id']
for t in j['temas']: assert all(len(r) == 4 and r[0] in ('fede', 'ok', 'norma') for r in t['r']), t['id']
h = (A / 'plantilla.html').read_text().replace('%%LOGO%%', svg).replace('%%TITULO%%', j['titulo'].split(':')[0]).replace('%%ESQUEMAS%%', esq).replace('%%TENSIONES%%', (A / 'tensiones.js').read_text()).replace('%%DATOS%%', json.dumps(j, ensure_ascii=False).replace('</', '<\\/'))
assert '%%' not in h; (A / 'index.html').write_text(h)
def md(titulo, casos, temas, extra=()):
    m = [f"# {titulo}", f"\nGenerado por `construir.py` desde `reglas.json` ({j['fecha']}). No editar a mano.\n", j['idea'], '\n## Flujo'] + [f'{i}. **{e[0]}: {e[1].lower()}.** {e[2]} Para pasar: {e[3]}. Vuelve atrás si: {e[4]}.' for i, e in enumerate(j['flujo'], 1)] + ['\n## Quién verifica'] + [f'- **{e[0]}**: {e[1]}. {e[2]}.' for e in j['quien']] + ['\n## Factores'] + [f'- **{e[0]}**: {e[1]}. Lo pone: {e[2]}. Se aplica: {e[3]}. No se aplica: {e[4]}.' for e in j['factores']]
    m += list(extra)
    for c in casos: m += [f"\n## Caso: {c['t']} ({c['g'].lower()}, {c['e']})", f"- Reconocer: {c['rec']}", f"- Reparto: {c['rep']}", f"- Dimensionar: {c['dim']}"] + [f'- {x[0]}. {x[1]}: {x[2]} ({x[3]}; φ {x[4]})' for x in c['c']] + [f"- Fatiga: {c['fat']}", f"- Cuidado: {c['ojo']}"]
    for t in temas: m += [f"\n## {t['t']}"] + [f"- **{t['id']}-{i}** {r[1]} Motivo: {r[2]} Fuente: {r[3]}." for i, r in enumerate(t['r'], 1)]
    m += ['\n## El 0.93 del espesor', j['espesor']['lead']] + [f'- {e[0]}: {e[1]}. {e[2]}.' for e in j['espesor']['normas']] + [f'- {e[0]}: {e[1]}.' for e in j['espesor']['donde']]
    return m + (['\n## Por definir'] if npt else []) + [f'- **{d[0]}. {d[2]}.** {d[3]} Propuesta: {d[4]}' for d in j['definir']]
pasos = ['\n## Cálculo, paso a paso'] + [f'{i}. **{p[0]}.** {p[1]} Puerta: {p[2]}.' for i, p in enumerate(j['pasos'], 1)]
barra = ['\n## Factores en una barra (M272 del puente)'] + [f'- {e[0]}: {e[1]}. {e[2]}.' for e in j['cadena']]
tension = ['\n## Lectura de tensiones (' + j['tensiones']['fuente'] + ')'] + [f'- {x}' for x in j['tensiones']['r']]
P = RAIZ / 'plugin/skills'; de = lambda g: [c for c in j['casos'] if c['g'] == g]
(P / 'verificacion-uniones/reglas.md').write_text('\n'.join(md('Uniones: forma de trabajo', de('Unión'), j['temas'], pasos)) + '\n')
(P / 'verificacion-piezas/reglas.md').write_text('\n'.join(md('Piezas: forma de trabajo', de('Pieza'), [t for t in j['temas'] if t['id'] not in ('REP', 'SOL', 'BUL')], barra + tension)) + '\n')
print(len(ids), 'reglas,', len(j['casos']), 'casos,', npt, 'por definir,', len(h) // 1024, 'KB')
