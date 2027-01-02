"""Ejes de los tubos 80×80 y 50×50 del STEP del carro contra las barras de RISA del carro solo. Uso: python3 ejes_cad_risa.py <malla.json> <modelo.r3d>
Malla: cad20/mesh.py (vértices por prototipo y matriz por instancia). Marco: RISA (X, Y, Z) = STEP (z, x, y + 2300)."""
import sys, json, base64, re, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import v20_desde_v19 as v
from en7_contorno import hull
D = json.load(open(sys.argv[1])); t = v.leer(sys.argv[2])
N = [np.array(n[1:4]) for n in v.nudos(t)]
B = [(b['lab'], N[b['a'] - 1], N[b['b'] - 1]) for b in v.barras(t) if np.linalg.norm(N[b['a'] - 1] - N[b['b'] - 1]) > 1]
def eje(i):
    p = D['protos'][i['n']]; q = np.frombuffer(base64.b64decode(p['v']), '<f4').reshape(-1, 3).astype(float)
    M = np.array(i['m'], float).reshape(3, 4); f = np.frombuffer(base64.b64decode(p['f']), '<u4').reshape(-1, 3)
    q = q @ M[:, :3].T + M[:, 3]; q = q[:, [2, 0, 1]] + [0, 0, 2300]
    a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; n = np.cross(b - a, c - a); L = np.linalg.norm(n, axis=1); n = n[L > 1e-6] / L[L > 1e-6, None]
    w, V = np.linalg.eigh((n * L[L > 1e-6, None]).T @ n); u = V[:, 0]                       # las caras del tubo son paralelas al eje: dirección con menos normal
    s = q @ u; e = np.cross(u, [1, 0, 0] if abs(u[0]) < .9 else [0, 1, 0]); e /= np.linalg.norm(e); g = np.cross(u, e)
    # centro de la sección: baricentro de las aristas exteriores proyectadas (envolvente de la sección)
    P = np.c_[q @ e, q @ g]; h = hull(P.round(3)); x, y = h[:, 0], h[:, 1]; x1, y1 = np.roll(x, -1), np.roll(y, -1); k = x * y1 - x1 * y; A = k.sum() / 2
    C = np.array([((x + x1) * k).sum(), ((y + y1) * k).sum()]) / 6 / A; o = C[0] * e + C[1] * g
    return o + s.min() * u, o + s.max() * u, u
if __name__ == '__main__':
    peor = []; T = [i for i in D['inst'] if re.search(r'(80x80|50x50)x[\d.]+_T', i['n'])]; print(len(T), 'tubos', len(B), 'barras')
    for i in T:
        a, b, u = eje(i); m = (a + b) / 2; r = []
        for l, p, q in B:
            w = (q - p) / np.linalg.norm(q - p)
            if abs(w @ u) < .99: continue
            s = (m - p) @ w
            if -30 <= s <= np.linalg.norm(q - p) + 30: r.append((max(np.linalg.norm((c - p) - ((c - p) @ w) * w) for c in (a, b)), np.degrees(np.arccos(min(1, abs(w @ u)))), l))
        r.sort(); peor.append((round(float(r[0][0]), 1), round(float(r[0][1]), 2), r[0][2], re.sub('.* - ', '', i['n'])[:22], m.round().tolist()) if r else (999, 0, 'sin barra', i['n'][-22:], m.round().tolist()))
    peor.sort(key=lambda x: -x[0]); print(*peor[:26], sep='\n'); print('a menos de 1 mm:', sum(p[0] < 1 for p in peor), 'de', len(peor))
