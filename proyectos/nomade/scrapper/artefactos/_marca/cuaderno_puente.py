"""Pasa el cuaderno de diseño del puente a la plantilla de estilo única (solo estilo).
Uso: python3 cuaderno_puente.py <html_original> <html_salida>
No toca contenido técnico ni números: cambia paleta, tipografía, encabezado (logo + franjas
verdes), marcador de h2 y agrega la leyenda A VERIFICAR (D-30)."""
import sys
from comun import Doc, CSS_COMUN, MARCA, AVERIF

src, dst = sys.argv[1], sys.argv[2]
d = Doc(open(src, encoding='utf8').read())
rep = d.rep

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
dark_new = '--bg:#15191d;--paper:#1d2329;--ink:#e7eaec;--muted:#9aa4ad;--line:#323a42;--accent:#80c342;--steel:#7fb0de;--steel-soft:#1f3347;--weld:#ef7a4f;--weld-soft:#3a261c;--piece:#ef7a4f;--ok:#5cc28a;--warn:#e3aa4a;--bad:#ef7d70;--view:#252c33;color-scheme:dark'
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
section h2{display:flex;align-items:center;gap:10px}
section h2::before{content:"";flex:none;width:6px;height:22px;background:var(--accent);border-radius:1px}
'''+CSS_COMUN+'''</style>

<div class="wrap">''')
rep('<header>\n  <p class="tag">Recuperadora de arena · puente móvil con redler</p>',
    '<header>\n  ' + MARCA + '\n  ' + AVERIF + '\n  <p class="tag">Recuperadora de arena · puente móvil con redler</p>')

# 5. Fórmulas en LaTeX (MathJax). Mismos símbolos y valores; solo cambia cómo se escriben.
HTML = [
 ('(cargas × ν)', r'(cargas \(\times\,\nu\))'),
 ('e = 2 · (c0 / 10 250) · 1850', r'\(e = 2\cdot\dfrac{c_0}{10\,250}\cdot 1850\)'),
 ('K = 0,65 y L promedio', r'\(K = 0{,}65\) y \(L\) promedio'),
 ('cargas variables (excavación, arena, inercias) × ν_k', r'cargas variables (excavación, arena, inercias) \(\times\,\nu_k\)'),
 ('ν_k sobre lo variable', r'\(\nu_k\) sobre lo variable'),
 ('(×ν)', r'(\(\times\,\nu\))'),
 ('10.9 pretensado a 0,7 Rp. N_a = 0,1 · Rp · As / φ (φ de la Tabla 15', r'10.9 pretensado a \(0{,}7\,R_p\). \(N_a = 0{,}1\,R_p\,A_s/\varphi\) (\(\varphi\) de la Tabla 15'),
 ('ya multiplicado por ν.', r'ya multiplicado por \(\nu\).'),
 ('admisible ISO Tabla 10 × ν = 169 MPa', r'admisible ISO Tabla 10 \(\times\,\nu = 169\ \mathrm{MPa}\)'),
 ('L = 20 500 mm. Secciones', r'\(L = 20\,500\ \mathrm{mm}\). Secciones'),
 ('E = 200 GPa', r'\(E = 200\ \mathrm{GPa}\)'),
 ('Una carga a distancia e del eje', r'Una carga a distancia \(e\) del eje'),
 ('(P/2 a cada reticulado) más un par de torsión T = P·e.', r'(\(P/2\) a cada reticulado) más un par de torsión \(T = P\,e\).'),
 ('b = 1500 mm entre reticulados', r'\(b = 1500\ \mathrm{mm}\) entre reticulados'),
 ('de los reticulados, P/2 + P·e/b. Cerrada: flujo de corte de Bredt q = T / 2A con A = b·h; cada reticulado toma q·h = P·e/2b',
  r'de los reticulados, \(P/2 + P\,e/b\). Cerrada: flujo de corte de Bredt \(q = T/2A\) con \(A = b\,h\); cada reticulado toma \(q\,h = P\,e/2b\)'),
 ('L/h = 20,5 / 1,85 ≈ 11, del lado favorable del rango habitual L/10 a L/15', r'\(L/h = 20{,}5/1{,}85 \approx 11\), del lado favorable del rango habitual \(L/10\) a \(L/15\)'),
 ('I ≈ A_cs·A_ci / (A_cs + A_ci) · h²', r'\(I \approx \dfrac{A_{cs}\,A_{ci}}{A_{cs}+A_{ci}}\,h^2\)'),
 ('δ+ y δ−', r'\(\delta^+\) y \(\delta^-\)', 3),
 ('cargas × ν (1,5 / 1,33 / 1,2)', r'cargas \(\times\,\nu\) (1,5 / 1,33 / 1,2)'),
 ('(γ del grupo', r'(\(\gamma\) del grupo'),
 ('porque γ escala', r'porque \(\gamma\) escala'),
 ('(k ≈ 24 mm, N = 0): J.10.2 Rn ≈ 197 kN; J.10.3 φRn ≈ 132 kN', r'(\(k \approx 24\ \mathrm{mm},\ N = 0\)): J.10.2 \(R_n \approx 197\ \mathrm{kN}\); J.10.3 \(\varphi R_n \approx 132\ \mathrm{kN}\)'),
 ('(It del HEB 140 ≈ 20 cm⁴)', r'(\(I_t\) del HEB 140 \(\approx 20\ \mathrm{cm^4}\))'),
 ('It ≈ 770 cm⁴', r'\(I_t \approx 770\ \mathrm{cm^4}\)'),
 ('(e ≈ 56 mm)', r'(\(e \approx 56\ \mathrm{mm}\))'),
 ('Tramo cajón + cartela pasante (e = 0)', r'Tramo cajón + cartela pasante (\(e = 0\))'),
 ('par F·e con e ≈ 56 mm (F = 30 kN → ≈ 1,7 kNm)', r'par \(F\,e\) con \(e \approx 56\ \mathrm{mm}\) (\(F = 30\ \mathrm{kN} \rightarrow\ \approx 1{,}7\ \mathrm{kN\,m}\))'),
 ('k_v = 5 + 5/(a/h)²', r'\(k_v = 5 + \dfrac{5}{(a/h)^2}\)'),
 ('τ = (σ1 − σ2)/2 supera τ_cr', r'\(\tau = (\sigma_1 - \sigma_2)/2\) supera \(\tau_{cr}\)'),
 ('τ_cr ≈ 11,5 MPa', r'\(\tau_{cr} \approx 11{,}5\ \mathrm{MPa}\)', 2),
 ('(τ_cr ∝ t², unos', r'(\(\tau_{cr} \propto t^2\), unos'),
 ('τ_cr', r'\(\tau_{cr}\)', 2),
 ('g = 10 mm', r'\(g = 10\ \mathrm{mm}\)'),
 ('g ≥ t1 + t2', r'\(g \ge t_1 + t_2\)', 2),
 ('g ≈ 12 mm', r'\(g \approx 12\ \mathrm{mm}\)'),
 ('(g = 0)', r'(\(g = 0\))'),
 ('(β = 1)', r'(\(\beta = 1\))'),
 ('(L ≥ 4w, U = 1 − x̄/L)', r'(\(L \ge 4w,\ U = 1 - \bar{x}/L\))'),
 ('−0,55 ≤ e/H ≤ 0,25', r'\(-0{,}55 \le e/H \le 0{,}25\)'),
 ('U = |σ_max| / σ_D', r'\(U = |\sigma_{max}|/\sigma_D\)', 2),
 ('(caso I, sin ν)', r'(caso I, sin \(\nu\))'),
 ('esa clase y ese κ. U > 1 no cumple', r'esa clase y ese \(\kappa\). \(U > 1\) no cumple'),
 ('σ_D clase C, Fe 360, κ = −1', r'\(\sigma_D\) clase C, Fe 360, \(\kappa = -1\)'),
 ('0,9 &lt; U ≤ 1', r'\(0{,}9 \lt U \le 1\)', 2),
 ('U ≤ 0,9<', r'\(U \le 0{,}9\)<'),
 ('(U ≤ 0,8)', r'(\(U \le 0{,}8\))'),
 ('divididas por ν_I = 1,5; σ_D de las tablas', r'divididas por \(\nu_I = 1{,}5\); \(\sigma_D\) de las tablas'),
 ('(σ_D ≈ 100–160)', r'(\(\sigma_D \approx 100\text{–}160\))'),
 ('U ≤ 0,69', r'\(U \le 0{,}69\)'),
 ('ranura de t + 3 mm', r'ranura de \(t + 3\ \mathrm{mm}\)'),
 ('η = 0,955', r'\(\eta = 0{,}955\)'),
 ('(L/h ≈ 11)', r'(\(L/h \approx 11\))'),
 ('e = 0,25·H', r'\(e = 0{,}25\,H\)'),
 ('(curvas σ_D leídas', r'(curvas \(\sigma_D\) leídas'),
]
JS = [
 ('`φPn ${', r'`\\(\\varphi P_n\\) ${'),
 ('`τ ${fmt(tau', r'`\\(\\tau\\) ${fmt(tau'),
 ('`U ${fmt(U,2)}', r'`\\(U\\) ${fmt(U,2)}'),
 ('"φPn "+', r'"\\(\\varphi P_n\\) "+'),
 ('"KL/r (K 0,65)"', r'"\\(KL/r\\) (\\(K\\) 0,65)"'),
 ('(β = b/B ≤ 0,85)', r'(\\(\\beta = b/B \\le 0{,}85\\))'),
 ('g ≥ t1 + t2 = 9,5 mm', r'\\(g \\ge t_1 + t_2 = 9{,}5\\ \\mathrm{mm}\\)'),
 ('−0,55 ≤ e/H ≤ 0,25. El momento M = ΣF·e', r'\\(-0{,}55 \\le e/H \\le 0{,}25\\). El momento \\(M = \\Sigma F\\,e\\)'),
 ('L ≥ 4w, U = 1 − x̄/L', r'\\(L \\ge 4w,\\ U = 1 - \\bar{x}/L\\)'),
 ('(g ≥ t1 + t2)', r'(\\(g \\ge t_1 + t_2\\))'),
 ('L ≥ 4w', r'\\(L \\ge 4w\\)'),
 ('(β = 1)', r'(\\(\\beta = 1\\))'),
 ('β = 1:', r'\\(\\beta = 1\\):'),
 ('σ_D clase C (Fe 360, κ = −1)', r'\\(\\sigma_D\\) clase C (Fe 360, \\(\\kappa = -1\\))'),
 ('σ_D clase C (κ = −1)', r'\\(\\sigma_D\\) clase C (\\(\\kappa = -1\\))', 2),
 ('(σ_D clase C κ = −1: 101)', r'(\\(\\sigma_D\\) clase C, \\(\\kappa = -1\\): 101)'),
 ('U ≤ 0,77', r'\\(U \\le 0{,}77\\)'),
 ('K3 ≤ 0,69', r'K3 \\(\\le 0{,}69\\)'),
 ('U ≤ 0,78', r'\\(U \\le 0{,}78\\)'),
]
d.rep_en('<div class="wrap">', '<script src=', HTML)
d.rep_en('<script src=', None, JS)
d.fin_body()
open(dst, 'w', encoding='utf8').write(d.s)
print('ok', len(d.s))
