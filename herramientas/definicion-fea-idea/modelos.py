"""Arma los modelo.js de los visores 3D.
  python modelos.py fea  <malla.npz> <post.npz> <estados.json> <simulacion/ns2-inferior>   -> fea/modelo.js
  python modelos.py idea <carpeta con las escenas *.json.xz de IDEA StatiCa>                -> idea/modelo.js
Formato: v = vertices (int16, centesimas de unidad), t = triangulos, a = aristas de la pieza, piezas = [nombre, grupo, tri0, tri1, ari0, ari1]; estados: s = tension/2 MPa (uint8), d = desplazamiento (int16)."""
import base64, json, lzma, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
b64 = lambda a, t: base64.b64encode(np.ascontiguousarray(a, t).tobytes()).decode()


def aristas(x, t, ang=30):
    """aristas vivas: borde libre o quiebre mayor que ang grados"""
    n = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1); f = np.tile(np.arange(len(t)), 3)
    o = np.lexsort(e.T); e, f = e[o], f[o]; par = np.r_[(e[1:] == e[:-1]).all(1), False]; seg = np.r_[False, par[:-1]]
    viva = np.zeros(len(e), bool); viva[~par & ~seg] = True; i = np.where(par)[0]; viva[i[np.abs((n[f[i]] * n[f[i + 1]]).sum(1)) < np.cos(np.radians(ang))]] = True
    return e[viva]


def armar(salida, modelos):
    J = []
    for m in modelos:
        V, T, A, P, k = [], [], [], [], [0, 0, 0]
        for nom, g, x, t in m['piezas']:
            a = aristas(x, t); P.append([nom, g, k[1], k[1] + len(t), k[2], k[2] + len(a)]); V.append(x); T.append(t + k[0]); A.append(a + k[0]); k = [k[0] + len(x), k[1] + len(t), k[2] + len(a)]
        V = np.concatenate(V); c = (V.min(0) + V.max(0)) / 2; esc = 32000 / np.abs(V - c).max()
        j = dict(t=m['t'], u=1 / esc, v=b64((V - c) * esc, '<i2'), tri=b64(np.concatenate(T), '<u4'), ari=b64(np.concatenate(A), '<u4'), piezas=P, grupos=m['grupos'], estados=[])
        for nom, s, d in m.get('estados', []):
            ed = 32000 / np.abs(d).max(); j['estados'].append(dict(t=nom, s=b64(np.clip(np.round(s / 2), 0, 255), 'u1'), d=b64(d * ed, '<i2'), ud=1 / ed))
        J.append(j); print(m['t'], len(V), 'vertices', k[1], 'triangulos', len(P), 'piezas')
    f = AQUI / salida; f.write_text('window.MODELOS=' + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + ';'); print(f, f.stat().st_size // 1024, 'KB')


def fea(malla, post, estados, ns2):
    sys.argv = ['x', malla.replace('/malla.npz', '').replace('n2_a', 'n2_{}'), str(Path(post).parent), estados, '/tmp']; sys.path.insert(0, ns2)
    import post_imagenes as P
    t = Path(post).stem[-1]; x, con, pz, nom = P.malla(t); piezas, S, U = [], {'diagonal': [], 'cruz': []}, {'diagonal': [], 'cruz': []}
    N = dict(RIEL='Larguero 120×120', COL='Columna', TRANS='Transversal', PRATT_P='Diagonal, lado +', PRATT_M='Diagonal, lado −', CRUZV='Barra de la cruz vertical', CRUZH_P='Barra de la cruz horizontal, lado +', CRUZH_M='Barra de la cruz horizontal, lado −',
             G8P='Chapa de la diagonal, lado +', G8M='Chapa de la diagonal, lado −', G5P='Chapa de la cruz horizontal, lado +', G5M='Chapa de la cruz horizontal, lado −', G4='Chapa de la cruz vertical')
    for i, n in enumerate(nom):
        ids, c = np.unique(con[pz == i], return_inverse=True); c = c.reshape(-1, 10)[:, :4]
        f = np.concatenate([c[:, q] for q in ((1, 2, 3), (0, 3, 2), (0, 1, 3), (0, 2, 1))]); _, k, m = np.unique(np.sort(f, axis=1), axis=0, return_index=True, return_counts=True); f = f[k[m == 1]]
        us, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); X = P.W(x[ids][us])
        piezas.append((N.get(n) or 'Cordón de ' + n[2:].replace('_', ' '), 2 if n[0] == 'w' else 1 if n[0] == 'G' else 0, X, f))
        for e in S: _, _, u, _, vm = P.campo(t, e)[n]; S[e].append(vm[us]); U[e].append(P.W(u[us]))
    armar('fea/modelo.js', [dict(t='Nudo inferior NS-2', piezas=piezas, grupos=['Barras', 'Chapas', 'Cordones'],
          estados=[(a, np.concatenate(S[e]), np.concatenate(U[e])) for a, e in (('Carro izquierda-centro: trabajan las diagonales', 'diagonal'), ('Carro centrado: trabaja la cruz horizontal', 'cruz'))])])


def idea(carpeta):
    M = []; G = {'member': 0, 'plate': 1, 'weld': 2, 'boltGrid': 3}; R = ['Barra', 'Chapa', 'Cordón', 'Bulones']
    for f, t in (('Puente__Nudo 1 - V23', 'Nudo inferior NS-2 en IDEA'), ('Puente__UP S (union central superior) - V23', 'Unión central superior')):
        e = json.loads(lzma.open(f'{carpeta}/{f}.json.xz').read())['e']; x = np.reshape(e['vertices'], (-1, 3)) * 1000; pz = []
        for q in e['groups']:
            if not q.get('faces'): continue
            g = G[q['selected']['type']['kind']]; c = np.reshape(q['faces'], (-1, 3)); w, c = np.unique(np.round(x[c].reshape(-1, 3), 3), axis=0, return_inverse=True); c = c.reshape(-1, 3)
            c = c[(c[:, 0] != c[:, 1]) & (c[:, 1] != c[:, 2]) & (c[:, 0] != c[:, 2])]; s = next((v['value'] for v in q.get('text') or []), ''); pz.append((f'{R[g]} {s}'.strip(), g, w, c))
        M.append(dict(t=t, piezas=pz, grupos=['Barras', 'Chapas', 'Cordones', 'Bulones'] if any(p[1] == 3 for p in pz) else ['Barras', 'Chapas', 'Cordones']))
    armar('idea/modelo.js', M)


{'fea': fea, 'idea': idea}[sys.argv[1]](*sys.argv[2:])
