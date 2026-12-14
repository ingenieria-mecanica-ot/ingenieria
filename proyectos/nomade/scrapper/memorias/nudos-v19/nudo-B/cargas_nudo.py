"""Acciones de cada barra sobre un nudo de RISA V19 (ejes globales de RISA).

Fuerza y momento que la barra ejerce sobre el nudo: +E_J en el extremo J y
-E_I en el extremo I, en los ejes locales de iface.axes (memorias/_cargas-v19).
Compresión positiva en N (convención de RISA, README de datos-risa/V19).
Datos: risa_model.pkl (nudos y barras del .r3d, inventario/risa.py) y
ends/<pos>.pkl (fuerzas de extremo, inventario/parse_ends.py).
"""
import os, pickle, glob, numpy as np
DATA = os.environ.get('NUDOS_DATA', '/tmp/claude-0/-home-user/40beab1e-647c-5e3b-8ac4-edb53314fa30/scratchpad')
nodes, mem = pickle.load(open(f'{DATA}/risa_model.pkl', 'rb'))
Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])

def axes(m):
    I, J = mem[m]['I'], mem[m]['J']
    x = np.array(nodes[J]) - np.array(nodes[I]); x /= np.linalg.norm(x)
    if abs(abs(x @ Y) - 1) < 1e-6:
        z = Z if x @ Y > 0 else -Z; y = np.cross(z, x)
    else:
        z = np.cross(x, Y); z /= np.linalg.norm(z); y = np.cross(z, x)
    return x, y, z

def runs():
    return {os.path.basename(f)[:-4]: f for f in sorted(glob.glob(f'{DATA}/ends/*.pkl'))}

def members_at(n):
    return [(m, v['set'], 'I' if v['I'] == n else 'J') for m, v in mem.items() if n in (v['I'], v['J'])]

def action(R, lc, m, e):
    """(F, M) global que la barra m hace sobre su nudo extremo e, combinación lc."""
    v = R[(lc, m, e)]; x, y, z = axes(m); s = 1 if e == 'J' else -1
    F = s * (v[0] * x + v[1] * y + v[2] * z)
    M = s * (v[3] * x + v[4] * y + v[5] * z)
    return F, M

if __name__ == '__main__':
    # control: equilibrio de fuerzas en los 16 nudos superiores tipo
    B = [n for n, p in nodes.items() if abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1
         and round(abs(p[0])) in (2113, 4163, 6213, 8263)]
    worst = 0
    for pos, f in runs().items():
        R = pickle.load(open(f, 'rb'))
        for n in B:
            for lc in (8, 30, 60):
                S = sum(action(R, lc, m, e)[0] for m, _, e in members_at(n))
                Fmax = max(np.linalg.norm(action(R, lc, m, e)[0]) for m, _, e in members_at(n))
                worst = max(worst, np.linalg.norm(S) / Fmax)
    print('nudos', len(B), 'max |sum F| / max |F barra| =', round(worst, 4))
