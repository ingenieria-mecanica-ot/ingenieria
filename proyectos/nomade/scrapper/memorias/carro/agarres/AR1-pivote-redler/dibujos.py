"""AR1 · esquemas de la memoria del pivote inferior (sobre esquemas.py). Plano (T, U): origen en el eje del perno; T transversal y U a lo largo de la horquilla."""
import json, math
from pathlib import Path
import esquemas as Z
from esquemas import E, pt, R, N
A = json.loads((Path(__file__).resolve().parent / 'resultados.json').read_text()); g = A['geo']; AZ = Z.Z
k = lambda x, d=1: f'{x:.{d}f}'
ralo = lambda P, n: [p for i, p in enumerate(P) if i % n == 0 or math.dist(p, P[i - 1]) > 15 or math.dist(p, P[(i + 1) % len(P)]) > 15]
EN2, RAMA = ralo(g['EN2C'], 3), ralo(g['RAMA'], 4); B, HR = g['B'], g['HR']; S = g['SUP']

def frente():
    e = E(8.6, -215, 330, 'frente'); e.pol(EN2, f='fill=black!6').pol(RAMA, e='thick', f='fill=black!16').rec(*S, e='thin,dashed')
    for x, y in B: e.cir(x, y, 11, f='fill=white')
    for x, y in HR: e.cir(x, y, 11, f='fill=white')
    e.cir(0, 0, 20, f='fill=black!30').eje((0, -70), (0, 410)).eje((-65, 0), (65, 0))
    e.cota((-96, 222), (-96, 362), '140', 1.15).cota((-96, 362), (-16, 362), '80', .75).cota((-96, 222), (0, 0), '222', -1.75, d=(0, 1))
    e.cota((68.8, 151.8), (168.8, 151.8), '100', -.9).cota((168.8, 251.8), (168.8, 151.8), '100', 1.25)
    e.ref((-62, 90), (-105, 60), 'rama interior', 'east').ref((120, 60), (170, 20), 'EN2').ref((20, 0), (80, -45), r'perno $\varnothing40$').ref((-60, 380), (-95, 425), 'suplemento', 'east')
    e.ref((168.8, 251.8), (240, 262), '4 M20 al redler').ref((-16, 362), (60, 420), '4 M20 de horquilla')
    e.fle((240, 310), (240, 390), c=N).tex(235, 392, 'U', 'east').fle((240, 310), (305, 310), c=N).tex(310, 310, 'T', 'west'); return e.out()

def corte():
    e = E(8.4, 560, 700, 'corte'); u = 1
    e.rer(587.3, -24, 603.2, -49, paso=2.6).rer(587.3, 20.5, 603.2, 92, paso=2.6).rer(603.2, 56, 625.4, 92, ang=-45, paso=2.6).rer(625.4, 20.5, 641.3, 92, paso=2.6).rer(625.4, -24, 641.3, -49, paso=2.6)
    e.rer(607.7, 20.5, 620.4, 48, paso=2.).rer(607.7, -49, 620.4, -20.5, paso=2.).rec(622.2, 20.5, 625.4, 30, f='fill=black!50').rec(622.2, -30, 625.4, -20.5, f='fill=black!50')
    e.rec(580.3, -20, 648.3, 20, f='fill=black!12'); e.eje((572, 0), (657, 0))
    for x in (583.4, 643.4): e.rec(x, 18, x + 1.8, 25, f='fill=black!70').rec(x, -25, x + 1.8, -18, f='fill=black!70')
    for a, b, o in ((587.3, 603.2, -.55), (607.7, 620.4, -.55), (625.4, 641.3, -.55)): e.cota((a, -49), (b, -49), k(b - a), o)
    e.cota((603.2, 92), (625.4, 92), '22.2', .35).cota((580.3, -49), (648.3, -49), '68', -1.15)
    e.ref((595, 70), (577, 78), 'rama interior', 'east').ref((633, 70), (655, 78), 'EN2').ref((614, -35), (652, -36), 'EN1').ref((623.8, 25), (652, 45), 'arandela').ref((584.3, 24), (577, 45), 'Seeger', 'east').ref((614, 85), (560 + 17, 100), 'suplemento', 'east')
    return e.out()

def _pie(e, x, y, f, L, t, a_=None, c=R):
    n = math.hypot(*f); e.fle((x - f[0] / n * L, y - f[1] / n * L), (x, y), t, a_=a_, c=c)

def despiece():
    """Cuerpo libre de cada pieza en el plano (T, U)."""
    h, rd, p = A['hq'], A['rd'], A['perno']; o = []
    d = (h['gT'], h['gU']); n = math.hypot(*d); u = (d[0] / n, d[1] / n)
    e = E(5.3, -260, 200, 'dcl rama'); e.pol(RAMA, f='fill=black!8').cir(0, 0, 20.5, f='fill=white')
    e.fle((-u[0] * 125, -u[1] * 125), (-u[0] * 20, -u[1] * 20), f'{k(p["ri"])}', a_='north east')
    for (x, y), v in zip(B, h['v']): e.cir(x, y, 11, f='fill=white').fle((x, y), (x - v[0] * 1.7, y - v[1] * 1.7), c=AZ)
    e.tex(-60, 415, 'rama interior', 'south'); o.append(e.out())
    e = E(5.3, -260, 330, 'dcl en2'); e.pol(EN2, f='fill=black!8').cir(0, 0, 20.5, f='fill=white'); e.fle((-u[0] * 125, -u[1] * 125), (-u[0] * 20, -u[1] * 20), k(p['ro']), a_='north east')
    for (x, y), v in zip(B, h['v']): e.cir(x, y, 11, f='fill=white').fle((x - v[0] * 1.7, y - v[1] * 1.7), (x, y))
    w = redler()
    for (x, y), v in zip(HR, w): e.cir(x, y, 11, f='fill=white').fle((x, y), (x - v[0] * 1.7, y - v[1] * 1.7), c=AZ)
    e.tex(20, 415, 'placa del redler EN2', 'south'); o.append(e.out())
    f = A['f']; q = f['F']; e = E(4.8, -150, 130, 'dcl en1'); e.pol([(-55, -60), (55, -60), (45, 20), (25, 48), (-25, 48), (-45, 20)], f='fill=black!8').cir(0, 0, 20.5, f='fill=white')
    e.fle((f['X'] / q * 105, f['Z'] / q * 105), (f['X'] / q * 20, f['Z'] / q * 20), k(q), a_='south').rer(-75, -72, 75, -60, paso=3)
    e.fle((0, -105), (0, -73), k(f['Z']), c=AZ, a_='north').fle((60, -90), (110, -90), c=AZ).tex(85, -100, k(f['X']), 'north', AZ).mom(-95, -25, 18, 220, 40, c=AZ).tex(-95, 5, f'{f["X"] * .06:.2f} kN·m', 'south', AZ); e.tex(0, 118, 'placa del larguero EN1', 'south'); o.append(e.out())
    return '% esq:dcl\n' + r'\begin{tabular}{@{}c@{\hspace{4mm}}c@{\hspace{4mm}}c@{}}' + '&\n'.join(o) + r'\end{tabular}'

def redler():
    r = A['rd']; J = 20000.; M = r['M']; o = []
    for x, y in HR: a, b = x - r['cT'], y - r['cU']; o.append((r['FT'] / 4 - M * b / J, r['FA'] / 4 + M * a / J))
    return o

def grupo(P, vs, cx, cy, nom, i):
    e = E(5.2, cx - 165, cx + 185, nom); d_ = lambda v, y: (1 if y > cy else -1)
    e.cir(cx, cy, 2.5, f='fill=black').tex(cx + 5, cy - 4, 'C', 'north west')
    for j, ((x, y), v) in enumerate(zip(P, vs)): e.cir(x, y, 11).fle((x, y), (x + v[0] * 1.1, y + v[1] * 1.1), c=R if j == i else AZ).tex(x + (-15 if x < cx else 15) * (1 if (x < cx) != (v[0] < 0) else 1), y + (-14 if v[1] > 0 else 14), k(math.hypot(*v)), ('north' if v[1] > 0 else 'south') + (' east' if x < cx else ' west'), R if j == i else N)
    return e.out()

def perno():
    p = A['perno']; L, a, ri, ro, M = p['L'], p['a'], p['ri'], p['ro'], p['M']
    return Z.diagramas([('V', 'kN', [(0, 0), (0, ri), (a, ri), (a, -ro), (L, -ro), (L, 0)]), ('M', r'N$\cdot$m', [(0, 0), (a, M), (L, 0)])], 10.5, 'perno', [(a, 'EN1')],
        dict(cargas=[(0, k(ri), 1), (a, k(ri + ro), -1), (L, k(ro), 1)], nombre='perno'))

def en1():
    b = A['base']; y, z = abs(b['Y']), b['e']
    return Z.diagramas([('V_y', 'kN', [(0, y), (z, y)]), ('M_x', r'N$\cdot$m', [(0, y * z), (z, 0)]), ('N', 'kN', [(0, -b['Z']), (z, -b['Z'])])], 9.5, 'en1', [(0, 'larguero')], dict(apoyo='izq', cargas=[(z, k(y), -1)], nombre=''))

def rama():
    h, n = A['hq'], A['neta']; gT, gU, v = h['gT'], h['gU'], h['v']; f1 = v[0][0] + v[1][0]; f2 = v[2][0] + v[3][0]; m0 = gU * 56; c1 = -40 * v[0][1] + 40 * v[1][1]; M1 = gT * 222 + m0; M1b = M1 - c1; M2 = M1b + (gT - f1) * 140; c2 = -40 * v[2][1] + 40 * v[3][1]
    assert abs(M2 - c2) < 20 and abs(gT - f1 - f2) < .01; q = 1e-3
    return Z.diagramas([('V', 'kN', [(0, gT), (222, gT), (222, gT - f1), (362, gT - f1), (362, 0)]), ('N', 'kN', [(0, -gU), (222, -gU), (222, -gU + v[0][1] + v[1][1]), (362, -gU + v[0][1] + v[1][1]), (362, 0)]), ('M', r'kN$\cdot$m', [(0, m0 * q), (222, M1 * q), (222, M1b * q), (362, M2 * q), (362, 0)])], 11, 'rama', [(222, 'fila 1'), (362, 'fila 2')],
        dict(cargas=[(0, k(gT), 1), (222, k(f1), -1), (362, k(-f2), 1)], nombre=''))

def seccion(B1, h, tab, nom, ancho=4.6):
    """Sección rectangular B1 x h con las tensiones en las esquinas: tab [(x, y, texto, ancla, color)]."""
    e = E(ancho, -B1 * .95, B1 * .95, nom); e.rer(-B1 / 2, -h / 2, B1 / 2, h / 2, paso=2.6)
    for x, y, t, a, c in tab: e.cir(x, y, B1 * .012, c=c, f=f'fill={c}').tex(x, y + (h * .25 if 'south' in a else -h * .25 if 'north' in a else 0), t, a, c)
    e.eje((-B1 * .62, 0), (B1 * .62, 0)).eje((0, -h * 1.6), (0, h * 1.6)); return '% esq:tensiones\n' + e.out()

def circular():
    p = A['perno']; e = E(4.6, -42, 55, 'seccion perno'); e.cir(0, 0, 20, f='fill=black!12').eje((-26, 0), (26, 0)).eje((0, -26), (0, 26))
    e.cir(0, 20, .8, f='fill=black').cir(0, -20, .8, f='fill=black').tex(2, 21, rf'$-{p["s"]:.0f}$', 'south west', AZ).tex(2, -21, rf'$+{p["s"]:.0f}$', 'north west', R).tex(24, 1, rf'$\tau={p["tau"]:.0f}$', 'south west', N); return '% esq:tensiones\n' + e.out()

def neta():
    n = A['neta']; e = E(6.0, -95, 95, 'neta'); h = 7.94
    for a, b in ((-70, -52), (-28, 28), (52, 70)): e.rer(a, -h, b, h, paso=2.6)
    for x in (-40, 40): e.linea((x - 12, h), (x + 12, h), e='thin,dashed').linea((x - 12, -h), (x + 12, -h), e='thin,dashed')
    s = n['sM'] + n['sN'] + n['sF']; e.cir(70, h, 1, f='fill=red').tex(72, h + 4, f'P: {-s:.0f}', 'south', R).tex(-74, 0, f'{n["sM"] - n["sN"]:.0f}', 'east', AZ)
    e.cota((-70, -h), (70, -h), '140', -.55).cota((-52, h), (-28, h), '24', .3); return '% esq:tensiones\n' + e.out()

def cordon():
    e = E(4.8, -75, 90, 'cordon'); e.rer(-6.35, 0, 6.35, 60, paso=2.4).rer(-60, -6.35, 60, 0, ang=-45, paso=2.4).filete(6.35, 0, 7, 1, 1).filete(-6.35, 0, 7, -1, 1)
    e.fle((0, 85), (0, 62), '', c=R).tex(3, 82, f'{k(A["fil"]["Z"])} kN', 'west', R).ref((-6, 40), (-25, 48), 'EN1', 'east').tex(-64, -10, 'cara del larguero', 'north west').iso((9, 3), (30, 24), '6'); return e.out()
