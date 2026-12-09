"""Cargas RISA V19 en las uniones del puente (14 corridas): unión central (eslabones que cruzan x = 0) y bridas a la testera
(fuerza que el puente pasa a la testera en cada nudo: suma de fuerzas de extremo de las barras, en ejes globales).
Convención de ejes locales verificada por equilibrio de nudos (risa/iface.py). Global: x a lo largo del puente, y vertical, z transversal."""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/risa')
from v19lib import *
from iface import axes
E = {p: RAW[p]['E'] for p in POS}
def env(m, e, lcs):
    """envolvente de las fuerzas de extremo (N,Vy,Vz,T,My,Mz) de la barra m en el extremo e."""
    A = np.array([[E[p][(lc, m, e)] for lc in lcs] for p in POS])     # [pos, lc, 6]
    return A
D = list(range(8, 69)); VU = list(range(69, 94))
out = {}
# ---- unión central: eslabones del cordón (M637, M639) y del riel (M641, M643) que cruzan x = 0 (extremo J, nudo central)
for nombre, ms in (('cordon', ('M637', 'M639')), ('riel', ('M641', 'M643'))):
    r = {}
    for lcs, tag in ((D, 'D'), (VU, 'VU')):
        A = np.concatenate([env(m, 'J', lcs) for m in ms], axis=1)
        N = A[..., 0]
        r[tag] = dict(Ncomp=float(N.max()), Ntrac=float(-N.min()), V=float(np.hypot(A[..., 1], A[..., 2]).max()), T=float(np.abs(A[..., 3]).max()),
                      M=float(np.hypot(A[..., 4], A[..., 5]).max()))
        i = np.unravel_index(N.argmin(), N.shape); r[tag]['pos_trac'] = POS[i[0]]; r[tag]['lc_trac'] = (lcs * len(ms))[i[1]] if False else None
    out[nombre] = r
# ---- bridas a la testera: nudos del puente sobre la testera
tn = {'N17': 'x+ z+750', 'N383': 'x+ z−750', 'N19': 'x− z+750', 'N373': 'x− z−750', 'N4': 'x+ refuerzo', 'N3': 'x− refuerzo'}
for n in tn:
    bars = [(m, e) for m in PUENTE for e, nn in zip('IJ', (MEM[m]['I'], MEM[m]['J'])) if nn == n]
    F = np.zeros((len(POS), 89, 3))
    for m, e in bars:
        x, y, z = axes(m); sg = 1 if e == 'I' else -1
        A = np.array([[E[p][(lc, m, e)] for lc in range(8, 97)] for p in POS])
        F += sg * (A[..., 0:1] * x + A[..., 1:2] * y + A[..., 2:3] * z)
    F = -F      # fuerza que el puente ejerce sobre la testera en ese nudo
    Fd = F[:, :61]; Fv = F[:, 61:86]
    out.setdefault('bridas', {})[n] = dict(ubic=tn[n], barras=[m for m, _ in bars],
        Fx=float(np.abs(Fd[..., 0]).max()), Fy_baja=float(-Fd[..., 1].min()), Fy_sube=float(max(Fd[..., 1].max(), Fv[..., 1].max())), Fz=float(np.abs(Fd[..., 2]).max()),
        R=float(np.linalg.norm(Fd, axis=-1).max()))
json.dump(out, open('uniones_datos.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
