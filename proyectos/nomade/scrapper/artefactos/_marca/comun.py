"""Piezas comunes para pasar artefactos de Nómade a la plantilla de estilo única.
Solo estilo: no tocan texto técnico ni números (las fórmulas se reescriben en LaTeX
con los mismos símbolos y valores)."""
import base64, pathlib

REPO = pathlib.Path(__file__).resolve().parents[5]
LOGO = base64.b64encode((REPO / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_bytes()).decode()
LOGO_IMG = f'<img class="logo" alt="Laurus" src="data:image/svg+xml;base64,{LOGO}">'
BOTON_TEMA = '<button id="tema" type="button" aria-label="Cambiar tema claro u oscuro">Tema oscuro</button>'
AVERIF = ('<p class="averif" role="note"><b>A VERIFICAR (D-30)</b> · Resultados anteriores a las corridas RISA V19. '
          'Todo lo calculado acá queda a verificar hasta recalcularlo con V19 bajo las normas de trabajo 2.0.</p>')
# Encabezado: barra de marca (logo a la izquierda, selector de tema a la derecha) arriba de todo.
MARCA = '<div class="marca">' + LOGO_IMG + BOTON_TEMA + '</div>'
CSS_COMUN = '''header .marca{display:flex;justify-content:space-between;align-items:center;gap:16px;margin:0 0 10px}
header .logo{height:46px;width:auto;background:#fff;border-radius:6px;padding:3px 8px}
#tema{font-size:12px;padding:3px 9px}
.averif{border:1px solid var(--warn);border-left:4px solid var(--warn);color:var(--warn);background:color-mix(in srgb,var(--warn) 8%,var(--panel,var(--paper)));border-radius:6px;padding:8px 12px;font-size:13.5px;margin:0 0 14px}
.averif b{font-family:var(--font-display,var(--f-disp));letter-spacing:.04em}
mjx-container{color:inherit}
'''
# Selector de tema (plantilla §6)
JS_TEMA = r'''<script>{const r=document.documentElement,b=document.getElementById('tema'),
 osc=()=>r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches,
 txt=()=>b.textContent=osc()?'Tema claro':'Tema oscuro';
 b.addEventListener('click',()=>{r.dataset.theme=osc()?'light':'dark';txt();});txt();}</script>
'''
# MathJax 3 SVG para páginas que no lo tenían; se re-tipografía lo que los controles reescriben.
JS_HOOK = r'''<script>{let t=0;const tp=()=>{clearTimeout(t);t=setTimeout(()=>{if(window.MathJax&&MathJax.typesetPromise)MathJax.typesetPromise().catch(()=>{});},60);};
 ['input','change','click'].forEach(e=>document.addEventListener(e,tp));}</script>
'''
JS_MJ = JS_HOOK + r'''<script>window.MathJax={tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},svg:{fontCache:'global'}};</script>
<script async src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js"></script>
'''

class Doc:
    def __init__(self, s): self.s = s
    def rep(self, old, new, n=1):
        c = self.s.count(old)
        assert c == n, (old[:70], c)
        self.s = self.s.replace(old, new)
    def rep_en(self, a, b, pares):
        """Reemplaza solo entre los marcadores a y b (p. ej. el HTML o el script)."""
        i = self.s.index(a); j = self.s.index(b, i) if b else len(self.s)
        seg = self.s[i:j]
        for old, new, *n in pares:
            c = seg.count(old)
            assert c == (n[0] if n else c) and c >= 1, (old[:70], c)
            seg = seg.replace(old, new)
        self.s = self.s[:i] + seg + self.s[j:]
    def fin_body(self, mathjax=True):
        """mathjax=True: carga MathJax; 'hook': la página ya lo carga, solo se re-tipografía al interactuar."""
        js = JS_TEMA + (JS_MJ if mathjax is True else JS_HOOK if mathjax == 'hook' else '')
        i = self.s.rindex('</body>') if '</body>' in self.s else len(self.s)
        self.s = self.s[:i] + js + self.s[i:]
