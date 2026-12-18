"""Detalle de componentes del carro del redler para el CAD (V10 final, 18/12/2026).

Genera la sección «Detalle de componentes» del artefacto carro-redler: por componente, tabla de
piezas y plano 2D acotado (SVG). Geometría esquemática para modelar; nada de esto está calculado.
Fuentes: RISA V10 final (Tensores y Piston, .txt de Fede 17/12), STEP Demag DRS-M-200 (zip 17/12),
STEP Lentax F2T3 90 PH_HB3, catálogos Moro 70008 y Green Pin G-6313, memorias/antivuelco/garra_carro.py.

Uso: python3 detalle_componentes.py  -> escribe detalle_componentes.html (fragmento) e imprime las cuentas.
"""
import math, os

H = os.path.dirname(os.path.abspath(__file__))
ST, NEW, DIM, CL = '#5f7d95', '#1d9e75', '#e24b4a', '#9aa7b2'
STF, NEWF = '#dfe6ec', 'rgba(29,158,117,.18)'
_n = [0]


def f(v, d=1):
    """Número con coma decimal."""
    s = f'{v:.{d}f}'.rstrip('0').rstrip('.') if d else f'{v:.0f}'
    return s.replace('.', ',')


class S:
    """SVG en mm con y hacia arriba (se invierte al dibujar)."""

    def __init__(self, x0, y0, x1, y1, fs=14, label=''):
        _n[0] += 1
        self.id = f'dm{_n[0]}'
        self.vb = (x0, -y1, x1 - x0, y1 - y0)
        self.fs, self.label, self.o = fs, label, []

    def rect(self, x, y, w, h, new=False, fill=None, dash=False, sw=1.2):
        c = NEW if new else ST
        fl = fill or (NEWF if new else STF)
        d = ' stroke-dasharray="6 3"' if dash else ''
        self.o.append(f'<rect x="{x:.1f}" y="{-(y + h):.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fl}" stroke="{c}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, new=False, fill=None, sw=1.2):
        c = NEW if new else ST
        fl = fill or (NEWF if new else STF)
        p = ' '.join(f'{x:.1f},{-y:.1f}' for x, y in pts)
        self.o.append(f'<polygon points="{p}" fill="{fl}" stroke="{c}" stroke-width="{sw}"/>')

    def circ(self, x, y, r, new=False, fill='#fff', sw=1.2):
        c = NEW if new else ST
        self.o.append(f'<circle cx="{x:.1f}" cy="{-y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, c=CL, sw=0.8, dash='8 3 2 3'):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.o.append(f'<line x1="{x1:.1f}" y1="{-y1:.1f}" x2="{x2:.1f}" y2="{-y2:.1f}" stroke="{c}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, t, a='middle', c=ST, k=1.0, b=False):
        w = 'font-weight:600;' if b else ''
        self.o.append(f'<text x="{x:.1f}" y="{-y:.1f}" text-anchor="{a}" style="fill:{c};font-size:{self.fs * k:.1f}px;{w}">{t}</text>')

    def dim(self, x1, y1, x2, y2, off, t):
        """Cota entre (x1,y1) y (x2,y2), desplazada 'off' perpendicular (positivo: izquierda del sentido 1→2)."""
        L = math.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        a1, b1 = x1 + nx * off, y1 + ny * off
        a2, b2 = x2 + nx * off, y2 + ny * off
        e = 4 if off > 0 else -4
        self.line(x1, y1, a1 + nx * e, b1 + ny * e, DIM, 0.6, None)
        self.line(x2, y2, a2 + nx * e, b2 + ny * e, DIM, 0.6, None)
        self.o.append(f'<line x1="{a1:.1f}" y1="{-b1:.1f}" x2="{a2:.1f}" y2="{-b2:.1f}" stroke="{DIM}" stroke-width="0.9" marker-start="url(#{self.id})" marker-end="url(#{self.id})"/>')
        ang = -math.degrees(math.atan2(y2 - y1, x2 - x1))
        if ang > 90.5: ang -= 180
        if ang < -90.5: ang += 180
        mx, my = (a1 + a2) / 2 + nx * self.fs * 0.35 * (1 if off > 0 else -1), (b1 + b2) / 2 + ny * self.fs * 0.35 * (1 if off > 0 else -1)
        dy = -self.fs * 0.3 if off > 0 else self.fs * 0.9
        self.o.append(f'<text transform="translate({mx:.1f},{-my:.1f}) rotate({ang:.1f})" y="{dy:.1f}" text-anchor="middle" style="fill:{DIM};font-size:{self.fs * 0.9:.1f}px">{t}</text>')

    def svg(self):
        x, y, w, h = self.vb
        m = (f'<defs><marker id="{self.id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
             f'orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{DIM}"/></marker></defs>')
        return (f'<svg viewBox="{x:.0f} {y:.0f} {w:.0f} {h:.0f}" width="100%" style="max-width:{min(860, 560 * w / h):.0f}px;display:block;margin:auto;background:#fff;border-radius:6px" '
                f'font-family="inherit" role="img" aria-label="{self.label}">{m}{"".join(self.o)}</svg>')


def tabla(cab, filas):
    th = ''.join(f'<th>{c}</th>' for c in cab)
    tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in filas)
    return f'<div class="tblwrap"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def fig(svg, cap):
    return f'<figure style="margin:14px 0">{svg}<figcaption class="small" style="text-align:center;margin-top:6px">{cap}</figcaption></figure>'


# ---------------------------------------------------------------- datos base (mm)
# DRS-M-200 (STEP Demag, origen en el centro de la rueda, eje de la rueda = x local)
DRS_TOP, DRS_L, DRS_X0, DRS_X1 = 138.0, 340.0, -65.0, 93.5     # caja: tapa a +138, largo 340 según riel, ancho −65 / +93,5
R_RUEDA, R_PEST, PAT_A, PAT_B = 100.0, 123.6, 65.0, 275.0      # rueda Ø200, pestañas Ø247,2, patrón K 65 × 275
PASADOR_D, PASADOR_H = 34.6, 46.0                               # centradores Ø34,6 que sobresalen 46 de la tapa
EJE_F = (-53.0, 35.0, 305.0)                                     # eje F de Demag: estriado de −53 a +35; sale hasta +305
BARRA_H, ALA_HEB, ANCHO_HEB = 31.75, 11.0, 120.0                # barra 2¼″ × 1¼″; ala HEB 120
X_RUEDA, X_COL, L_TEST = 1250.0, 612.5, 3400.0
Z_RIEL = 750.0
LUZ_GARRA, G_LABIO_IN, G_PUNTA_ALA, T1 = 5.0, 785.0, 810.0, 25.4

H_RUEDA_TAPA = DRS_TOP + R_RUEDA                 # 238: tapa del bloque → contacto rueda-barra
Y_ALA_INF = -(H_RUEDA_TAPA + BARRA_H + ALA_HEB)  # cara inferior del ala del HEB, medida desde la tapa del bloque


# Cajón armado que EMBUTE el bloque DRS (Fede, 18/12): ala superior PL ½″ donde abulona la unión «K»,
# 2 almas PL 3/16″ a los costados del bloque y ala inferior PL 3/16″ solo donde no hay bloque.
TF, TW, HW, BF = 12.7, 4.76, 220.0, 180.0       # ala sup., almas, alto de alma, ancho del ala sup.
LUZ_B = 1.75                                    # luz bloque–alma por lado
BI = (DRS_X1 - DRS_X0) + 2 * LUZ_B              # 162: separación interior de almas
ZC = (DRS_X0 + DRS_X1) / 2                      # +14,25: eje del cajón respecto del plano de la rueda (bloque asimétrico)
X_GARRA = (1440.0, 1700.0)                      # garra entre el bloque (termina en 1420) y la punta de la testera


def seccion(cerrada=True):
    p = [(BF, TF, HW + TF / 2), (TW, HW, HW / 2), (TW, HW, HW / 2)]
    if cerrada: p.append((BF, TW, -TW / 2))          # ala inferior PL 3/16″ del ancho del ala superior
    A = sum(b * h for b, h, y in p); yc = sum(b * h * y for b, h, y in p) / A
    I = sum(b * h ** 3 / 12 + b * h * (y - yc) ** 2 for b, h, y in p)
    ym = max(max(y + h / 2 - yc, yc - (y - h / 2)) for b, h, y in p)
    return A, I, I / ym


def testera():
    s = S(-1880, -470, 1880, 420, fs=60, label='Testera del carro: elevación')
    yt = DRS_TOP                                   # cara inferior del ala superior = tapa del bloque
    ya = yt - HW                                   # borde inferior de las almas
    hb = R_RUEDA
    s.rect(-1860, -hb - BARRA_H - 120, 3720, 120, fill='#eef1f4', dash=True)
    s.rect(-1860, -hb - BARRA_H, 3720, BARRA_H, fill='#eef1f4')
    s.rect(-L_TEST / 2, ya, L_TEST, HW, new=True)                                   # alma (vista)
    s.rect(-L_TEST / 2, yt, L_TEST, TF, new=True, fill='rgba(29,158,117,.35)')      # ala superior
    for xr in (-X_RUEDA, X_RUEDA):
        s.rect(xr - DRS_L / 2, -93.2, DRS_L, DRS_TOP + 93.2, dash=True, fill='rgba(223,230,236,.6)')
        s.circ(xr, 0, R_PEST, fill='none'); s.circ(xr, 0, R_RUEDA, fill='none')
        s.line(xr, -170, xr, yt + TF + 80)
        for sx in (-PAT_B / 2, PAT_B / 2):
            s.line(xr + sx, yt - 30, xr + sx, yt + TF + 40, DIM, 1.6, None)
    # ala inferior solo fuera de los bloques
    tramos = [(-L_TEST / 2, -X_RUEDA - DRS_L / 2 - 10), (-X_RUEDA + DRS_L / 2 + 10, X_RUEDA - DRS_L / 2 - 10), (X_RUEDA + DRS_L / 2 + 10, L_TEST / 2)]
    for a, b in tramos:
        s.rect(a, ya - TW, b - a, TW, new=True, fill='rgba(29,158,117,.5)')
    for xe in (-L_TEST / 2, L_TEST / 2 - 12.7):
        s.rect(xe, ya - TW, 12.7, HW + TW + TF, new=True, fill='rgba(29,158,117,.5)')
    for xg in (X_GARRA, (-X_GARRA[1], -X_GARRA[0])):
        s.rect(xg[0], -180, xg[1] - xg[0], yt + TF + 180, fill='rgba(29,158,117,.12)', dash=True)
    for xc in (-X_COL, X_COL):
        s.line(xc, yt + TF, xc, yt + TF + 110, ST, 1.4, None)
        s.text(xc, yt + TF + 125, 'marco ±612,5', k=0.7)
    s.dim(-L_TEST / 2, yt + TF, L_TEST / 2, yt + TF, 210, f(L_TEST, 0))
    s.dim(-X_RUEDA, -R_PEST, X_RUEDA, -R_PEST, -230, '2500 entre ejes de rueda')
    s.dim(X_RUEDA - PAT_B / 2, yt + TF, X_RUEDA + PAT_B / 2, yt + TF, 60, '275')
    s.dim(-L_TEST / 2, ya - TW, -L_TEST / 2, yt + TF, 70, f'{f(HW + TF + TW, 1)}')
    s.dim(X_GARRA[0], -180, X_GARRA[1], -180, -60, f'garra {f(X_GARRA[1] - X_GARRA[0], 0)}')
    s.dim(X_RUEDA + DRS_L / 2 + 10, ya - TW, L_TEST / 2, ya - TW, -50, f(L_TEST / 2 - X_RUEDA - DRS_L / 2 - 10, 0))
    s.text(0, (ya + yt) / 2 - 15, 'cajón armado: alas ½″ y 3/16″, almas 3/16″ × 220', k=0.85, c=NEW)
    s.text(-X_RUEDA, -160, 'DRS embutido', k=0.75)
    s.text(0, -hb - BARRA_H - 75, 'barra □2¼″ sobre HEB 120', k=0.8)
    return s.svg()


def testera_corte():
    s = S(-200, -330, 330, 300, fs=16, label='Corte de la testera por un bloque DRS')
    yt = DRS_TOP; ya = yt - HW
    zi0, zi1 = ZC - BI / 2, ZC + BI / 2
    s.rect(-ANCHO_HEB / 2, -R_RUEDA - BARRA_H - ALA_HEB, ANCHO_HEB, ALA_HEB, fill='#eef1f4')
    s.rect(-3.25, -R_RUEDA - BARRA_H - 120, 6.5, 120 - ALA_HEB, fill='#eef1f4')
    s.rect(-57.15 / 2, -R_RUEDA - BARRA_H, 57.15, BARRA_H, fill='#eef1f4')
    s.rect(DRS_X0, -93.2, DRS_X1 - DRS_X0, DRS_TOP + 93.2)
    s.rect(-50.5, -R_PEST, 101, 2 * R_PEST, fill='none')
    s.rect(-50.5, -R_RUEDA, 101, 2 * R_RUEDA, fill='none', dash=True)
    s.rect(zi0 - TW, ya, TW, HW, new=True); s.rect(zi1, ya, TW, HW, new=True)
    s.rect(ZC - BF / 2, yt, BF, TF, new=True)
    for xb in (-PAT_A / 2, PAT_A / 2):
        s.rect(xb - PASADOR_D / 2, yt - 29, PASADOR_D, 29 + TF, fill='rgba(201,138,43,.4)')
        s.line(xb, yt - 60, xb, yt + TF + 30, DIM, 1.2, None)
        s.rect(xb - 15, yt + TF, 30, 10, fill='#c98a2b')
    s.circ(zi1 + TW / 2, 0, 40, new=True, fill='#fff')
    s.dim(ZC - BF / 2, yt + TF, ZC + BF / 2, yt + TF, 45, f(BF, 0))
    s.dim(zi0, ya, zi1, ya, -30, f'{f(BI, 0)} interior')
    s.dim(-PAT_A / 2, yt + TF, PAT_A / 2, yt + TF, 18, '65')
    s.dim(zi1 + TW, ya, zi1 + TW, yt, -35, f(HW, 0))
    s.dim(zi1 + TW, yt, zi1 + TW, yt + TF, -75, '12,7')
    s.text(ZC + BF / 2 + 10, yt + TF + 55, '4 × M16 10.9 desde arriba', a='start', k=0.8, c=DIM)
    s.text(zi1 + 45, 0, 'Ø80 paso del eje', a='start', k=0.8, c=NEW)
    s.text(0, -R_RUEDA - BARRA_H - 140, 'HEB 120 + barra □2¼″', k=0.8)
    s.text(-140, 60, 'lado libre', k=0.7); s.text(250, 60, 'lado motor', k=0.7)
    return s.svg()


def eje():
    x2 = ZC + BI / 2 + TW + 20                     # cara exterior del alma del lado motor + 20 de luz
    x0, x1, x3 = EJE_F[0], EJE_F[1], x2 + 225
    s = S(-120, -130, x3 + 150, 120, fs=14, label='Eje estriado propio')
    s.rect(x0, -23.05, x1 - x0, 46.1, new=True)
    s.rect(x0, -25, x1 - x0, 50, new=True, fill='none')
    for xx in range(int(x0) + 6, int(x1), 8):
        s.line(xx, -25, xx, 25, NEW, 0.4, None)
    s.rect(x1, -25, x2 - x1, 50, new=True)
    s.rect(x2, -25, x3 - x2, 50, new=True)
    s.rect(x2 + 12, 25 - 5.5, 200, 5.5, fill='#c98a2b')
    s.line(x0 - 30, 0, x3 + 30, 0)
    s.rect(DRS_X0, -60, DRS_X1 - DRS_X0, 120, fill='none', dash=True)
    s.rect(ZC + BI / 2, -70, TW, 140, fill='rgba(29,158,117,.35)')
    s.rect(x2 + 5, -75, 225 - 10, 150, fill='none', dash=True)
    s.text((DRS_X0 + DRS_X1) / 2, -75, 'caja DRS', k=0.8)
    s.text(x2 + 112, 85, 'eje hueco Lentax Ø50 H7', k=0.8)
    s.dim(x0, 25, x1, 25, 30, '88 estriado')
    s.dim(x1, 25, x2, 25, 30, f'{f(x2 - x1, 1)}')
    s.dim(x2, 25, x3, 25, 30, '225')
    s.dim(x0, -25, x3, -25, -95, f'{f(x3 - x0, 1)} total')
    s.dim(x3, -25, x3, 25, -30, 'Ø50 k6')
    s.dim(x0, -23.05, x0, 23.05, 28, 'Ø46,1')
    s.text(x2 + 112, 38, 'chaveta 14×9×200', k=0.8, c='#8a5a12')
    s.text(x3 + 10, -60, 'M16 de retención', a='start', k=0.75)
    s.text(x0 - 10, -60, 'tope', a='end', k=0.75)
    return s.svg(), x3 - x0, x2 - x1


def mensula():
    A_, B_ = 140.0, 240.0
    s = S(-230, -180, 230, 230, fs=13, label='Ménsula de reacción del Lentax')
    s.rect(-170, -130, 340, 260, new=True)
    for sx in (-B_ / 2, B_ / 2):
        for sy in (-A_ / 2, A_ / 2):
            s.rect(sx - 9, sy - 20, 18, 40, fill='#fff')
            s.circ(sx, sy, 20, fill='none', new=True)
    s.line(-200, 0, 200, 0); s.line(0, -160, 0, 160)
    s.dim(-B_ / 2, A_ / 2, B_ / 2, A_ / 2, 85, '240')
    s.dim(B_ / 2, -A_ / 2, B_ / 2, A_ / 2, -75, '140')
    s.dim(-170, -130, 170, -130, -30, '340')
    s.dim(-170, -130, -170, 130, 30, '260')
    s.text(0, 205, 'PL ⅝″ · 4 colisos 18×40 · buje elástico Ø40 en cada pata', k=0.9)
    return s.svg()


def garra():
    """Corte por la garra (testera z = +750, lado motor del bloque hacia afuera). z del modelo."""
    s = S(430, -260, 1020, 230, fs=17, label='Garra antivuelco: corte transversal')
    zc = Z_RIEL + ZC                               # eje del cajón (lado motor hacia afuera del carro)
    ze = zc + BI / 2 + TW                          # cara exterior del alma exterior
    yt, ya = DRS_TOP, DRS_TOP - HW
    y_ala = -(R_RUEDA + BARRA_H + ALA_HEB)          # cara inferior del ala del HEB, desde el eje de la rueda
    s.rect(zc - BI / 2 - TW, ya, TW, HW); s.rect(zc + BI / 2, ya, TW, HW)
    s.rect(zc - BF / 2, yt, BF, TF)
    s.rect(zc - BI / 2 - TW, ya - TW, BI + 2 * TW, TW)
    for yy in (yt - 40, yt - 140):
        s.rect(zc - BI / 2, yy - 16, BI, 32, fill='rgba(201,138,43,.25)', dash=True)
        s.line(zc - BI / 2 - 30, yy, ze + T1 + 30, yy, DIM, 1.1, None)
    s.rect(Z_RIEL - ANCHO_HEB / 2, y_ala, ANCHO_HEB, ALA_HEB, fill='#eef1f4')
    s.rect(Z_RIEL - 57.15 / 2, y_ala + ALA_HEB, 57.15, BARRA_H, fill='#eef1f4')
    s.rect(Z_RIEL - 3.25, y_ala - 60, 6.5, 60, fill='#eef1f4')
    y_lab = y_ala - LUZ_GARRA - 6 - T1
    s.rect(ze, y_lab, T1, yt + TF - y_lab, new=True)
    s.rect(G_LABIO_IN, y_lab, ze - G_LABIO_IN, T1, new=True)
    s.rect(G_LABIO_IN, y_lab + T1, G_PUNTA_ALA + 10 - G_LABIO_IN, 6, fill='#c98a2b')
    s.dim(ze + T1, y_lab, ze + T1, yt + TF, -40, f(yt + TF - y_lab, 0))
    s.dim(G_LABIO_IN, y_lab, ze, y_lab, -35, f(ze - G_LABIO_IN, 1))
    s.dim(ze + T1, yt - 40, ze + T1, yt + TF, -16, f(TF + 40, 1))
    s.dim(ze + T1, yt - 140, ze + T1, yt - 40, -16, '100')
    s.text(ze + 40, yt + TF + 18, 'pierna PL 1″', a='start', k=0.85, c=NEW)
    s.text(G_LABIO_IN - 10, y_lab - 28, 'labio PL 1″ + patín bronce 6', a='start', k=0.85, c=NEW)
    s.text(zc - BI / 2 - 40, yt - 90, '2 filas M20 pasantes', a='end', k=0.8, c=DIM)
    s.text(zc - BI / 2 - 40, yt - 110, 'buje Ø32×4 (zona sin bloque)', a='end', k=0.8, c=DIM)
    s.text(G_PUNTA_ALA + 25, y_ala + 2, '5 de luz', a='start', k=0.75, c=DIM)
    s.text(Z_RIEL, y_ala - 85, 'HEB 120', k=0.85)
    s.text(zc, ya + 40, 'testera', k=0.8)
    return s.svg(), yt + TF - y_lab, ze - G_LABIO_IN, ze


def enganche(var):
    """Placa de enganche del agarre superior (PL 1″) sobre la placa 200×200×⅝″ del fabricante."""
    s = S(-260, -360, 320, 230, fs=14, label=f'Placa de enganche superior, variante {var}')
    s.rect(-100, -100, 200, 200, fill='none', dash=True)
    s.text(105, -90, 'placa ⅝″ del fabricante', a='start', k=0.75)
    if var == 'Piston':
        pts = [(-100, 100), (100, 100), (100, -100), (55, -200), (55, -230), (-55, -230), (-55, -200), (-100, -100)]
        s.poly(pts, new=True)
        s.circ(0, -200, 13, new=True)
        s.dim(0, 0, 0, -200, -150, '200')
        s.text(30, -200, 'Ø26 · cilindro (perno Ø25)', a='start', k=0.8, c=NEW)
    else:
        pts = [(-100, 100), (100, 100), (100, -100), (70, -330), (-40, -330), (-100, -200)]
        s.poly(pts, new=True)
        s.circ(-55, -190, 11.5, new=True); s.circ(25, -300, 11.5, new=True)
        s.dim(-100, 0, -100, -190, 50, '190')
        s.dim(100, 0, 100, -300, -90, '300')
        s.text(-40, -175, 'Ø23 · tensor corto', a='start', k=0.8, c=NEW)
        s.text(45, -290, 'Ø23 · tensor largo', a='start', k=0.8, c=NEW)
    for sx in (-50, 50):
        for sy in (-50, 50):
            s.circ(sx, sy, 11)
    s.line(-150, 0, 150, 0); s.line(0, -440, 0, 140)
    s.dim(-50, -50, 50, -50, -25, '100')
    s.dim(-100, 100, 100, 100, 30, '200')
    s.dim(-50, -50, -50, 50, 75, '100')
    s.text(0, 205, '4 × Ø22 · M20 10.9 pretensados', k=0.85)
    return s.svg()


def pivote():
    s = S(-430, -280, 330, 200, fs=14, label='Pivote del agarre inferior: horquilla del carro y perno')
    s.rect(-140, -230, 280, 40, fill='#fff')
    s.text(0, -250, 'tubo del carro 80×80 (vista de costado)', k=0.8)
    for zz in (-13.5 - T1, 13.5):
        s.rect(zz, -190, T1, 190, new=True)
    s.rect(-13, -60, 26, 160, new=True, fill='rgba(29,158,117,.35)')
    s.rect(-60, -35, 120, 10, fill='none', dash=True)
    s.rect(-110, -20.5, 220, 41, fill='#c98a2b')
    s.rect(-120, -30, 10, 60, fill='#c98a2b')
    s.dim(-13.5, -190, 13.5, -190, -25, '27')
    s.dim(-13.5 - T1, 0, -13.5, 0, 0.1, '')
    s.dim(-13.5 - T1, -190, -13.5 - T1, 0, 35, '190')
    s.dim(110, -20.5, 110, 20.5, -35, 'Ø40')
    s.dim(-110, 20.5, 110, 20.5, 40, '220')
    s.text(0, 120, 'placa de enganche inferior PL 1″ (Ø41)', k=0.85, c=NEW)
    s.text(150, -120, 'horquilla 2 × PL 1″', a='start', k=0.85, c=NEW)
    s.text(150, -140, 'Ø41, filete 8 al tubo', a='start', k=0.85, c=NEW)
    s.text(-125, 45, 'perno Ø40 SAE 4140 + placa de retención M10', a='end', k=0.75, c='#8a5a12')
    return s.svg()


def oreja():
    s = S(-200, -120, 260, 220, fs=14, label='Oreja de la torre para tensor o cilindro')
    s.rect(-160, -80, 80, 80, fill='#fff'); s.text(-120, -100, 'tubo 80×80', k=0.8)
    s.poly([(-80, -60), (-80, 60), (60, 60), (120, 30), (120, -30), (60, -60)], new=True)
    s.circ(80, 0, 11.5, new=True)
    s.line(-180, 0, 220, 0)
    s.dim(-80, 60, 80, 60, 35, '160 (eje del agujero)')
    s.dim(120, -30, 120, 30, -30, '60')
    s.dim(-80, -60, -80, 60, 30, '120')
    s.text(80, -45, 'Ø23 tensor 1″ · Ø26 cilindro', k=0.8, c=NEW)
    s.text(0, 150, 'PL 1″ en el eje del vínculo · filete 8 de los dos lados', k=0.85, c=NEW)
    return s.svg()


def canasto():
    # V10: marcos x = ±612,5; z −1150 a −1850; fondo en y = 700 (tubos 80), techo en y = 3000 (tubos 50 y 80)
    s = S(-960, 560, 860, 3300, fs=72, label='Canasto y losas: elevación')
    t80, t50, piso = 80.0, 50.0, 6.35
    s.rect(-612.5 - 40, 700 - 40, 1225 + 80, t80)
    for xx in (-612.5, 612.5):
        s.rect(xx - t50 / 2, 700 + 40, t50, 2300 - 700 - 40)
        s.rect(xx - t50 / 2, 2300, t50, 700)
    s.rect(-612.5 - 40, 2300 - 40, 1225 + 80, t80, fill='none', dash=True)
    s.rect(-612.5 - 25, 3000 - 25, 1225 + 50, t50)
    s.rect(-612.5 - 40, 700 + 40, 1225 + 80, piso, new=True)
    y = 700 + 40 + piso
    for i in range(N_LOSAS):
        s.rect(-LX / 2, y, LX, LH, new=True, fill='rgba(160,160,160,.35)')
        if i < N_LOSAS - 1:
            s.text(0, y + LH / 2 - 12, f'losa {i + 1}', k=0.7)
        y += LH
    y_top = y
    for i in range(2):
        s.rect(-LX / 2, y, LX, 25.4, new=True, fill='rgba(201,138,43,.5)'); y += 25.4
    s.dim(-LX / 2, y_top - LH / 2 - 40, LX / 2, y_top - LH / 2 - 40, 0.1, f'losa {N_LOSAS} · {f(LX, 0)}')
    s.dim(612.5 + 40, 700 + 40 + piso, 612.5 + 40, y_top, -70, f'{N_LOSAS} × {f(LH, 0)} = {f(N_LOSAS * LH, 0)}')
    s.dim(-612.5 - 40, 700, -612.5 - 40, 3000, 90, '2300 (ejes)')
    s.dim(-612.5, 3000, 612.5, 3000, 120, '1225 (ejes de marcos)')
    s.line(-800, Y_CG, 800, Y_CG, DIM, 1.2, '12 6')
    s.text(-560, Y_CG + 20, f'CG losas y = {f(Y_CG, 0)} (RISA 1850)', a='start', k=0.6, c=DIM)
    s.text(0, 3230, '2 chapas de ajuste 1″ + traba superior', k=0.6, c=NEW)
    return s.svg()


def canasto_planta():
    s = S(-760, -1960, 760, -1040, fs=26, label='Canasto y losas: planta')
    s.rect(-612.5 - 40, -1850 - 40, 1225 + 80, 700 + 80, fill='#fff')
    s.rect(-612.5 + 40, -1850 + 25, 1225 - 80, 700 - 50, fill='#fff')
    s.rect(-LX / 2, -1500 - LZ / 2, LX, LZ, new=True, fill='rgba(160,160,160,.35)')
    for xx in (-LX / 2 - 11, LX / 2):
        s.rect(xx, -1500 - 150, 11, 300, fill='#c98a2b')
    s.dim(-LX / 2, -1500 + LZ / 2, LX / 2, -1500 + LZ / 2, 70, f'{f(LX, 0)}')
    s.dim(LX / 2, -1500 - LZ / 2, LX / 2, -1500 + LZ / 2, -90, f'{f(LZ, 0)}')
    s.dim(-612.5 + 40, -1850 + 25, 612.5 - 40, -1850 + 25, -60, f'{f(1225 - 80, 0)} libre')
    s.dim(-612.5 - 40, -1850 + 25, -612.5 - 40, -1150 - 25, 50, f'{f(700 - 50, 0)} libre')
    s.text(0, -1500, 'losa H-25 con 2 insertos de izaje', k=0.8)
    s.text(LX / 2 + 15, -1500 + 170, 'guía UHMW 11', a='start', k=0.6, c='#8a5a12')
    return s.svg()


# ---------------------------------------------------------------- losas: cuentas por código
G, RHO, W_REQ = 9.81, 2500.0, 35.0                     # m/s², kg/m³ (hormigón, memoria del proyecto), kN
LX, LZ, LH, N_LOSAS = 1100.0, 600.0, 310.0, 7
m_losa = LX * LZ * LH * 1e-9 * RHO
W_losas = N_LOSAS * m_losa * G / 1000
m_chapa = LX * LZ * 25.4 * 1e-9 * 7850
Y_CG = 700 + 40 + 6.35 + N_LOSAS * LH / 2
assert W_losas >= W_REQ and 700 + 40 + 6.35 + N_LOSAS * LH + 2 * 25.4 < 3000 - 25


PLANOS = os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')


def img(nombre, cap):
    """Plano LaTeX (planos_carro.py) a 200 dpi: se muestra a la mitad de sus píxeles."""
    from PIL import Image
    w = Image.open(os.path.join(PLANOS, nombre + '.png')).width
    return (f'<figure style="margin:14px 0"><a href="planos/{nombre}.pdf" target="_blank"><img src="planos/{nombre}.png" alt="{cap}" '
            f'style="width:100%;max-width:{w // 2}px;display:block;margin:auto;background:#fff;border-radius:4px"></a>'
            f'<figcaption class="small" style="text-align:center;margin-top:6px">{cap} <a href="planos/{nombre}.pdf" target="_blank">PDF</a></figcaption></figure>')


def html():
    _, e_tot, e_lib = eje()
    _, g_h, g_lab, g_z = garra()
    o = []
    o.append('<h2 id="detalle">Detalle de componentes para el CAD (V10 final)</h2>')
    o.append('<div class="averif"><b>Geometría para modelar, sin calcular.</b> Medidas del CAD de los fabricantes (STEP Demag y Lentax), de RISA V10 '
             'final y de catálogo. Lo que no sale de un STEP o de un catálogo es propuesta de diseño y se verifica cuando el CAD esté: '
             'cada unión con la ficha de uniones, la testera y el canasto en RISA.</div>'
             '<p class="small">Planos en LaTeX con <code>shigley-tikz</code> (D-74): cotas en mm desde caras de pieza, soldaduras ISO 2553 sistema A (z = cateto, E70, K3), '
             'aceros F-24 (roscadas F-36) y tubos IRAM-IAS U 500-218 grado I. Fuente: <code>carro/planos_carro.py</code>. Cada plano abre en PDF.</p>')
    # 1 testera
    o.append('<h3 id="d-testera">1. Testera (2 por carro)</h3>')
    o.append(img('testera_elev', f'Elevación de una testera: cajón armado de {f(L_TEST, 0)} que embute los dos bloques DRS; ala inferior solo fuera de los bloques; garras en las puntas.'))
    o.append(img('testera_corte_A', 'Corte A-A por un bloque DRS: embutido entre las almas, abulonado contra el ala superior con la unión «K» (4 M16 y 4 centradores Ø34,6).'))
    o.append(img('testera_corte_B', 'Corte B-B entre ruedas: cajón cerrado.'))
    Ac, Ic, Wc = seccion(True); Aa, Ia, Wa = seccion(False)
    o.append(tabla(['Pieza (por testera)', 'Medida', 'Cant.', 'Nota'], [
        ['Ala superior', f'PL ½″ × {f(BF, 0)} × {f(L_TEST, 0)}', '1', 'Los bloques DRS abulonan contra su cara inferior: 4 agujeros Ø36 en 65 × 275 para los centradores Ø34,6 y 4 M16 10.9 desde arriba (unión «K»). Las columnas del carro (x = ±612,5) se sueldan encima.'],
        ['Almas', f'PL 3/16″ × {f(HW, 0)} × {f(L_TEST, 0)}', '2', f'Separación interior {f(BI, 0)} (bloque 158,5 + 1,75 por lado). El alma del lado motor lleva un agujero Ø80 en cada rueda motriz para el eje.'],
        ['Ala inferior', f'PL 3/16″ × {f(BF, 0)}', '3 tramos', f'Solo donde no hay bloque: entre ruedas (|x| ≤ {f(X_RUEDA - DRS_L / 2 - 10, 0)}) y en las puntas (|x| ≥ {f(X_RUEDA + DRS_L / 2 + 10, 0)}). Abierta sobre los bloques para embutirlos desde abajo. Sobresale 4,25 de cada alma para el filete exterior.'],
        ['Placas de extremo', f'PL ½″ × {f(BF, 0)} × {f(HW + TF + TW, 1)}', '2', f'Cierran en x = ±{f(L_TEST / 2, 0)}; ahí apoyan los topes del carro.'],
        ['Diafragmas', f'PL 3/16″ × {f(BI, 0)} × {f(HW, 0)}', '4', f'A cada lado de cada bloque (x = ±{f(X_RUEDA - DRS_L / 2 - 10, 0)} y ±{f(X_RUEDA + DRS_L / 2 + 10, 0)}): cierran el alojamiento.'],
        ['Bloques DRS', 'DRS-M-200-A50-A-65-K-H-F (motriz) / sin A50 (libre)', '2', 'Embutidos entre las almas, tapa contra el ala superior. Testera z = +750: 2 motrices, lado motor hacia afuera del carro.'],
    ]))
    o.append(f'<p class="small"><b>Sección para RISA</b> (reemplaza al tubo 160×160×4,8): cerrada entre ruedas A = {f(Ac / 100, 1)} cm², I = {f(Ic / 1e4, 0)} cm⁴, W = {f(Wc / 1e3, 0)} cm³, {f(Ac * 7.85e-3, 1)} kg/m; '
             f'abierta sobre el bloque I = {f(Ia / 1e4, 0)} cm⁴, W = {f(Wa / 1e3, 0)} cm³. El tubo 160×160×4,8 tiene I = 1197 cm⁴, W = 150 cm³ y 23,4 kg/m. Hay que cargarla en RISA para confirmar.</p>')
    # 2 eje
    o.append('<h3 id="d-eje">2. Eje estriado (2, fabricación propia)</h3>')
    o.append(img('eje', 'Eje de la rueda motriz al reductor. El tramo estriado copia el eje F de Demag (STEP); el tramo Ø50 k6 entra en el eje hueco del Lentax.'))
    o.append(tabla(['Tramo', 'Medida', 'Nota'], [
        ['Estriado', 'Ø50 / Ø46,1 × 88, 24 dientes', 'Igual al eje F de Demag (de −53 a +35 desde el plano de la rueda). Probablemente DIN 5480 W 50×2×24: confirmar con Demag.'],
        ['Cuello', f'Ø50 × {f(e_lib, 1)}', 'Sale del bloque (+93,5), cruza el alma del cajón del lado motor por un agujero Ø80 y deja 20 de luz al reductor.'],
        ['Asiento del reductor', 'Ø50 k6 × 225, chaveta DIN 6885 A 14×9×200', 'Eje hueco Ø50 H7 del Lentax F2T3.'],
        ['Retención', 'Agujero roscado M16 × 32 en cada punta', 'Arandela de retención del lado del Lentax (kit del fabricante) y tope del lado Demag.'],
        ['Material', 'SAE 4140 bonificado, 28–32 HRC', 'Torneado y chavetero en taller externo (el taller propio no fresa).'],
        ['Largo total', f'{f(e_tot, 1)}', 'Desde la punta del estriado hasta la punta del lado Lentax.'],
    ]))
    # 3 accionamiento
    o.append('<h3 id="d-accion">3. Motorreductor y ménsula de reacción (2)</h3>')
    o.append(img('motor_testera_corte', 'Corte por el eje motriz: bloque DRS embutido, eje estriado, Lentax con patas sobre la ménsula soldada al alma del cajón.'))
    o.append(img('motor_testera_planta', 'Planta del asiento de la ménsula con la pata del Lentax (contorno del STEP).'))
    import visor_motor
    o.append(visor_motor.html())
    o.append(tabla(['Pieza', 'Medida', 'Nota'], [
        ['Motorreductor', 'Lentax F2T3, i 44,23 + IEC 90L 1,5 kW 4 polos, con freno, patas y eje hueco Ø50', 'STEP scrapper/carro/cad/Lentax_F2T3_90_PH_HB3_patas.stp (556 × 290 × 437, 72 kg). Montado del lado de afuera de la testera; el motor apunta hacia afuera del carro.'],
        ['Respaldo', 'PL ⅝″ F-24, de 70 sobre a 146,8 bajo el eje, agujero Ø80 para el eje', 'Contra la cara exterior del alma del lado motor; filete z4 en 3 lados.'],
        ['Asiento', 'PL ⅝″ F-24 × 320 × 240, cara superior en el plano de las patas (130,9 bajo el eje)', 'Filete z6 de los dos lados al respaldo. 4 colisos para las patas.'],
        ['Cartelas', '2 × PL ⅜″ triangulares 180 × 100', 'Sobre el asiento, en sus bordes (fuera de las patas), contra el respaldo; filete z6 de los dos lados.'],
        ['Bulones de patas', '4 × M12 8.8 en 155 × 160 (agujeros del STEP Ø14,3)', 'Con buje elástico y tuerca autofrenante. El catálogo Lentax dice M16 en 140 × 240: confirmar con Lentax antes de agujerear.'],
    ]))
    # 4 garra
    o.append('<h3 id="d-garra">4. Garra antivuelco (4)</h3>')
    o.append(img('garra', 'Corte por la garra, en la punta de la testera: pierna abulonada al cajón cerrado, labio bajo el ala del HEB 120 con patín de bronce y 5 de luz.'))
    o.append(tabla(['Pieza (por garra)', 'Medida', 'Nota'], [
        ['Pierna', f'PL 1″ × {f(X_GARRA[1] - X_GARRA[0], 0)} × {f(g_h, 0)}', f'Contra la cara exterior del alma (z = ±{f(g_z, 1)}), entre x = ±{f(X_GARRA[0], 0)} y ±{f(X_GARRA[1], 0)}: fuera del bloque, donde el cajón está cerrado.'],
        ['Labio', f'PL 1″ × {f(X_GARRA[1] - X_GARRA[0], 0)} × {f(g_lab, 1)}', 'Soldado a tope K3 al pie de la pierna; llega hasta z = 785 (25 de solape con el ala del HEB).'],
        ['Patín', f'Bronce 6 × {f(X_GARRA[1] - X_GARRA[0], 0)} × 35', 'Atornillado al labio con M8 avellanados; luz vertical 5 al ala, juego lateral ±3,9.'],
        ['Bulones', '4 × M20 10.9 pretensados, pasantes', f'2 filas (40 y 140 bajo la cara superior del ala) × 2 columnas (x = ±{f(X_GARRA[0] + 60, 0)} y ±{f(X_GARRA[1] - 60, 0)}). Buje Ø33,7 × 4,5 soldado z4 todo alrededor a las dos almas en cada agujero.'],
    ]))
    # 5 unión regulable
    o.append('<h3 id="d-union">5. Unión regulable con el redler</h3>')
    o.append('<p class="small">Una placa de enganche PL 1″ por lado en cada agarre, abulonada a la placa 200×200×⅝″ del fabricante con sus 4 agujeros Ø22 (100 × 100) y 4 M20 10.9 pretensados. <b>Topes (18/12, dimensionamiento con RISA V10):</b> cada placa de enganche lleva 2 topes PL ¾″ × 150 soldados z8, apoyados con laina contra dos cantos opuestos de la placa ⅝″ del fabricante; toman el corte y la torsión del ojo excéntrico, que por rozamiento no verifica en el pivote (ver «Dimensionamiento aproximado con RISA V10»). '
             'Pivota en el agarre inferior y se regula en el superior. Todas las orejas son PL 1″: entran en la horquilla del cilindro (28) y en la del tensor 1″ (31).</p>')
    o.append(img('enganche_piston', 'Agarre superior, variante Pistón: un ojo Ø26 para la horquilla del cilindro Moro 70008.'))
    o.append(img('enganche_tensores', 'Agarre superior, variante Tensores: dos ojos Ø23, uno por tensor.'))
    o.append(img('enganche_inferior', 'Agarre inferior: placa de enganche con ojo Ø41 y corte C-C por los topes (igual en las placas superiores).'))
    o.append(img('pivote', 'Agarre inferior (pivote): placa de enganche con ojo Ø41 dentro de la horquilla soldada al carro, perno Ø40.'))
    o.append(img('oreja', 'Oreja de la torre, una por vínculo, en el eje del tensor o del cilindro.'))
    o.append(tabla(['Pieza', 'Medida', 'Cant. Tensores / Pistón', 'Nota'], [
        ['Placa de enganche superior', 'PL 1″ (ver planos)', '2 / 2', 'Recortada por plasma; agujeros Ø22 y ojos taladrados.'],
        ['Placa de enganche inferior', 'PL 1″ 260 × 360, ojo Ø41 a 200 del centro del patrón', '2 / 2', 'Misma placa en las dos variantes.'],
        ['Topes de contacto', 'PL ¾″ × 25 × 150, filete z8 de los dos lados', '8 / 8', 'Dos por placa de enganche, contra dos cantos opuestos de la placa ⅝″ del fabricante.'],
        ['Lainas', '10 × 25 × 150 con chaflán 9 × 45°, más suplementos de 0,5 y 1', '8 / 8', 'Entre el tope y el canto; el chaflán libra el filete interior. Se ajustan sin juego al montar.'],
        ['Horquilla del pivote', '2 × PL 1″ × 120, eje del perno a 150 de la base, R60, Ø41, separación 27', '2 / 2', 'Sobre base PL ⅝″ × 160 soldada z4 todo alrededor al tubo 80×80 (RISA y = 3000); orejas a la base con ½V de penetración completa desde afuera.'],
        ['Perno del pivote', 'Ø40 × 220, SAE 4140, cabeza Ø60 × 10 y placa de retención con 2 M10', '2 / 2', 'Engrasador en la cabeza.'],
        ['Tensor corto', 'Green Pin G-6313 1″ × 6″ (447–554, perno Ø22)', '2 / —', 'M104/M105, del nudo (±612,5; 4400; −350) al agarre superior.'],
        ['Tensor largo', 'Green Pin G-6313 1″ × 18″ (750–1168, perno Ø22)', '2 / —', 'M131/M132, del nudo (±612,5; 3700; −350). Se propone 1″ en vez de ¾″ × 18″ para una sola oreja y un solo perno; pasar la sección de RISA a D22,3.'],
        ['Cilindro', 'Moro 70008, 63,5 × 203 × 38,1 (520–723, pernos Ø25)', '— / 2', 'M131/M132. La oreja de la torre sale 245 hacia el agarre para que entre pernos queden ≈ 620 a mitad de regulación.'],
        ['Traba del cilindro', '2 planchuelas 2½″ × ½″ con coliso 22 × 80, M20', '— / 2 juegos', 'Una a cada lado del cilindro, de la oreja de la torre a la placa de enganche; se aprietan después de regular (sin aceite en el camino de la carga, D-CR1).'],
        ['Orejas de la torre', 'PL 1″ 160 × 80, R40 (cilindro: 400 de largo)', '4 / 2', 'Filete z6 de los dos lados al nudo; agujero Ø23 (tensor) o Ø26 (cilindro).'],
    ]))
    # 5b control de altura y opción mecánica A
    import json
    rg = json.load(open(os.path.join(H, 'regulacion_v10.json')))
    cT, cP = rg['T']['cinematica'], rg['P']['cinematica']
    o.append('<h4>Control de altura de la punta (geometría V10, cuerpo rígido)</h4>')
    o.append(tabla(['Vínculo', 'Largo entre nudos', 'Punta por mm de vínculo', 'Carrera para ±65 en la punta'], [
        ['Tensor corto M104/M105', f(cT['vinculos']['M104']['L_nudos'], 1), f(abs(cT['vinculos']['M104']['punta_por_mm']), 2) + ' mm/mm', '±' + f(cT['vinculos']['M104']['carrera_para_65'], 1)],
        ['Tensor largo M131/M132', f(cT['vinculos']['M132']['L_nudos'], 1), f(abs(cT['vinculos']['M132']['punta_por_mm']), 2) + ' mm/mm', '±' + f(cT['vinculos']['M132']['carrera_para_65'], 1)],
        ['Cilindro M131/M132 (Pistón)', f(cP['vinculos']['M132']['L_nudos'], 1), f(abs(cP['vinculos']['M132']['punta_por_mm']), 2) + ' mm/mm', '±' + f(cP['vinculos']['M132']['carrera_para_65'], 1) + ' (carrera del 70008: 203)'],
    ]))
    cd = lambda v, g: f(rg[v]['caida'][g]['min'], 1) + ' (' + rg[v]['caida'][g]['lc_min'] + ')'
    o.append('<p class="small">Giro del redler para ±65 en la punta: ±' + f(cT['giro_para_65_grados'], 2) + '° alrededor del pivote inferior. '
             'Acortar un vínculo sube la punta. Con tensores, los dos de cada lado se giran en la proporción de la tabla. '
             'Caída en Y de la punta en las corridas V10 (RISA, ×ν), peor combinación: Tensores ' + cd('T', 'III') + ', Pistón ' + cd('P', 'III') +
             '. La caída en servicio (sin ν) y la fuerza del cilindro al regular salen de la V12 (S1–S4 y MONT-1/2). '
             'Cuentas en <code>carro/regulacion_v10.py</code>.</p>')
    o.append(img('opcion_a', 'Opción mecánica A con el pivote abajo: cartela del carro con colisos en arco con centro en el pivote y 2 tornillos de empuje.'))
    # 6 canasto
    o.append('<h3 id="d-canasto">6. Canasto y contrapeso (35 kN)</h3>')
    o.append(img('canasto', 'Elevación del canasto de la V10 con 7 losas y 2 chapas de ajuste.'))
    o.append(img('canasto_planta', 'Planta: losa centrada en z = −1500 con guías UHMW contra los postes.'))
    o.append(tabla(['Pieza', 'Medida', 'Cant.', 'Nota'], [
        ['Losa', f'H-25 {f(LX, 0)} × {f(LZ, 0)} × {f(LH, 0)}, malla Ø8 c/15 dos caras', f'{N_LOSAS}', f'{f(m_losa, 0)} kg c/u (2500 kg/m³); 2 insertos de izaje. Total {f(W_losas, 1)} kN ≥ 35 kN.'],
        ['Chapa de ajuste', f'PL 1″ {f(LX, 0)} × {f(LZ, 0)}', '0 a 2', f'{f(m_chapa, 0)} kg c/u ({f(m_chapa * G / 1000, 2)} kN); entran arriba de la última losa.'],
        ['Piso', 'PL ¼″ 1305 × 780', '1', 'Sobre el marco inferior (y = 700); filete z4 intermitente 4 × 50 (150). La losa no apoya en los tubos de borde.'],
        ['Guías', 'UHMW 11 × 60 × 300', '8', 'Atornilladas a los postes, 2 por cara, para que la losa baje centrada.'],
        ['Traba superior', '2 planchuelas 2″ × ½″ × 760, M16', '1 juego', 'Cruzan arriba de la pila apoyadas en el techo (y = 3000) y aprietan contra la última pieza: traban el contrapeso contra levantamiento en vuelco.'],
    ]))
    o.append(f'<p class="small">Centro de gravedad de las {N_LOSAS} losas: y = {f(Y_CG, 0)} (RISA carga el contrapeso en y = 1850, z = −1500). '
             f'Cuentas en <code>carro/detalle_componentes.py</code>.</p>')
    return '\n'.join(o)


if __name__ == '__main__':
    print('losa kg', round(m_losa, 1), 'W losas kN', round(W_losas, 2), 'chapa kg', round(m_chapa, 1), 'CG y', round(Y_CG, 1))
    g = garra(); print('garra: pierna', round(g[1], 1), 'labio', round(g[2], 1), 'z alma', round(g[3], 1), 'eje total', round(eje()[1], 1)); print('seccion cerrada', [round(v) for v in seccion(True)], 'abierta', [round(v) for v in seccion(False)])
    open(os.path.join(H, 'detalle_componentes.html'), 'w', encoding='utf-8').write(html())
    print('ok')
