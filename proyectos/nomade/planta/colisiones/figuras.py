"""Figuras de los problemas con las mallas reales. Cada una: vista general con círculo y detalle acotado."""
import sys, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from recorridos import *
OUT = 'C:/ingenieria-puente/proyectos/nomade/planta/colisiones/'
CARPA = np.load(PA + 'carpa-planta.npy'); EJ = {'planta': (0, 2, 1), 'frente': (2, 1, 0), 'costado': (0, 1, 2)}          # u, v, profundidad
COL = {'10.01': '#6b6b6b', '10.03': '#1f4e9c', '10.04': '#b03030', '10.05': '#8c1c1c', '10.07.01': '#6a2c91', '10.07.02': '#d9822b', '10.07.03': '#b35309', '10.08': '#0f766e', '10.09': '#166534', '10.10': '#4b5563', '10.02': '#7c4a1e'}
MEM = {}


def m_(i):
    if i not in MEM: MEM[i] = malla(i)
    return MEM[i]


def dibujar(ax, T, vista, color, caja=None, alfa=1.0, dx=(0, 0, 0)):
    """Triángulos proyectados, sombreados por orientación; caja=(lo, hi) recorta."""
    T = T + np.array(dx, float)
    if caja is not None: T = recorte(T, *map(np.array, caja))
    if not len(T): return
    u, v, w = EJ[vista]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s = abs(n[:, w]) / np.linalg.norm(n, axis=1).clip(1e-9); o = np.argsort(T[..., w].mean(1) * (1 if vista != 'planta' else 1))
    c = np.array(matplotlib.colors.to_rgb(color)); F = c * (0.55 + 0.45 * s[o])[:, None] + (1 - (0.55 + 0.45 * s[o]))[:, None] * 0.12
    ax.add_collection(PolyCollection(T[o][:, :, [u, v]], facecolors=np.c_[F.clip(0, 1), np.full(len(o), alfa)], edgecolors='none', antialiaseds=False))


def piezas(filtro): return [i for i in range(len(P)) if filtro(i)]


def ejes(ax, vista, u, v, titulo):
    ax.set_xlim(*u); ax.set_ylim(*(v[::-1] if vista == 'planta' else v)); ax.set_aspect('equal'); ax.set_title(titulo, fontsize=11, loc='left'); ax.set_xticks([]); ax.set_yticks([])


def cota(ax, a, b, t, desp=(0, 0), color='#c00000'):
    ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', color=color, lw=1.6, shrinkA=0, shrinkB=0)); ax.text((a[0] + b[0]) / 2 + desp[0], (a[1] + b[1]) / 2 + desp[1], t, color=color, fontsize=11, weight='bold', ha='center', va='center', bbox=dict(fc='white', ec=color, lw=.8, pad=2.5))


def general(ax, vista, centro, radio, u, v, titulo, prof=None):
    """Todos los sistemas por su silueta de cajas, con el círculo del problema."""
    a, b, w = EJ[vista]
    for i, p in enumerate(P):
        if any(n in p['s'] for n in ('Carpa', 'Plano', 'Acopio')) or 'Arco' in p['s']: continue
        k = {'ct movil': COL['10.07.02'], 'carro': COL['10.04']}.get(G[i]) or next((c for n, c in COL.items() if p['s'].startswith(n)), '#999999')
        ax.add_patch(plt.Rectangle((LO[i, a], LO[i, b]), HI[i, a] - LO[i, a], HI[i, b] - LO[i, b], fc=k, ec='none', alpha=.5))
    for n in (1, 2): dibujar(ax, np.load(PA + f'arco{n}-tri.npy').astype(float), vista, COL['10.01'])
    C = CARPA if prof is None else CARPA[(CARPA[..., w].max(1) > prof[0]) & (CARPA[..., w].min(1) < prof[1])]
    ax.add_collection(PolyCollection(C[:, :, [a, b]], facecolors=(.45, .62, .85, .05), edgecolors='none')); ejes(ax, vista, u, v, titulo); ax.add_patch(plt.Circle(centro, radio, fill=False, ec='#c00000', lw=2.5))


def par(n, titulo):
    f, A = plt.subplots(1, 2, figsize=(17, 8)); f.suptitle(titulo, fontsize=14, weight='bold', x=.01, ha='left'); return f, A


def guardar(f, n): f.tight_layout(); f.savefig(OUT + n + '.png', dpi=110); plt.close(f); print(n, flush=True)
