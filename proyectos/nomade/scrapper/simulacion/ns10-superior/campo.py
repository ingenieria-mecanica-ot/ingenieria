"""Tension de Von Mises del nudo completo para un estado de RISA (estado.json, de combinar.py): promedio nodal dentro de cada pieza.
Guarda la piel de la malla para dibujar (imagen.py) y lista, por pieza, el maximo a mas de un espesor (7 mm) de todo cordon.
Uso: python campo.py <carpeta de la corrida> <carpeta de la malla> <estado.json> <salida.npz>"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
import reducir as R

SEC = json.load(open(sys.argv[2] + '/secciones.json')); x, con, pz, nom, u, k = R.cargar(sys.argv[1], sys.argv[2]); q = np.array(json.load(open(sys.argv[3]))['q']); U = np.einsum('i,ijk->jk', q, u)[k]; X = x[con]; UE = U[con]
s = sum(s * w[:, None, None] for _, w, s in R.tension(X, UE)); v = sum(w for _, w, _ in R.tension(X, UE)); SE = s / v[:, None, None]
cor = np.unique(con[np.isin(pz, [i for i, n in enumerate(nom) if n.startswith('w_')])]); arbol = cKDTree(x[cor])
C4 = con[:, :4]; tri, val, ip = [], [], []; desp = 0; XX, UU = [], []
for i, n in enumerate(nom):
    e = pz == i; nn, inv = np.unique(C4[e], return_inverse=True); inv = inv.reshape(-1, 4); S = np.zeros((len(nn), 3, 3)); W = np.zeros(len(nn))
    for j in range(4): np.add.at(S, inv[:, j], SE[e] * v[e][:, None, None]); np.add.at(W, inv[:, j], v[e])
    S /= W[:, None, None]; d = S - np.trace(S, axis1=1, axis2=2)[:, None, None] * np.eye(3) / 3; vm = np.sqrt(1.5 * (d ** 2).sum((1, 2)))
    f = np.sort(np.concatenate([inv[:, c] for c in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))]), 1); f, c = np.unique(f, axis=0, return_counts=True); f = f[c == 1]
    if not n.startswith('w_'):
        l = arbol.query(x[nn])[0] > 7
        if n == 'RIEL': l &= (x[nn][:, 2] > -330) & (x[nn][:, 2] < min(330, SEC['RIEL_C']['centro'][2] - 34))                        # fuera de los extremos cargados y fijo
        if n[:5] in ('COL', 'TRANS', 'PRATT', 'CRUZV', 'CRUZH'): l &= np.linalg.norm(x[nn], axis=1) < 340
        a = int(np.argmax(np.where(l, vm, 0))); print(f'{n:6s} max {vm[a]:6.1f} MPa en {np.round(x[nn][a], 0).tolist()}   percentil 99: {np.percentile(vm[l], 99):.1f}')
    tri.append(f + desp); val.append(vm); ip.append(np.full(len(f), i)); XX.append(x[nn]); UU.append(U[nn]); desp += len(nn)
np.savez_compressed(sys.argv[4], x=np.concatenate(XX).astype('f4'), u=np.concatenate(UU).astype('f4'), t=np.concatenate(tri).astype('i4'), vm=np.concatenate(val).astype('f4'), p=np.concatenate(ip).astype('i2'), nom=nom)
