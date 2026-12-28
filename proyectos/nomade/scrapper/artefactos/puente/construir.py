"""ANTECEDENTE (hasta el 14 dic): la página vigente es salida/index-puente.html, editada directo; no volver a correr este script.
Artefacto único del Puente recuperador (pedido de Fede, 14 dic 2026): una página por tema, con solo lo vigente.

Fuentes (repo): artefactos/<tema>/index.html. Se copian las secciones vigentes según la auditoría del 14 dic
(contra ESTADO, DECISIONES y DESCARTES) y se dejan afuera las obsoletas, que quedan en el historial del repo.
Salida: artefactos/puente/salida/ (index.html = Resumen, una .html por pestaña). La página de la unión
cinta–puente se genera con artefactos/cinta-puente/actualizar.py y acá solo se le agrega la barra de pestañas.
"""
import bs4, re
from pathlib import Path

A = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / 'salida'
OUT.mkdir(exist_ok=True)

PEST = [('index.html', 'Resumen'), ('cinta-puente.html', 'Unión cinta–puente'), ('union-central.html', 'Unión central'),
        ('bridas.html', 'Bridas a la testera'), ('metodo.html', 'Método: caminos de carga')]

def nav(actual):
    css = ('<style>.pnav{position:sticky;top:0;z-index:50;display:flex;flex-wrap:wrap;gap:4px;padding:8px 12px;'
           'background:var(--panel,#fff);border-bottom:2px solid var(--accent,#0a6836);font-family:"IBM Plex Sans Condensed",'
           '"Arial Narrow",system-ui,sans-serif}.pnav b{margin-right:10px;align-self:center;color:var(--accent,#0a6836)}'
           '.pnav a{padding:4px 10px;border:1px solid var(--line,#d8dcd9);border-radius:4px;color:var(--ink,#1d2329);'
           'text-decoration:none;font-size:14px}.pnav a.on{background:var(--accent,#0a6836);color:#fff;border-color:var(--accent,#0a6836)}</style>')
    links = ''.join(f'<a href="{f}"{" class=\"on\"" if f == actual else ""}>{t}</a>' for f, t in PEST)
    return css + f'<nav class="pnav" aria-label="Temas del puente"><b>Puente recuperador</b>{links}</nav>'

NOTA = ('Página del artefacto único del Puente. Contiene solo lo vigente al 14 dic 2026; las cifras de verificación '
        'están en las memorias de cada tema (ver Resumen). Lo superado quedó en el historial del repo.')

def recortar(carpeta, salida, guardar, titulo='', sub='', sacar_grid=False):
    """Deja en div.wrap solo las secciones cuyo título empieza con alguno de `guardar`."""
    soup = bs4.BeautifulSoup((A / carpeta / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    w = soup.find('div', class_='wrap')
    for h in list(w.find_all('h2')):
        t = h.get_text(' ', strip=True)
        if any(t.startswith(g) for g in guardar):
            continue
        card = h.find_parent('div', class_='card')
        if card is not None and card.find_parent('div', class_='wrap') is w and card.parent is w:
            card.decompose(); continue
        if h.parent is not w:            # dentro de un aside u otra caja: se saca la caja
            h.find_parent(['div', 'aside']).decompose(); continue
        nodo = h
        while True:                       # de este h2 hasta el próximo h2 hermano
            sig = nodo.next_sibling
            if nodo is not h: nodo.extract()
            if sig is None or (isinstance(sig, bs4.Tag) and (sig.name == 'h2' or sig.find('h2'))): break
            nodo = sig
        h.decompose()
    for c in list(w.children):           # bloques previos al primer h2 que traen cifras o avisos viejos
        if isinstance(c, bs4.Tag) and (c.name == 'h2' or c.find('h2')):
            break
        if isinstance(c, bs4.Tag) and c.name != 'header' and (set(c.get('class') or []) & {'warnbar', 'decision', 'alert', 'viewer'}):
            c.decompose()
    hd = w.find('header')                 # encabezado nuevo: el viejo trae cargas, opciones y cifras superadas
    if hd is not None:
        h1 = hd.find('h1'); tit = h1.get_text(' ', strip=True) if h1 else ''
        tema = hd.find(id='tema')
        tema = tema.extract() if tema is not None else None
        hd.clear()
        if tema is not None: hd.append(tema)
        nh = soup.new_tag('h1'); nh.string = titulo or tit; hd.append(nh)
        sb = soup.new_tag('div', attrs={'class': 'sub'}); sb.string = sub; hd.append(sb)
        nt = soup.new_tag('p', attrs={'class': 'averif', 'role': 'note'}); nt.string = NOTA; hd.append(nt)
    for c in list(w.find_all(['div', 'section'])):   # contenedores que quedaron vacíos
        pass
    for g in list(w.find_all('div', class_='grid')):   # visores con alternativas descartadas
        if sacar_grid: g.decompose()
    MALO = re.compile(r'%|FEM|kN|M20×45|me quedaría|V18|Rev\. ?\d|cada opción|\\Delta|Capacidades|Cargas de diseño|filete de \d|opciones? \d')
    for t in list(w.find_all(['p', 'li', 'table', 'tr', 'h3', 'h4'])):   # párrafos y tablas con cifras, cargas o alternativas superadas
        if t.decomposed or t.find_parent('svg') is not None or t.find_parent('header') is not None:
            continue
        if MALO.search(t.get_text(' ', strip=True)):
            t.decompose()
    for t in list(w.find_all('table')):  # tablas de usos de modelos o cargas superadas
        th = t.get_text(' ', strip=True)
        if re.search(r'\bUso\b|FEM|p99', th): t.decompose()
    ids = {t.get('id') for t in soup.find_all(id=True)}
    for sc in list(soup.find_all('script')):   # scripts de visores que ya no están en la página
        js = sc.string or ''
        refs = set(re.findall(r"getElementById\(['\"]([^'\"]+)", js))
        if refs and not refs <= ids:
            sc.decompose()
    html = str(soup)
    html = html.replace('<body>', '<body>' + nav(salida), 1)
    (OUT / salida).write_text(html, encoding='utf-8')
    return [h.get_text(' ', strip=True) for h in soup.find('div', class_='wrap').find_all('h2')]

R = {}
R['union-central.html'] = recortar('union-central', 'union-central.html', ['Ranura del larguero', 'Requisitos'], 'Unión central desmontable del puente', 'Empalme en X = 0 entre las dos mitades: llaves en horquilla, larguero con 8 M20 en chapas pasantes en ranuras hechas en el taller, riel HEB con chapa interior roscada de 1¼″ (ESTADO §4).')
R['bridas.html'] = recortar('brida-blt', 'bridas.html', ['Concepto pulido', 'Extender la placa roscada'], 'Bridas del puente a la testera', 'Concepto adoptado: base roscada de 1¼″ F-36 soldada a la testera y placa del puente con agujeros pasantes, M20 10.9 pretensado; en la brida lateral (BLT), la superior (BS) y la de refuerzo (ESTADO §5).', True)
_ = ('uniones-antiaflojamiento', 'bulones.html', ['Plan de inspección'], 'Bulonería: criterio antiaflojamiento (propuesta)', 'Pretensado con el K del lote, sin Grower ni trabarroscas, marca de pintura y bulones nuevos en cada mudanza. Propuesta abierta: el pretensado del resto del puente (155 kN ISO §6.3.1 o 179 kN AISC t.J3.1M, como en la unión cinta–puente por D-93) falta fijarlo.')
R['metodo.html'] = recortar('caminos-carga', 'metodo.html', ['1. El método', '2. Visor 3D'], 'Método: caminos de carga en uniones', 'Cómo seguir la fuerza del perfil al nudo, pieza por pieza (cortes, DCL y DCE). Apunte de método: las verificaciones con cifras están en las memorias de cada unión.')

# unión cinta–puente: la página completa del hilo, con la barra de pestañas
cp = (A / 'cinta-puente' / 'index.html').read_text(encoding='utf-8')


def bloque(h, corte=('h2',)):
    """El título h y sus hermanos siguientes hasta el próximo título del mismo nivel o superior."""
    out = [h]
    for x in h.find_next_siblings():
        if x.name in corte:
            break
        out.append(x)
    return out


def limpiar_cp(html):
    """Unión cinta–puente: deja solo lo vigente (opción B, fijo, rozamiento, verificaciones Rev. 6, registro)."""
    s = bs4.BeautifulSoup(html, 'html.parser')
    H = lambda pre, tag='h2': next(h for h in s.find_all(tag) if h.get_text(strip=True).startswith(pre))
    # historial y todo lo que sigue
    hist = H('Historial')
    for x in [hist] + list(hist.find_next_siblings()):
        if x.name != 'script':
            x.decompose()
    # bloques superados (el cálculo, los planos y el procedimiento de revisiones anteriores; la opción A)
    for pre in ('Cálculo desarrollado', 'Cómo se verificó', 'Planos de detalle y de piezas'):
        for x in bloque(H(pre)):
            x.decompose()
    for x in bloque(H('Corte: HOY y PROPUESTA', 'h3'), ('h2', 'h3')):
        x.decompose()
    for x in bloque(H('Verificaciones del fijo', 'h3'), ('h2', 'h3')):
        x.decompose()
    for pane in s.find_all(attrs={'data-tabpane': 'C'}):
        pane.decompose()
    for b in s.find_all('button', attrs={'data-tab': 'C'}) + s.find_all('button', attrs={'data-p': 'desl'}):
        b.decompose()
    for b in s.find_all('button', attrs={'data-tab': 'A'}):
        b.string = 'Verificaciones (memoria Rev. 6)'
    # registro: sin filas descartadas; D-75 queda solo para los fijos; decisiones del 14/12
    h = H('Decisiones, supuestos')
    tb = h.find_next('table')
    for tr in tb.find_all('tr'):
        t = tr.get_text(' ', strip=True)
        if 'descartad' in t:
            tr.decompose()
        elif t.startswith('D-75'):
            tr.find_all('td')[1].string = '½″ en los 2 fijos (asiento 100×200 y chapa vertical 80×200); calce 6,35; poste de 190,95.'
    for fila in (('D-99', 'Deslizantes: asiento ¼″ 150×200, chapa vertical ⅜″ 80×200, grapa ½″ 80×64 soldada al suplemento ¾″ 63,5×80, M20×70 HV 10.9 pretensado.'),
                 ('D-100', 'Supuestos e interpretaciones de la memoria Rev. 6 aceptados; sin límite de flecha (solo se informa para corregir alturas).'),
                 ('D-101', 'Fatiga sobre tubos (Fy 205): curvas de ISO 5049-1 t.21 con techo 205/1,5 = 137 MPa.')):
        tr = s.new_tag('tr')
        for c in fila + ('vigente',):
            td = s.new_tag('td'); td.string = c; tr.append(td)
        tb.append(tr)
    # planos: las láminas de pieza vigentes (DXF cotizados, D-99); las de detalle del 11/12 quedan fuera
    h = H('Planos de la opción B')
    for x in bloque(h)[1:]:
        x.decompose()
    n = len(sorted(OUT.glob('piezas-d99-*.svg')))
    frag = ('<p>Planos de pieza de los deslizantes con las medidas de los DXF cotizados (D-99). '
            '<a href="grapa-piezas.pdf">Piezas (PDF)</a> · <a href="memoria-union-cinta-puente-rev6.pdf">Memoria Rev. 6 (PDF)</a>.</p>'
            + ''.join(f'<figure><img src="piezas-d99-{i}.svg" alt="Planos de pieza, lámina {i} de {n}" style="width:100%;background:#fff"/>'
                      f'<figcaption>Planos de pieza, lámina {i} de {n}.</figcaption></figure>' for i in range(1, n + 1)))
    h.insert_after(bs4.BeautifulSoup(frag, 'html.parser'))
    for d in s.find_all('div', class_='box'):   # aviso de la opción A en la pestaña de verificaciones
        if d.get_text().startswith('Opción A: DESCARTADA'):
            d.decompose()
    for f in s.find_all('figure'):          # P8 arandela Ø84: era de la opción A
        i = f.find('img')
        if i is not None and i.get('src') == 'pieza-4.svg':
            f.decompose()
    out = str(s)
    R = [('asiento ½″ 150×200', 'asiento ¼″ 150×200'),
         ('Agujeros, colisa y filetes no se dibujan', 'Agujeros y filetes no se dibujan'),
         ('<b>Adoptada por Fede el 11/12.</b> En los 20 deslizantes sale el bulón sin pretensar que atravesaba chapa vertical y alma de la UPN. La UPN se retiene',
          '<b>Decisión interna D-87.</b> En los 20 deslizantes ningún bulón atraviesa la chapa vertical ni el alma de la UPN. La UPN se retiene'),
         ('(2 filetes de 8, W10; Fede 11/12)', '(2 filetes de 8, W10)'),
         ('Chapa vertical lisa, calce, poste, cartelas y cubrejuntas: como antes. Uso ISO máximo <span class="pill p-ok">0,57</span> (G4).',
          'Chapa vertical lisa ⅜″; calce, poste, cartelas y cubrejuntas iguales a los del fijo. Máximo ISO <span class="pill p-warn">0,95</span> (G6, distancia al borde).'),
         ('Definidos por Fede y cerrados:', 'Supuestos cerrados (Decisión interna):'),
         ('resueltos en RISA por Fede (10–11/12)', 'resueltos en RISA (10–11/12)'),
         ('definido por Fede', 'cerrado (Decisión interna)'),
         ('sobre el calce y el asiento, como antes.', 'sobre el calce y el asiento.'),
         ('chapa vertical lisa P2B y calce como antes.', 'chapa vertical lisa P2B y calce.'),
         ('chapa vertical 80×200×½″, calce 20×180×6,35, grapa ½″ 78×64 soldada al suplemento ¾″ 60,5×80',
          'chapa vertical 80×200 (½″ en los fijos, ⅜″ en los deslizantes), calce 20×180×6,35, grapa ½″ 80×64 soldada al suplemento ¾″ 63,5×80'),
         ('(P2, con colisa, es de la opción A, descartada).', ''),
         ('(P2, con colisa, es de la opción A, descartada). ', ''),
         ('Piezas de la unión armadas con las medidas de los STEP UCP del 10/12 (20:59) y D-75/D-76: ', 'Piezas de la unión con las medidas de los STEP UCP finales y de los DXF cotizados (D-99): '),
         (', arandela redonda Ø84×6,35 (opción A, descartada)', ''),
         ('Abierta la interpretación I-R6h y la revisión independiente de la Rev. 6 (normas §15).',
          'Pendientes de la memoria Rev. 6 abiertos (lista al pie del recuadro). Supuestos abiertos: S-U07 y S-033.'),
         ('<b>Configuración (D-75, D-87)</b><span>22 apoyos con chapa vertical 80×200 de ½″, calce 20×180×6,35 con doble filete, poste 80×80×6,35 de 190,95. Asiento ½″: 100×200 en los fijos (STEP UCP Fijo; el cálculo usa 94, del lado seguro), 150×200 en los deslizantes.</span>',
          '<b>Configuración (D-75, D-87, D-99)</b><span>22 apoyos con poste 80×80×6,35 y calce 20×180×6,35 con doble filete. Fijos: asiento ½″ 100×200 (el cálculo usa 94, del lado seguro) y chapa vertical ½″ 80×200. Deslizantes: asiento ¼″ 150×200 y chapa vertical ⅜″ 80×200.</span>'),
         ('Grapa ½″ soldada al suplemento ¾″ (una pieza), 1 M20 HV 10.9 pretensado; chapa vertical lisa. Uso ISO máximo <span class="pill p-ok">0,57</span> (G4).',
          'Grapa ½″ 80×64 soldada al suplemento ¾″ 63,5×80, 1 M20×70 HV 10.9 pretensado; chapa vertical lisa. Máximo AISC <span class="pill p-ok">0,71</span> (S9gbC); ISO <span class="pill p-warn">0,95</span> (G6, distancia al borde).'),
         (' Abierta: I-R6h (tablas ISO de Fe 360 en filetes sobre tubo).<br/><b>Estado al 11/12.</b> Fede adoptó la opción B para los deslizantes; la A queda descartada por norma (pestaña Comparación). Verificado con RISA V19_V2 y V19_Roz (7 posiciones), cada verificación con una sola combinación. Revisión independiente de la B hecha e incorporada.',
          ' Fatiga sobre tubos con las curvas de ISO 5049-1 t.21 y techo 205/1,5 = 137 MPa (D-101). Verificado con RISA V19_V2 y V19_Roz (7 posiciones), cada verificación con una sola combinación; revisión independiente hecha e incorporada.'),
         ('<b>Orden de módulos (adoptado, armado real de Fede 14/12):</b>', '<b>Orden de módulos (Decisión interna, 14/12):</b>'),
         ('129 hacia el tensor), I-R6h, IDEA StatiCa del fijo y revisión independiente de la Rev. 6.',
          '129 hacia el tensor); nota de plano «filete al espesor total» en los bordes de 6,35 (AISC J2.2b); IDEA StatiCa del fijo cuando haya licencia (D-102). Sin supuestos abiertos.'),
         (' (D-69)', ' (D-102)'),
         ('Con el rozamiento, el filete asiento–poste del fijo pasa de 0,70 a 0,88 y los bulones del fijo de 0,57 a 0,85.', 'Con el rozamiento gobiernan el filete asiento–poste y los bulones del fijo (ver la tabla de verificaciones).'),
         ('Supuestos abiertos: S-U07 y S-033.', 'Sin supuestos abiertos (arandela endurecida de ambos lados, D-102).'),
         ('Fatiga sobre tubos con las curvas de ISO 5049-1 t.21 y techo 205/1,5 = 137 MPa (D-101).', 'Filete mínimo 6 en toda la unión donde el espesor lo permite (D-102). Fatiga sobre tubos con las curvas de ISO 5049-1 t.21 y techo 205/1,5 = 137 MPa (D-101). Barrido de rosca y apriete aceptados (D-102); torsión del TS M42 por el code check de RISA (H3-6).'),
         ('IDEA StatiCa del fijo; interpretación I-R6h.', 'IDEA StatiCa del fijo.')]
    for a_, b_ in R:
        out = out.replace(a_, b_)
    return out


import subprocess
REV6 = A.parent / 'memorias' / 'union-cinta-puente' / 'rev-6'
for i in range(1, 6):
    subprocess.run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), str(REV6 / 'grapa-piezas.pdf'), str(OUT / f'piezas-d99-{i}.svg')], check=True)
for f in ('pieza-1.svg', 'pieza-2.svg', 'pieza-3.svg', 'detalle-3.svg', 'detalle-4.svg', 'detalle-5.svg'):
    (OUT / f).write_bytes((A / 'cinta-puente' / f).read_bytes())
for f in ('grapa-piezas.pdf', 'memoria-union-cinta-puente-rev6.pdf'):
    (OUT / f).write_bytes((REV6 / f).read_bytes())
cp = limpiar_cp(cp)
(OUT / 'cinta-puente.html').write_text(cp.replace('<body>', '<body>' + nav('cinta-puente.html'), 1), encoding='utf-8')
# Fede, 14 dic 18:21: por ahora el artefacto lleva solo la unión cinta–puente
(OUT / 'solo-cinta-puente.html').write_text(cp, encoding='utf-8')

# resumen
head = re.search(r'<head>.*?</head>', (A / 'caminos-carga' / 'index.html').read_text(encoding='utf-8'), re.S).group(0)
head = re.sub(r'<title>.*?</title>', '<title>Puente recuperador</title>', head)
FILAS = [
    ('Estructura del puente', 'Cordón inferior 120×120×6,35; riel del carro HEB 120; diagonales, transversales y pórticos 80×80×6,35; montantes y cruces 50×50×4,75; dos mitades de ≈ 3,3 t; sin contraflecha.', 'memorias/puente-iso5049/rev-2 (cargas V19)', 'A verificar: rehacer con V19_V2 (D-67)'),
    ('Fatiga de barras', 'Clase C (D-52), soldadura K3, operación de 5 años.', 'memorias/fatiga-barras/rev-9-desde-cero (en pausa)', 'Abierto: extremos de R-ALA y cartelas (D-53) a definir; revisión independiente pendiente'),
    ('Nudos soldados', 'Todo lo que está a ≤ 2 mm se suelda; cartelas y chapas de cierre del riel ya cortadas, se usan como están. Formato C y AISC 360-22 (D-89, D-97, D-98).', 'memorias/nudos-v19', 'En curso (hilo de nudos)'),
    ('Unión cinta–puente', '22 apoyos: 2 fijos (½″, M20×50) y 20 deslizantes con grapa (asiento ¼″, chapa ⅜″, M20×70), D-87, D-99.', 'memorias/union-cinta-puente/rev-6 (V19_V2)', 'Verifica; a verificar por los pendientes de la memoria'),
    ('Unión central', 'Llaves en horquilla sin bridas ni granallado; larguero con 8 M20 en chapas pasantes en ranuras a mano; riel HEB con chapa interior roscada de 1¼″ y rieles a tope. Chapas ya fabricadas.', 'memorias/nudos-v19/01_junta_larguero_rev6; uniones-v19', 'A verificar: separación de bulones 40–56 mm y calce a tope del riel'),
    ('Bridas a la testera', 'Base roscada de 1¼″ F-36 soldada a la testera + placa del puente; M20×60 10.9 pretensado; tres bridas (lateral, superior, de refuerzo).', 'memorias/uniones-v19 (Rev. 1, V19)', 'A verificar: método de apriete, garganta base–testera, respuesta del fabricante'),
    ('Bulonería', 'Pretensado con K del lote, sin Grower ni trabarroscas, bulones nuevos en cada mudanza (D-93 en cinta–puente).', 'handoffs/2026-12-10_uniones-antiaflojamiento.md', 'Propuesta: falta fijar el pretensado del resto del puente (D-93 / D-97)'),
]
filas = ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td class="mono" style="font-size:12px">{c}</td><td>{d}</td></tr>' for a, b, c, d in FILAS)
idx = f'''<!DOCTYPE html><html lang="es">{head}<body>{nav('index.html')}<div class="wrap">
<header><h1>Puente recuperador</h1><div class="sub">Nómade · Scrapper · estado de cada tema del puente al 14 dic 2026</div>
<p class="averif" role="note">{NOTA}</p></header>
<h2>Estado por tema</h2>
<table><thead><tr><th>Tema</th><th>Definido (vigente)</th><th>Memoria</th><th>Estado</th></tr></thead><tbody>{filas}</tbody></table>
<p class="small">Fuente: ESTADO.md, DECISIONES.md y memorias/ del repo ingenieria-mecanica-ot/ingenieria (proyectos/nomade/scrapper). Cada pestaña tiene solo lo vigente de su tema.</p>
</div></body></html>'''
(OUT / 'index.html').write_text(idx, encoding='utf-8')
for k, v in R.items():
    print(k, '→', v)
