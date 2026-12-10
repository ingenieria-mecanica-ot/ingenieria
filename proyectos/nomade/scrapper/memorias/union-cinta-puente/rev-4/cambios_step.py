"""Sección "Cambios al STEP del 10/12 para cerrar" del artefacto: HOY (STEP UCP Fijo/Movil del 10/12) contra PROPUESTA,
cortes y vistas laterales en SVG con los cambios marcados. Geometría medida de los STEP (OCP, 10/12) en mm, origen en el
centro de la cara superior del poste. Uso: from cambios_step import html_cambios."""
K = 1.55                                   # px por mm
GR, OR, BL, LN = '#9aa3ab', '#d85a30', '#8fa9c4', '#33393f'

def _svg(items, x0, x1, y0, y1, titulo):
    W, H = (x1 - x0)*K, (y1 - y0)*K
    X = lambda x: (x - x0)*K
    Y = lambda y: (y1 - y)*K
    out = []
    for it in items:
        k = it[0]
        if k == 'r':                          # rectángulo (za, ya, zb, yb, color, opacidad, trazo)
            _, a, b, c, d, col, op, dash = it
            out.append(f'<rect x="{X(min(a,c)):.1f}" y="{Y(max(b,d)):.1f}" width="{abs(c-a)*K:.1f}" height="{abs(d-b)*K:.1f}" '
                       f'fill="{col}" fill-opacity="{op}" stroke="{LN}" stroke-width="0.8"{" stroke-dasharray=\"4 3\"" if dash else ""}/>')
        elif k == 'c':                        # círculo (z, y, r)
            out.append(f'<circle cx="{X(it[1]):.1f}" cy="{Y(it[2]):.1f}" r="{it[3]*K:.1f}" fill="#fff" stroke="{it[4]}" stroke-width="1.2"/>')
        elif k == 'p':                        # polilínea discontinua (UPN)
            pts = ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in it[1])
            out.append(f'<polygon points="{pts}" fill="{BL}" fill-opacity="0.25" stroke="#5b7fa6" stroke-width="0.9" stroke-dasharray="5 3"/>')
        elif k == 't':                        # texto (z, y, texto, color, ancla)
            out.append(f'<text x="{X(it[1]):.1f}" y="{Y(it[2]):.1f}" font-size="10.5" fill="{it[4]}" text-anchor="{it[5]}" font-family="IBM Plex Sans,sans-serif">{it[3]}</text>')
        elif k == 'n':                        # número de cambio en círculo naranja
            out.append(f'<circle cx="{X(it[1]):.1f}" cy="{Y(it[2]):.1f}" r="8" fill="{OR}"/><text x="{X(it[1]):.1f}" y="{Y(it[2])+3.8:.1f}" '
                       f'font-size="10.5" font-weight="700" fill="#fff" text-anchor="middle" font-family="IBM Plex Sans,sans-serif">{it[3]}</text>')
    return (f'<figure style="margin:0"><figcaption class="small"><b>{titulo}</b></figcaption>'
            f'<svg viewBox="0 0 {W:.0f} {H:.0f}" style="width:100%;max-width:{W:.0f}px;background:#fff;border:1px solid var(--line);border-radius:6px">'
            + ''.join(out) + '</svg></figure>')

def _upn(zi, yb):                              # UPN 140 con el alma contra la cara interior de la chapa (z = zi), base en yb
    return ('p', [(zi, yb), (zi-60, yb), (zi-60, yb+10), (zi-7, yb+10), (zi-7, yb+130), (zi-60, yb+130), (zi-60, yb+140), (zi, yb+140)])

def corte(t, zc, H, calce, yB, prop, tipo):
    """t espesor asiento/chapa; zc = (cara interior, cara exterior) de la chapa; calce = (z0, z1); yB altura del bulón."""
    cA = OR if prop else GR
    it = [('r', -40, -60, 40, 0, GR, .45, False), ('r', -33.65, -60, 33.65, -0.01, '#fff', 1, False),
          ('r', -47, 0, 47, t, GR, .8, False),
          ('r', zc[0], t, zc[1], t + H, OR if prop else GR, .85, False),
          ('r', calce[0], t, calce[1], t + 6.35, OR if prop else GR, .85, False),
          _upn(zc[0], t + 6.35),
          ('c', (zc[0]+zc[1])/2, yB, 4.5, LN)]
    it.append(('t', 0, -50, 'poste 80×80', '#666', 'middle'))
    it.append(('t', 55, t + H + 4, f'chapa {H:g} de alto', cA if prop else '#444', 'start'))
    it.append(('t', 55, t + 1, f'calce {calce[1]-calce[0]:g} a {zc[0]-5-calce[1]:.4g} del pie de W8'.replace('.', ','), cA if prop else '#444', 'start'))
    if prop:
        it += [('n', zc[1] + 12, t + H - 8, 2), ('n', calce[0] - 12, t + 14, 3)]
        if tipo == 'fijo':
            it.append(('n', zc[1] + 12, t + 30, 4))
    elif tipo == 'fijo':
        it.append(('t', 55, t + 30, f'cara interior a {abs(zc[0]):g} (desl.: 24,5)'.replace('.', ',', 1), '#b3261e', 'start'))
    return _svg(it, -75, 175, -65, t + 155, ('PROPUESTA' if prop else 'HOY (STEP 10/12)') + ' · corte transversal')

def lateral(t, L, H, agujeros, colisa, yB, prop):
    it = [('r', -40, -60, 40, 0, GR, .45, False), ('r', -L/2, 0, L/2, t, GR, .8, False),
          ('r', -L/2, t, L/2, t + H, OR if prop else GR, .85, False)]
    if colisa:
        it += [('r', -25, yB - 11, 25, yB + 11, '#fff', 1, False)]
    for xb in agujeros:
        it.append(('c', xb, yB, 11, LN))
    lado = 'colisa 22×50' if colisa else f'2 Ø22 a ±{agujeros[1]:g}'
    it.append(('t', 0, t + H + 6, f'largo {L:g} · {lado}', OR if prop else '#444', 'middle'))
    if prop:
        it.append(('n', L/2 + 12, t + H/2, 1))
    return _svg(it, -128, 128, -65, t + H + 22, ('PROPUESTA' if prop else 'HOY (STEP 10/12)') + ' · vista lateral (desde la UPN)')

def html_cambios(U):
    """U: usos {clave: (hoy, propuesta)} calculados con calc.py (RISA V19_V2 y V19_Roz, la peor)."""
    f2 = lambda x: f'{x:.2f}'.replace('.', ',')
    pill = lambda u: f'<span class="pill {"p-ok" if u <= 0.9 else ("p-warn" if u <= 1.0 else "p-bad")}">{f2(u)}</span>'
    fila = lambda n, que, hoy, prop, porque, k: (f'<tr><td class="n"><b style="color:{OR}">{n}</b></td><td>{que}</td><td>{hoy}</td><td><b>{prop}</b></td>'
                                               f'<td>{porque}</td><td class="n">{(pill(U[k][0]) + " → " + pill(U[k][1])) if k in U else "—"}</td></tr>')
    tab = ('<div class="tbl"><table><tr><th>N.º</th><th>Qué</th><th>HOY (STEP 10/12)</th><th>PROPUESTA</th><th>Por qué</th><th>Uso: hoy → propuesta</th></tr>'
           + fila(1, 'Largo de asiento y chapa vertical (los dos tipos)', '120; bulones del fijo a ±30', '200; bulones del fijo a ±60',
                  'Con ±30 el par de los 2 M20 tiene la mitad de brazo para el momento longitudinal; en el deslizante, la chapa de 6,35 de 120 no resiste la fatiga', 'S15')
           + fila('1', 'idem, deslizante (fatiga de la chapa vertical en el pie del filete)', '120', '200', 'La tensión en el pie del filete va con 1/largo', 'F6bC')
           + fila(2, 'Alto de la chapa vertical (los dos tipos)', '90', '80', 'El contacto de la UPN sube y crece el momento en el pie del filete', 'F6bC90')
           + fila(3, 'Calce (los dos tipos)', '40 de ancho, a 15–17 del pie de W8: peso a 43 de la chapa', '20 de ancho, a 10 del pie de W8: peso a 28; doble filete W9',
                  'Con el peso lejos de la chapa, el asiento de 6,35 del deslizante no resiste la flexión', 'S9gbC')
           + fila(4, 'Posición de la chapa vertical del fijo', 'cara interior a 21,32 del eje (desl.: 24,5)', 'cara interior a 24,5, como el deslizante',
                  'La UPN no puede apoyar contra las dos chapas a la vez; los bulones pretensados la doblarían para cerrar 3,18', 'S15b')
           + '</table></div>')
    g = lambda a, b: f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:10px;margin:8px 0">{a}{b}</div>'
    yB6, yB12 = 6.35 + 45.05, 12.7 + 45.05
    desl = (g(corte(6.35, (24.5, 30.85), 90, (-35.5, 4.5), yB6, False, 'desl'), corte(6.35, (24.5, 30.85), 80, (-10.5, 9.5), yB6, True, 'desl'))
            + g(lateral(6.35, 120, 90, [], True, yB6, False), lateral(6.35, 200, 80, [], True, yB6, True)))
    fijo = (g(corte(12.7, (21.32, 34.03), 90, (-35.5, 4.5), yB12, False, 'fijo'), corte(12.7, (24.5, 37.2), 80, (-10.5, 9.5), yB12, True, 'fijo'))
            + g(lateral(12.7, 120, 90, [-30, 30], False, yB12, False), lateral(12.7, 200, 80, [-60, 60], False, yB12, True)))
    return ('<h3 style="color:' + OR + '">Cambios al STEP del 10/12 para cerrar (4 cambios, sin piezas nuevas)</h3>'
            '<p>Medido de <code>UCP - Fijo.STEP</code> y <code>UCP - Movil.STEP</code> del 10/12 y recalculado con <code>calc.py</code> (RISA V19_V2 y V19_Roz, la peor de las dos, cada una con su combinación). '
            'Naranja con número: lo que cambia. Gris: queda como en tu STEP. Azul a trazos: UPN 140 de la cinta.</p>' + tab
            + '<details open><summary><b>Deslizante (20)</b></summary>' + desl + '</details>'
            + '<details open><summary><b>Fijo (2)</b></summary>' + fijo + '</details>'
            + '<p class="small">Con los 4 cambios: deslizante máximo 0,90 (fatiga de la chapa vertical, igual que antes); fijo: bulones 0,61, chapas 0,47. '
              'El calce de 40 tampoco va con 200 de largo: la flexión del asiento del deslizante da 1,05. Los planos de detalle de abajo ya tienen el largo 200 y la chapa de 80; '
              'el calce y la chapa del fijo se pasan a esta propuesta cuando la confirmes.</p>')
