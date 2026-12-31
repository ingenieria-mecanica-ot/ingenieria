"""Esquemas de cada verificación de la brida BSR (UA-7). Planta: u = lateral (z del modelo), w = luz (x del modelo) [mm]. Corte: (z, y), con y desde la
cara superior de la base UT. Solo dibuja: los valores entran ya calculados."""
import math
import numpy as np
import calc as K
from esquemas import E, R, Z, N, mohr, diagramas
from dibujos_u import kn, registrar, bulon, apriete, espesor, grupo, filete, chapa

H = K.G_HALF; B = [(z, x) for x, z in K.BUL]; A = np.array(K.A_TUBO)[[2, 1]]; Q = np.array(K.N_TUBO)[[2, 1]]; P0 = np.array(K.E_TUBO)[[2, 1]]
zy = lambda s, n: tuple(P0 + s * A + n * Q)          # s: a lo largo del tubo desde su extremo; n: normal


def planta(ancho=4.4, nom='planta', m=35, piezas=True):
    e = E(ancho, -H - m, H + m, nom); e.rec(-H, -H, H, H, e=f'thick,rounded corners={K.G_R * e.k:.3f}cm')
    if piezas:
        e.rer(-74.8, -6.35, 70, 6.35, paso=2, e='thin')
        for s in (1, -1): e.rer(K.N1_Z[0], min(s * 6.35, s * K.N1_X[1]), K.N1_Z[1], max(s * 6.35, s * K.N1_X[1]), paso=2, e='thin')
    for u, w in B: e.cir(u, w, 11, f='fill=white')
    return e


def lateral(e, tubo=True, largo=150):
    """Cartela G1 de costado, placa G en corte y el tubo."""
    e.rer(-H, 0, H, K.T_G, paso=2.2).pol(K.G1_POLI)
    if tubo: e.linea(zy(0, 40), zy(largo, 40)).linea(zy(0, -40), zy(largo, -40)).linea(zy(0, -40), zy(0, 40)).zig(zy(largo, -40), zy(largo, 40)).eje(zy(-20, 0), zy(largo + 15, 0))
    return e


def cuerpo_libre(F, t, ancho=6.6):
    """La placa con lo que le hace el tubo (rojo) y lo que le devuelve la base (azul)."""
    e = lateral(E(ancho, -190, 210, 'cuerpo libre')); d = -A if F[1] < 0 else A; a, b = zy(215, 0), zy(160, 0)
    e.fle(a, b) if F[1] < 0 else e.fle(b, a); e.tex(a[0] + 12, a[1], f'$F={kn(math.hypot(F[1], F[2]))}$ kN', 'west', R)
    fil = [sum(x for x, q in zip(t, B) if q[0] == u) for u in (-80, 0, 80)]; m = max(abs(x) for x in fil)
    for u, f in zip((-80, 0, 80), fil):
        L = 18 + 32 * abs(f) / m; e.fle((u, -L), (u, -2), c=Z) if f < 0 else e.fle((u, 0), (u, -L), c=Z); e.tex(u, -L - 3, kn(abs(f)), 'north', Z)
    s = 1 if F[2] > 0 else -1                        # la base reacciona en contra de F_z
    e.fle((s * (H + 50), 6.35), (s * (H + 4), 6.35), c=Z).tex(s * (H + 52), 6.35, kn(abs(F[2])), 'west' if s > 0 else 'east', Z)
    return '% esq:dcl\n' + e.out()


def presion(t, ancho=4.6):
    e = planta(ancho, 'reparto', 12, False)
    for (u, w), x in zip(B, t): e.tex(u, w + (-14 if w > 0 else 14), f'${kn(x)}$', 'north' if w > 0 else 'south', Z if x < 0 else R)
    return e.out()


def corte(v, i, F, ancho=4.6):
    e = planta(ancho, 'corte', 45, False); s = 42 / max(math.hypot(*q) for q in v)
    for k, (u, w) in enumerate(B): e.fle((u, w), (u + v[k][1] * s, w + v[k][0] * s), c=R if k == i else Z)
    return e.tex(0, 38, f'$v_{{{i + 1}}}={kn(math.hypot(*v[i]), 2)}$ kN', 'center', R).tex(0, -38, f'$F_z={kn(F[2])}$ kN', 'center').out()


def bloque(ancho=4.6):
    """Los dos bloques: hacia el borde lateral (relleno) y hacia el de la luz (trazo)."""
    e = planta(ancho, 'bloque', 20, False); e.macizo([(-80, -80), (H, -80), (H, 80), (-80, 80)], R, .08)
    for s in (1, -1): e.linea((-80, s * 80), (H, s * 80), e='very thick', c=R)
    return e.linea((-80, -80), (-80, 80), e='very thick', c=Z).fle((-15, 0), (45, 0)).tex(-20, 0, '$V$', 'east', R).out()


def borde(lc, V, ancho=3.8):
    e = E(ancho, -62, 62, 'borde'); e.linea((-30, 45), (-30, 1.75)).arc(1.75, 1.75, 31.75, 180, 270).linea((1.75, -30), (45, -30)).zig((-30, 45), (45, 45)).zig((45, -30), (45, 45)).cir(0, 0, 11).eje((0, -16), (0, 16))
    return e.linea((-30, 0), (-11, 0), e='very thick', c=R).ref((-22, 0), (-36, -40), f'$l_c={lc:.1f}$', c=R).fle((42, 0), (0, 0)).tex(20, 3, f'${kn(V)}$', 'south', R).out()


def franja(b, p, ancho=4.8):
    e = planta(ancho, 'franja', 40); y = 80 - b
    e.macizo([(-H, y), (-H + p, y), (-H + p, 80), (-H, 80)], R, .22).linea((-H, y), (-H + p, y), e='very thick', c=R)
    return e.cota((-H, y), (-H, 80), f"$b'={b:.1f}$", .4, c=R).cota((-H, H), (-H + p, H), f'$p={p:.0f}$', .4, c=R).out()


def whitmore(bw, ancho=5.0):
    e = lateral(E(ancho, -150, 130, 'whitmore'), largo=120); g = math.tan(math.radians(30)); L = K.LW; m = 40 + L * g
    for s in (1, -1): e.linea(zy(0, s * 40), zy(L, s * 40), e='line width=1.6pt', c=Z).raw(rf'\draw[thin,dashed,{R}] ({zy(L, s * 40)[0]:.1f},{zy(L, s * 40)[1]:.1f}) -- ({zy(0, s * m)[0]:.1f},{zy(0, s * m)[1]:.1f});')
    return e.linea(zy(0, -bw / 2), zy(0, bw / 2), e='very thick', c=R).ref(zy(0, -bw / 2 + 4), (-100, 40), f'$b_W={bw:.1f}$', c=R).out()


def base_g1(N_, V, M, ancho=4.8): return chapa(144.8, 60, N_, V, M, 0, 'G1', ancho)


def pared(q, ancho=4.4):
    """Tubo ranurado en corte: G1 en la ranura y los cuatro filetes; en rojo, el plano de corte de la pared."""
    e = E(ancho, -80, 100, 'pared ranura'); t = 6.35
    for s in (1, -1): e.rer(min(s * 40, s * 40 - s * t), -40, max(s * 40, s * 40 - s * t), 40, paso=2)
    for s in (1, -1):
        y0, y1 = sorted((s * 40, s * (40 - t)))
        e.rer(-40 + t, y0, -7.35, y1, paso=2).rer(7.35, y0, 40 - t, y1, paso=2)
        for g in (1, -1): e.filete(g * 6.35, s * 40, 6, g, s).linea((g * 14.5, y0 - 2), (g * 14.5, y1 + 2), e='very thick', c=R)
    e.rec(-6.35, -58, 6.35, 58, f='fill=white').tex(0, -62, 'G1', 'north')
    return e.ref((14.5, 43), (34, 74), f'$q={q:.0f}$ N/mm', c=R).out()


def seccion_neta(ancho=4.4):
    e = E(ancho, -80, 80, 'ranura'); t = 6.35
    for s in (1, -1): e.rer(min(s * 40, s * 40 - s * t), -40, max(s * 40, s * 40 - s * t), 40, paso=2)
    for s in (1, -1):
        y0, y1 = sorted((s * 40, s * (40 - t))); e.rer(-40 + t, y0, -7.35, y1, paso=2).rer(7.35, y0, 40 - t, y1, paso=2)
    return e.cota((-7.35, 40), (7.35, 40), '$t+2$', .55, c=R, lado='b').cota((-40, -40), (40, -40), '80', -.45).out()


def filetes_tubo(q, ancho=4.8):
    e = lateral(E(ancho, -140, 140, 'filetes tubo'), largo=120)
    for s in (1, -1): e.linea(zy(0, s * 40), zy(K.LW, s * 40), e='line width=2pt', c=R)
    return e.ref(zy(20, 40), (85, 40), f'$q={q:.0f}$ N/mm', c=R).out()


def perimetro(q, ancho=4.4):
    e = planta(ancho, 'perimetro', 40, False); a = 78.25
    for s in (1, -1): e.linea((-a, s * H), (a, s * H), e='line width=2pt', c=R).linea((s * H, -a), (s * H, a), e='line width=2pt', c=R)
    return e.tex(0, 40, f'$q={q:.0f}$ N/mm', 'center', R).cota((-a, -H), (a, -H), '156.5', -.45).out()


def esfuerzos_g1(N_, V, M0, M1, s1, ancho=6.4):
    """Esfuerzos internos de G1 desde la base hasta donde empieza el filete del tubo."""
    return diagramas([('N', 'kN', [(0, 0), (0, N_ / 1e3), (s1, N_ / 1e3), (s1, 0)]), ('V', 'kN', [(0, 0), (0, V / 1e3), (s1, V / 1e3), (s1, 0)]),
                      ('M', 'kN·m', [(0, 0), (0, M0 / 1e6), (s1, M1 / 1e6), (s1, 0)])], ancho, 'esfuerzos G1', [(0, 'base'), (s1, 'filete')])
