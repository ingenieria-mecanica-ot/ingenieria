"""Arma index.html desde cuerpo.html; conserva el estilo, el logo y el botón de tema que ya trae index.html. Uso: python3 construir.py"""
import re
from pathlib import Path
H = Path(__file__).resolve().parent; c = (H / 'index.html').read_text(encoding='utf-8')
css = re.search(r'<style>(.*?)</style>', c, re.S)[1].split('/* carro V8 */')[0]; assert '/* tablas y fichas */' in css  # testera-carro/construir.py corta ahí
logo = re.search(r'<img class="logo"[^>]*>', c)[0]; tema = [s for s in re.findall(r'<script>.*?</script>', c, re.S) if "getElementById('tema')" in s][0]
b = (H / 'cuerpo.html').read_text(encoding='utf-8').replace('@@LOGO@@', logo); assert '@@' not in b
(H / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Carro del redler</title>
<style>{css}/* carro V8 */
#msg{{position:absolute;inset:0;display:grid;place-items:center;color:var(--muted)}}
td.n{{white-space:nowrap}}.leyenda{{font-size:13px;gap:14px}}.leyenda i{{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px}}
figure{{margin:12px 0}}figure img{{display:block;width:100%;height:auto;background:#fff;border:1px solid var(--line);border-radius:8px}}figcaption{{font-size:13px;color:var(--muted);margin-top:6px}}
.wrap li{{max-width:72ch;margin-bottom:5px}}a{{color:var(--accent)}}
@media(max-width:640px){{#v{{height:420px}}}}
</style></head>
<body>
{b}
<script src="lib/three.min.js"></script><script src="lib/OrbitControls.js"></script><script src="lib/mallas-v8.js"></script>
{tema}
<script>{(H / 'visor.js').read_text(encoding='utf-8')}</script>
</body></html>
''', encoding='utf-8')
