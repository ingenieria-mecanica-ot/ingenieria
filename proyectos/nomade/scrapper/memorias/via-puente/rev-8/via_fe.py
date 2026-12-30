"""Vía del puente, opción D1 (durmiente 1080×260×260 c/350, riel A75 de 24 m): viga de Euler–Bernoulli sobre apoyos
unilaterales (memoria de la vía Rev. 5, §modelo), reconstruida para las cargas V19.
Riel A75 (DIN 536-1, fuentes secundarias de la Rev. 5): I = 531 cm⁴, W = 88,41 cm³, 56,2 kg/m, R_e 440 MPa (S15).
Durmiente rígido apoyado en la tosca: resorte K = k·B·L (solo compresión), peso propio 2400 kg/m³ (S16)."""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

E, I, W = 210e9, 531e-8, 88.41e-6
q_r = 56.2 * 9.81                    # N/m
L, h = 24.0, 0.025
Bd, Ld, Hd, sep, x0 = 0.26, 1.08, 0.26, 0.35, 0.12
Wd = Bd * Ld * Hd * 2400 * 9.81      # N por durmiente
k0 = 44.8e6                          # N/m³ (Rev. 5: calibrado con la FEA R4, S17)
n = int(round(L / h)) + 1
xs = np.linspace(0, L, n)
xd = np.arange(x0, L, sep)
idx = np.array([int(round(x / h)) for x in xd])

def K_beam():
    ndof = 2 * n; Kb = np.zeros((ndof, ndof))
    l = h
    ke = E * I / l**3 * np.array([[12, 6*l, -12, 6*l], [6*l, 4*l*l, -6*l, 2*l*l], [-12, -6*l, 12, -6*l], [6*l, 2*l*l, -6*l, 4*l*l]])
    for e in range(n - 1):
        d = [2*e, 2*e+1, 2*e+2, 2*e+3]
        Kb[np.ix_(d, d)] += ke
    return Kb
KB = sp.csc_matrix(K_beam())

def solve(loads, k=k0, weights=True):
    """loads: lista (x [m], P [N], + hacia abajo). Devuelve w (+ abajo) en nodos y fuerza de cada durmiente sobre la tosca."""
    F = np.zeros(2 * n)
    if weights:
        F[0::2] += q_r * h; F[0] -= q_r * h / 2; F[-2] -= q_r * h / 2
        F[2 * idx] += Wd
    for x, P in loads:
        i = int(round(x / h)); F[2 * i] += P
    Ks = k * Bd * Ld
    act = np.ones(len(idx), bool)
    for _ in range(60):
        dg = np.zeros(2 * n); dg[0::2] += 1e-3        # resorte despreciable: riel libre en un tramo
        dg[2 * idx[act]] += Ks
        w = spsolve((KB + sp.diags(dg)).tocsc(), F)
        new = w[2 * idx] > 0                       # comprime la tosca (w hacia abajo)
        if (new == act).all(): break
        act = new
    R = np.where(act, Ks * w[2 * idx], 0.0)
    return w[0::2], R, w

_l = h
_ke = E * I / _l**3 * np.array([[12, 6*_l, -12, 6*_l], [6*_l, 4*_l*_l, -6*_l, 2*_l*_l], [-12, -6*_l, 12, -6*_l], [6*_l, 2*_l*_l, -6*_l, 4*_l*_l]])
def momento(wfull):
    # momento en los extremos de cada elemento: fuerzas de elemento ke·d (revisión independiente V1: las diferencias finitas subestiman el pico)
    D = np.stack([wfull[0:-2:2], wfull[1:-2:2], wfull[2::2], wfull[3::2]], 1)
    f = D @ _ke.T
    return np.maximum(np.abs(f[:, 1]), np.abs(f[:, 3]))

def set_durmiente(L_, B_, H_, s_):
    global Ld, Bd, Hd, sep, Wd, xd, idx
    Ld, Bd, Hd, sep = L_, B_, H_, s_
    Wd = Bd * Ld * Hd * 2400 * 9.81
    xd = np.arange(x0, L, sep); idx = np.array([int(round(x / h)) for x in xd])

def barrido(Pa, Pb, ks=(0.5, 1, 2), e_min=1.0, paso=0.05, sepw=2.594):
    """Par de ruedas de una testera (entre ejes 2.594 m, STEP, D-TR67). Devuelve máxima fuerza en un durmiente y máximo momento del riel."""
    Rmax = Mmax = 0
    for kf in ks:
        for xa in np.arange(e_min, L - e_min - sepw + 1e-9, paso):
            for (P1, P2) in ((Pa, Pb), (Pb, Pa)):
                w, R, wf = solve([(xa, P1), (xa + sepw, P2)], k=k0 * kf)
                Rmax = max(Rmax, R.max()); Mmax = max(Mmax, momento(wf).max())
    return Rmax, Mmax

def levantamiento(U, ks=(0.5, 1, 2), e_min=1.0, paso=0.25):
    lev = 0
    for kf in ks:
        w0, _, _ = solve([], k=k0 * kf)
        for xa in np.arange(e_min, L - e_min + 1e-9, paso):
            w, _, _ = solve([(xa, -U)], k=k0 * kf)
            lev = max(lev, (w0 - w).max())
    return lev
