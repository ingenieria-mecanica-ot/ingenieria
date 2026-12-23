"""Arma index.html y reglas.md (el texto que lee el plugin) con reglas.json y el modelo de ejemplo. Uso: python construir.py "modelo.r3d" """
import base64
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
SKILL = REPO / 'solidworks-estructural/skills/relevar-estructura'
sys.path.insert(0, str(SKILL))
from leer_r3d import leer, piezas  # noqa: E402

N, S, M = leer(sys.argv[1])
en_alcance = lambda m: m['conjunto'] and not m['conjunto'].startswith('3_')
Z, iguales = piezas(N, [m for m in M if en_alcance(m)])
tipos = {(z['perfil'], round(z['largo'])) for z in Z}
assert (len(Z), len(tipos), iguales) == (351, 42, 49), 'Cambió el modelo: revisar los números citados en reglas.json'
modelo = dict(n=[[round(c, 1) for c in p[1:]] for p in N],
              z=[[z['a'], z['b'], z['conjunto'], z['perfil'], round(z['largo']), z['barras']] for z in Z],
              f=[[m['a'], m['b'], m['id'], m['conjunto']] for m in M if not en_alcance(m)])
logo = base64.b64encode((REPO / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_bytes()).decode()
reglas = json.loads((SKILL / 'reglas.json').read_text(encoding='utf-8'))
md = ['# Reglas de modelado', '', f'Generado desde `reglas.json` ({reglas["fecha"]}). No editar a mano. Todas son inviolables, salvo las marcadas PROPUESTA: esas no se aplican sin preguntar.']
for t in reglas['temas']:
    md += ['', f'## {t["t"]}', ''] + [f'- **{t["id"]}-{i}.** {"PROPUESTA, sin aprobar: " if r[0] == "propuesta" else ""}{r[1]}' for i, r in enumerate(t['r'], 1)]
(SKILL / 'reglas.md').write_text('\n'.join(md).replace('\\(', '`').replace('\\)', '`').replace('{,}', ',').replace('\\,', ' ') + '\n', encoding='utf-8')
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
h = (AQUI / 'plantilla.html').read_text(encoding='utf-8')
h = h.replace('%%LOGO%%', logo).replace('%%MODELO%%', js(modelo))
h = h.replace('%%REGLAS%%', js(reglas))
(AQUI / 'index.html').write_text(h, encoding='utf-8')
print(len(h), 'caracteres')
