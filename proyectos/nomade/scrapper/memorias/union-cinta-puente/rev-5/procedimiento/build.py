"""Artefacto «Unión cinta–puente: cómo se verificó» (DCL, DCE, norma cláusula por cláusula y hallazgos), Rev. 5 (11/12).
Uso: python build.py -> index.html. Datos: ../checks_v5.json (RISA V19_V2) y ../checks_v5_roz.json (V19_Roz, rozamiento en las
7 posiciones), de rev-5/calc.py: configuración D-75/D-76 (½″ en los 22 apoyos, poste 190,95, calce 20×180×6,35, bulones a 50).
Estilo: plantillas/plantilla-estilo-artefactos.md (CSS base, logo, MathJax 3 SVG de cdnjs)."""
import json, re, base64, math
from pathlib import Path
H = Path(__file__).resolve().parent
ROOT = H.parents[6]
_V = json.loads((H.parent / 'checks_v5.json').read_text(encoding='utf-8')); _R = json.loads((H.parent / 'checks_v5_roz.json').read_text(encoding='utf-8'))
D = dict(v2=_V['checks'], roz=_R['checks'], geo=dict(_V['geo'], Fv={k: [v] for k, v in _V['Fv'].items()}, Ft={k: [v] for k, v in _V['Ft'].items()}))
CSS = re.search(r'```css\n(.*?)```', (ROOT / 'plantillas' / 'plantilla-estilo-artefactos.md').read_text(encoding='utf-8'), re.S).group(1)
LOGO = base64.b64encode((ROOT / 'plantillas' / 'marca' / 'laurus-logo-sin-bajada.svg').read_bytes()).decode()

def peor(i):
    c = [c for r in ('v2', 'roz') for c in D[r] if c['id'] == i]
    if c and c[0]['tipo'] == 'fatiga':                    # la fatiga sale de V2 (el rozamiento es caso II)
        return [x for x in c if x in D['v2']][0]
    return max(c, key=lambda c: c['U'])
fmt = lambda v, n=2: f'{v:.{n}f}'.replace('.', ',')
def pill(u):
    cls = 'p-ok' if u < 0.9 else ('p-warn' if u <= 1 else 'p-bad')
    return f'<span class="pill {cls}">{fmt(u)}</span>'

# ------------------------------------------------------------------ esquemas (SVG, mm a px)
G, O, B, F, R = '#9aa3ab', '#d85a30', '#2f6db3', '#183e8a', '#961e1e'
def svg(w, h, body, maxw=420):
    return (f'<svg viewBox="0 0 {w} {h}" style="width:100%;max-width:{maxw}px;background:#fff;border:1px solid var(--line);border-radius:6px">'
            '<defs><marker id="af" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0L10,5L0,10z" fill="{F}"/></marker><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0L10,5L0,10z" fill="{R}"/></marker></defs>{body}</svg>')
def rect(x, y, w, h, fill=G, op=.85, st='#33393f', extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{st}" stroke-width="0.8" {extra}/>'
def arrow(x1, y1, x2, y2, c=F, w=2):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" marker-end="url(#{"af" if c == F else "ar"})"/>'
def txt(x, y, s, c='#1d2329', sz=11, a='start', it=False):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" fill="{c}" text-anchor="{a}" font-family="IBM Plex Sans,sans-serif"{" font-style=\"italic\"" if it else ""}>{s}</text>'

def dcl_apoyo():
    k = 1.7; X = lambda z: 215 - z*k; Y = lambda y: 40 + (300 - y)*k      # z transversal (chapa a la izquierda), y desde la cara del TS
    b = [rect(X(40), Y(190.95), 80*k, 40*k, G, .45)]                               # tramo superior del poste (190,95)
    b.append(rect(X(47), Y(203.65), 94*k, 12.7*k, G, .8))                          # asiento ½″
    b.append(rect(X(37.2), Y(283.65), 12.7*k, 80*k, O, .85))                       # chapa vertical ½″
    b.append(rect(X(9.5), Y(210), 20*k, 6.35*k, G, .6))                           # calce 20×180×6,35
    b.append(f'<path d="M{X(24.5):.1f},{Y(210):.1f} L{X(-35.5):.1f},{Y(210):.1f} L{X(-35.5):.1f},{Y(220):.1f} L{X(17.5):.1f},{Y(220):.1f} L{X(17.5):.1f},{Y(298):.1f} M{X(24.5):.1f},{Y(210):.1f} L{X(24.5):.1f},{Y(298):.1f}" fill="none" stroke="{B}" stroke-dasharray="5 3" stroke-width="1.2"/>')
    b.append(txt(X(-8), Y(285), 'UPN 140 (cinta)', B, 10))
    b.append(f'<line x1="{X(50):.1f}" y1="{Y(253.65):.1f}" x2="{X(8):.1f}" y2="{Y(253.65):.1f}" stroke="#555" stroke-width="5"/>')
    b.append(txt(X(50) - 4, Y(253.65) + 4, 'bulón a 50', '#555', 10, 'end'))
    b.append(arrow(X(-70), Y(240), X(17.5) + 3, Y(240)))                           # Ft al alma (empuje)
    b.append(txt(X(-70) - 2, Y(240) + 16, 'F<tspan baseline-shift="sub" font-size="8">t</tspan>', F, 12))
    b.append(arrow(X(-14), Y(262), X(-14), Y(216.35) - 2))                         # peso sobre el calce
    b.append(txt(X(-18), Y(262) + 4, 'F<tspan baseline-shift="sub" font-size="8">v</tspan>', F, 12))
    b.append(arrow(X(0), Y(150), X(0), Y(185), R, 2))
    b.append(txt(X(0) + 6, Y(160), 'N, V, M de RISA (punta del poste)', R, 10.5))
    b.append(f'<line x1="{X(0):.1f}" y1="{Y(150):.1f}" x2="{X(0):.1f}" y2="{Y(298):.1f}" stroke="{R}" stroke-dasharray="8 2 2 2" stroke-width=".6"/>')
    b.append(txt(10, 18, 'DCL · apoyo (los 22 iguales, ½″), corte transversal', '#1d2329', 12))
    return svg(400, 320, ''.join(b))

def dcl_chapa(t, e_c, nombre, bul=50):
    k = 2.2; x0 = 120; Y = lambda y: 250 - y*k
    b = [rect(x0, Y(80), t*k, 80*k, O, .85), rect(x0 - 40, Y(0), t*k + 80, 6*k, G, .45)]
    for y in range(10, 80, 9):                                                    # contacto repartido (S-U11)
        b.append(arrow(x0 + t*k + 60, Y(y), x0 + t*k + 2, Y(y), F, 1.2))
    b.append(f'<line x1="{x0 + t*k + 60:.1f}" y1="{Y(6.35):.1f}" x2="{x0 + t*k + 60:.1f}" y2="{Y(80):.1f}" stroke="{F}" stroke-width="1"/>')
    b.append(txt(x0 + t*k + 64, Y(48), 'p = F<tspan baseline-shift="sub" font-size="8">t</tspan>/(L·73,65)', F, 10.5))
    b.append(f'<circle cx="{x0 + t*k/2:.1f}" cy="{Y(bul):.1f}" r="4" fill="#fff" stroke="#333"/>')
    b.append(txt(x0 - 6, Y(bul) + 4, 'bulón', '#333', 9.5, 'end'))
    b.append(arrow(x0 - 30, Y(0) - 14, x0 - 4, Y(0) - 14, R, 1.6)); b.append(txt(x0 - 32, Y(0) - 10, 'V = F<tspan baseline-shift="sub" font-size="8">t</tspan>', R, 10.5, 'end'))
    b.append(f'<path d="M{x0 - 22:.1f},{Y(0) + 4:.1f} a14,14 0 1,1 18,-24" fill="none" stroke="{R}" stroke-width="1.4" marker-end="url(#ar)"/>')
    b.append(txt(x0 - 26, Y(0) + 22, 'M = F<tspan baseline-shift="sub" font-size="8">t</tspan>·e<tspan baseline-shift="sub" font-size="8">c</tspan>', R, 10.5, 'end'))
    b.append(f'<line x1="{x0 + t*k + 75:.1f}" y1="{Y(0):.1f}" x2="{x0 + t*k + 75:.1f}" y2="{Y(e_c):.1f}" stroke="#333" stroke-width=".7"/>')
    b.append(txt(x0 + t*k + 79, Y(e_c/2) + 4, f'e<tspan baseline-shift="sub" font-size="8">c</tspan> = {fmt(e_c, 1)}', '#333', 10.5))
    b.append(txt(10, 16, f'DCL · chapa vertical ({nombre})', '#1d2329', 12))
    return svg(330, 300, ''.join(b), 330)

def dce_chapa(Ft, e_c, L, t):
    """Diagramas de corte y momento a lo largo de la altura de la chapa (contacto uniforme entre 6,35 y 80)."""
    a, c = 6.35, 80.0; w = Ft/(c - a)
    ys = [i*0.5 for i in range(0, 161)]
    V = [Ft if y <= a else w*(c - y) if y <= c else 0 for y in ys]
    M = [(Ft*(e_c - y) if y <= a else w*(c - y)**2/2) for y in ys]
    k = 2.2; Y = lambda y: 250 - y*k
    sx = 110/max(V); sm = 110/max(M)
    pv = ' '.join(f'{60 + v*sx:.1f},{Y(y):.1f}' for y, v in zip(ys, V))
    pm = ' '.join(f'{210 + m*sm:.1f},{Y(y):.1f}' for y, m in zip(ys, M))
    b = [f'<polygon points="60,{Y(0):.1f} {pv} 60,{Y(80):.1f}" fill="{F}" fill-opacity=".18" stroke="{F}"/>',
         f'<polygon points="210,{Y(0):.1f} {pm} 210,{Y(80):.1f}" fill="{R}" fill-opacity=".15" stroke="{R}"/>',
         f'<line x1="60" y1="{Y(0)}" x2="60" y2="{Y(85)}" stroke="#333"/><line x1="210" y1="{Y(0)}" x2="210" y2="{Y(85)}" stroke="#333"/>',
         txt(60, Y(88), 'V(y)', F, 11), txt(210, Y(88), 'M(y)', R, 11),
         txt(60 + max(V)*sx + 3, Y(2), f'{fmt(Ft/1e3)} kN', F, 10), txt(210 + max(M)*sm + 3, Y(2), f'{fmt(max(M)/1e6, 3)} kN·m', R, 10),
         txt(10, 16, 'DCE · corte y momento en la chapa (×ν)', '#1d2329', 12),
         txt(10, 265, f'σ al pie = M/(L·t²/6) = {fmt(max(M)/(L*t**2/6), 1)} MPa', '#1d2329', 11)]
    return svg(360, 275, ''.join(b), 360)

def dcl_asiento(t, e_v, nombre):
    k = 2.6; X = lambda z: 190 - z*k; Y = lambda y: 150 - y*k
    b = [rect(X(47), Y(t), 94*k, t*k, O, .85), rect(X(40), Y(0), 6.35*k, 30*k, G, .45), rect(X(-33.65), Y(0), 6.35*k, 30*k, G, .45)]
    zc = 24.5 + t/2                                                               # eje de la chapa vertical
    b.append(rect(X(24.5 + t), Y(t + 30), t*k, 30*k, G, .6))
    zcal = -0.5
    b.append(arrow(X(zcal), Y(t) - 55, X(zcal), Y(t) - 2))
    b.append(txt(X(zcal) + 4, Y(t) - 46, 'q = F<tspan baseline-shift="sub" font-size="8">v</tspan>/180', F, 10.5))
    b.append(arrow(X(36.8), Y(0) + 34, X(36.8), Y(0) + 4, R, 1.6)); b.append(arrow(X(-36.8), Y(0) + 34, X(-36.8), Y(0) + 4, R, 1.6))
    b.append(txt(X(0), Y(0) + 52, 'apoyo en las paredes del poste (73,65 entre ejes)', R, 10, 'middle'))
    b.append(f'<line x1="{X(zc):.1f}" y1="{Y(t) - 66:.1f}" x2="{X(zcal):.1f}" y2="{Y(t) - 66:.1f}" stroke="#333" stroke-width=".7"/>')
    b.append(txt((X(zc) + X(zcal))/2, Y(t) - 70, f'e<tspan baseline-shift="sub" font-size="8">v</tspan> = {fmt(e_v, 1)}', '#333', 10.5, 'middle'))
    b.append(txt(10, 16, f'DCL · asiento ({nombre}), corte transversal', '#1d2329', 12))
    return svg(380, 250, ''.join(b), 380)

def dcl_bulones():
    k = 1.3; X = lambda x: 190 + x*k; Y = lambda y: 170 - y*k
    b = [rect(X(-100), Y(80), 200*k, 80*k, O, .7)]
    for xb in (-60, 60):
        b.append(f'<circle cx="{X(xb):.1f}" cy="{Y(50):.1f}" r="{11*k:.1f}" fill="#fff" stroke="#333"/>')
        b.append(arrow(X(xb), Y(50), X(xb) + 40, Y(50), F, 1.6))
        b.append(arrow(X(xb), Y(50), X(xb), Y(50) + (38 if xb > 0 else -38), R, 1.6))
    b.append(txt(X(60) + 44, Y(50) + 4, 'V<tspan baseline-shift="sub" font-size="8">y</tspan>/2', F, 10.5))
    b.append(txt(X(60) + 4, Y(50) + 52, 'M<tspan baseline-shift="sub" font-size="8">z</tspan>/120', R, 10.5))
    b.append(f'<path d="M{X(-20):.1f},{Y(70):.1f} a28,28 0 1,1 40,0" fill="none" stroke="{R}" stroke-width="1.4" marker-end="url(#ar)"/>')
    b.append(txt(X(0), Y(84), 'M<tspan baseline-shift="sub" font-size="8">z</tspan> (punta del poste fijo)', R, 10.5, 'middle'))
    b.append(txt(10, 16, 'DCL · bulones del fijo (chapa vertical de frente)', '#1d2329', 12))
    return svg(380, 200, ''.join(b), 380)

def dcl_w6():
    k = 2.0; X = lambda z: 150 + z*k; Y = lambda y: 120 - y*k
    b = [f'<rect x="{X(-40)}" y="{Y(40)}" width="{80*k}" height="{80*k}" fill="none" stroke="{O}" stroke-width="5"/>']
    b.append(f'<polygon points="{X(40) + 4},{Y(40)} {X(40) + 50},{Y(40)} {X(40) + 4},{Y(-40)}" fill="{R}" fill-opacity=".15" stroke="{R}"/>')
    b.append(txt(X(40) + 8, Y(44), 'σ por M (lineal)', R, 10))
    b.append(txt(X(0), Y(0) + 4, 'filete W6 (contorno 80×80)', '#333', 10.5, 'middle'))
    b.append(txt(10, 16, 'DCL · filete asiento–poste del fijo, en planta', '#1d2329', 12))
    return svg(330, 220, ''.join(b), 330)

def chart_sd():
    CV = json.loads((H.parents[1] / 'rev-4' / 'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
    X = lambda k: 50 + (k + 1)*140; Y = lambda s: 220 - s*1.2
    b = [f'<line x1="50" y1="{Y(0)}" x2="330" y2="{Y(0)}" stroke="#333"/><line x1="50" y1="{Y(0)}" x2="50" y2="{Y(170)}" stroke="#333"/>']
    for kk, lab in ((-1, '−1'), (0, '0'), (1, '+1')):
        b.append(txt(X(kk), Y(0) + 14, lab, '#333', 10, 'middle'))
    for s in (0, 50, 100, 150):
        b.append(txt(44, Y(s) + 4, str(s), '#333', 10, 'end'))
    for key, col, lab in (('C_t_K4', O, 'K4 (pie de filete, 452)'), ('C_t_K3', B, 'K3')):
        p = ' '.join(f'{X(k):.1f},{Y(s):.1f}' for k, s in zip(CV['kappa'], CV[key]))
        b.append(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="2"/>')
        b.append(txt(X(0.2) + (8 if key.endswith('K3') else 30), Y(float(__import__('numpy').interp(0.2, CV['kappa'], CV[key]))) + (-8 if key.endswith('K3') else 14), lab, col, 10))
    for cid, lab in (('F6bC', 'F6 deslizante'), ('F6A', 'F6 fijo')):
        m = re.search(r'σ_max = (-?[\d.]+).*?κ = (-?[\d.]+)', peor(cid)['eq'])
        sm, kk = abs(float(m.group(1))), float(m.group(2))
        b.append(f'<circle cx="{X(kk):.1f}" cy="{Y(sm):.1f}" r="4" fill="{R}"/>')
        b.append(txt(X(kk) + 7, Y(sm) - 6 - (12 if cid == 'F6A' else 0), f'{lab}: σ = {fmt(sm, 1)} MPa, κ = {fmt(kk)}', R, 9.5))
    b.append(txt(190, Y(0) + 30, 'κ = σmin/σmax', '#333', 10.5, 'middle'))
    b.append(txt(10, 16, 'ISO 5049-1 t.21 (clase C): σD en MPa', '#1d2329', 12))
    return svg(360, 260, ''.join(b), 380)

# ------------------------------------------------------------------ contenido
geo = D['geo']; e_c = geo['e_c']
F6, S11, S9f, S9g, S9e = peor('F6bC'), peor('S11bC'), peor('S9fbC'), peor('S9gbC'), peor('S9ebC')
S10, S15, S13, F12, S12, S13t = peor('S10'), peor('S15'), peor('S13b'), peor('F12'), peor('S12bC'), peor('S13t')
Ft_d = geo['Ft']['desl'][0]
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10', 'S10P', 'S15',
        'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A', 'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
DESL = ['S2', 'K2', 'S4b', 'S10b', 'S13', 'S13b', 'S13t', 'S14', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC',
        'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC']
ALL = {c['id'] for r in ('v2', 'roz') for c in D[r]}
REC = [peor(i) for i in FIJO + DESL if i in ALL]
Umax = max(c['U'] for c in REC); cmax = max(REC, key=lambda c: c['U'])
Ud = max(peor(i)['U'] for i in DESL if i in ALL)
TOP = sorted(REC, key=lambda c: -c['U'])[:20]
corr = lambda c: 'V19_Roz' if c in D['roz'] else 'V19_V2'
filas = ''.join(f"<tr><td class='n'>{c['id']}</td><td>{c['titulo']}</td><td>{c['ref']}</td><td class='n'>{pill(c['U'])}</td>"
                f"<td class='n'>{fmt(c['FS']) if isinstance(c['FS'], (int, float)) else '—'}</td><td class='small'>{corr(c)}</td></tr>" for c in TOP)

NORMA = [
    ('§3.2.5', 'Rozamiento en partes que deslizan: μ = 0,25, carga del caso II.', 'Corrido en RISA en las 7 posiciones (BLC 41: F = 0,25·(N + |F_t|) por poste, ×1,33 en los dos sentidos). La regla de la fuerza por poste es S-U21, a confirmar.', 'Literal + supuesto', 'p-warn'),
    ('§5.3', 'Admisible estático: σa = Rp0,2/1,5 · /1,33 · /1,2 (casos I, II, III).', 'Esfuerzo de RISA ×ν contra Rp0,2 = 235 MPa (D-65). Es la misma desigualdad multiplicada por ν.', 'Equivalente', 'p-ok'),
    ('§6.1, t.10', 'Filete, Fe 360: 113 / 127 / 141 MPa (I / II / III); valor de comparación para tensiones combinadas.', 'σw ×ν contra 113·1,5 = 169 MPa (el menor de los tres productos). F-24 entra por la columna Fe 360 (D-78).', 'Equivalente', 'p-ok'),
    ('§6.2.2, t.11', 'Bulones no calibrados: no se toleran en uniones sometidas a fatiga.', 'Deslizante: M20 4.6 sin pretensar en colisa con arandela-placa de 6,35 (D-82); recibe la tracción alternada del retroceso de F_t (chica). Aceptado por el responsable (D-76). Aplastamiento contra el alma de la UPN (7), la parte más delgada.', 'Aceptado (D-76)', 'p-ok'),
    ('§6.3.1, §6.3.2, t.12, t.13, t.15', 'Ta = (F − Na)·μ·n/νT; Na = 0,12·Rp0,2·As/(νa·φ); μ = 0,3; νT 1,4 / 1,25 / 1,1; φ = 0,40.', 'Al pie de la letra (S15); arandelas de 4: l_g = 27,7, φ = 0,40 (D-78).', 'Literal', 'p-ok'),
    ('§7.1', 'Fatiga con las cargas del caso I (principales), si varían más de 2×10⁴ veces.', 'Esfuerzos del caso I de RISA ÷ 1,5 (se saca el ν). El rozamiento es caso II: no entra.', 'Literal', 'p-ok'),
    ('§7.2.1', 'Clase C: más de 6×10⁵ ciclos.', 'Clase C (D-60: los mismos ciclos que las barras).', 'Literal (dato de Fede)', 'p-ok'),
    ('§7.2.2', 'κ = σmin/σmax.', 'Con F_t del mismo poste en todos los LC del caso I; el retroceso lo toma el bulón (brazo 50).', 'Literal', 'p-ok'),
    ('t.18, t.21', 'Caso 452 (K4): doble filete que une piezas a flexión y corte. σD de la t.21 (relevada y cotejada con el escaneo).', 'Pie de los filetes de la chapa vertical (F6) y filetes W7/W8 (F5).', 'Literal', 'p-ok'),
]
norma_html = ''.join(f"<tr><td class='n'>{a}</td><td>{b}</td><td>{c}</td><td><span class='pill {p}'>{d}</span></td></tr>" for a, b, c, d, p in NORMA)

HALL = [
    ('1', 'Chapa vertical de 6,35 del deslizante', 'No verificaba a fatiga (F6 1,02 con tu STEP, hasta 2,1 según el ancho efectivo y el punto de contacto). Con ½″ la tensión baja a la cuarta parte: F6 ' + fmt(F6['U']) + ' en todo el rango de S-U11/S-U17 (peor 0,53).', 'Resuelto (D-75)', 'p-ok'),
    ('2', 'Retroceso de F<sub>t</sub> por el bulón', 'Cuando F<sub>t</sub> cambia de signo, la UPN tira del bulón a 50 del asiento: entra en la fatiga con ese brazo.', 'Incorporado', 'p-ok'),
    ('3', 'Bulón del deslizante y §6.2.2', 'El bulón (M20 4.6, D-82) recibe tracción alternada chica (S13t ' + fmt(S13t['U']) + ', con σ_z de la clase 4.6). Se acepta sin pretensar.', 'Aceptado (D-76)', 'p-ok'),
    ('4', 'Bulones pretensados del fijo', 'S15 al pie de la letra del §6.3.2 (N<sub>a</sub> con φ = 0,40 y ν<sub>T</sub>): ' + fmt(S15['U']) + '.', 'Literal', 'p-ok'),
    ('5', 'Distancias a borde de los agujeros', 'CIRSOC 301-2018 t.J.3.4 leída: 26 con borde cortado térmicamente; con cizalla pide 34 y el borde superior (30) no alcanza.', 'Confirmar corte térmico', 'p-warn'),
    ('6', 'Rozamiento en las 7 posiciones', 'Corrido en RISA (V19_Roz). Filete asiento–poste del fijo: S10 ' + fmt(S10['U']) + ' (M308, LC 115, RUEDA DER – CENTRO IZQUIERDO). La torsión de la TS (S5) también se toma de esas corridas.', 'Hecho', 'p-ok'),
    ('7', 'M<sub>z</sub> del fijo en el asiento (S-U12)', 'Por equilibrio: el par de bulones a ±60 lleva F<sub>b</sub> = |M<sub>z</sub>|/120 a un voladizo de 20 → M = |M<sub>z</sub>|/6.', 'Resuelto', 'p-ok'),
    ('9', 'Filete cartela–poste con la excentricidad de F<sub>c</sub>', 'La revisión del 11/12 marcó que S8b no tomaba el momento F<sub>c</sub>·37,5 (resultante a 77,5 del eje, filete a 40). Con el modelo elástico de línea da ' + fmt(peor('S8b')['U']) + ' (cota; con el par horizontal entre W2 y el filete baja a ≈ 0,30).', 'Incorporado', 'p-warn'),
    ('8', 'Aplastamiento del bulón', 'Se toma contra el alma de la UPN 140 (7), la parte más delgada que atraviesa el bulón.', 'Corregido 11/12', 'p-ok'),
]
hall_html = ''.join(f"<div class='card'><div class='hd'><h3 style='margin:0'>{n} · {a}</h3><span class='pill {p}'>{c}</span></div><p style='margin:6px 0 0;font-size:14px'>{b}</p></div>" for n, a, b, c, p in HALL)

def eqb(lbl, tex, res=''):
    return f"<div class='eqb'><div class='lbl'>{lbl}</div>{tex}{('<div class=small>' + res + '</div>') if res else ''}</div>"

PAGE = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unión cinta–puente: cómo se verificó</title>
<style>{CSS}
.p-warn{{color:var(--warn)}} .p-ok{{color:var(--ok)}} .p-bad{{color:var(--bad)}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px;align-items:start;margin:10px 0}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px}}
.card .hd{{display:flex;justify-content:space-between;gap:8px;align-items:center}}
</style>
<script>window.MathJax={{tex:{{inlineMath:[['\\\\(','\\\\)']]}},svg:{{fontCache:'global'}}}};</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js" async></script>
</head><body><main style="max-width:1100px;margin:0 auto;padding:16px">
<header><div class="marca" style="display:flex;justify-content:space-between;align-items:center"><h1>Unión cinta–puente: cómo se verificó</h1>
<img class="logo" style="height:46px;background:#fff;border-radius:6px;padding:3px 8px" alt="Laurus" src="data:image/svg+xml;base64,{LOGO}"></div>
<div class="sub">Scrapper · ISO 5049-1:1994 rige, CIRSOC 301-2018 y Shigley de control · RISA V19_V2 y V19_Roz (7 posiciones) · configuración D-75/D-76 · memoria Rev. 5 · 11/12/2026</div></header>
<div class="averif"><b>CONTIENE SUPUESTOS A VERIFICAR.</b> Abiertos: S-U21 (fuerza de rozamiento por poste: máximos de servicio N y |F<sub>t</sub>| de cada posición, aplicada igual en todo el caso II; cota), S-U15 (holgura arandela–radio de la UPN, a medir en el CAD), S-025 (curvas de la t.21 relevadas). Definidos por el responsable: S-U11, S-U14, S-U16, S-U17 (D-77). Pendientes: corte térmico de los bordes, límite de flecha, IDEA del fijo, revisión del responsable.</div>

<h2>1 · Respuesta corta</h2>
<div class="cards">
<div class="card"><div class="hd"><h3 style="margin:0">¿Verifica?</h3>{pill(Umax)}</div><p style="margin:6px 0 0">Sí, todo. El peor es {cmax['titulo'].lower()} ({cmax['id']}, {fmt(Umax)}); el filete asiento–poste del fijo con el rozamiento da {fmt(S10['U'])}; la fatiga, {fmt(F12['U'])} (F12). El deslizante queda en {fmt(Ud)}.</p></div>
<div class="card"><div class="hd"><h3 style="margin:0">¿La norma al pie de la letra?</h3><span class="pill p-ok">sí</span></div><p style="margin:6px 0 0">Literal o equivalente en estática, soldaduras, bulones y fatiga. Dos decisiones del responsable: §6.2.2 (bulón sin pretensar, D-76) y los supuestos de D-77. Un supuesto abierto: S-U21. Ver sección 3.</p></div>
<div class="card"><div class="hd"><h3 style="margin:0">¿Por qué cambió tanto antes?</h3><span class="pill p-ok">fatiga K4</span></div><p style="margin:6px 0 0">Con 6,35 la chapa vertical trabajaba casi en el admisible de fatiga y cualquier cambio de geometría se notaba entero. Con ½″ la tensión baja a la cuarta parte. Ver sección 2.</p></div>
</div>

<h2>2 · Por qué los números se movían tanto</h2>
<div class="grid2"><div>
{eqb('Tensión en el pie de la chapa vertical', r'\[\sigma=\frac{M}{W}=\frac{F_t\,e_c}{L\,t^2/6}\]', 'Proporcional a la altura del contacto e<sub>c</sub>; inversa al largo L y al cuadrado del espesor t.')}
<div class="tbl"><table><tr><th>Chapa vertical del deslizante</th><th>Factor sobre σ</th><th>F6 (fatiga)</th></tr>
<tr><td>6,35 × 200 × 80, STEP del 10/12</td><td class="n">1</td><td class="n">1,02 (hasta 2,1)</td></tr>
<tr><td><b>½″ × 200 × 80 (D-75, adoptada)</b></td><td class="n">÷ 4</td><td class="n"><b>{fmt(F6['U'])}</b></td></tr></table></div>
<p class="small">El rango de 6,35 depende del ancho efectivo (S-U17) y del punto de contacto (S-U11). Con ½″ verifica en todo ese rango.</p>
<img src="fig_sens.svg" alt="Sensibilidad de la fatiga F6 al largo y espesor de la chapa vertical" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px">
</div><div><img src="fig_t21.svg" alt="ISO 5049-1 t.21 clase C con los puntos verificados" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px">
<p class="small">La gobierna la fatiga: detalle 452 (K4), clase C y F<sub>t</sub> que cambia de signo (κ negativo).</p></div></div>

<h2>3 · La norma, cláusula por cláusula</h2>
<div class="tbl"><table><tr><th>Cláusula</th><th>Qué dice (resumen)</th><th>Cómo se aplicó</th><th>Estado</th></tr>{norma_html}</table></div>
<p class="small">ISO 5049-1:1994 leída en la sesión (biblioteca, .md cotejado con el PDF). «Equivalente»: la misma desigualdad escrita del otro lado.</p>

<h2>4 · Pieza por pieza: DCL y DCE</h2>
<h3>4.1 · El apoyo y las cargas de RISA</h3>
<div class="grid2"><div><img src="dcl-apoyo.svg" alt="DCL del apoyo deslizante, corte transversal" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"></div><div>
<p>RISA da, en la punta de cada poste (estaciones 4 y 5), <b>N, V<sub>y</sub>, V<sub>z</sub>, T, M<sub>y</sub>, M<sub>z</sub></b>, ya mayorados por ν (1,5 / 1,33 / 1,2). La cinta transmite:</p>
<ul><li><b>F<sub>v</sub></b> (peso) por el ala de la UPN al calce y de ahí al asiento.</li><li><b>F<sub>t</sub></b> (transversal) por el alma de la UPN a la chapa vertical cuando empuja; por el bulón cuando tira.</li><li><b>H</b> (longitudinal): el rozamiento de los deslizantes (μ = 0,25, BLC 41 de V19_Roz) se acumula en los fijos, que lo toman con los 2 bulones pretensados.</li></ul>
<p class="small">Peor deslizante: F<sub>v</sub> = {fmt(geo['Fv']['desl'][0]/1e3)} kN, F<sub>t</sub> = {fmt(Ft_d/1e3)} kN (×ν). Peor fijo: F<sub>v</sub> = {fmt(geo['Fv']['fijo'][0]/1e3)} kN, F<sub>t</sub> = {fmt(geo['Ft']['fijo'][0]/1e3)} kN.</p></div></div>

<h3>4.2 · Chapa vertical</h3>
<div class="grid2"><div><img src="dcl-chapa.svg" alt="DCL de la chapa vertical: empuje y retroceso" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"></div><div><img src="fig_dce.svg" alt="DCE de la chapa vertical" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"><p class='small'>σ al pie = M/(L·t²/6): con el empuje M = F<sub>t</sub>·e<sub>c</sub>; con el retroceso M = F<sub>t</sub>·h<sub>b</sub> (gobierna, S11).</p></div></div>
{eqb('Estática · ISO 5049-1 §5.3 (S11)', r'\[\sigma=\frac{F_t\,\max(e_c,h_b)}{L\,t^2/6}\le 235\ \text{MPa}\]', f'{S11["eq"]} · uso {fmt(S11["U"])} · FS = {fmt(S11["FS"])}')}
{eqb('Fatiga · ISO 5049-1 §7, t.18 caso 452 (K4), t.21 clase C (F6)', r'\[\sigma=\frac{F_{t,I}/1{,}5\cdot e}{L\,t^2/6};\quad \kappa=\frac{\sigma_{min}}{\sigma_{max}}\ \Rightarrow\ \sigma_D\ (\text{t.21})\]', f'{F6["eq"]} · uso {fmt(F6["U"])}. {F6["nota"]}')}

<h3>4.3 · Asiento</h3>
<div class="grid2"><div><img src="dcl-asiento.svg" alt="DCL del asiento" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"></div><div>
{eqb('Flexión local de la pata horizontal (S9f)', r'\[\sigma=\frac{6\,q\,e_v}{t^2}\]', f'{S9f["eq"]} · uso {fmt(S9f["U"])}')}
{eqb('Faja entre las paredes del poste (S9e)', r'\[\sigma=\frac{6\,q\,a\,b}{L_s\,t^2},\quad L_s=73{,}65\]', f'{S9e["eq"]} · uso {fmt(S9e["U"])}')}
{eqb('Von Mises con la misma combinación (S9g)', r'\[\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\le R_{p0,2}\]', f'{S9g["eq"]} · uso {fmt(S9g["U"])}')}
</div></div>

<h3>4.4 · Filete asiento–poste del fijo (W6, el que gobierna)</h3>
<div class="grid2"><div><img src="dcl-w6.svg" alt="Filete asiento–poste del fijo en planta" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"></div><div>
{eqb('ISO 5049-1 §6.1, t.10 (S10)', r'\[\sigma_w=\frac{-N}{L_w}+\frac{(|M_y|+|M_z|)\,c}{I_w}\Big/a,\qquad \sigma_{cp}=\sqrt{\sigma_w^2+2\tau_w^2}\le 169\ \text{MPa}\]', f'{S10["eq"]} · uso {fmt(S10["U"])} ({S10["nota"]})')}
<p class="small">Cota: filete contado solo en las caras planas y |M<sub>y</sub>| + |M<sub>z</sub>| sumados en la misma esquina. Con el filete 6 en todo el perímetro (D-69), S10P = {fmt(peor('S10P')['U'])}.</p></div></div>

<h3>4.5 · Bulones</h3>
<div class="grid2"><div><img src="dcl-bulones.svg" alt="Bulones del fijo" style="width:100%;background:#fff;border:1px solid var(--line);border-radius:6px"></div><div>
{eqb('Fijo: 2 M20 10.9 pretensados · ISO 5049-1 §6.3.1–6.3.2 (S15)', r'\[R=\sqrt{\left(\frac{V_y}{2}\right)^2+\left(\frac{M_z}{120}\right)^2}\le T_a=\frac{(F-N_a)\,\mu\,n}{\nu_T}\]', f'{S15["eq"]} · uso {fmt(S15["U"])}')}
{eqb('Deslizante: 1 M20 en colisa (S13b)', r'\[\tau=\frac{F_{up}}{A_s},\qquad \sigma_L=\frac{F_{up}}{d\,t_{min}},\ t_{min}=7\ (\text{alma UPN})\]', f'{S13["eq"]} · uso {fmt(S13["U"])}')}
{eqb('Deslizante: tracción por el retroceso (S13t)', r'\[\sigma_z=\frac{F_t}{A_s}\]', f'{S13t["eq"]} · uso {fmt(S13t["U"])}')}
</div></div>

<h2>5 · Hallazgos y cómo se resolvieron</h2>
<div class="cards">{hall_html}</div>

<h2>6 · Los 20 chequeos más cargados (peor de V2 y Roz)</h2>
<div class="tbl"><table><tr><th>ID</th><th>Chequeo</th><th>Norma</th><th>Uso ISO</th><th>FS</th><th>Corrida</th></tr>{filas}</table></div>
<p class="small">Fuente: rev-5/calc.py con RISA V19_V2 (7 posiciones) y V19_Roz (7 posiciones con el rozamiento). Cada chequeo usa una sola combinación (la peor) y se informa la corrida que la da; la fatiga sale de V2. FS = resistencia / esfuerzo sin ν. Memoria Rev. 5 completa en el artefacto «Unión cinta–puente: opciones».</p>
</main></body></html>"""

if __name__ == '__main__':
    (H / 'index.html').write_text(PAGE, encoding='utf-8')
    # sección para el artefacto único de la unión (artefactos/cinta-puente/actualizar.py la inserta)
    sec = PAGE[PAGE.index('<h2>1 · Respuesta corta</h2>'):PAGE.index('</main>')]
    sec = sec.replace('<h3', '<h4').replace('</h3>', '</h4>').replace('<h2', '<h3').replace('</h2>', '</h3>')
    (H / 'seccion.html').write_text(sec, encoding='utf-8')
    print('OK', len(PAGE))
