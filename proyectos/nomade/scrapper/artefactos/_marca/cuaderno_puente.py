"""Pasa el cuaderno de diseño del puente a la plantilla de estilo única (solo estilo).
Uso: python3 cuaderno_puente.py <html_original> <html_salida>
No toca contenido técnico ni números: cambia paleta, tipografía, encabezado (logo + franjas
verdes), marcador de h2 y agrega la leyenda A VERIFICAR (D-30)."""
import base64, pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[5]
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf8').read()
logo = base64.b64encode((REPO / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_bytes()).decode()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (old[:60], c)
    s = s.replace(old, new)

# 1. Tipografía: IBM Plex Sans Condensed reemplaza a Archivo Narrow
rep('family=Archivo+Narrow:wght@500;600&', 'family=IBM+Plex+Sans+Condensed:wght@500;600;700&')

# 2. Paleta: neutros acero + acento verde de marca. --steel / --weld siguen como colores de
#    estructura y de fuerzas de los diagramas (azul acero, naranja pieza).
rep('''  --bg:#f3f5f7; --paper:#ffffff; --ink:#18212b; --muted:#5a6573; --line:#d5dbe2;
  --steel:#2f5d8a; --steel-soft:#e3ecf5; --weld:#c8612b; --weld-soft:#f8e6dc;
  --ok:#2e7d4f; --bad:#b3362c; --view:#eef2f6;
  --f-disp:"Archivo Narrow","Arial Narrow",sans-serif; --f-body:"IBM Plex Sans",system-ui,sans-serif; --f-mono:"IBM Plex Mono",ui-monospace,monospace;''',
'''  --bg:#f4f5f3; --paper:#ffffff; --ink:#1d2329; --muted:#5d6670; --line:#d8dcd9;
  --accent:#0a6836; --brand-claro:#80c342; --brand-medio:#509642; --brand-oscuro:#0a6836;
  --steel:#2f5d8a; --steel-soft:#e3ecf5; --weld:#d85a30; --weld-soft:#f8e6dc; --piece:#d85a30;
  --ok:#2c7a4b; --warn:#9a6200; --bad:#b0372b; --view:#e9ebe7;
  --f-disp:"IBM Plex Sans Condensed","Arial Narrow",system-ui,sans-serif; --f-body:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif; --f-mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace;''')
dark_old = '--bg:#11161c;--paper:#18202a;--ink:#e6ebf0;--muted:#9aa6b3;--line:#2c3744;--steel:#7fb0de;--steel-soft:#1f3347;--weld:#e8875a;--weld-soft:#3a261c;--ok:#5cc28a;--bad:#ef7a6f;--view:#141b23;color-scheme:dark'
dark_new = '--bg:#15191d;--paper:#1d2329;--ink:#e7eaec;--muted:#9aa4ad;--line:#323a42;--accent:#f0c33c;--steel:#7fb0de;--steel-soft:#1f3347;--weld:#ef7a4f;--weld-soft:#3a261c;--piece:#ef7a4f;--ok:#5cc28a;--warn:#e3aa4a;--bad:#ef7d70;--view:#252c33;color-scheme:dark'
rep(dark_old, dark_new, 2)

# 3. Acentos de interfaz: verde de marca (los diagramas siguen con --steel)
rep('nav a:hover,nav a:focus-visible{color:var(--ink);border-left-color:var(--steel)', 'nav a:hover,nav a:focus-visible{color:var(--ink);border-left-color:var(--accent)')
rep('.tag{font:500 11px var(--f-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--steel)}',
    '.tag{font:600 12px var(--f-disp);letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}')
rep('.decision{background:var(--steel-soft);border-left:3px solid var(--steel);',
    '.decision{background:color-mix(in srgb,var(--accent) 7%,var(--paper));border-left:4px solid var(--accent);border-radius:0 6px 6px 0;')
rep('.row input[type=range]{grid-column:1/-1;width:100%;accent-color:var(--steel)}', '.row input[type=range]{grid-column:1/-1;width:100%;accent-color:var(--accent)}')
rep('.seg button[aria-pressed=true]{background:var(--steel);border-color:var(--steel);color:var(--paper)}',
    '.seg button[aria-pressed=true]{border-color:var(--piece);background:color-mix(in srgb,var(--piece) 14%,var(--paper));font-weight:600}')
rep('button:focus-visible{outline:2px solid var(--steel);', 'button:focus-visible{outline:2px solid var(--accent);')
rep('.ref{font:12px var(--f-mono);color:var(--steel)}', '.ref{font:12px var(--f-mono);color:var(--muted)}')
rep('th{font:500 12px var(--f-mono);color:var(--muted);text-transform:uppercase;letter-spacing:.05em}',
    'th{font:600 13px var(--f-disp);color:var(--muted);background:var(--bg)}')
rep('.w3row button.w3on{background:var(--steel);border-color:var(--steel);color:var(--paper)}',
    '.w3row button.w3on{border-color:var(--piece);background:color-mix(in srgb,var(--piece) 14%,var(--paper));font-weight:600}')
rep('.w3row input[type=range]{accent-color:var(--steel)}', '.w3row input[type=range]{accent-color:var(--accent)}')
rep('.pill{display:inline-block;font:500 12px var(--f-mono);padding:2px 8px;border-radius:99px}',
    '.pill{display:inline-block;font-size:11.5px;font-weight:600;padding:1px 8px;border-radius:10px;border:1px solid currentColor;white-space:nowrap}')

# 4. Encabezado con franjas verdes y logo; marcador verde en cada h2; leyenda D-30
rep('</style>\n\n<div class="wrap">', '''header{border-top:4px solid var(--accent);border-bottom:4px solid var(--accent);padding:14px 0}
header .brand{display:flex;justify-content:space-between;align-items:flex-start;gap:16px}
header .logo{height:58px;width:auto;flex:none;background:#fff;border-radius:6px;padding:4px 8px}
section h2{display:flex;align-items:center;gap:10px}
section h2::before{content:"";flex:none;width:6px;height:22px;background:var(--accent);border-radius:1px}
.averif{border:1px solid var(--warn);border-left:4px solid var(--warn);color:var(--warn);background:color-mix(in srgb,var(--warn) 8%,var(--paper));border-radius:6px;padding:8px 12px;font-size:13.5px;margin:0 0 14px}
.averif b{font-family:var(--f-disp);letter-spacing:.04em}
</style>

<div class="wrap">''')
rep('<header>\n  <p class="tag">Recuperadora de arena · puente móvil con redler</p>',
    '<header>\n  <p class="averif" role="note"><b>A VERIFICAR (D-30)</b> · Resultados anteriores a las corridas RISA V19. Todo lo calculado acá queda a verificar hasta recalcularlo con V19 bajo las normas de trabajo 2.0.</p>\n'
    f'  <div class="brand"><p class="tag">Recuperadora de arena · puente móvil con redler</p><img class="logo" alt="Laurus" src="data:image/svg+xml;base64,{logo}"></div>')

open(dst, 'w', encoding='utf8').write(s)
print('ok', len(s))
