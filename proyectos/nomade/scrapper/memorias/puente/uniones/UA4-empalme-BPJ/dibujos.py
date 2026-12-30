"""Esquemas de cada verificación del empalme del riel (UA-4). Vista lateral: (z, y) con origen en la junta y el eje del alma. Corte: (x, y) con origen
en el eje del alma, chapa R a la izquierda (interior) y P a la derecha (exterior). Solo dibuja: los valores entran ya calculados."""
import math
import calc as C
from esquemas import E, R, Z, N, mohr, diagramas
from dibujos_u import kn, registrar

HP, HB, XR, XP = C.hp / 2, C.hH / 2, -C.tw / 2 - C.tR, C.tw / 2 + C.tP
FI = [1 / C.n_b - C.sc * r / C.Sr2 for r in C.ri]          # fuerza de cada bulón por unidad de V, contraria a V (equilibrio de media chapa)


def media(ancho=5.4, nom='media chapa', x0=-45, x1=235, corte=True):
    """Media chapa cortada en la junta, con sus tres agujeros."""
    e = E(ancho, x0, x1, nom); a = C.Lp / 2
    e.linea((0, -HP), (a, -HP), (a, HP), (0, HP))
    e.zig((0, -HP), (0, HP)) if corte else e.linea((0, -HP), (0, HP))
    for s in C.s_b: e.cir(s, 0, C.dhP / 2)
    return e


def cuerpo_libre(V=1., ancho=7.0, un='V_y'):
    """Media chapa: el corte entra por la junta y los tres bulones lo equilibran, en fuerza y en momento."""
    e = media(ancho, 'cuerpo libre'); e.fle((-14, -48), (-14, 20)).tex(-14, -52, f'${un}$' if V == 1. else f'${kn(V)}$ kN', 'north', R)
    for s, f in zip(C.s_b, FI):
        L = 34 + 42 * abs(f); d = -1 if f > 0 else 1
        e.fle((s, 0), (s, d * L), c=Z).tex(s + (5 if d > 0 else 0), d * (L - 3) if d > 0 else -L - 3, f'${abs(f):.3f}\\,{un}$' if V == 1. else f'${kn(abs(f) * V)}$', 'west' if d > 0 else 'north', Z)
    for s, q in zip((0, *C.s_b), C.s_b): e.cota((s, HP), (q, HP), f'{q - s:.0f}', .95)
    return '% esq:dcl\n' + e.out()


def esfuerzos(V, ancho=6.6):
    """Corte y momento de la media chapa a lo largo del riel, con las fuerzas reales de los bulones. Convención: dM/dz = V."""
    v = [(0, 0), (0, V)]; m = [(0, 0)]; q = V; M = 0; z = 0
    for s, f in zip(C.s_b, FI):
        M += q * (s - z); m.append((s, M / 1e3)); v.append((s, q)); q -= f * V; v.append((s, q)); z = s
    assert abs(q) < 1e-6 * abs(V) and abs(M) < 1e-6 * abs(V) * 100
    return diagramas([('V', 'kN', [(a, b / 1e3) for a, b in v]), ('M', 'N·m', m)], ancho, 'esfuerzos chapa', [(0, 'junta')] + [(s, f'b{i + 1}') for i, s in enumerate(C.s_b)])


def seccion(ancho=4.6, nom='seccion', bul=True):
    """Corte por un bulón: R, alma del riel y P."""
    e = E(ancho, -75, 75, nom); w = C.tw / 2; h = C.dhP / 2 if bul else 0
    for s in (1, -1):
        y0, y1 = sorted((s * 10, s * HP)) if bul else ((0, HP) if s > 0 else (-HP, 0))
        e.rer(XR, y0, -w, y1, paso=2.4).rer(w, y0, XP, y1, ang=-45, paso=2.4)
        y0, y1 = sorted((s * 10 if bul else 0, s * 52)); e.rer(-w, y0, w, y1, paso=2, ang=-45)
        e.zig((-w - 2, s * 52), (w + 2, s * 52))
    if bul:
        e.rec(XR - C.L_fuera, -10, XP, 10, f='fill=white').rec(XP, -18.5, XP + 4, 18.5, f='fill=white').rec(XP + 4, -17, XP + 16.5, 17, f='fill=white').eje((XR - 8, 0), (XP + 24, 0))
    return e


def corte_bulon(Vb, ancho=4.8):
    e = seccion(ancho, 'bulon corte'); w = C.tw / 2
    for x in (-w, w): e.linea((x, -10), (x, 10), e='very thick', c=R)
    e.fle((0, 78), (0, 55)).tex(4, 70, f'$V_b={kn(Vb)}$ kN', 'west', R)
    return e.fle((XR + 14, -62), (XR + 14, -38), c=Z).fle((XP - 4, -62), (XP - 4, -38), c=Z).tex(XR + 10, -56, '$V_b$', 'east', Z).out()


def traccion_bulon(Tb, ancho=4.8):
    e = seccion(ancho, 'bulon traccion'); a = XP + 16.5
    return e.fle((a, 0), (a + 22, 0)).tex(a + 2, 24, f'$T_b={kn(Tb)}$ kN', 'south west', R).out()


def roza(Vb, F, ancho=4.8):
    e = seccion(ancho, 'rozamiento', False); w = C.tw / 2
    for x in (-w, w): e.linea((x, -HP), (x, HP), e='very thick', c=R)
    e.fle((XR - 24, 0), (XR - 1, 0), c=Z).fle((XP + 24, 0), (XP + 1, 0), c=Z).tex(XP + 4, 5, f'${F / 1e3:.0f}$ kN', 'south west', Z)
    return e.fle((0, 78), (0, 55)).tex(4, 70, f'$V_b={kn(Vb)}$ kN', 'west', R).out()


def desgarro(Vb, borde, lc, nom, ancho=4.4):
    """Agujero, borde horizontal y distancia libre."""
    e = E(ancho, -62, 62, 'desgarro ' + nom); r = C.dhP / 2
    e.linea((-45, borde), (45, borde)).zig((-45, borde), (-45, -26)).zig((45, borde), (45, -26)).zig((-45, -26), (45, -26)).cir(0, 0, r)
    e.linea((-r, 0), (-r, borde), e='thin', c=R).linea((r, 0), (r, borde), e='thin', c=R).fle((0, -20), (0, r - 1)).tex(4, -18, f'${kn(Vb)}$ kN', 'west', R)
    return e.cota((r + 3, r), (r + 3, borde), f'$l_c={lc:.0f}$', -.55, c=R).out()


def contacto(s0, sm, tope=None, ancho=5.0):
    """Extremo del riel cortado en la junta: compresión uniforme más flexión (MPa) en el alto."""
    k = 50 / (s0 + sm); e = E(ancho, -100, 95, 'contacto')
    e.linea((0, -HB), (-80, -HB)).linea((0, HB), (-80, HB)).linea((0, HB - C.tf), (-80, HB - C.tf), e='thin').linea((0, -HB + C.tf), (-80, -HB + C.tf), e='thin').zig((-80, -HB), (-80, HB)).linea((0, -HB), (0, HB), e='very thick', c=R)
    e.macizo([(0, HB), (k * (s0 + sm), HB), (k * (s0 - sm), -HB), (0, -HB)], Z, .16).linea((0, HB), (k * (s0 + sm), HB), (k * (s0 - sm), -HB), (0, -HB), e='semithick', c=Z)
    e.raw(rf'\draw[thin,dashed] ({k * s0:.1f},{HB:.1f}) -- ({k * s0:.1f},{-HB:.1f});')
    e.tex(k * (s0 + sm), HB + 3, f'${s0 + sm:.1f}$ MPa', 'south', Z).tex(max(k * (s0 - sm), 14), -HB - 3, f'${s0 - sm:.1f}$ MPa', 'north', Z).tex(k * s0 + 3, -14, rf'$\sigma_N={s0:.1f}$', 'west')
    return '% esq:tensiones\n' + e.out()


def corte_chapa(V, neta=False, ancho=4.8):
    e = media(ancho, 'corte chapa'); s = C.s_b[0]
    e.linea((s, -HP), (s, -11), e='very thick', c=R).linea((s, 11), (s, HP), e='very thick', c=R).linea((8, -HP), (8, HP), e='very thick', c=R)
    return e.fle((-14, -36), (-14, 30)).tex(-14, -40, f'${kn(V)}$ kN', 'north', R).tex(8, HP + 3, 'bruta', 'south').tex(s + 4, HP + 3, 'neta', 'south west').out()


def flexion(sel, F, neta=False, ancho=4.6):
    """Sección de la chapa en flexión en su plano: tensión elástica que hay y bloque plástico que resiste."""
    e = E(ancho, -52, 100, 'flexion chapa'); h = HP; g = 12 if neta else 0
    for s in (1, -1):
        y0, y1 = sorted((s * g, s * h)); e.rer(-44, y0, -30, y1, paso=2.6)
        e.macizo([(0, s * g), (s * 24 * g / h, s * g), (s * 24, s * h), (0, s * h)], R if s > 0 else Z, .18).linea((s * 24 * g / h, s * g), (s * 24, s * h), (0, s * h), e='semithick')
        e.macizo([(66, s * g), (66 + s * 20, s * g), (66 + s * 20, s * h), (66, s * h)], R if s > 0 else Z, .18).linea((66, s * g), (66 + s * 20, s * g), (66 + s * 20, s * h), (66, s * h), e='semithick')
    e.linea((0, -h - 4), (0, h + 4), e='thin').linea((66, -h - 4), (66, h + 4), e='thin')
    return '% esq:tensiones\n' + e.tex(24, h + 3, f'${sel:.0f}$ MPa', 'south', R).tex(80, h + 3, f'${F:.0f}$ MPa', 'south', R).tex(0, -h - 6, 'elástica', 'north').tex(66, -h - 6, 'plástica', 'north').out()


def tirante(T, planos=(), nom='tirante', ancho=5.0):
    """Media chapa traccionada; en rojo, las líneas de rotura."""
    e = media(ancho, nom, x0=-75); e.fle((-4, 0), (-40, 0)).tex(-42, 6, f'${kn(T)}$ kN', 'south', R)
    for p in planos: e.linea(*p, e='very thick', c=R)
    return e.out()


def alma(T, planos=(), nom='alma', ancho=5.0):
    """Extremo del riel: los bulones empujan el alma hacia el extremo."""
    e = E(ancho, -75, 235, nom)
    e.linea((210, HB), (0, HB), (0, -HB), (210, -HB)).linea((0, HB - C.tf), (210, HB - C.tf), e='thin').linea((0, -HB + C.tf), (210, -HB + C.tf), e='thin').zig((210, -HB), (210, HB))
    for s in C.s_b: e.cir(s, 0, C.dhw / 2)
    for p in planos: e.linea(*p, e='very thick', c=R)
    return e.fle((-4, 0), (-40, 0)).tex(-42, 6, f'${kn(T)}$ kN', 'south', R).out()


def transversal(H, ancho=5.4):
    """Barra articulada en los nudos vecinos con la carga en la junta y su momento."""
    v = H / 2e3; M = H * 126 / 4e3
    return diagramas([('V', 'kN', [(-63, 0), (-63, v), (0, v), (0, -v), (63, -v), (63, 0)]), ('M', 'N·m', [(-63, 0), (0, M), (63, 0)])], ancho, 'transversal', [(-63, 'nudo'), (0, 'junta'), (63, 'nudo')], dict(cargas=[(0, f'${kn(H)}$ kN', -1)]))


def rosca(T=None, ancho=4.8):
    e = seccion(ancho, 'rosca'); x0, x1 = XR - C.L_fuera, -C.tw / 2
    for s in (1, -1): e.linea((x0, s * 10), (x1, s * 10), e='very thick', c=R)
    e.ref((x0 + 8, 10), (XR - 8, 56), '$L_e+2P$', c=R)
    if T: a = XP + 16.5; e.fle((a, 0), (a + 22, 0)).tex(a + 2, 24, f'${kn(T)}$ kN', 'south west', R)
    return e.out()
