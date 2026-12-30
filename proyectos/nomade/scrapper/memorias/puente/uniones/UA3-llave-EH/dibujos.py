"""Esquemas de cada verificación de la llave inferior (UA-3). Vista en el plano del reticulado: z a lo largo de la luz (0 en la junta) e y desde el
borde inferior de las chapas. Solo dibuja: los valores entran ya calculados."""
import math
from esquemas import E, R, Z, N, mohr, diagramas
from dibujos_u import kn, registrar, filete, corte_doble, desgarro

H, ZB, YB, ZE, ZH, C, CH = 250., 16., (47., 103., 159., 215.), 51., -71., 79., 12.7


def placa(pl='E', ancho=4.2, nom='chapa', x1=None):
    """Chapa E o H con su columna al lado (contorno fino) y los cuatro agujeros."""
    s = -1 if pl == 'E' else 1; b = ZE if pl == 'E' else ZH; k = b + s * CH
    e = E(ancho, -190, 130, nom) if pl == 'E' else E(ancho, -130, 190, nom)
    e.linea((s * C, 0), (k, 0), (b, CH), (b, H - CH), (k, H), (s * C, H))
    for x in (s * C, s * 159): e.linea((x, -28), (x, H + 28), e='thin')
    e.zig((s * C, -28), (s * 159, -28)).zig((s * C, H + 28), (s * 159, H + 28))
    for y in YB: e.cir(ZB, y, 11)
    return e


def cuerpo_libre(pl, P=44., e_=95, ancho=5.0):
    """Chapa cortada en la cara de la columna; carga vertical en la línea de bulones."""
    s = -1 if pl == 'E' else 1; b = ZE if pl == 'E' else ZH; k = b + s * CH; q = 1 if pl == 'E' else -1
    e = E(ancho, -230, 230, 'cuerpo libre ' + pl)
    e.linea((s * C, 0), (k, 0), (b, CH), (b, H - CH), (k, H), (s * C, H)).linea((s * C, 0), (s * C, H), e='very thick', c=Z)
    for y in YB: e.cir(ZB, y, 11)
    e.fle((ZB, H + 78), (ZB, H + 8)).tex(ZB + 7, H + 56, f'${P:.0f}$ kN', 'west', R)
    x = s * (C + 20); e.fle((x, 30), (x, 110), c=Z).tex(s * (C + 28), 70, f'${P:.0f}$ kN', 'east' if s < 0 else 'west', Z)
    e.mom(s * C, 190, 34, *((100, 260) if s < 0 else (80, -80)), c=Z).tex(s * (C + 42), 190, f'${P * e_ / 1e3:.2f}$ kN·m', 'east' if s < 0 else 'west', Z)
    return '% esq:dcl\n' + e.cota((min(ZB, s * C), 0), (max(ZB, s * C), 0), f'{e_:.0f}', -.55).out()


def corte(fb): return corte_doble(fb, na=('E', 'H'))
def aprieta(fb, T): return corte_doble(fb, planos=False, T=T, na=('E', 'H'))


def bloque(pl, F, v=True, ancho=3.8):
    """Bloque que se arranca: v, carga vertical; si no, carga a lo largo de la luz."""
    e = placa(pl, ancho, 'bloque v ' + pl if v else 'bloque z ' + pl); b = ZE if pl == 'E' else ZH; s = 1 if pl == 'E' else -1
    if v:
        e.macizo([(ZB, YB[0]), (b, YB[0]), (b, H - CH), (b - s * CH, H), (ZB, H)], R, .1).linea((ZB, YB[0]), (ZB, H), e='very thick', c=R).linea((ZB, YB[0]), (b, YB[0]), e='very thick', c=Z)
        x = (ZB + b) / 2; return e.fle((x, H + 6), (x, H + 56)).tex(x + 6, H + 40, f'${kn(F)}$ kN', 'west', R).out()
    e.macizo([(ZB, YB[0]), (b, YB[0]), (b, YB[-1]), (ZB, YB[-1])], R, .1)
    for y in (YB[0], YB[-1]): e.linea((ZB, y), (b, y), e='very thick', c=R)
    e.linea((ZB, YB[0]), (ZB, YB[-1]), e='very thick', c=Z)
    return e.fle((b, 131), (b + s * 62, 131)).tex(b + s * 36, 138, f'${kn(F)}$', 'south', R).out()


def esfuerzos(Fy, Fz, e_, dy, ancho=6.0):
    """Esfuerzos de la chapa entre la cara de la columna y la línea de bulones."""
    k = 1e6; return diagramas([('V', 'kN', [(0, 0), (0, Fy / 1e3), (e_, Fy / 1e3), (e_, 0)]), ('N', 'kN', [(0, 0), (0, Fz / 1e3), (e_, Fz / 1e3), (e_, 0)]),
        ('M', 'kN·m', [(0, 0), (0, (Fy * e_ + Fz * dy) / k), (e_, Fz * dy / k), (e_, 0)])], ancho, 'esfuerzos chapa', [(0, 'columna'), (e_, 'bulones')])


def seccion(sM, sN, M, ancho=4.8):
    """Tensión normal en el alto de la chapa, en la cara de la columna: flexión más axial."""
    e = E(ancho, -150, 240, 'tension chapa'); h = H / 2; a, b = sM + sN, sN - sM; k = 70 / max(abs(a), abs(b))
    e.linea((0, -h), (110, -h)).linea((0, h), (110, h)).zig((110, -h), (110, h)); y0 = -sN / sM * h
    e.macizo([(0, y0), (-a * k, h), (0, h)], R, .18).macizo([(0, y0), (-b * k, -h), (0, -h)], Z, .18).linea((-a * k, h), (-b * k, -h), e='semithick').linea((0, -h), (0, h), e='very thick', c=R)
    e.tex(-a * k, h + 8, rf'${a:.1f}$ MPa', 'south', R).tex(-b * k, -h - 8, rf'${b:.1f}$ MPa', 'north', Z).mom(165, 0, 38, -80, 80)
    return '% esq:tensiones\n' + e.tex(211, 0, rf'${M / 1e6:.2f}$', 'west', R).out()


def pandeo(pl, e_, ancho=5.0):
    """Chapa comprimida vista de canto: empotrada en la columna y guiada en la línea de bulones."""
    t = 12.7 if pl == 'E' else 6.35; e = E(ancho, -45, e_ + 60, 'pandeo ' + pl)
    e.rer(-14, -26, 0, 26, paso=4).linea((0, -t / 2), (e_, -t / 2)).linea((0, t / 2), (e_, t / 2)).linea((e_, -t / 2), (e_, t / 2))
    n = 24
    e.linea(*[(e_ * i / n, 14 * (1 - math.cos(math.pi * i / n)) / 2) for i in range(n + 1)], e='dashed', c=Z)
    e.fle((e_ + 45, 0), (e_ + 4, 0)).tex(e_ + 26, 5, '$F_z$', 'south', R)
    return e.cota((0, -26), (e_, -26), f'{e_:.0f}', -.45).out()


def bruta(pl, F, ancho=3.8):
    s = -1 if pl == 'E' else 1
    return placa(pl, ancho, 'bruta ' + pl).linea((s * C, 0), (s * C, H), e='line width=1.8pt', c=R).out()


def neta(pl, ancho=3.8):
    e = placa(pl, ancho, 'neta ' + pl); ys = [0] + [q for y in YB for q in (y - 11, y + 11)] + [H]
    for a, b in zip(ys[::2], ys[1::2]): e.linea((ZB, a), (ZB, b), e='line width=1.8pt', c=R)
    return e.out()


def cordon(pl, qn, qm, qy, ancho=4.4):
    """Fuerza por unidad de largo del filete: normal a la cara (roja), de un extremo (máxima) al otro, y paralela (azul)."""
    s = -1 if pl == 'E' else 1; e = placa(pl, ancho, 'cordon ' + pl); k = 60 / qn
    e.macizo([(s * C, H), (s * (C + qn * k), H), (s * (C + qm * k), 0), (s * C, 0)], R, .18).linea((s * C, 0), (s * C, H), e='line width=1.8pt', c=R)
    e.tex(s * 125, 140, f'${qn:.0f}$', 'south', R)
    return e.fle((s * (C - 22), 25), (s * (C - 22), 85), c=Z).tex(s * (C - 22), 93, f'${qy:.0f}$', 'south', Z).out()


def pared(pl, F, corte=False, ancho=4.8):
    """Corte horizontal de la columna 80 × 80 × 6.35: la chapa carga la cara (líneas de fluencia o corte junto a los filetes)."""
    nom = ('corte pared ' if corte else 'pared ') + pl; e = E(ancho, -60, 130, nom); t = 6.35
    e.rer(0, -40, t, 40, paso=3).rer(-48, 40 - t, 0, 40, paso=3).rer(-48, -40, 0, -40 + t, paso=3).zig((-48, 40 - t), (-48, 40)).zig((-48, -40), (-48, -40 + t))
    ys = [(-6.35, 6.35)] if pl == 'E' else [(-13.7, -7.35), (7.35, 13.7)]
    for a, c in ys:
        e.rec(-30, a, 74, c, f='fill=white').zig((74, a), (74, c))
        if pl == 'E' or a > 0: e.macizo([(t, c), (t + 6, c), (t, c + 6)], N, .8)
        if pl == 'E' or a < 0: e.macizo([(t, a), (t + 6, a), (t, a - 6)], N, .8)
        if corte:
            for y in ((a, c) if pl == 'E' else ((a,) if a < 0 else (c,))): e.linea((0, y), (t, y), e='very thick', c=R)
    if not corte:
        f = max(c for _, c in ys); e.linea((t, 40), (t + 12, f), e='dashed', c=Z).linea((t, -40), (t + 12, -f), e='dashed', c=Z)
        for y in (37, f + 2, -f - 2, -37): e.cir(t / 2, y, 1.8, f='fill=' + Z)
    return e.fle((78, 0), (112, 0)).tex(116, 0, f'${kn(F)}$ kN', 'west', R).cota((-48, -40), (-48, 40), '80', .45).out()


def bordes(ancho=4.0):
    e = placa('E', ancho, 'bordes')
    return e.cota((ZE, 0), (ZE, YB[0]), '47', -.45).cota((ZE, YB[0]), (ZE, YB[1]), '56', -.45).cota((ZE, YB[-1]), (ZE, H), '35', -.45).cota((ZB, 0), (ZE, 0), '35', -.45).out()
