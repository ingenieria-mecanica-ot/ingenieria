"""Pasa un artefacto de Nómade a la plantilla de estilo única (solo estilo).
Uso: python3 aplicar.py <nombre> <html_original> <html_salida>
- Acento verde de marca (#0a6836; #80c342 en tema oscuro). El amarillo viejo queda solo como color de
  resaltado en los dibujos (--hl), porque ahí es significado ("en amarillo: ...").
- Logo y selector de tema en el encabezado; leyenda A VERIFICAR (D-30).
- Fórmulas escritas como texto pasadas a LaTeX (latex_auto) + correcciones a mano por artefacto (MANUAL).
Las piezas de cada artefacto que no siguen la plantilla se ajustan en PROPIO."""
import re, sys
from comun import Doc, CSS_COMUN, MARCA, AVERIF
from latex_auto import convertir_doc

FUENTES = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">'
H2 = 'h2{display:flex;align-items:center;gap:8px}\nh2::before{content:"";flex:none;width:5px;height:1.15em;background:var(--accent);border-radius:1px}\n'

# Fórmulas que la regla automática no reconoce (texto exacto -> LaTeX). Dentro de <script> se
# duplican las barras solas.
MANUAL = {
 'comun': [
   ('g ≥ t1 + t2', r'\(g \ge t_1 + t_2\)'),
   ('δ+ y δ−', r'\(\delta^+\) y \(\delta^-\)'),
   ('Δσ', r'\(\Delta\sigma\)'),
 ],
 'caminos-carga': [
   ('Pn sinθ = Fy t²[2η/(1-β) + 4/√(1-β)]·Qf', r'\(P_n \sin\theta = F_y\,t^2\left[\dfrac{2\eta}{1-\beta} + \dfrac{4}{\sqrt{1-\beta}}\right] Q_f\)'),
   ('Ta = (F - Na)·μ·n/νT', r'\(T_a = (F - N_a)\,\mu\,n/\nu_T\)'),
   ('con Na = tracción admisible', r'con \(N_a\) = tracción admisible'),
   ('τ∥ = N/(4aL) = ${', r'\(\tau_\parallel = N/(4aL)\) = ${'),
   ('σwcp = √2·τ = ${', r'\(\sigma_{wcp} = \sqrt{2}\,\tau\) = ${'),
   ('σ⊥ = N/Aw ± M·(B/2)/Iw = ${f(R.E2.s_N)} ± ${f(R.E2.s_M)} MPa', r'\(\sigma_\perp = N/A_w \pm M\,(B/2)/I_w\) = ${f(R.E2.s_N)} ± ${f(R.E2.s_M)} MPa'),
   ('Ti = N/4 + M·y/Σy² = ${', r'\(T_i = N/4 + M\,y/\Sigma y^2\) = ${'),
   ('σwcp = ${', r'\(\sigma_{wcp}\) = ${'), ('τ∥ = ${', r'\(\tau_\parallel\) = ${'), ('σ⊥ = ${', r'\(\sigma_\perp\) = ${'),
   ('σw,all = 113 (tracción), 130 (compresión), τw,all = 113 MPa', r'\(\sigma_{w,all}\) = 113 (tracción), 130 (compresión), \(\tau_{w,all} = 113\ \mathrm{MPa}\)'),
   ('R = τa·Agv + σa·Ant', r'\(R = \tau_a\,A_{gv} + \sigma_a\,A_{nt}\)'),
   ('(0,6Fu -&gt; τa, Ubs·Fu -&gt; σa)', r'(\(0{,}6\,F_u \rightarrow \tau_a\), \(U_{bs}\,F_u \rightarrow \sigma_a\))'),
   ('σD(K4) = 44,8, σD(K3) = 76,4, τD = 96,6 MPa', r'\(\sigma_D(K4) = 44{,}8\), \(\sigma_D(K3) = 76{,}4\), \(\tau_D = 96{,}6\ \mathrm{MPa}\)'),
 ],
 'carro-redler': [
   ('φR<sub>n</sub>', r'\(\varphi R_n\)'),
 ],
 'cinta-puente': [
   ('σ<sub>D</sub>(κ = −1, clase B) ≈ 60 MPa', r'\(\sigma_D(\kappa = -1,\ \text{clase B}) \approx 60\ \mathrm{MPa}\)'),
   ('f(n) = 1,3(1+n)', r'\(f(n) = 1{,}3\,(1+n)\)'),
   ('K3(κ = −1) ≈ 61–63', r'K3 \((\kappa = -1) \approx 61\text{–}63\)'),
   ('τ<sub>D</sub>(−1) ≈ 85', r'\(\tau_D(-1) \approx 85\)'),
   ('±V<sub>y</sub>·sen 40°', r'\(\pm V_y \sin 40^\circ\)'),
 ],
 'vias-rodadura': [
   ("q<sub>ult</sub> = c'N<sub>c</sub>s<sub>c</sub>i<sub>c</sub> + γD N<sub>q</sub>s<sub>q</sub>i<sub>q</sub> + ½γB N<sub>γ</sub>s<sub>γ</sub>i<sub>γ</sub>",
    r"\(q_{ult} = c'\,N_c\,s_c\,i_c + \gamma D\,N_q\,s_q\,i_q + \tfrac12\,\gamma B\,N_\gamma\,s_\gamma\,i_\gamma\)"),
   ('N<sub>q</sub> = e<sup>π tanφ</sup> tan²(45+φ/2), N<sub>c</sub> = (N<sub>q</sub>−1) cotφ, N<sub>γ</sub> = 2(N<sub>q</sub>−1) tanφ',
    r'\(N_q = e^{\pi\tan\varphi}\tan^2(45+\varphi/2)\), \(N_c = (N_q-1)\cot\varphi\), \(N_\gamma = 2(N_q-1)\tan\varphi\)'),
   ('k = k<sub>s</sub>·B. Durmientes: k = k<sub>s</sub>·a·b / s.', r'\(k = k_s\,B\). Durmientes: \(k = k_s\,a\,b/s\).'),
   ('β = (k / 4EI)<sup>¼</sup>; largo de reparto ≈ π/β.', r'\(\beta = (k/4EI)^{1/4}\); largo de reparto \(\approx \pi/\beta\).'),
   ('w(x) = Σ P β/(2k) · e<sup>−βx</sup>(cos βx + sin βx)', r'\(w(x) = \Sigma\,P\,\dfrac{\beta}{2k}\,e^{-\beta x}(\cos\beta x + \sin\beta x)\)'),
   ('M(x) = Σ P/(4β) · e<sup>−βx</sup>(cos βx − sin βx)', r'\(M(x) = \Sigma\,\dfrac{P}{4\beta}\,e^{-\beta x}(\cos\beta x - \sin\beta x)\)'),
   ('p = k<sub>s</sub>·w (continuo) o p = k·s·w / (a·b)', r'\(p = k_s\,w\) (continuo) o \(p = k\,s\,w/(a\,b)\)'),
   ('φR<sub>n</sub> = F<sub>y</sub>·t<sub>w</sub>·(5k + l<sub>b</sub>), l<sub>b</sub> = 2·t<sub>tira</sub>.', r'\(\varphi R_n = F_y\,t_w\,(5k + l_b)\), \(l_b = 2\,t_{tira}\).'),
   ('M<sub>u</sub> = R<sub>u</sub>(a − b<sub>f</sub>)/8', r'\(M_u = R_u\,(a - b_f)/8\)'),
   ('k<sub>L</sub> = 3EI<sub>alma</sub>/h³', r'\(k_L = 3EI_{alma}/h^3\)'),
   ("φMn = 0,6·0,42·√f'c·S = ", r"\(\varphi M_n = 0{,}6\cdot 0{,}42\,\sqrt{f'_c}\,S\) = "),
   ('(r ≈ 0,14·ℓ)', r'(\(r \approx 0{,}14\,\ell\))'),
 ],
 'testera-puente': [
   ("t = √(4·T·b'/(φ·p·Fu)), p ≈ 80, Fu 370)", r"\(t = \sqrt{4\,T\,b'/(\varphi\,p\,F_u)}\), \(p \approx 80\), \(F_u\) 370)"),
   ("(b' ≈ 25)", r"(\(b' \approx 25\))"), ("(b' ≈ 60,", r"(\(b' \approx 60\),"),
   ('P media I ≤ P_L·c₁·c₂·b·D y P media II ≤ 1,38·P_L·b·D, con P_L del acero',
    r'\(\bar P_{I} \le P_L\,c_1\,c_2\,b\,D\) y \(\bar P_{II} \le 1{,}38\,P_L\,b\,D\), con \(P_L\) del acero'),
   ('Ancho útil b = 80 − 2·3 = 74 mm', r'Ancho útil \(b = 80 - 2\cdot 3 = 74\ \mathrm{mm}\)'),
 ],
}

def manual(d, pares):
    partes = re.split(r'(<script(?![^>]*\bsrc=)[^>]*>.*?</script>)', d.s, flags=re.S)
    for k, p in enumerate(partes):
        js = p.startswith('<script')
        for old, new in pares:
            partes[k] = partes[k].replace(old, new.replace('\\', '\\\\') if js else new)
    d.s = ''.join(partes)
CLARO = '--bg:#f4f5f3;--panel:#ffffff;--muted:#5d6670;--line:#d8dcd9;--canvas:#e9ebe7;--ok:#2c7a4b;--warn:#9a6200;--bad:#b0372b;--accent:#0a6836;--accent-ink:#ffffff;--piece:#d85a30;--hl:#d9a400;color-scheme:light'
OSCURO = '--bg:#15191d;--panel:#1d2329;--muted:#9aa4ad;--line:#323a42;--canvas:#252c33;--ok:#5cc28a;--warn:#e3aa4a;--bad:#ef7d70;--accent:#80c342;--accent-ink:#15191d;--piece:#ef7a4f;--hl:#f0c33c;color-scheme:dark'
CUERPO = '"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif'
DISPLAY = '"IBM Plex Sans Condensed","Arial Narrow",system-ui,sans-serif'

def visor_propio(tinta):
    """Visores 3D de pantalla completa (Testera del puente, Mecanismos, Brida BLT): llevan su propia
    hoja de estilos; se les sobreescribe la paleta con la de la plantilla, en claro y en oscuro."""
    def f(d):
        t = f'--{tinta}:'
        css = (f':root{{{CLARO};{t}#1d2329}}\n'
               f'@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{{OSCURO};{t}#e7eaec}}}}\n'
               f':root[data-theme="dark"]{{{OSCURO};{t}#e7eaec}}\n:root[data-theme="light"]{{{CLARO};{t}#1d2329}}\n'
               f'body{{font-family:{CUERPO}}}\nh1,h2,h3,h4,button,.sub,th{{font-family:{DISPLAY}}}\n'
               'header{border-top:4px solid var(--accent);border-bottom:4px solid var(--accent);padding:10px 0}\n'
               'header .marca,header .averif{flex-basis:100%}\n'
               'button[aria-pressed="true"],button.on{background:color-mix(in srgb,var(--piece) 14%,var(--panel));color:var(--' + tinta + ');border-color:var(--piece);font-weight:600}\n')
        i = d.s.rindex('</style>', 0, d.s.index('<body') if '<body' in d.s[400:] else len(d.s))
        d.s = d.s[:i] + css + d.s[i:]
    return f

def brida(d):
    d.s = d.s.replace('--acc:#e3b21a', '--acc:#0a6836')

PROPIO = {
 'mecanismos-traslacion': [visor_propio('fg')],
 'testera-puente': [visor_propio('fg')],
 'brida-blt': [brida, visor_propio('ink')],
}

def acento(d):
    s = d.s
    s = re.sub(r'--accent:\s*#d9a400;', '--accent:#0a6836; --hl:#d9a400; --brand-claro:#80c342; --brand-medio:#509642; --brand-oscuro:#0a6836;', s)
    s = re.sub(r'--accent:\s*#(f0c33c|f0bd1e);', r'--accent:#80c342; --hl:#\1;', s)
    # usos de --accent como color de dibujo (SVG, 3D, gráficos) -> --hl; los de la interfaz quedan verdes
    estilos = [(m.start(), m.end()) for m in re.finditer(r'<style\b.*?</style>', s, re.S)]
    def en_estilo(i): return any(a <= i < b for a, b in estilos)
    def r(m):
        if en_estilo(m.start()): return m.group(0)
        ctx = s[max(0, m.start()-40):m.start()]
        if re.search(r'border[\w-]*:\s*[^;"]*$', ctx) or re.search(r'(outline|accent-color|box-shadow)[\w-]*:\s*[^;"]*$', ctx): return m.group(0)
        return m.group(0).replace('accent', 'hl')
    s = re.sub(r"var\(--accent\)|css\(\s*['\"]--accent['\"]\s*\)|getPropertyValue\(\s*['\"]--accent['\"]\s*\)", r, s)
    d.s = s

def main(nombre, src, dst):
    d = Doc(open(src, encoding='utf8').read())
    tenia_mj = 'mathjax' in d.s.lower()
    acento(d)
    for f in PROPIO.get(nombre, []): f(d)
    if 'IBM+Plex+Sans+Condensed' not in d.s or 'family=IBM+Plex+Sans:' not in d.s and 'family=IBM+Plex+Sans&' not in d.s:
        d.s = d.s.replace('</style>', '</style>\n' + FUENTES, 1)
    css = CSS_COMUN + ('' if 'h2::before' in d.s else H2)
    i = d.s.index('</style>'); d.s = d.s[:i] + css + d.s[i:]
    d.s = re.sub(r'<header\b[^>]*>', lambda m: m.group(0) + '\n' + MARCA + '\n' + AVERIF, d.s, count=1)
    manual(d, MANUAL['comun'] + MANUAL.get(nombre, []))
    d.s, nh, nj = convertir_doc(d.s)
    d.fin_body('hook' if tenia_mj else True)
    open(dst, 'w', encoding='utf8').write(d.s)
    print(nombre, 'ok', len(d.s), '| fórmulas HTML', nh, '| JS', nj)

if __name__ == '__main__':
    main(*sys.argv[1:4])
