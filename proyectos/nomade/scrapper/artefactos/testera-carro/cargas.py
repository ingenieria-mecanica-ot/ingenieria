"""Esquema de las cargas de la testera motriz, pieza por pieza (cuerpos libres). Los números salen de calculo.py. Lo usa construir.py."""
import calculo as c
f = lambda v, d=1: f'{v:.{d}f}'
W = c.nt.W; N0, N1 = min(c.Nw), max(c.Nw); H = max(z['H'] / z['nu'] for z in c.n.F)
FT = c.TN / c.bx / 2                                  # par de servicio repartido en las 4 patas: dos tiran y dos empujan, kN cada una (bx en mm, TN en N·m)
def flecha(x0, y0, x1, y1, col='#c0392b'): return f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{col}" stroke-width="3" marker-end="url(#cgr{"a" if col == "#2b6cb0" else ""})"/>'
def tx(x, y, *L, a='middle', n=13, col='currentColor', w=400): return ''.join(f'<text x="{x}" y="{y + i * (n + 4)}" text-anchor="{a}" style="font-size:{n}px;font-weight:{w};fill:{col}">{s}</text>' for i, s in enumerate(L))
def caja(x, y, w, h, col='#dfe6ea'): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" stroke="#4a5a63" stroke-width="1.5"/>'
def giro(x, y, r, col='#c0392b'): return f'<path d="M{x - r},{y} A{r},{r} 0 1 1 {x},{y + r}" fill="none" stroke="{col}" stroke-width="3" marker-end="url(#cgr)"/>'
def esquema():
    R = '#c0392b'; A = '#2b6cb0'; o = ['<defs>' + ''.join(f'<marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{k}"/></marker>' for i, k in (('cgr', R), ('cgra', A))) + '</defs>']
    for x, t in ((130, '1. Rueda y eje'), (400, '2. Reductor KL2'), (690, '3. Soporte del reductor'), (930, '4. Garra')): o.append(tx(x, 24, t, n=15, w=600))
    # 1 rueda
    o += ['<circle cx="130" cy="180" r="62" fill="#dfe6ea" stroke="#4a5a63" stroke-width="1.5"/><circle cx="130" cy="180" r="20" fill="#fff" stroke="#4a5a63"/>', flecha(130, 330, 130, 248, R), tx(130, 350, f'riel: {f(N0)} a {f(N1)} kN', '(RISA, sin factor)', col=R), flecha(130, 70, 130, 154, R), tx(130, 60, 'carga del carro'), giro(130, 180, 38), tx(218, 172, 'par', f'{f(c.TN, 0)} N·m', n=12, col=R)]
    # 2 reductor
    o += [caja(325, 130, 150, 110), '<circle cx="400" cy="180" r="20" fill="#fff" stroke="#4a5a63"/>', caja(325, 240, 34, 10), caja(441, 240, 34, 10), flecha(290, 120, 290, 175, R), tx(290, 95, 'peso', f'{f(W)} kN', col=R), '<g transform="translate(800,0) scale(-1,1)">' + giro(400, 180, 36) + '</g>', tx(400, 100, 'reacción al par', f'{f(c.TN, 0)} N·m', col=R),
          flecha(342, 306, 342, 256, R), flecha(458, 256, 458, 306, R), tx(342, 326, f'{f(2 * FT)} kN', n=12, col=R), tx(458, 326, f'{f(2 * FT)} kN', n=12, col=R), tx(400, 350, 'las patas: un par que sube', 'y otro que baja'), flecha(500, 235, 500, 180, A), tx(512, 200, 'fuerza', 'interna', a='start', n=12, col=A)]
    # 3 soporte
    o += ['<path d="M602,100H659.8A44,44 0 1 0 720.2,100H778V200L752,226V252H746V240H638V252H632V226L602,200Z" fill="#cfe3d8" stroke="#2f7d5b" stroke-width="1.5"/>'] + [f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="#4a5a63"/>' for x in (620, 760) for y in (112, 156)]
    o += [flecha(655, 180 + 10, 655, 230, R), flecha(725, 230, 725, 180 + 10, R), tx(690, 70, 'rodea la tapa del rodamiento;', '4 M16 a la pared', n=12), tx(690, 130, 'las mismas', 'dos fuerzas', n=11, col=R), flecha(690, 300, 690, 252, A), tx(690, 320, f'{f(c.PDT)} kN: el eje baja {f(c.DT, 2)} mm', f'{f(c.PPT)} kN: el soporte se deforma con el par', f'{f(c.PLZ)} kN: armado', n=12, col=A)]
    # 4 garra
    o += ['<path d="M915,90H940V260H890V246H915Z" fill="#f3cdbb" stroke="#d85a30" stroke-width="1.5"/>'] + [f'<circle cx="927" cy="{y}" r="5" fill="#fff" stroke="#4a5a63"/>' for y in (115, 165)] + [flecha(900, 200, 900, 242, R), tx(930, 290, f'{f(c.FG)} kN, solo si', 'el carro se levanta', col=R)]
    o.append(tx(20, 405, 'Rojo: cargas de afuera. Salen de RISA, del motor y del catálogo.', a='start', col=R) + tx(20, 425, 'Azul: fuerzas internas. Aparecen porque el reductor está tomado en dos lugares, el eje y el soporte.', a='start', col=A))
    return '<svg viewBox="0 0 1040 440" role="img" aria-label="Cargas de la testera pieza por pieza">' + ''.join(o) + '</svg>'
