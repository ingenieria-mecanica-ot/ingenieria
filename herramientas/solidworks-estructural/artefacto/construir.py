"""Arma index.html con reglas.json y el modelo de ejemplo. Uso: python construir.py "modelo.r3d" """
import base64
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from leer_r3d import leer, unir  # noqa: E402

N, S, M = leer(sys.argv[1])
assert (len(M), len(unir(N, M))) == (656, 413), 'Cambió el modelo: revisar los números citados en reglas.json'
modelo = dict(n=[[round(c, 1) for c in p[1:]] for p in N],
              m=[[m['id'], m['a'], m['b'], m['conjunto'], m['perfil'], m['giro'], round(m['largo'], 1), m['material']] for m in M])
logo = base64.b64encode((AQUI.parents[2] / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_bytes()).decode()
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
h = (AQUI / 'plantilla.html').read_text(encoding='utf-8')
h = h.replace('%%LOGO%%', logo).replace('%%MODELO%%', js(modelo))
h = h.replace('%%REGLAS%%', js(json.loads((AQUI.parent / 'reglas.json').read_text(encoding='utf-8'))))
(AQUI / 'index.html').write_text(h, encoding='utf-8')
print(len(h), 'caracteres')
