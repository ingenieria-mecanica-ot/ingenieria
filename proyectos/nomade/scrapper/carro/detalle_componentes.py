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
CAJ, CAJ_T, X_RUEDA, X_COL, L_TEST = 160.0, 4.8, 1250.0, 612.5, 3200.0
Z_RIEL = 750.0
LUZ_GARRA, G_LABIO_IN, G_PUNTA_ALA, T1 = 5.0, 785.0, 810.0, 25.4

H_RUEDA_TAPA = DRS_TOP + R_RUEDA                 # 238: tapa del bloque → contacto rueda-barra
Y_ALA_INF = -(H_RUEDA_TAPA + BARRA_H + ALA_HEB)  # cara inferior del ala del HEB, medida desde la tapa del bloque


def testera():
    s = S(-1720, -440, 1720, 400, fs=58, label='Testera del carro: elevación y corte')
    hb = DRS_TOP + R_RUEDA
    # riel y barra
    s.rect(-1700, -hb - BARRA_H - 120, 3400, 120, fill='#eef1f4', dash=True)
    s.rect(-1700, -hb - BARRA_H, 3400, BARRA_H, fill='#eef1f4')
    for xr in (-X_RUEDA, X_RUEDA):
        s.rect(xr - DRS_L / 2, 0 - (DRS_TOP + 93.2), DRS_L, DRS_TOP + 93.2)          # caja DRS (−93,2 a +138 respecto del eje)
        s.circ(xr, -DRS_TOP, R_PEST, fill='none'); s.circ(xr, -DRS_TOP, R_RUEDA, fill='none')
        s.line(xr, -DRS_TOP - 140, xr, 60)
        for sx in (-PAT_B / 2, PAT_B / 2):
            s.rect(xr + sx - PASADOR_D / 2, 0, PASADOR_D, 19.05, new=True)
    # placa de asiento ¾″ y cajón
    for xr in (-X_RUEDA, X_RUEDA):
        s.rect(xr - 200, 0, 400, 19.05, new=True)
    s.rect(-L_TEST / 2, 19.05, L_TEST, CAJ, new=True)
    for xe in (-L_TEST / 2, L_TEST / 2 - 19.05):
        s.rect(xe, 19.05, 19.05, CAJ, new=True, fill='rgba(29,158,117,.35)')
    for xc in (-X_COL, X_COL):
        s.line(xc, 19.05 + CAJ, xc, 19.05 + CAJ + 110, ST, 1.2, None)
        s.text(xc, 19.05 + CAJ + 125, 'marco ±612,5', k=0.75)
    for xr in (-X_RUEDA, X_RUEDA):
        s.rect(xr - 160, 19.05 + CAJ - CAJ_T, 320, CAJ_T, fill='#fff', dash=True)
    s.dim(-L_TEST / 2, 19.05 + CAJ, L_TEST / 2, 19.05 + CAJ, 150, f'{f(L_TEST, 0)}')
    s.dim(-X_RUEDA, -DRS_TOP, X_RUEDA, -DRS_TOP, -330, '2500 (eje a eje de ruedas)')
    s.dim(X_RUEDA - PAT_B / 2, 0, X_RUEDA + PAT_B / 2, 0, -60, '275')
    s.dim(L_TEST / 2, 19.05, L_TEST / 2, 19.05 + CAJ, -40, '160')
    s.dim(-L_TEST / 2, -hb, -L_TEST / 2, 0, 60, '238')
    s.text(0, 19.05 + CAJ / 2 - 10, 'cajón 160×160×4,8 (V10)', k=0.9, c=NEW)
    s.text(-X_RUEDA, -DRS_TOP - 50, 'DRS 200', k=0.8)
    s.text(X_RUEDA, 19.05 + CAJ + 30, 'ventana 320×100', k=0.7, c=NEW)
    s.text(0, -hb - BARRA_H - 70, 'barra □2¼″ sobre HEB 120', k=0.8)
    return s.svg()


def testera_corte():
    s = S(-250, -360, 300, 230, fs=16, label='Corte de la testera sobre el bloque DRS')
    hb = DRS_TOP + R_RUEDA
    s.rect(-ANCHO_HEB / 2, -hb - BARRA_H - ALA_HEB, ANCHO_HEB, ALA_HEB, fill='#eef1f4')
    s.rect(-3.25, -hb - BARRA_H - 120, 6.5, 120 - ALA_HEB, fill='#eef1f4')
    s.rect(-57.15 / 2, -hb - BARRA_H, 57.15, BARRA_H, fill='#eef1f4')
    s.rect(DRS_X0, -(DRS_TOP + 93.2), DRS_X1 - DRS_X0, DRS_TOP + 93.2)
    s.rect(-50.5, -hb, 101, 2 * R_RUEDA, fill='none')
    s.rect(-PAT_A / 2 - PASADOR_D / 2, 0, PASADOR_D, 19.05, new=True); s.rect(PAT_A / 2 - PASADOR_D / 2, 0, PASADOR_D, 19.05, new=True)
    s.rect(-80, 0, 160, 19.05, new=True)
    s.rect(-80, 19.05, 160, CAJ, new=True, fill='#fff')
    s.rect(-80 + CAJ_T, 19.05 + CAJ_T, 160 - 2 * CAJ_T, CAJ - 2 * CAJ_T, fill='#fff')
    s.poly([(-80, 19.05), (80, 19.05), (80, 19.05 + CAJ), (-80, 19.05 + CAJ)], new=True, fill='none', sw=2)
    for xb in (-PAT_A / 2, PAT_A / 2):
        s.line(xb, -40, xb, 19.05 + 40, DIM, 1.2, None)
        s.rect(xb - 12, 19.05, 24, 10, fill='#c98a2b')
    s.dim(-80, 19.05 + CAJ, 80, 19.05 + CAJ, 30, '160')
    s.dim(-PAT_A / 2, 0, PAT_A / 2, 0, -45, '65')
    s.dim(80, 0, 80, 19.05, -40, '19,05')
    s.dim(-80, 19.05, -80, 19.05 + CAJ, 40, '160')
    s.dim(DRS_X0, -hb, DRS_X0, 0, 40, '238')
    s.text(150, 100, '4 × M16 10.9', a='start', k=0.8, c=DIM)
    s.text(150, 70, 'cabeza adentro', a='start', k=0.8, c=DIM)
    s.text(0, -hb - BARRA_H - 60, 'HEB 120 + barra □2¼″', k=0.8)
    return s.svg()


def eje():
    x0, x1, x2, x3 = EJE_F[0], EJE_F[1], DRS_X1 + 20, DRS_X1 + 20 + 225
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
    s = S(540, -470, 1000, 260, fs=19, label='Garra antivuelco: corte transversal')
    yb = 0.0                                  # cara inferior del cajón = tapa del bloque + placa de asiento
    y_ala = Y_ALA_INF - 19.05                  # cara inferior del ala, medida desde la cara inferior del cajón
    s.rect(Z_RIEL - 80, 0, 160, CAJ, fill='#fff')
    s.rect(Z_RIEL - 80, -19.05, 160, 19.05)
    s.rect(Z_RIEL - 65, -19.05 - DRS_TOP - 93.2, 158.5, DRS_TOP + 93.2, fill='none', dash=True)
    s.rect(Z_RIEL - ANCHO_HEB / 2, y_ala, ANCHO_HEB, ALA_HEB, fill='#eef1f4')
    s.rect(Z_RIEL - 57.15 / 2, y_ala + ALA_HEB, 57.15, BARRA_H, fill='#eef1f4')
    s.rect(Z_RIEL - 3.25, y_ala - 109, 6.5, 109, fill='#eef1f4')
    zp = Z_RIEL + 80                          # cara exterior del cajón: pierna apoyada ahí
    y_lab = y_ala - LUZ_GARRA - 6 - T1        # labio debajo del ala, con patín de bronce de 6 y luz de 5
    s.rect(zp, y_lab, T1, CAJ - y_lab, new=True)
    s.rect(G_LABIO_IN, y_lab, zp - G_LABIO_IN, T1, new=True)
    s.rect(G_LABIO_IN, y_lab + T1, G_PUNTA_ALA + 10 - G_LABIO_IN, 6, fill='#c98a2b')
    for yy in (30.0, 130.0):
        s.line(Z_RIEL - 100, yy, zp + T1 + 30, yy, DIM, 1.1, None)
        s.rect(Z_RIEL - 80 + CAJ_T, yy - 16, 160 - 2 * CAJ_T, 32, fill='rgba(201,138,43,.25)', dash=True)
    s.dim(zp + T1, y_lab, zp + T1, CAJ, -45, f'{f(CAJ - y_lab, 0)}')
    s.dim(G_LABIO_IN, y_lab, zp, y_lab, -40, f'{f(zp - G_LABIO_IN, 0)}')
    s.dim(zp + T1, 0, zp + T1, 30, -18, '30')
    s.dim(zp + T1, 30, zp + T1, 130, -18, '100')
    s.dim(G_PUNTA_ALA, y_ala, G_PUNTA_ALA, y_lab + T1 + 6, 30, '5')
    s.text(zp + 40, CAJ + 15, 'pierna PL 1″', a='start', k=0.85, c=NEW)
    s.text(G_LABIO_IN - 10, y_lab - 25, 'labio PL 1″ + patín bronce 6', a='start', k=0.85, c=NEW)
    s.text(Z_RIEL - 110, 80, '2 filas M20 10.9', a='end', k=0.8, c=DIM)
    s.text(Z_RIEL - 110, 60, 'con buje Ø32×4', a='end', k=0.8, c=DIM)
    s.text(Z_RIEL, y_ala - 140, 'HEB 120', k=0.85)
    s.text(Z_RIEL - 80, -110, 'DRS', a='end', k=0.8)
    return s.svg(), CAJ - y_lab, zp - G_LABIO_IN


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


def html():
    e_svg, e_tot, e_lib = eje()
    g_svg, g_h, g_lab = garra()
    o = []
    o.append('<h2 id="detalle">Detalle de componentes para el CAD (V10 final)</h2>')
    o.append('<div class="averif"><b>Geometría para modelar, sin calcular.</b> Medidas del CAD de los fabricantes (STEP Demag y Lentax), de RISA V10 '
             'final y de catálogo. Lo que no sale de un STEP o de un catálogo es propuesta de diseño y se verifica cuando el CAD esté: '
             'cada unión con la ficha de uniones, la testera y el canasto en RISA. Cotas en mm, medidas desde caras de pieza.</div>')
    # 1 testera
    o.append('<h3 id="d-testera">1. Testera (2 por carro)</h3>')
    o.append(fig(testera(), 'Elevación de una testera: cajón 160×160×4,8 de 3200, placas de extremo ¾″, placa de asiento ¾″ por bloque y ventana de acceso a los bulones en el ala superior.'))
    o.append(fig(testera_corte(), 'Corte sobre un bloque DRS: el cajón apoya en la placa de asiento, que encastra en los 4 centradores Ø34,6 del bloque (sobresalen 46).'))
    o.append(tabla(['Pieza (por testera)', 'Medida', 'Cant.', 'Nota'], [
        ['Cajón', '4 chapas 4,8 (ancho 160 × 160) × 3200', '1', 'Sección de RISA V10 final («Viga Ruedas Redler» 160X160X4.8). Filete continuo de 4 en las 4 esquinas.'],
        ['Placa de asiento', 'PL ¾″ × 160 × 400', '2', 'Centrada en cada rueda (x = ±1250). 4 agujeros Ø35 H11 en 65 × 275 para los centradores; bulones M16 10.9 por adentro.'],
        ['Ventana de acceso', '320 × 100 en el ala superior, R 30', '2', 'Sobre cada placa de asiento, para colocar los M16 desde arriba. Tapa de chapa 3 mm con 6 tornillos M8.'],
        ['Placas de extremo', 'PL ¾″ × 160 × 160', '2', 'Cierran el cajón en x = ±1600; ahí apoyan los topes del carro.'],
        ['Bloques DRS', 'DRS-M-200-A50-A-65-K-H-F (motriz) / sin A50 (libre)', '2', 'Testera z = +750: 2 motrices. Testera z = −750: 2 libres. Unión «K» con 4 M16.'],
        ['Columnas del carro', 'Tubo 80×80 a x = ±612,5', '2', 'Soldadas sobre el ala superior, filete 6 todo alrededor (RISA V10).'],
    ]))
    # 2 eje
    o.append('<h3 id="d-eje">2. Eje estriado (2, fabricación propia)</h3>')
    o.append(fig(e_svg, 'Eje de la rueda motriz al reductor. El tramo estriado copia el eje F de Demag (STEP); el tramo Ø50 k6 entra en el eje hueco del Lentax.'))
    o.append(tabla(['Tramo', 'Medida', 'Nota'], [
        ['Estriado', 'Ø50 / Ø46,1 × 88, 24 dientes', 'Igual al eje F de Demag (de −53 a +35 desde el plano de la rueda). Probablemente DIN 5480 W 50×2×24: confirmar con Demag.'],
        ['Cuello', f'Ø50 × {f(e_lib, 1)}', 'Cruza la tapa del bloque (+93,5) y deja 20 de luz al reductor.'],
        ['Asiento del reductor', 'Ø50 k6 × 225, chaveta DIN 6885 A 14×9×200', 'Eje hueco Ø50 H7 del Lentax F2T3.'],
        ['Retención', 'Agujero roscado M16 × 32 en cada punta', 'Arandela de retención del lado del Lentax (kit del fabricante) y tope del lado Demag.'],
        ['Material', 'SAE 4140 bonificado, 28–32 HRC', 'Torneado y chavetero en taller externo (el taller propio no fresa).'],
        ['Largo total', f'{f(e_tot, 1)}', 'Desde la punta del estriado hasta la punta del lado Lentax.'],
    ]))
    # 3 accionamiento
    o.append('<h3 id="d-accion">3. Motorreductor y ménsula de reacción (2)</h3>')
    o.append(fig(mensula(), 'Ménsula de reacción: las patas del Lentax apoyan con bujes elásticos en colisos; toman solo el par.'))
    o.append(tabla(['Pieza', 'Medida', 'Nota'], [
        ['Motorreductor', 'Lentax F2T3, i 44,23 + IEC 90L 1,5 kW 4 polos, con freno, patas y eje hueco Ø50', 'STEP scrapper/carro/cad/Lentax_F2T3_90_PH_HB3_patas.stp (556 × 290 × 437, 72 kg). Motor hacia el centro del carro.'],
        ['Ménsula', 'PL ⅝″ × 340 × 260, 4 colisos 18 × 40 en 240 × 140', 'Soldada a la cara interior del cajón con 2 cartelas PL ⅜″; colisos en la dirección radial del eje.'],
        ['Bujes elásticos', 'Ø40 × 20, agujero Ø16, uno por pata', 'Entre la pata y la ménsula; M16 8.8 con tuerca autofrenante.'],
    ]))
    # 4 garra
    o.append('<h3 id="d-garra">4. Garra antivuelco (4)</h3>')
    o.append(fig(g_svg, 'Corte transversal por la garra: pierna abulonada al cajón, labio bajo el ala del HEB 120 con patín de bronce y 5 de luz.'))
    o.append(tabla(['Pieza (por garra)', 'Medida', 'Nota'], [
        ['Pierna', f'PL 1″ × 500 × {f(g_h, 0)}', 'Contra la cara exterior del cajón (z = ±830). Ocupa x = ±1100 a ±1600, por fuera del bloque DRS.'],
        ['Labio', f'PL 1″ × 500 × {f(g_lab, 0)}', 'Soldado a tope K3 al pie de la pierna; llega hasta z = 785 (25 de solape con el ala).'],
        ['Patín', 'Bronce 6 × 500 × 35', 'Atornillado al labio con M8 avellanados; luz vertical 5 al ala, juego lateral ±3,9.'],
        ['Bulones', '4 × M20 10.9 pretensados, pasantes', 'Filas a 30 y 130 sobre la cara inferior del cajón, columnas a 100 de cada punta de la pierna. Buje Ø32 × 4 soldado adentro del cajón en cada agujero.'],
    ]))
    # 5 unión regulable
    o.append('<h3 id="d-union">5. Unión regulable con el redler</h3>')
    o.append('<p class="small">Una placa de enganche PL 1″ por lado en cada agarre, abulonada a la placa 200×200×⅝″ del fabricante con sus 4 agujeros Ø22 (100 × 100) y 4 M20 10.9 pretensados. '
             'Pivota en el agarre inferior y se regula en el superior. Todas las orejas son PL 1″: entran en la horquilla del cilindro (28) y en la del tensor 1″ (31).</p>')
    o.append(fig(enganche('Piston'), 'Agarre superior, variante Pistón: un ojo Ø26 a 200 bajo el centro del patrón para la horquilla del cilindro Moro 70008.'))
    o.append(fig(enganche('Tensores'), 'Agarre superior, variante Tensores: dos ojos Ø23, uno por tensor (corto hacia atrás, largo hacia la torre).'))
    o.append(fig(pivote(), 'Agarre inferior (pivote): placa de enganche con ojo Ø41 dentro de la horquilla soldada al carro, perno Ø40.'))
    o.append(fig(oreja(), 'Oreja de la torre, una por vínculo, en el eje del tensor o del cilindro.'))
    o.append(tabla(['Pieza', 'Medida', 'Cant. Tensores / Pistón', 'Nota'], [
        ['Placa de enganche superior', 'PL 1″ (ver planos)', '2 / 2', 'Recortada por plasma; agujeros Ø22 y ojos taladrados.'],
        ['Placa de enganche inferior', 'PL 1″ 200 × 320, ojo Ø41 a 200 del centro del patrón', '2 / 2', 'Misma placa en las dos variantes.'],
        ['Horquilla del pivote', '2 × PL 1″ × 120 × 190, separación 27, Ø41', '2 / 2', 'Sobre el tubo del carro bajo el agarre inferior (RISA y = 3000), filete 8 de los dos lados.'],
        ['Perno del pivote', 'Ø40 × 220, SAE 4140, cabeza Ø60 × 10 y placa de retención con 2 M10', '2 / 2', 'Engrasador en la cabeza.'],
        ['Tensor corto', 'Green Pin G-6313 1″ × 6″ (447–554, perno Ø22)', '2 / —', 'M104/M105, del nudo (±612,5; 4400; −350) al agarre superior.'],
        ['Tensor largo', 'Green Pin G-6313 1″ × 18″ (750–1168, perno Ø22)', '2 / —', 'M131/M132, del nudo (±612,5; 3700; −350). Se propone 1″ en vez de ¾″ × 18″ para una sola oreja y un solo perno; pasar la sección de RISA a D22,3.'],
        ['Cilindro', 'Moro 70008, 63,5 × 203 × 38,1 (520–723, pernos Ø25)', '— / 2', 'M131/M132. La oreja de la torre sale 245 hacia el agarre para que entre pernos queden ≈ 620 a mitad de regulación.'],
        ['Traba del cilindro', '2 planchuelas 2½″ × ½″ con coliso 22 × 80, M20', '— / 2 juegos', 'Una a cada lado del cilindro, de la oreja de la torre a la placa de enganche; se aprietan después de regular (sin aceite en el camino de la carga, D-CR1).'],
        ['Orejas de la torre', 'PL 1″ 200 × 120 (cilindro: 400 × 120 con 2 cartelas ⅜″)', '4 / 2', 'Filete 8 de los dos lados al nudo; agujero Ø23 (tensor) o Ø26 (cilindro).'],
    ]))
    # 6 canasto
    o.append('<h3 id="d-canasto">6. Canasto y contrapeso (35 kN)</h3>')
    o.append(fig(canasto(), 'Elevación del canasto de la V10 (marcos x = ±612,5; z −1150 a −1850; de y = 700 a 3000) con 7 losas y 2 chapas de ajuste.'))
    o.append(fig(canasto_planta(), 'Planta: losa centrada en z = −1500 con guías UHMW contra los postes.'))
    o.append(tabla(['Pieza', 'Medida', 'Cant.', 'Nota'], [
        ['Losa', f'H-25 {f(LX, 0)} × {f(LZ, 0)} × {f(LH, 0)}, malla Ø8 c/15 dos caras', f'{N_LOSAS}', f'{f(m_losa, 0)} kg c/u (2500 kg/m³); 2 insertos de izaje. Total {f(W_losas, 1)} kN ≥ 35 kN.'],
        ['Chapa de ajuste', f'PL 1″ {f(LX, 0)} × {f(LZ, 0)}', '0 a 2', f'{f(m_chapa, 0)} kg c/u ({f(m_chapa * G / 1000, 2)} kN); entran arriba de la última losa.'],
        ['Piso', 'PL ¼″ 1305 × 780', '1', 'Sobre el marco inferior (y = 700); filete 4 intermitente. La losa no apoya en los tubos de borde.'],
        ['Guías', 'UHMW 11 × 60 × 300', '8', 'Atornilladas a los postes, 2 por cara, para que la losa baje centrada.'],
        ['Traba superior', '2 planchuelas 2″ × ½″ × 760, M16', '1 juego', 'Cruzan arriba de la pila apoyadas en el techo (y = 3000) y aprietan contra la última pieza: traban el contrapeso contra levantamiento en vuelco.'],
    ]))
    o.append(f'<p class="small">Centro de gravedad de las {N_LOSAS} losas: y = {f(Y_CG, 0)} (RISA carga el contrapeso en y = 1850, z = −1500). '
             f'Cuentas en <code>carro/detalle_componentes.py</code>.</p>')
    return '\n'.join(o)


if __name__ == '__main__':
    print('losa kg', round(m_losa, 1), 'W losas kN', round(W_losas, 2), 'chapa kg', round(m_chapa, 1), 'CG y', round(Y_CG, 1))
    print('garra: pierna', round(garra()[1], 1), 'labio', round(garra()[2], 1), 'eje total', round(eje()[1], 1))
    open(os.path.join(H, 'detalle_componentes.html'), 'w', encoding='utf-8').write(html())
    print('ok')
