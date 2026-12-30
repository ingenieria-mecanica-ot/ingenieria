"""Láminas A3 (mm de papel) para piezas de refuerzo: marco, rótulo Laurus, cotas, DXF 1:1 y STEP."""
import math
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
AZ, RO, NE = '#1f4e9c', '#b01515', '#111111'
RAIZ = Path(__file__).resolve().parents[5]
n = lambda v, d=2: f'{v:.{d}f}'.rstrip('0').rstrip('.').replace('.', ',')


class Lamina:
    def __init__(s, num, tit, datos, rev='Rev. 0   24/12/2026'):
        s.num = num; s.f = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); s.a = s.f.add_axes([0, 0, 1, 1]); a = s.a; a.set_xlim(0, 420); a.set_ylim(0, 297); a.set_axis_off()
        a.plot([20, 410, 410, 20, 20], [10, 10, 287, 287, 10], c=NE, lw=1.4)
        x0, y0 = 230, 10; a.plot([x0, x0, 410], [y0, y0 + 46, y0 + 46], c=NE, lw=1.1)
        for y in (12, 23, 34): a.plot([x0 + 48, 410], [y0 + y] * 2, c=NE, lw=.6)
        a.plot([x0 + 48] * 2, [y0, y0 + 46], c=NE, lw=.6)
        im = plt.imread(RAIZ / 'plantillas/marca/laurus-logo-color.png'); h, w = im.shape[:2]; b = min(42 / w, 38 / h); a.imshow(im, extent=(x0 + 24 - w * b / 2, x0 + 24 + w * b / 2, y0 + 23 - h * b / 2, y0 + 23 + h * b / 2), zorder=1); a.set_xlim(0, 420); a.set_ylim(0, 297)
        a.text(x0 + 51, y0 + 40, tit, size=10.5, weight='bold', va='center'); a.text(x0 + 51, y0 + 28.5, datos[0], size=8, va='center'); a.text(x0 + 51, y0 + 17.5, datos[1], size=8, va='center')
        a.text(x0 + 51, y0 + 6, f'{num}   {rev}   A3   medidas en mm   Dibujó: Ingeniería', size=7.2, va='center')

    def vista(s, ox, oy, e): return Vista(s, ox, oy, e)
    def titulo(s, x, y, t, sub=''): s.a.text(x, y, t, size=10, weight='bold', ha='center'); s.a.text(x, y - 5, sub, size=7.5, ha='center')
    def notas(s, x, y, L, w=None):
        for i, t in enumerate(L): s.a.text(x, y - 5.6 * i, t, size=8, va='top')
    def imagen(s, f, x, y, w, rec=None):
        im = plt.imread(f)
        if rec: H, W = im.shape[:2]; im = im[int(rec[1] * H):int(rec[3] * H), int(rec[0] * W):int(rec[2] * W)]
        s.a.imshow(im, extent=(x, x + w, y, y + w * im.shape[0] / im.shape[1]), zorder=0); s.a.set_xlim(0, 420); s.a.set_ylim(0, 297); s.a.set_aspect('equal')
    def guardar(s, d):
        s.f.savefig(Path(d) / f'{s.num}.pdf', dpi=200); s.f.savefig(f'/tmp/n24/pl/{s.num}.png', dpi=90); plt.close(s.f)


class Vista:
    def __init__(s, L, ox, oy, e): s.a, s.o, s.e = L.a, np.array([ox, oy], float), e
    def p(s, q): return s.o + np.array(q, float) * s.e
    def pol(s, P, fc='none', ec=NE, lw=1.1, ls='-', z=2, al=1): s.a.add_patch(Polygon([s.p(q) for q in P], closed=True, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z, alpha=al))
    def rect(s, x0, y0, x1, y1, **k): s.pol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)
    def lin(s, a, b, **k): a, b = s.p(a), s.p(b); s.a.plot([a[0], b[0]], [a[1], b[1]], **{'c': NE, 'lw': .8, **k})
    def circ(s, c, r, **k): s.pol([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], **k)
    def cota(s, a, b, d, t=None, eje=None):
        """Cota entre a y b (modelo) corrida d mm de papel; eje 'x' o 'y' proyecta."""
        A, B = s.p(a), s.p(b); u = {'x': np.array([1., 0]), 'y': np.array([0, 1.])}.get(eje)
        if u is None: u = (B - A) / np.linalg.norm(B - A)
        v = np.array([-u[1], u[0]]); m = max(A @ v, B @ v) if d > 0 else min(A @ v, B @ v); P, Q = [u * (X @ u) + v * (m + d) for X in (A, B)]; val = abs((B - A) @ u) / s.e; t = t or n(val)
        for X, Y in ((A, P), (B, Q)): r = (Y - X) / (np.linalg.norm(Y - X) + 1e-9); s.a.plot([X[0] + r[0], Y[0] + r[0]], [X[1] + r[1], Y[1] + r[1]], c=AZ, lw=.4)
        L = np.linalg.norm(Q - P); c = (P + Q) / 2; an = math.degrees(math.atan2(u[1], u[0])); an = an - 180 if an > 90 else an
        if L > 9: s.a.annotate('', P, Q, arrowprops=dict(arrowstyle='<|-|>,head_length=.32,head_width=.11', color=AZ, lw=.6, shrinkA=0, shrinkB=0))
        else:
            w = (Q - P) / L
            for X, k in ((P, -1), (Q, 1)): s.a.annotate('', X, X + w * k * 6, arrowprops=dict(arrowstyle='-|>,head_length=.32,head_width=.11', color=AZ, lw=.6, shrinkA=0, shrinkB=0))
            c = Q + w * 6 + w * len(t) * .9
        nrm = np.array([-math.sin(math.radians(an)), math.cos(math.radians(an))]); s.a.text(*(c + nrm * 2.2), t, color=AZ, size=8, ha='center', va='center', rotation=an)
    def nota(s, a, dxy, t, c=NE, ha='left'): A = s.p(a); s.a.annotate(t, A, A + np.array(dxy, float), size=8, color=c, ha=ha, va='center', arrowprops=dict(arrowstyle='-|>,head_length=.3,head_width=.1', color=c, lw=.6), zorder=9)
    def chaflan(s, a, dxy, z, L=20, c=NE):                                 # ISO 2553: bisel con talón ancho, al ras, "sX" = garganta; todo alrededor
        A = s.p(a); B = A + np.array(dxy, float); y = B[1]; x = B[0] + L * .62
        s.a.annotate('', A, B, arrowprops=dict(arrowstyle='-|>,head_length=.3,head_width=.15', lw=.7, color=c)); s.a.plot([B[0], B[0] + L], [y, y], c=c, lw=.8); s.a.plot([B[0], B[0] + L], [y - 1, y - 1], c=c, lw=.6, ls='--')
        s.a.plot([x, x], [y, y + 4], c=c, lw=.9); s.a.plot([x, x, x + 2.6], [y, y + 1.6, y + 4], c=c, lw=.9); s.a.plot([x - 1, x + 3.6], [y + 5, y + 5], c=c, lw=.9); s.a.text(x - 1, y + 2.2, z, size=8, color=c, ha='right', va='center')
        s.a.add_patch(Polygon([B + 1.3 * np.array([math.cos(k), math.sin(k)]) for k in np.linspace(0, 2 * math.pi, 30)], closed=True, fc='none', ec=c, lw=.7))

    def filete(s, a, dxy, z, L=20, todo=True, ha='left', c=NE):             # símbolo ISO 2553 sistema A: filete del lado de la flecha, "z" a la izquierda; círculo = todo alrededor
        A = s.p(a); B = A + np.array(dxy, float); g = 1 if ha == 'left' else -1; x0 = min(B[0], B[0] + g * L); x1 = x0 + L; y = B[1]
        s.a.annotate('', A, B, arrowprops=dict(arrowstyle='-|>,head_length=.3,head_width=.15', lw=.7, color=c)); s.a.plot([x0, x1], [y, y], c=c, lw=.8); s.a.plot([x0, x1], [y - 1, y - 1], c=c, lw=.6, ls='--')
        xt = x0 + L * .62; s.a.add_patch(Polygon([(xt, y), (xt, y + 4), (xt + 4, y)], closed=True, fc='none', ec=c, lw=.9)); s.a.text(xt - 1, y + 2.2, z, size=8, color=c, ha='right', va='center')
        if todo: s.a.add_patch(Polygon([B + 1.3 * np.array([math.cos(k), math.sin(k)]) for k in np.linspace(0, 2 * math.pi, 30)], closed=True, fc='none', ec=c, lw=.7))


def dxf(f, P, agujeros=()):
    e = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
    for a, b in zip(P, list(P[1:]) + [P[0]]): e += ['0', 'LINE', '8', 'CORTE', '10', f'{a[0]:.4f}', '20', f'{a[1]:.4f}', '30', '0', '11', f'{b[0]:.4f}', '21', f'{b[1]:.4f}', '31', '0']
    for x, y, r in agujeros: e += ['0', 'CIRCLE', '8', 'CORTE', '10', f'{x:.4f}', '20', f'{y:.4f}', '30', '0', '40', f'{r:.4f}']
    Path(f).write_text('\n'.join(e + ['0', 'ENDSEC', '0', 'EOF', '']))


def step(f, P, t, agujeros=()):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.gp import gp_Pnt, gp_Vec, gp_Ax2, gp_Dir
    from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
    w = BRepBuilderAPI_MakePolygon(); [w.Add(gp_Pnt(x, y, 0)) for x, y in P]; w.Close(); W = STEPControl_Writer(); S = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w.Wire()).Face(), gp_Vec(0, 0, t)).Shape()
    for x, y, r in agujeros: S = BRepAlgoAPI_Cut(S, BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, -1), gp_Dir(0, 0, 1)), r, t + 2).Shape()).Shape()
    W.Transfer(S, STEPControl_AsIs); W.Write(str(f))


def eje(f, tramos, agujero):                                               # pieza de revolución: tramos (largo, diámetro); agujero pasante (posición, diámetro)
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir
    from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
    S = None; x = 0
    for l, d in tramos: c = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)), d / 2, l).Shape(); S = c if S is None else BRepAlgoAPI_Fuse(S, c).Shape(); x += l
    S = BRepAlgoAPI_Cut(S, BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(agujero[0], 0, -99), gp_Dir(0, 0, 1)), agujero[1] / 2, 198).Shape()).Shape(); W = STEPControl_Writer(); W.Transfer(S, STEPControl_AsIs); W.Write(str(f))
