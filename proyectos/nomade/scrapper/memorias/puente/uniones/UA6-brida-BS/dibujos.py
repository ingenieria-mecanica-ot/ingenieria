"""Esquemas de cada verificación de la brida superior BS (UA-6). Coordenadas de la placa BS-G en planta: u lateral, w en la luz [mm],
desde el centro del grupo de bulones. Solo dibuja: los valores entran ya calculados."""
import math
from esquemas import E, R, Z, N, mohr, elemento
from dibujos_u import kn, registrar, bulon, apriete, voladizo, espesor, grupo, filete

B = [(-180, 80), (0, 80), (180, 80), (-180, -80), (0, -80), (180, -80)]
CHAPAS = [(-96.3, -124, -83.6, -50), (-40, -6.4, 207.8, 6.4), (-96.3, 40, -83.6, 105), (-195, -6.4, -130, 6.4), (53.7, 6.4, 66.4, 71.3), (53.7, -71.4, 66.4, -6.4)]


def planta(ancho=5.2, nom='planta', m=30, piezas=True):
    e = E(ancho, -210 - m, 210 + m, nom); e.rec(-210, -110, 210, 110, e=f'thick,rounded corners={31.75 * e.k:.3f}cm')
    if piezas:
        for c in CHAPAS: e.rer(*c, paso=2, e='thin')
        e.rer(-130, -40, -50, 40, paso=2).rec(-123.6, -33.6, -56.4, 33.6, f='fill=white', e='thin')
    for u, w in B: e.cir(u, w, 11, f='fill=white')
    return e


def tracciones(T, i, ancho=5.8):
    e = planta(ancho, 'tracciones', 14)
    for k, (u, w) in enumerate(B):
        c = R if k == i else N; e.cir(u, w, 11, f=f'fill={c}!{40 if k == i else 0}', c=c)
        e.tex(u + (-15 if u > 0 else 15), w + (-1 if u else 0), kn(T[k]), 'east' if u > 0 else 'west', c)
    return e.out()


def cuerpo_libre(Fy, M, C, T, ancho=7.0):
    """Corte vertical a lo largo de la placa (lado de 420): fuerza y momento de las barras, tracción de cada fila y apoyo en el borde."""
    e = E(ancho, -290, 320, 'cuerpo libre'); g = 1 if M > 0 else -1
    e.rer(-210, 0, 210, 14, paso=2.2).rec(-130, 14, -50, 80, e='thin').rec(-40, 14, 208, 60, e='thin').zig((-130, 80), (-50, 80))
    tx = max(T)
    for u, t in zip((-180, 0, 180), T): e.eje((u, -12), (u, 28)).fle((u, 0), (u, -18 - 45 * t / tx), c=Z).tex(u + 8, -14 - 45 * t / tx, kn(t), 'west', Z)
    for x in range(-150, 160, 60): (x not in (-150, 30)) and e.fle((x, -40), (x, -3), c=Z, e='thin')
    b = -210 * g; e.fle((b, -90), (b, -3), c=Z).tex(b, -94, f'$C={kn(C)}$', 'north', Z)
    e.fle((0, 150), (0, 66)).tex(8, 145, f'$F_y={kn(abs(Fy))}$', 'west', R).mom(-190, 110, 40, -30 if g > 0 else 210, 210 if g > 0 else -30, '', R).tex(-190, 156, f'$M_u={abs(M) / 1e6:.2f}$ kN·m', 'south', R)
    e.tex(214, 7, 'BS-G', 'west').tex(60, -94, f'apoyo $F_y$ repartido', 'north', Z)
    return '% esq:dcl\n' + e.out()


def corte(S, i, F, ancho=5.8):
    e = planta(ancho, 'corte', 14, False); s = 38 / max(math.hypot(*x) for x in S)
    for k, (u, w) in enumerate(B): e.fle((u, w), (u + S[k][0] * s, w + S[k][1] * s), c=R if k == i else Z)
    u, w = B[i]; e.tex(0, 8, f'$V_{{{i + 1}}}={kn(math.hypot(*S[i]))}$ kN', 'south', R).tex(0, 0, f'$F_u={kn(F[0])}$, $F_w={kn(F[1])}$', 'north')
    return e.out()


def bloque(d, ancho=5.4):
    """Bloque que se arranca de BS-G: rojo grueso, planos de corte; azul grueso, planos de tracción."""
    e = planta(ancho, 'bloque ' + d, 14, False); y = 80
    if d == 'lat':
        for s in (1, -1): e.linea((-180, s * y), (210, s * y), e='very thick', c=R)
        e.linea((-180, -y), (-180, y), e='very thick', c=Z).fle((40, 0), (110, 0)).tex(34, 0, '$F_u$', 'east', R).macizo([(-180, -y), (210, -y), (210, y), (-180, y)], R, .08)
    else:
        for u in (-180, 180): e.linea((u, -y), (u, 110), e='very thick', c=R)
        e.linea((-180, -y), (180, -y), e='very thick', c=Z).fle((60, -30), (60, 30)).tex(66, 0, '$F_w$', 'west', R).macizo([(-180, -y), (180, -y), (180, 110), (-180, 110)], R, .08)
    return e.out()


def borde(e_, lc, V, ancho=4.0):
    """Agujero de esquina: distancia al borde y distancia libre."""
    e = E(ancho, -62, 62, 'borde'); r = 31.75; cx, cy = -30 + r, -30 + r; q = 1 / math.sqrt(2)
    P = [(-30, 45), (-30, cy)] + [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(180, 271, 6)] + [(45, -30)]
    e.linea(*P).zig((-30, 45), (45, 45)).zig((45, -30), (45, 45)).cir(0, 0, 11).eje((-16, 0), (16, 0)).eje((0, -16), (0, 16))
    e.linea((-11 * q, -11 * q), (-e_ * q, -e_ * q), e='very thick', c=R).ref((-20 * q, -20 * q), (-38, -44), f'$l_c={lc:.1f}$', c=R)
    if V: e.fle((34 * q, 34 * q), (0, 0)).tex(34 * q + 2, 34 * q + 2, f'${kn(V)}$ kN', 'south', R)
    return e.out()


def franja(b, p, ancho=5.2):
    e = planta(ancho, 'franja', 34); f = [(90, 6.4), (210, 6.4), (210, 80), (90, 80)]
    return e.macizo(f, R, .22).linea(f[0], f[1], e='very thick', c=R).cota((210, 6.4), (210, 80), f'$b={b:.1f}$', -.4, c=R).cota((90, 110), (210, 110), f'$p={p:.0f}$', .4, c=R).out()


def separacion(ancho=5.2):
    e = planta(ancho, 'separacion', 40, False); return e.cota((-180, -110), (0, -110), '180', -.45).cota((180, -80), (180, 80), '160', -.75).cota((180, -110), (210, -110), '30', -.45, lado='b').out()


def chapa(L, h, N_, V_, M_, smax, nom, ancho=4.8):
    """Cartela cortada en su base, con la fuerza que baja por ella y la distribución de tensión normal en la cara del corte."""
    e = E(ancho, -.85 * L, .85 * L, 'chapa ' + nom); H = .8 * L
    e.linea((-L / 2, 0), (-L / 2, H)).linea((L / 2, 0), (L / 2, H)).zig((-L / 2, H), (L / 2, H)).linea((-L / 2, 0), (L / 2, 0), e='very thick', c=R)
    s0 = N_ / (L * 12.7); s1 = 6 * M_ / (12.7 * L**2); q = .32 * L / (s0 + s1); a, b = (s0 + s1) * q, (s0 - s1) * q
    e.macizo([(-L / 2, 0), (-L / 2, -a), (L / 2, -b), (L / 2, 0)], Z, .18).linea((-L / 2, 0), (-L / 2, -a), (L / 2, -b), (L / 2, 0), e='thin', c=Z)
    e.fle((0, H + .42 * L), (0, H + .05 * L)).tex(.05 * L, H + .3 * L, f'$N={kn(N_)}$ kN', 'west', R).fle((-.25 * L, .5 * H), (.2 * L, .5 * H)).tex(0, .54 * H, f'$V={kn(V_)}$ kN', 'south', R)
    e.tex(-.48 * L, -a - .05 * L, f'${s0 + s1:.1f}$ MPa', 'north', Z)
    e.tex(0, .1 * H, f'$M={M_ / 1e6:.2f}$ kN·m', 'south', R)
    return '% esq:tensiones\n' + e.out()


def perimetro(q, ancho=5.0):
    """Filete de la base BS-UT: tramos rectos que se cuentan."""
    e = planta(ancho, 'perimetro', 40, False)
    for a, b in (((-178.25, 110), (178.25, 110)), ((-178.25, -110), (178.25, -110)), ((-210, -78.25), (-210, 78.25)), ((210, -78.25), (210, 78.25))): e.linea(a, b, e='line width=2pt', c=R)
    return e.tex(0, 0, f'$q={q:.0f}$ N/mm', 'center', R).cota((-178.25, -110), (178.25, -110), '356.5', -.45).cota((210, -78.25), (210, 78.25), '156.5', -.45).out()


def corte_fila(ancho=13.0):
    """Corte por una fila de bulones. Alturas desde la cara superior de la tapa de la testera."""
    e = E(ancho, -300, 320, 'figura-corte'); y1, y2 = 31.75, 44.45
    e.rer(-250, -15.9, 250, 0, ang=-45, paso=2.6).rer(-210, 0, 210, y1, paso=2.6).rer(-210, y1, 210, y2, ang=-45, paso=2.6)
    e.rec(-130, y2, -50, 170, e='thin').linea((-130, 170), (-50, 170), e='thin').pol([(-40, y2), (207.8, y2), (207.8, 113.4), (136.5, 168.3), (-40, 168.3)], e='thin')
    e.tex(-90, 125, 'CT', 'center').tex(70, 125, 'G2', 'center')
    for x in (-180, 0, 180):
        e.rec(x - 10, y2 + 4 - 45, x + 10, y2 + 4, f='fill=white').rec(x - 18.5, y2, x + 18.5, y2 + 4, f='fill=white', e='thin').rec(x - 15, y2 + 4, x + 15, y2 + 16.5, f='fill=white').eje((x, -8), (x, y2 + 26))
    e.filete(-210, 0, 8, -1, 1).filete(210, 0, 8, 1, 1)
    e.cota((-210, 0), (-210, y1), '31.75', 1.0).cota((-210, y1), (-210, y2), '12.7', 1.0, lado='b').cota((250, -15.9), (250, 0), '15.9', -.5, lado='a')
    e.ref((60, 38), (250, 78), 'BS-G').ref((95, 14), (255, 40), 'BS-UT, z8 todo alrededor').ref((-60, -8), (-40, -42), 'tapa de la testera')
    return e.out()
