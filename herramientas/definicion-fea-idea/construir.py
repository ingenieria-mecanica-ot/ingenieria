"""Arma index.html y reglas.md de cada definicion (fea, idea) desde su reglas.json, que es la fuente unica. Uso: python construir.py"""
import json, re
from pathlib import Path
A = Path(__file__).resolve().parent; svg = (A.parents[1] / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_text(); svg = svg[svg.index('<svg'):]
E = dict(fede='Regla del responsable', aprobada='Aprobada', norma='Ya vigente', propuesta='PROPUESTA, sin aprobar')
PL = {'fea': 'fea-uniones', 'idea': 'idea-statica-uniones'}
for d in ('fea', 'idea'):
    j = json.loads((A / d / 'reglas.json').read_text()); ids = {f"{t['id']}-{i}" for t in j['temas'] for i, _ in enumerate(t['r'], 1)} | {f"C-{c['id']}-{i}" for c in j['controles'] for i, _ in enumerate(c['f'], 1)}
    for r in re.findall(r'\b(?:C-)?[A-Z]{3}-\d+\b', json.dumps(j['errores'] + j['definir'], ensure_ascii=False)): assert r in ids, (d, r)
    for t in j['temas']: assert all(len(r) == 4 and r[0] in E for r in t['r']), (d, t['id'])
    for g in j['graficos'] + j['modelo']: assert not g[0] or list((A / d / 'img').glob(g[0] + '.*')), (d, g[0])
    j['img'] = {p.stem: p.name for p in (A / d / 'img').iterdir()}
    h = (A / 'plantilla.html').read_text().replace('%%LOGO%%', svg).replace('%%TITULO%%', j['titulo']).replace('%%DATOS%%', json.dumps(j, ensure_ascii=False).replace('</', '<\\/')); assert '%%' not in h; (A / d / 'index.html').write_text(h)
    m = [f"# {j['titulo']}", f"\nGenerado por `construir.py` desde `reglas.json` ({j['fecha']}). No editar a mano.\n", j['idea'], '\n## Pasos'] + [f'{i}. **{p[0]}.** {p[1]} Puerta: {p[2]} ({p[3].lower()}).' for i, p in enumerate(j['pasos'], 1)]
    for t in j['temas']: m += [f"\n## {t['t']}"] + [f"- **{t['id']}-{i}** ({E[r[0]]}) {r[1]} Motivo: {r[2]} Fuente: {r[3]}." for i, r in enumerate(t['r'], 1)]
    m += ['\n## Controles'] + [f"- **C-{c['id']}-{i}** {f[0]}. Límite: {f[1]} ({f[2]})." for c in j['controles'] for i, f in enumerate(c['f'], 1)]
    m += ['\n## Qué se lee'] + [f'- **{x[0]}:** {x[1]}. Para: {x[2]}. Contra: {x[3]}.' for x in j['lecturas']] + ['\n## Gráficos'] + [f'- **{g[1]}.** {g[2]} Mirar: {g[3]} Evita: {g[4]}' for g in j['graficos']]
    m += ['\n## Cuándo parar y preguntar'] + ['- ' + x for x in j['parar']] + ['\n## Qué se entrega'] + [f'- **{x[0]}:** {x[1]}' for x in j['entrega']] + ['\n## Por definir'] + [f'- **{x[0]}.** {x[1]} Propuesta: {x[2]}' for x in j['definir']]
    [q.write_text('\n'.join(m) + '\n') for q in (A / d / 'reglas.md', A.parents[1] / PL[d] / 'skills' / PL[d] / 'reglas.md')]; print(d, len(ids), 'reglas y controles', len(h) // 1024, 'KB')
