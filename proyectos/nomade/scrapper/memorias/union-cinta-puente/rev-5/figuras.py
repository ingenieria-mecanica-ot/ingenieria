"""Figuras de la memoria Rev. 5 (matplotlib, estilo de la memoria de riesgos NEXA: título, grilla mayor y menor, referencias
punteadas con rótulo gris, leyenda con marco). Uso: python figuras.py -> fig/*.pdf
Control del relevamiento de la t.21: puntos leídos por columnas de píxeles de la página escaneada de la ISO 5049-1 (p. 36 del
PDF de la biblioteca), con la grilla calibrada (σ = 0 y 200 MPa; κ = −1, 0, +1). La imagen no se guarda en el repo (derechos);
solo los puntos: relevamiento_t21_control.json (lo genera _relevar_t21.py)."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
OUT = H / 'fig'; OUT.mkdir(exist_ok=True)
CV = json.loads((H.parent / 'rev-4' / 'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
D = json.loads((H / 'checks_v5.json').read_text(encoding='utf-8'))
K = {c['id']: c for c in D['checks']}
FAT = D['FAT']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.titlesize': 10.5, 'axes.labelsize': 9,
                     'legend.fontsize': 8, 'axes.grid': True, 'grid.color': '#c8c8c8', 'grid.linewidth': 0.6,
                     'figure.dpi': 150, 'savefig.bbox': 'tight'})
AZ, NA, VE, RO, GR = '#2a5fa8', '#e0a000', '#2a9d7a', '#c0392b', '#7a7a7a'
dec = lambda v, n=1: f'{v:.{n}f}'.replace('.', ',')

def grilla(ax):
    ax.minorticks_on(); ax.grid(which='minor', color='#e6e6e6', linewidth=0.4); ax.grid(which='major', color='#c8c8c8', linewidth=0.6)

# ---------------------------------------------------------------- 1. t.21 con los puntos verificados
def fig_t21():
    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    k = np.array(CV['kappa'])
    ax.plot(k, CV['C_t_K3'], color=AZ, lw=1.8, label='K3 · tracción (t.21, clase C, Fe 360)')
    ax.plot(k, CV['C_t_K4'], color=RO, lw=1.8, label='K4 · tracción')
    ax.plot(k, CV['C_c_K3'], color=AZ, lw=1.4, ls='--', label='K3 · compresión')
    ax.plot(k, CV['C_c_K4'], color=RO, lw=1.4, ls='--', label='K4 · compresión')
    ax.axhline(160, color=GR, ls=':', lw=0.9); ax.text(-0.98, 163, 'tope Fe 360 = 160', color=GR, fontsize=7.5)
    ax.axvline(0, color=GR, ls=':', lw=0.9)
    pts = [('F6bC', 'o', NA, 'F6 chapa vertical, desl. opción A'), ('F5bC', 's', VE, 'F5 filete chapa–asiento, desl. A'),
           ('F10bC', '^', AZ, 'F10 asiento, desl.'), ('F6A', 'D', '#8e44ad', 'F6 chapa vertical, fijo')]
    for i, mk, col, lab in pts:
        f = FAT[i]; det = 'K3' if i.startswith('F10') else 'K4'
        sd = float(np.interp(f['k'], k, CV[f'C_t_{det}']))
        ax.plot(f['k'], abs(f['hi']), mk, mfc='none', mec=col, mew=1.5, ms=7, label=f'{lab}: σ = {dec(abs(f["hi"]))}, σD = {dec(sd)}')
        ax.plot([f['k'], f['k']], [abs(f['hi']), sd], color=col, lw=0.8, ls=':')
    gj = H / 'grapa.json'
    if gj.exists():                               # opción B adoptada (D-85): chapa vertical del deslizante, solo empuje (κ = 0)
        g8 = [c for c in json.loads(gj.read_text(encoding='utf-8'))['checks'] if c['id'] == 'G8'][0]
        sm = g8['U']*float(np.interp(0.0, k, CV['C_t_K4']))
        ax.plot(0.0, sm, '*', mfc='none', mec='#1b7a3e', mew=1.4, ms=10, label=f'G8 chapa vertical, desl. opción B: σ = {dec(sm)}, σD = {dec(sm/g8["U"])}')
    ax.set_xlim(-1, 1); ax.set_ylim(0, 175)
    ax.set_xlabel('κ = σmín / σmáx'); ax.set_ylabel('σD admisible y σmáx de servicio (MPa)')
    ax.set_title('ISO 5049-1 t.21 (clase C): σD y los puntos verificados'); grilla(ax)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.13), frameon=True, ncol=2, fontsize=7)
    fig.savefig(OUT / 'fig_t21.pdf'); plt.close(fig)

# ---------------------------------------------------------------- 2. control del relevamiento
def fig_relev():
    R = json.loads((H / 'relevamiento_t21_control.json').read_text(encoding='utf-8'))
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    k = np.array(CV['kappa'])
    for det, col in (('K3', AZ), ('K4', RO)):
        ax.plot(k, CV[f'C_t_{det}'], color=col, lw=1.6, label=f'{det}: curva usada en calc.py')
        kk, ss = np.array(R[det]['kappa']), np.array(R[det]['sigma'])
        ax.plot(kk, ss, 'o', mfc='none', mec=col, ms=5, label=f'{det}: leído del escaneo (dif. máx. {dec(R[det]["dif_max"])} MPa)')
    ax.set_xlim(-1, 1); ax.set_ylim(0, 170); ax.set_xlabel('κ'); ax.set_ylabel('σD (MPa)')
    ax.set_title('Control del relevamiento de la t.21 (tracción, clase C, Fe 360)'); grilla(ax)
    ax.legend(loc='upper left')
    fig.savefig(OUT / 'fig_relev.pdf'); plt.close(fig)

# ---------------------------------------------------------------- 3. sensibilidad de F6 del deslizante
def fig_sens():
    f = FAT['F6bC']; hi, lo = f['hi'], f['lo']
    T0 = 12.7                                     # FAT['F6bC'] sale de calc.py con la chapa adoptada (½″, D-75): se escala desde ahí
    def U(L=200, t=6.35, hb=50.0):
        esc = (200/L)*(T0/t)**2
        h_, l_ = hi*esc*hb/50, lo*esc            # el lado que gobierna es el del bulón (σ_hi con brazo h_b)
        a, b = (h_, l_) if abs(h_) >= abs(l_) else (l_, h_)
        kk = b/a
        return abs(a)/float(np.interp(kk, CV['kappa'], CV['C_t_K4']))
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    Ls = np.linspace(120, 260, 71)
    ax.plot(Ls, [U(L) for L in Ls], color=RO, lw=1.8, label='6,35, bulón a 50 (STEP 10/12)')
    ax.plot(Ls, [U(L, hb=45) for L in Ls], color=NA, lw=1.8, ls='--', label='6,35, bulón a 45')
    ax.plot(Ls, [U(L, t=12.7) for L in Ls], color=AZ, lw=1.8, ls='-.', label='½″, bulón a 50')
    ax.axhline(1, color=GR, ls=':', lw=1); ax.text(122, 1.03, 'uso = 1', color=GR, fontsize=7.5)
    ax.axvline(200, color=GR, ls=':', lw=0.9); ax.text(202, 0.5, 'STEP 10/12', color=GR, fontsize=7.5)
    ax.plot(200, U(200), 'o', mfc='none', mec=RO, ms=7); ax.plot(200, U(200, t=12.7), 'o', mfc='none', mec=AZ, ms=7)
    ax.set_xlabel('Largo de la chapa vertical L (mm)'); ax.set_ylabel('Uso a fatiga F6 (ISO)')
    ax.set_ylim(0, 2.6); ax.set_title('Chapa vertical del deslizante, opción A: sensibilidad de la fatiga'); grilla(ax)
    ax.legend(loc='upper right')
    fig.savefig(OUT / 'fig_sens.pdf'); plt.close(fig)

# ---------------------------------------------------------------- 4. DCE de la chapa vertical (empuje y retroceso)
def fig_dce():
    g = D['geo']; ec, hb, tc, Hc = g['e_c'], g['h_b'], g['TC'], g['Hch']
    F = 1.0
    y = np.linspace(0, Hc, 400)
    w = F/(Hc - tc)
    Vp = np.where(y <= tc, F, w*(Hc - y)); Mp = np.where(y <= tc, F*(ec - y), w*(Hc - y)**2/2)
    Vr = np.where(y <= hb, F, 0.0); Mr = np.where(y <= hb, F*(hb - y), 0.0)
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.4), sharey=True)
    axs[0].plot(Vp, y, color=AZ, lw=1.8, label='empuje (contacto repartido)'); axs[0].plot(Vr, y, color=RO, lw=1.6, ls='--', label='retroceso (bulón)')
    axs[1].plot(Mp, y, color=AZ, lw=1.8); axs[1].plot(Mr, y, color=RO, lw=1.6, ls='--')
    for a, t_ in ((axs[0], '$V(y)/F_t$'), (axs[1], '$M(y)/F_t$  (mm)')):
        a.set_xlabel(t_); grilla(a); a.axhline(tc, color=GR, ls=':', lw=0.8); a.axhline(hb, color=GR, ls=':', lw=0.8)
    axs[0].text(0.02, tc + 1.5, 'cara del calce', color=GR, fontsize=7); axs[0].text(0.02, hb + 1.5, 'eje del bulón', color=GR, fontsize=7)
    axs[1].annotate(f'$M(0) = {dec(ec)}\\,F_t$', (ec, 0), (ec*0.35, 18), arrowprops=dict(arrowstyle='->', color=AZ), color=AZ, fontsize=8)
    axs[1].annotate(f'$M(0) = {dec(hb, 0)}\\,F_t$', (hb, 0), (hb*0.55, 34), arrowprops=dict(arrowstyle='->', color=RO), color=RO, fontsize=8)
    axs[0].set_ylabel('altura sobre el asiento y (mm)'); axs[0].legend(loc='upper right', fontsize=7.5)
    fig.suptitle('DCE de la chapa vertical por unidad de $F_t$', fontsize=10.5)
    fig.savefig(OUT / 'fig_dce.pdf'); plt.close(fig)

# ---------------------------------------------------------------- 5. usos ISO y n de Shigley
def fig_usos(ids):
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    us = [K[i]['U'] for i in ids]
    cols = [RO if u > 1 else (NA if u > 0.9 else AZ) for u in us]
    ax.barh(range(len(ids)), us, color=cols, alpha=0.85)
    ax.set_yticks(range(len(ids)), [i for i in ids]); ax.invert_yaxis()
    ax.axvline(1, color=GR, ls=':', lw=1); ax.set_xlabel('Uso ISO 5049-1 (esfuerzo ×ν / resistencia, o σ/σD en fatiga)')
    ax.set_title('Las verificaciones más cargadas (peor de V19_V2 y V19_Roz)'); grilla(ax)
    fig.savefig(OUT / 'fig_usos.pdf'); plt.close(fig)

if __name__ == '__main__':
    fig_t21(); fig_relev(); fig_sens(); fig_dce()
    import sys
    fig_usos(sys.argv[1].split(',') if len(sys.argv) > 1 else sorted(K, key=lambda i: -K[i]['U'])[:14])
    import subprocess
    for n in ('fig_t21', 'fig_relev', 'fig_sens', 'fig_dce', 'fig_usos'):   # SVG para el artefacto, igual que fig_dce
        subprocess.run(['pdftocairo', '-svg', OUT / f'{n}.pdf', OUT / f'{n}.svg'], check=True)
    print('OK', sorted(p.name for p in OUT.iterdir()))
