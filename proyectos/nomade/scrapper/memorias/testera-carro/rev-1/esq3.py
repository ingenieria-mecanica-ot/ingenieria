"""Esquemas de la memoria 3: soporte del motorreductor. Vista de frente: x a lo largo del riel (0 = eje de la rueda), y hacia arriba (0 = eje de la rueda).
Vista de costado: z a lo largo del eje (0 = cara del soporte contra la pared). Medidas en mm, de testera.py."""
from math import *
from esquemas import *
import testera as t
T = t.S_T; YP = t.YP; XI, XD = t.S_X[0] - t.X0, t.S_X[1] - t.X0; ZF = t.S_Z - t.ZG; ZK = t.ZK - t.ZG; Z1, Z2 = (z - t.ZG for z in t.PZ); PX = [x - t.X0 for x in t.PX]
YN = YP - T - t.S_N[1]; XN = (XI + t.S_N[3], XD - t.S_N[3] - t.S_N[0]); TN = t.S_N[0]; R = 'bad'; BX, BY = t.S_B; XM = (XI + XD) / 2
CARA = [(-t.S_W, t.S_Y), (t.S_W, t.S_Y), (t.S_W, t.S_YW), (XD, YP), (XD, YN), (XI, YN), (XI, YP), (-t.S_W, t.S_YW)]
def frente(e, sup=True, bul=True, e_='thick'):
    e.pol(CARA, e=e_).cir(0, 0, t.S_D / 2, e=e_).linea((XI, YP), (XD, YP), e='thin').linea((XI, YP - T), (XD, YP - T), e='thin')
    for x in XN: e.linea((x, YP - T), (x, YN), e='thin').linea((x + TN, YP - T), (x + TN, YN), e='thin')
    for sx in (-1, 1):
        if sup: e.rec(sx * BX - 25.5, -t.S_SY, sx * BX + 25.5, t.S_SY, e='very thin,dashed')
        if bul:
            for sy in (-1, 1): e.cir(sx * BX, sy * BY, 9, e='thin')
    return e
def costado(e, x0=0., rayar=True, pared=False):
    """Corte por el plano medio: cara vertical, chapa horizontal y un nervio visto de costado."""
    f = e.rer if rayar else e.rec
    f(x0, YN, x0 + T, t.S_Y); f(x0 + T, YP - T, x0 + ZF, YP)
    e.pol([(x0 + T, YP - T - t.S_CH), (x0 + T, YN), (x0 + Z1 + 15, YN), (x0 + ZF, YP - T - t.S_N[2]), (x0 + ZF, YP - T), (x0 + T + t.S_CH, YP - T)], e='thin')
    e.filete(x0 + T, YP, 6, 1, 1)
    if pared: e.rer(x0 - 9.6 - 19.05, -105, x0 - 9.6, 138, ang=-45)
    return e
def plano_soporte():
    e = E(13.9, -320, 730, 'plano soporte'); frente(e).eje((-200, 0), (200, 0)).eje((0, YN - 12), (0, 105))
    for x in PX: e.eje((x, YP + 14), (x, YN - 8))
    e.cota((-t.S_W, t.S_Y), (t.S_W, t.S_Y), '340', .7).cota((-t.S_W, YN), (-t.S_W, t.S_Y), f'{t.S_Y - YN:.1f}', .5).cota((XI, YN), (XD, YN), '270', -.45).cota((-BX, -BY), (BX, -BY), r'\hspace{9mm}280', -.3).cota((BX, -BY), (BX, BY), '110', -1.5)
    e.cota((t.S_W, 0), (t.S_W, t.S_Y), '85', -.45).cota((t.S_W, t.S_YW), (t.S_W, 0), r'\raisebox{9pt}[0pt][0pt]{100}', -.45).cota((XD, YN), (t.S_W, YN), '70', -.45, d=(1, 0))
    e.ref((-115 * .643, 115 * .766), (-178, 118), 'agujero Ø230', 'south east').ref((BX + 6, BY + 6), (215, 100), '4 M16', 'west').ref((-BX - 25.5, 40), (-215, 60), 'suplemento $51\\times154$', 'east').ref((XN[0] + 4, YN + 8), (-215, -150), 'nervio 9.5', 'east')
    e.tex(0, YN - 78, 'Vista desde el motor', 'north')
    x0 = 395.; costado(e, x0, pared=True).eje((x0 - 45, 0), (x0 + ZF + 15, 0))
    for z in (Z1, Z2): e.eje((x0 + z, YP + 30), (x0 + z, YN - 8))
    e.cota((x0, t.S_Y), (x0 + T, t.S_Y), '12.7', .35, lado='b').cota((x0 + T, YP), (x0 + ZF, YP), f'{ZF - T:.1f}', .5).cota((x0 + T, YN), (x0 + Z1, YN), f'{Z1 - T:.1f}', -.4).cota((x0 + Z1, YN), (x0 + Z2, YN), '165', -.4)
    e.cota((x0 + ZF, YP - T), (x0 + ZF, YP), '12.7', -.4, lado='b')
    e.cota((x0 + ZF, 0), (x0 + ZF, YP), '180', -1.25, d=(0, 1)).iso((x0 + T + 3, YP + 3), (x0 + 75, YP + 100), 'z6').ref((x0 + T + 5, YP - T - 5), (x0 - 22, YN - 62), 'chaflán $10\\times10$', 'east').ref((x0 + 215, YN + 12), (x0 + 230, YN - 62), 'nervio $9.5\\times30$', 'west')
    e.ref((x0 - 20, -60), (x0 - 45, -85), 'pared 19.05', 'east').tex(x0 + 150, YN - 85, 'Corte por el eje de la rueda', 'north')
    return e.out()
def dcl_reductor(G, Tm, q, xg, an=8.6):
    """Motorreductor suelto, visto desde la cola del motor. Rojo: fuerzas de afuera. Azul: lo que le hacen el eje y el soporte."""
    e = E(max(an, 7.4), -330, 330, 'dcl reductor'); e.rec(-130, YP, 130, 150, e='thick').cir(0, 0, 30).tex(70, 120, 'KL2', libre=True).eje((-150, 0), (150, 0)).eje((0, YP - 10), (0, 165))
    e.fle((-xg, 70), (-xg, -40), '').tex(-xg - 6, 70, f'$G={G:.2f}$', 'east', R).mom(0, 0, 42, 30, 240, '').tex(138, 50, f'$T={Tm:.0f}$', 'west', R, libre=True)
    a = (0, 110) if q[1] > 0 else (0, -110); b = (115, 0) if q[0] > 0 else (-115, 0)
    e.fle((0, 0), a, '', Z).tex(a[0] + 6, a[1], f'$q_y={abs(q[1]):.2f}$', 'west', Z, libre=True).fle((0, 0), b, '', Z).tex(-138, b[1] - 50, f'$q_x={abs(q[0]):.2f}$', 'north east', Z, libre=True)
    for x in PX: e.fle((x, YP - 75), (x, YP - 5), '', Z)
    e.tex(XM, YP - 80, 'soporte', 'north', Z).cota((-xg, 150), (0, 150), f'$x_G={xg:.0f}$', .35)
    return '% esq:dcl\n' + e.out()
def marcos(ya, yf, ea, ba, bb, lf):
    """Los dos marcos en L: frente con las franjas y costado con las tres barras."""
    e = E(13.4, -290, 560, 'marcos'); frente(e, e_='thin')
    xh = sqrt(115**2 - yf**2)
    for s in (-1, 1):
        xr = XM + s * (XD - XI - 2 * t.S_N[3] - TN) / 2; a, b = (xh, t.S_W) if s > 0 else (-t.S_W, -xh); e.macizo([(a, yf), (b, yf), (b, ya), (a, ya)], R, .2)
        e.macizo([(min(XM, XM + s * bb), ya), (max(XM, XM + s * bb), ya), (max(XM, XM + s * bb), YP - T), (min(XM, XM + s * bb), YP - T)], Z, .12)
        e.linea((s * ea, yf), (s * ea, ya), (xr, ya), (xr, YP - T / 2), e='very thick', c=R)
        e.raw(rf'\fill[{R}] {pt((s * ea, yf))} circle (4);')
    e.tex(-ea - 30, (ya + yf) / 2, '1', 'east', R).tex(XN[0] + 22, -150, '2', 'west', R).tex(0, YN - 22, 'Vista desde el motor', 'north')
    e.cota((-t.S_W, ya), (-t.S_W, yf), f'{yf - ya:.0f}', .4).cota((-t.S_W, YP - T / 2), (-t.S_W, ya), f'{ya - YP + T / 2:.1f}', .4)
    x0 = 310.; costado(e, x0, rayar=False); zp = x0 + T / 2; ys = YP - T / 2
    e.linea((zp, yf), (zp, ys), (x0 + T + lf, ys), e='very thick', c=R).raw(rf'\fill[{R}] {pt((zp, yf))} circle (4);').raw(rf'\draw[thick,{R}] {pt((zp - 16, yf))} -- {pt((zp + 16, yf))};')
    e.tex(zp - 12, -100, '1 y 2', 'east', R).tex(x0 + 50, ys + 10, '3', 'south', R).cota((x0 + T, YP), (x0 + T + lf, YP), f'$l_f={lf:.1f}$', .35)
    e.raw(rf'\fill[{Z}] {pt((x0 + ZK, 0))} circle (4);').tex(x0 + ZK + 8, 6, 'K', 'south west', Z).eje((x0 - 20, 0), (x0 + ZK + 40, 0)).linea((x0 + ZK, 0), (x0 + ZK, YP), (x0 + T + lf, YP), e='thin,dashed', c=Z)
    e.ref((x0 + ZK, -90), (x0 + ZK + 30, -70), 'carcasa rígida', 'west', Z).ref((zp, yf), (x0 + 60, yf + 40), 'fijo', 'west').tex(x0 + 150, YN - 22, 'Vista de costado', 'north')
    return e.out()
def dcl_soporte(p, w):
    """Soporte suelto, de costado. Rojo: lo que le hace el reductor en K. Azul: lo que le devuelve la pared en el centro de los cuatro bulones."""
    e = E(9.2, -260, 440, 'dcl soporte'); costado(e, 0., rayar=False).eje((-30, 0), (ZK + 60, 0)); k = (ZK, 0)
    e.raw(rf'\fill[{R}] {pt(k)} circle (4);').tex(ZK + 8, 22, 'K', 'south west', R, libre=True)
    sy = 1 if p[1] < 0 else -1; e.fle((ZK, sy * 105), k, '').tex(ZK + 6, sy * 100, f'$p_y={abs(p[1]) / 1e3:.2f}$', 'west', R, libre=True)
    sz = 1 if p[2] < 0 else -1; e.fle((ZK + sz * 110, 0), k, '').tex(ZK + sz * 60, 8, f'$p_z={abs(p[2]) / 1e3:.2f}$', 'south', R, libre=True)
    e.mom(ZK, 0, 48, 210, 330, '').tex(ZK + 30, -55, f'$m_x={abs(p[3]) / 1e6:.3f}$', 'north west', R, libre=True)
    o = (T / 2, 0); e.raw(rf'\fill[{Z}] {pt(o)} circle (4);'); a, b = (T / 2, t.S_Y + 5), (T / 2, t.S_Y + 85); e.fle(*((a, b) if w[1] > 0 else (b, a)), '', Z).tex(T / 2 + 6, t.S_Y + 45, f'$R_y={abs(w[1]) / 1e3:.2f}$', 'west', Z, libre=True)
    a, b = (-120, 0), (-10, 0); e.fle(*((a, b) if w[2] > 0 else (b, a)), '', Z).tex(-122, 0, f'$R_z={abs(w[2]) / 1e3:.2f}$', 'east', Z, libre=True)
    e.mom(T / 2, 0, 60, 120, 240, '', Z).tex(-55, -62, f'$M_x={abs(w[3]) / 1e6:.3f}$', 'north east', Z, libre=True)
    return '% esq:dcl\n' + e.cota((T / 2, YN), (ZK, YN), f'{ZK - T / 2:.2f}', -.5, d=(1, 0)).out()
def sec_T(S, pts, b=135., ag=0., an=5.2):
    """Media chapa horizontal con su nervio, cara cortada, y la tensión normal a lo alto. S = (A1, A2, c, I); pts: [(y bajo el plano medio, valor, rótulo)]."""
    e = E(an, -95, 230, 'seccion T'); hn = S[1] / TN; e.rer(-b / 2, -T / 2, b / 2 - ag, T / 2).rer(b / 2 - 19.5, -T / 2 - hn, b / 2 - 10, -T / 2)
    if ag: e.rec(b / 2 - ag, -T / 2, b / 2, T / 2, e='very thin,dashed')
    e.eje((-b / 2 - 8, -S[2]), (b / 2 + 8, -S[2])).tex(-b / 2 - 10, -S[2], 'G', 'east')
    x0 = 125.; k = max(abs(q[1]) for q in pts); ya, yb = -pts[0][0], -pts[-1][0]
    if not k: return e.tex(-b / 2 - 4, T / 2 + 4, 'A', 'south east', R).tex(b / 2 - 14.75, -T / 2 - hn - 4, 'C', 'north', R).cota((-b / 2, T / 2), (b / 2, T / 2), f'{b:.0f}', .3).out()
    k = 38 / k
    P = [(x0, ya)] + [(x0 + k * q[1], -q[0]) for q in pts] + [(x0, yb)]; e.macizo(P, R, .15).linea(*P[1:-1], c=R).linea((x0, ya + 4), (x0, yb - 4), e='thin')
    for (y, x, r), a_ in zip(pts, ('south west', 'north west', 'west', 'west')): e.tex(*((x0 - 5, -y, f'{r}: {x:.1f}', 'north east') if abs(x) < .05 else (x0 + max(k * x, 0) + 4, -y, f'{r}: {x:.1f}', a_)), R, libre=True)
    return '% esq:tensiones\n' + e.out()
def patas(F, an=5.4):
    """Las cuatro patas vistas desde arriba, con el tiro de cada bulón (kN). F: {(lado, fila): kN}."""
    e = E(an, XI - 60, XD + 70, 'patas'); e.rec(XI, T, XD, ZF).rer(XI, 0, XD, T); m = max(F.values())
    for i, x in enumerate(PX):
        for j, z in enumerate((Z1, Z2)): f = F[(-1, 1)[i], j]; e.cir(x, z, 9, c=R if f == m else N).tex(x - 14 if x > 0 else x + 14, z, f'{f:.2f}', 'east' if x > 0 else 'west', R if f == m else N, libre=True)
    e.cota((PX[0], Z2), (PX[1], Z2), '150', .75).cota((XD, Z1), (XD, Z2), '165', -.4)
    return e.tex(XM, -8, 'cara vertical', 'north').out()
def pie_nervios(TE, an=6.4):
    """Corte por la primera fila de patas: el pie macizo del KL2, la chapa de 12.7 y los dos nervios. Rojo: tiro de los bulones; azul: lo que sostienen los nervios."""
    e = E(an, XI - 40, XD + 40, 'pie y nervios'); tn, hn = t.S_N[:2]; bv = XD - XI - 2 * t.S_N[3] - tn; tt = t.S_T
    e.rer(-149, 0, 69, 28, ang=-45).rer(XI, -tt, XD, 0)
    for s in (-1, 1): x = XM + s * bv / 2; e.rec(x - tn / 2, -tt - hn, x + tn / 2, -tt).fle((x, -tt - hn - 4), (x, -tt - hn - 44), '', Z)
    for x in PX: e.eje((x, -tt - 14), (x, 40)).fle((x, 44), (x, 84), '', R)
    e.tex(PX[1] + 6, 70, f'$T={TE:.2f}$ kN', 'west', R, libre=True).tex(XM, 34, 'pie del KL2, 28', 'south', libre=True)
    return e.cota((PX[1], -tt), (XM + bv / 2 - tn / 2, -tt), '40.5', -.5).out()
def franja(yf, ya, N_, M_):
    """Franja de la cara vertical al costado del agujero, cortada en el borde de los suplementos. Azul: esfuerzos internos en la cara cortada."""
    e = E(5.0, -235, 95, 'franja'); frente(e, sup=False, bul=False, e_='very thin'); xh = sqrt(115**2 - yf**2)
    e.macizo([(-t.S_W, yf), (-xh, yf), (-xh, ya), (-t.S_W, ya)], R, .25).linea((-t.S_W, yf), (-xh, yf), e='very thick', c=Z)
    xc = -(t.S_W + xh) / 2; e.fle((xc, yf + 4), (xc, yf + 70), '', Z).tex(xc - 5, yf + 74, '$N$', 'south', Z, libre=True).tex(XM, YN - 12, f'$N={N_ / 1e3:.2f}$ kN, $M={M_ / 1e3:.0f}$ N' + chr(183) + 'm', 'north', Z, libre=True)
    return '% esq:tensiones\n' + e.cota((-t.S_W, yf), (-xh, yf), f'{t.S_W - xh:.1f}', -.25, d=(1, 0)).out()
def cordones(CD, pto, an=5.4):
    """Grupo de cordones contra la cara vertical, como líneas. En rojo, el punto más cargado."""
    e = E(an, -190, 190, 'cordones')
    for a, b in CD: e.linea(a, b, e='very thick')
    e.raw(rf'\fill[{R}] {pt(pto)} circle (5);').eje((-160, 0), (160, 0)).eje((0, -40), (0, 20)).tex(165, 0, '$x$', 'west').tex(6, 6, '$y$', 'south west')
    return e.cota(CD[0][1], CD[0][0], '270', .5).out()
def bulones_pared(V, Tt, an=5.4):
    e = E(an, -230, 230, 'bulones pared'); frente(e, sup=False, e_='very thin')
    for sx in (-1, 1):
        for sy in (-1, 1): e.cir(sx * BX, sy * BY, 9, c=R)
    e.cota((-BX, BY), (BX, BY), '280', .95).cota((BX, -BY), (BX, BY), '110', -.75)
    return e.tex(0, YN - 14, f'$V={V:.2f}$ kN, $T={Tt:.2f}$ kN por bulón', 'north', R).out()
def alma(ys):
    """Alma del cajón en la fila de bulones del soporte: sección neta."""
    e = E(4.6, -150, 150, 'alma'); e.rer(-2.4, 0, 2.4, 220, paso=2.2)
    for y in (-55, 55): e.rec(-2.4, 82 + y - 9, 2.4, 82 + y + 9, f='fill=white', e='thin').ref((2.4, 82 + y), (40, 82 + y), 'Ø18', 'west')
    return e.cota((-2.4, 0), (-2.4, 220), '220', .5).ref((0, 200), (40, 205), 'alma 4.8', 'west').out()

def empuje(an=10.5):
    """Eje suelto, de costado, con la rueda, los dos rodamientos y el reductor. Rojo: empuje de la rueda. Azul: lo que lo equilibra."""
    e = E(an, -190, 330, 'empuje'); e.rec(-150, -10, 260, 10).rec(-35, -70, 35, 70, e='thick').tex(0, 80, 'rueda', 'south').eje((-175, 0), (290, 0))
    for x, nn in ((-70, 'punta'), (70, 'motor')): e.rec(x - 16, 10, x + 16, 45).rec(x - 16, -45, x + 16, -10).tex(x * 1.5, 52, nn, 'south')
    e.rec(150, -50, 250, 50).tex(200, 30, 'KL2', libre=True).linea((130, -90), (130, -55)).linea((130, -75), (240, -75), (240, -50)).tex(185, -80, 'soporte', 'north')
    e.fle((-60, -95), (10, -95), '').tex(14, -95, '$H$', 'west', R).fle((-86, -28), (-125, -28), '', Z).tex(-128, -28, '$A_1$', 'east', Z).fle((125, -28), (88, -28), '', Z).tex(110, -40, '$A_2$', 'north', Z, libre=True).fle((300, -62), (255, -62), '', Z).tex(303, -62, '$F_z$', 'west', Z)
    return '% esq:dcl\n' + e.out()
def mov(k):
    """Pictograma del movimiento del eje: viga sobre los dos rodamientos, con K en voladizo. En rojo, la magnitud del paso."""
    e = E(5.2, -110, 250, 'mov ' + k); e.linea((-90, 0), (230, 0), e='very thin').linea((-70, 0), (0, -9), (70, -3), (215, 22) if k != 'r' else (215, -3), e='thick')
    for x in (-70, 70): e.pol([(x, -3 if x > 0 else 0), (x - 9, -22), (x + 9, -22)], e='thin')
    e.fle((0, 45), (0, -5), '$N$', N, 'south').raw(rf'\fill[{Z}] (215,{22 if k != "r" else -3}) circle (3);').tex(*((204, 26, 'K', 'south east', Z) if k == 'k' else (222, 26 if k != 'r' else 4, 'K', 'south west', Z)))
    if k == 'r': e.cota((95, 0), (95, -3), r'$\delta_r$', -.2, R, lado='a')
    if k == 't': e.tex(120, 16, r'$\theta$', 'south', R)
    if k == 'k': e.cota((215, 0), (215, 22), r'$\delta_y$', -.25, R, lado='b')
    if k == 'h': e.tex(215, -8, r'$\theta_x,\ \theta_y$', 'north', R)
    return e.out()
def abanico():
    """Alojamiento en la pared: la carga del rodamiento se abre en abanico de compresión radial."""
    e = E(4.8, -115, 115, 'abanico'); e.raw(r'\fill[black!8] (-115,-115) rectangle (115,115); \draw[thin] (-115,-115) rectangle (115,115);\fill[white] (0,0) circle (70); \draw[thick] (0,0) circle (70); \draw[dashed,thin] (0,0) circle (93);')
    for g in (-60, -30, 0, 30, 60):
        s_, c_ = sin(radians(g)), cos(radians(g)); l = 38 * c_; e.fle((70 * s_, -70 * c_), ((70 + l) * s_, -(70 + l) * c_), '', R)
    return e.fle((0, 45), (0, -45), '$Q$', N, 'south').tex(-34, 0, 'Ø140').tex(0, 93, 'bulones', 'south').tex(60, -84, r'$\sigma_r$', 'north west', R).out()
def rosca():
    """Bulón M16 roscado en la pared de 19.05."""
    e = E(4.2, -60, 60, 'rosca'); e.rer(-45, -19.05, -8, 0).rer(8, -19.05, 45, 0).rec(-8, -16, 8, 22, e='thin').rec(-12, 22, 12, 32)
    return e.cota((45, -16), (45, 0), '16', -.25, R, lado='b').cota((-45, -19.05), (-45, 0), '19.05', .3).out()
def palanca(an=5.2):
    """La chapa sola, entre el nervio y el tope del pie: qué fuerza hace cada uno. Rojo: bulón; azul: nervio y pie."""
    e = E(an, -30, 130, 'palanca'); xb = 45.25; xq = xb + 50.6
    e.rer(-14.75, -T, 118, 0).zig((118, -T), (118, 0)).rec(-TN / 2, -T - 30, TN / 2, -T)
    e.eje((xb, -T - 14), (xb, 12)).fle((xb, 6), (xb, 44), '', R).tex(xb, 47, '$T+Q$', 'south', R).fle((xq, 40), (xq, 3), '', Z).tex(xq, 42, '$Q$', 'south', Z).fle((0, -T - 34), (0, -T - 68), '', Z).tex(5, -T - 60, '$T$', 'west', Z)
    return '% esq:dcl\n' + e.cota((xb - 8, -T), (xq, -T), "$a'$", -.4).out()
def conos(an=3.0):
    """Junta de la pata: pie de fundición de 28 y chapa de 12.7, con los tres conos que aprieta el bulón."""
    e = E(an, -46, 60, 'conos'); h = (28 + T) / 2; q = tan(pi / 6); r = 12.
    e.rec(-40, -T, 40, 0).rec(-40, 0, 40, 28).rec(-8, -T - 10, 8, 38, e='thin').rec(-12, 28, 12, 38).rec(-12, -T - 10, 12, -T)
    for s in (-1, 1):
        e.linea((s * r, -T), (s * (r + h * q), -T + h), e='thick', c=R).linea((s * (r + h * q), -T + h), (s * r, 28), e='thick', c=R)
    e.linea((-r - h * q, -T + h), (r + h * q, -T + h), e='thin,dashed', c=R)
    return e.ref((36, 20), (46, 30), 'fundición, 28', 'west').ref((36, -6), (46, -14), 'acero, 12.7', 'west').ref((r + h * q - 2, -T + h), (46, 8), 'zona apretada', 'west', R).out()
