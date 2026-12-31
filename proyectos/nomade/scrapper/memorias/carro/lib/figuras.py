"""Figuras de las memorias del carro: vista 3D del nudo (STEP NC/UC) y cartela acotada en su plano."""
import sys
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import geo
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
VERDE, GRIS = '#2f6b4f', '#8a9199'


def tri(s):
    BRepMesh_IncrementalMesh(s, 1.0, False, .6); e = TopExp_Explorer(s, TopAbs_FACE); o = []
    while e.More():
        f = TopoDS.Face_s(e.Current()); e.Next(); l = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, l)
        if t is None: continue
        T = l.Transformation(); P = np.array([[p.Z(), p.X(), p.Y() + 2300] for p in (t.Node(i).Transformed(T) for i in range(1, t.NbNodes() + 1))])
        for i in range(1, t.NbTriangles() + 1): o.append(P[[k - 1 for k in t.Triangle(i).Get()]])
    return np.array(o)


def vista(solidos, out, vistas=((20, -60), (20, 120))):
    S = [(k, t) for k, t in ((k, tri(s)) for k, s in solidos) if len(t)]
    A = np.concatenate([t for _, t in S]).reshape(-1, 3); lo, hi = A.min(0), A.max(0); r = (hi - lo).max() / 2 * .62; c = (lo + hi) / 2
    fig = plt.figure(figsize=(9, 4.4))
    for j, (el, az) in enumerate(vistas):
        ax = fig.add_subplot(1, 2, j + 1, projection='3d', computed_zorder=False); TT, CC = [], []
        for cl, T in S:
            col = np.array(matplotlib.colors.to_rgb({'tubo': GRIS, 'chapa': VERDE}.get(cl, '#c98a2b')))
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
            TT.append(T); CC.append(np.clip((.5 + .5 * abs(n @ np.array([.35, .5, .79])))[:, None] * col, 0, 1))
        ax.add_collection3d(Poly3DCollection(np.concatenate(TT), facecolors=np.concatenate(CC), linewidths=0))
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r); ax.view_init(el, az); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1, 0, 0); fig.savefig(out, dpi=220); plt.close(fig)


def cartela(g, out):
    """Contorno medido en el STEP, en el plano de la chapa: x sobre el primer apoyo."""
    P = np.array(g['P'], float); n = np.array(g['n'], float); a0 = g['apoyos'][0]; x = np.subtract(a0['q'], a0['p']); x = x / np.linalg.norm(x); y = np.cross(n, x)
    o = P[0]; f = lambda p: np.array([(np.array(p, float) - o) @ x, (np.array(p, float) - o) @ y]); Q = np.array([f(p) for p in P])
    if Q[:, 1].mean() < f(a0['p'])[1]: y = -y; Q = np.array([f(p) for p in P])
    fig, ax = plt.subplots(figsize=(3.7, 3.3)); ax.fill(Q[:, 0], Q[:, 1], fc='#dfe9e3', ec='#1d2a26', lw=1.1)
    for a in g['apoyos']:
        p, q = f(a['p']), f(a['q']); ax.plot([p[0], q[0]], [p[1], q[1]], color='#b3261e', lw=3, solid_capstyle='butt'); m = (p + q) / 2; d = m - Q.mean(0); d /= np.linalg.norm(d)
        ax.annotate(f"{a['barra']}: {a['L']:.0f}", m, m + 16 * d, ha='center', va='center', fontsize=7.5, color='#b3261e')
    B, t = g['Bt'], f(g['punta']); u = np.array([np.dot(g['dir'], x), np.dot(g['dir'], y)]); u /= np.linalg.norm(u); v = np.array([-u[1], u[0]])
    L = g['Lov'] + 45; R = np.array([t + v * B / 2, t + v * B / 2 + u * L, t - v * B / 2 + u * L, t - v * B / 2]); ax.plot(*np.vstack([R, R[:1]]).T, color='#59636b', lw=.9)
    ax.plot(*np.array([t - u * 40, t + u * (L + 15)]).T, color='#59636b', lw=.6, ls='-.')
    ax.text(*(t + u * (L + 30)), f"{g['barra']}\n{B}×{B}", ha='center', va='center', fontsize=7.5, color='#59636b')
    ax.set_aspect('equal'); ax.margins(.12); ax.axis('off'); fig.savefig(out, bbox_inches='tight', pad_inches=.03); plt.close(fig)
