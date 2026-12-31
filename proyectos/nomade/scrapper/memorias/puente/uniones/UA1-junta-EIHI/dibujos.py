"""Esquemas de cada verificación de la junta del larguero (UA-1). Vista de costado: (u, v), con u a lo largo de la luz (0 en la junta, EI del lado u < 0)
y v desde el eje del larguero. Solo dibuja: los valores entran ya calculados."""
from esquemas import E, R, Z, N, mohr, diagramas
from dibujos_u import kn, registrar, filete, corte_doble, desgarro, tension_alto

COLS, ROWS = (-39., 16.), (-84., -28., 28., 84.)
CONT = {'EI': [(-215, 60), (-159, 60), (-159, 115), (38.3, 115), (51, 102.3), (51, -102.3), (38.3, -115), (-79, -115), (-119, -60), (-215, -60)],
        'HI': [(215, 60), (159, 60), (159, 115), (-58.3, 115), (-71, 102.3), (-71, -102.3), (-58.3, -115), (79, -115), (119, -60), (215, -60)]}
SG = {'EI': -1, 'HI': 1}


def chapa(pl, ancho=4.8, nom='chapa', tubo=True, m=0):
    """EI o HI con su larguero 120 × 120 en contorno fino, cortada dentro del larguero."""
    s = SG[pl]; e = E(ancho, *((-235 - m, 95) if s < 0 else (-95, 235 + m)), f'{nom} {pl}')
    e.linea(*CONT[pl]).zig((s * 215, -60), (s * 215, 60))
    if tubo: e.linea((s * 215, 60), (s * 79, 60), (s * 79, -60), (s * 215, -60), e='thin')
    for u in COLS:
        for v in ROWS: e.cir(u, v, 11)
    return e


def cuerpo_libre(bl, P, Vy, My, Mz, ancho=6.4):
    """EI cortada en la boca de su larguero: lo que trae el larguero (rojo) y la fuerza de cada bulón (azul)."""
    e = E(ancho, -235, 175, 'cuerpo libre EI')
    e.linea((-79, 115), (38.3, 115), (51, 102.3), (51, -102.3), (38.3, -115), (-79, -115)).linea((-79, -115), (-79, 115), e='very thick', c=R)
    k = 62 / max((b['fu'] ** 2 + b['fv'] ** 2) ** .5 for b in bl); s = 1 if sum(b['fu'] for b in bl) > 0 else -1
    for b in bl:
        u, v = b['h']; e.cir(u, v, 9).fle((u, v), (u + s * b['fu'] * k, v + s * b['fv'] * k), c=Z)
    e.fle((-84, 0), (-140, 0)).tex(-145, 0, f'$P={kn(P)}$ kN', 'east', R)
    V = -s * sum(b['fv'] for b in bl); M = -s * sum((b['h'][0] + 79) * b['fv'] - b['h'][1] * b['fu'] for b in bl)      # la cara equilibra a los bulones
    assert abs(abs(M) - abs(Mz)) < 1e3 and abs(abs(V) - abs(Vy)) < 1, (M, Mz, V, Vy)
    e.mom(-92, 62, 24, *((60, 300) if M > 0 else (300, 60))).tex(-125, 62, f'$M_z={abs(Mz) / 1e6:.2f}$ kN·m', 'east', R)
    return '% esq:dcl\n' + e.fle(*(((-92, -100), (-92, -55)) if V > 0 else ((-92, -55), (-92, -100)))).tex(-99, -80, f'$V_y={abs(Vy) / 1e3:.2f}$ kN', 'east', R).out()


def esfuerzos(v, m, us, nus, ancho=6.6):
    """Esfuerzos del larguero en el tramo de la junta, con los momentos de RISA trasladados con el corte del tramo."""
    N_, Vy, Vz, T, My, Mz = v; a, b = -79., 79.
    f = lambda M0, V_: [(a, 0), (a, M0 + V_ * m * a / 1e3), (b, M0 + V_ * m * b / 1e3), (b, 0)]
    return diagramas([('P', 'kN', [(a, 0), (a, -N_), (b, -N_), (b, 0)]), ('M_y', 'kN·m', f(My, Vz)), ('M_z', 'kN·m', f(Mz, -Vy))], ancho, f'esfuerzos {nus}', [(us, nus)])


def aprieta(V, T, ancho=4.8): return corte_doble(V, ancho, planos=False, T=T, na=('EI', 'HI'))
def corte(V, ancho=4.8): return corte_doble(V, ancho, na=('EI', 'HI'))


def traccion(Nt, V=None, ancho=4.8):
    """Bulón entero con la tracción externa en sus dos extremos y, si corresponde, el corte de EI."""
    e = E(ancho, -62, 62, 'traccion bulon'); a, b = 6.4, 13.7
    for s in (1, -1):
        y0, y1 = sorted((s * 10, s * 34)); e.rer(-a, y0, a, y1, paso=2.2)
        for g in (1, -1): x0, x1 = sorted((g * (a + .9), g * b)); e.rer(x0, y0, x1, y1, paso=2.2, ang=-45)
    e.rec(-b, -10, b, 10, f='fill=white')
    for g in (1, -1): e.rec(min(g * b, g * (b + 4)), -18.5, max(g * b, g * (b + 4)), 18.5, f='fill=white').rec(min(g * (b + 4), g * (b + 16)), -16, max(g * (b + 4), g * (b + 16)), 16, f='fill=white').fle((g * 32, 0), (g * 54, 0))
    e.tex(35, 7, f'${kn(Nt)}$ kN', 'south west', R)
    if V: e.fle((0, 60), (0, 36)).tex(3, 52, f'${kn(V)}$ kN', 'west', R)
    return e.out()


def bloque(pl, P, patron, ancho=5.0):
    """Bloque que se arranca hacia el extremo libre: corte por las dos filas extremas (rojo) y tracción (azul)."""
    e = chapa(pl, ancho, 'bloque', tubo=False); s = -SG[pl]; ut = 51 if pl == 'EI' else -71; uc = COLS[0] if pl == 'EI' else COLS[1]
    for v in (ROWS[0], ROWS[-1]): e.linea((uc, v), (ut, v), e='very thick', c=R)
    if patron == 'A':
        e.linea((uc, ROWS[0]), (uc, ROWS[-1]), e='very thick', c=Z).macizo([(uc, ROWS[0]), (ut, ROWS[0]), (ut, ROWS[-1]), (uc, ROWS[-1])], R, .1)
    else:
        for g in (1, -1): e.linea((uc, g * 84), (uc, g * 115), e='very thick', c=Z)
    return e.fle((ut + s * 4, 0), (ut + s * 40, 0)).tex(ut + s * 40, 10, f'${kn(P)}$ kN', 'south', R).out()


def seccion(pl, u, neta=False, ancho=4.6):
    """Sección crítica marcada en la chapa."""
    e = chapa(pl, ancho, 'seccion'); ys = [-115, 115]
    if neta: ys = [-115] + [q for v in ROWS for q in (v - 11, v + 11)] + [115]
    for a, b in zip(ys[::2], ys[1::2]): e.linea((u, a), (u, b), e='line width=1.8pt', c=R)
    return e.out()


def cupla(P, My, so, ancho=5.0):
    """Las dos HI vistas de arriba: la tracción se reparte por mitades y el momento M_y es una cupla entre ellas."""
    e = E(ancho, -62, 84, 'cupla HI'); a = so / 2; F1, F2 = P / 2 + abs(My) / so, P / 2 - abs(My) / so
    for g in (1, -1): e.rer(-40, g * a - 3.2, 28, g * a + 3.2, paso=2.4).zig((28, g * a - 3.2), (28, g * a + 3.2)).linea((-40, g * a - 3.2), (-40, g * a + 3.2), e='very thick', c=R)
    e.fle((32, a), (54, a)).tex(57, a, f'${kn(F1)}$ kN', 'west', R).fle((32, -a), (54, -a)).tex(57, -a, f'${kn(F2)}$ kN', 'west', R)
    return e.cota((-40, -a), (-40, a), f'{so:.1f}', .4).tex(-6, a + 5, 'HI', 'south').tex(-6, -a - 5, 'HI', 'north').out()


def local(Vz, L, M, ancho=5.4):
    """Una HI en el tramo libre, con los extremos sin giro: corte constante y momento de signo cambiado en cada extremo."""
    return diagramas([('V', 'kN', [(0, 0), (0, abs(Vz) / 2e3), (L, abs(Vz) / 2e3), (L, 0)]), ('M', 'N·m', [(0, 0), (0, -M / 1e3), (L, M / 1e3), (L, 0)])], ancho, 'flexion local HI', [(0, 'EI'), (L, 'larguero')])


def tubo(lado, s, ancho=4.4):
    """Larguero 120 × 120 × 6.35 cortado en las ranuras: queda el área neta."""
    e = E(ancho, -95, 95, 'larguero neto'); t = 6.35
    for x0, x1 in ((-60, -60 + t), (60 - t, 60)): e.rer(x0, -60, x1, 60, paso=3)
    xs = [(-s / 2, s / 2)] if lado == 'LI-E' else [(-9.5 - s / 4, -9.5 + s / 4), (9.5 - s / 4, 9.5 + s / 4)]
    pts = [-60 + t] + [q for a in xs for q in a] + [60 - t]
    for a, b in zip(pts[::2], pts[1::2]):
        for y in (-60, 60 - t): e.rer(a, y, b, y + t, paso=3)
    for a, b in xs:
        for y in (-60 + t / 2, 60 - t / 2): e.linea((a, y), (b, y), e='very thick', c=R)
    return e.cota((-60, -60), (60, -60), '120', -.4).tex(0, 0, 'ranuras', 'center', R).out()


def cordones(pl, q, L, ancho=5.0):
    """Filetes de la chapa en las ranuras de arriba y abajo del larguero, con el punto más cargado."""
    s = SG[pl]; e = E(ancho, -70, 370, 'cordones ' + pl)
    X = lambda u: u if s > 0 else 300 - u
    e.linea((0, -60), (330, -60)).linea((0, 60), (330, 60)).linea((0, -60), (0, 60)).zig((330, -60), (330, 60)).linea((300, -60), (300, 60), e='thin')
    e.linea((-45, 110), (0, 110), e='thin').linea((-45, -110), (0, -110), e='thin').zig((-45, -110), (-45, 110)).linea((0, 60), (0, 110)).linea((0, -60), (0, -110))
    for v in (60, -60): e.linea((0, v), (300, v), e='line width=1.8pt', c=R)
    e.cir(0, 60, 6, f='fill=' + R).tex(12, 70, f'$q={q:.0f}$ N/mm', 'south west', R).tex(150, 0, pl + ' dentro del larguero', 'center')
    return e.cota((0, -60), (300, -60), '300', -.5).out()


def bordes(ancho=5.0):
    e = chapa('EI', ancho, 'bordes', m=0)
    return e.cota((COLS[0], -115), (COLS[1], -115), '55', -.4).cota((COLS[1], -115), (51, -115), '35', -.4).cota((51, ROWS[-1]), (51, 115), '31', -.45).cota((51, ROWS[1]), (51, ROWS[2]), '56', -.45).out()


def juego(g, L, ancho=5.0):
    """Una HI en voladizo desde la boca de su larguero: el apriete cierra el juego con EI."""
    e = E(ancho, -30, 130, 'juego'); e.rer(-14, -24, 0, 24, paso=4)
    n = 20; f = lambda x: -10 * (3 * (x / L) ** 2 - (x / L) ** 3) / 2
    e.linea((0, 4), (L, 4)).linea((0, -2), (L, -2)).linea((L, -2), (L, 4)).linea(*[(L * i / n, 1 + f(L * i / n)) for i in range(n + 1)], e='dashed', c=Z)
    return e.fle((L, 30), (L, 6)).tex(L + 3, 22, '$F_g$', 'west', R).cota((0, -24), (L, -24), f'{L:.0f}', -.4).tex(L + 4, -5, f'juego {g:.0f}', 'west', Z).out()
