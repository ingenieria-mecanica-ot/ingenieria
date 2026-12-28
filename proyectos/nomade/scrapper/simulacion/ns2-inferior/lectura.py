"""Reduce los desplazamientos unitarios de NS-2 a lo que pide LECTURA.md, por carga unitaria: fuerza y momento de cada cordon sobre cada pieza,
reaccion del extremo fijo y tension en los puntos de los cortes A y B de las chapas (sin promediar entre elementos).
Uso: python lectura.py <carpeta con malla.med y u.rmed> <carpeta con malla.npz y secciones.json> <salida.npz>"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
for p in (Path(__file__).parent, Path(__file__).resolve().parents[1] / 'ns10-superior'): sys.path.insert(0, str(p))
from reducir import cargar, nodales, dN, D

T = 6.35; CAT = {'PRATT': 6.35, 'CRUZH': 4.75, 'CRUZV': 4.75, 'riel': 6.35, 'trans': 6.35, 'col': 4.75}   # espesor de chapa; cateto por cordon, igual que en mesh.py (D-146)
cateto = lambda w: next(v for k, v in CAT.items() if k in w.split('_', 1)[1] and (k.isupper() or w.split('_')[2] == k))
# chapa: (ejes del plano, signos, direccion de la barra, medio ancho de barra, cordones de barra, cordones de borde, caras de los tubos que reciben)
CH = {}
for q, s in (('P', 1), ('M', -1)):
    CH['G8' + q] = ((2, 1), (s, 1), (.725, .689), 40, f'w_PRATT_{q}', (f'w_G8{q}_riel_a', f'w_G8{q}_col_a'), (60, 25))
    CH['G5' + q] = ((2, 0), (s, -1), (.807, .59), 25, f'w_CRUZH_{q}', (f'w_G5{q}_riel_a', f'w_G5{q}_trans_a'), (60, 40))
CH['G4'] = ((0, 1), (-1, 1), (.61, .793), 25, 'w_CRUZV', ('w_G4_trans_a', 'w_G4_col_a'), (40, 25))


def cortes(x, con, pz, nom):
    """Cortes: {(chapa, corte): (s a lo largo, puntos 3D (n,3 en espesor), normal 3D, tangente 3D, espesor 3D)}."""
    c = lambda n, ij, sg: np.vstack([x[np.unique(con[pz == nom.index(k)])] for k in ([n] if isinstance(n, str) else n)])[:, list(ij)] * sg; R = {}      # n: un cordon o la lista de sus tramos
    for g, (ij, sg, u, mb, barra, bor, (eb, ec)) in CH.items():
        u = np.array(u) / np.hypot(*u); SA, SV, SC = (1.5 * cateto(k if isinstance(k, str) else k[0]) for k in (barra, *bor)); v = np.array([-u[1], u[0]]); e3 = np.setdiff1d(range(3), ij)[0]
        a3 = lambda q: np.stack([(q[..., 0] * sg[0]) if k == ij[0] else (q[..., 1] * sg[1]) if k == ij[1] else np.zeros(q.shape[:-1]) for k in range(3)], -1)
        w = [c(f'{barra}_{k}_a', ij, sg) for k in 'pm']; s = np.vstack(w) @ u; s0, L = s.min(), np.ptp(s); esp = np.eye(3)[e3]
        cr, cc = c(bor[0], ij, sg), c(bor[1], ij, sg); med = lambda a, b, n: a + (np.arange(n) + .5) * (b - a) / n
        # A: ancho de Whitmore recortado por los tubos que reciben
        b = np.linspace(-mb - L * np.tan(np.pi / 6), mb + L * np.tan(np.pi / 6), 4001); p = (s0 - SA) * u + b[:, None] * v; b = b[(p[:, 1] > eb + 1) & (p[:, 0] > ec + 1)]; b = med(b[0], b[-1], 60)
        lin = {'A': (b, (s0 - SA) * u + b[:, None] * v, u, v)}
        t = med(cr[:, 0].min(), cr[:, 0].max(), 50); lin['Bviga'] = (t, np.c_[t, np.full(50, cr[:, 1].max() + SV)], np.array([0, 1.]), np.array([1., 0]))
        t = med(cc[:, 1].min(), cc[:, 1].max(), 50); lin['Bcol'] = (t, np.c_[np.full(50, cc[:, 0].max() + SC), t], np.array([1., 0]), np.array([0, 1.]))
        for k, (t, q, n, tg) in lin.items():
            if k != 'A':                                                # fuera los puntos bajo un cordon de la barra (mas 1,5 catetos)
                lib = ~np.any([(np.abs((q @ u) - (r @ u).mean()) < np.ptp(r @ u) / 2 + 1) & (np.abs((q @ v) - (r @ v).mean()) < np.ptp(r @ v) / 2 + 1) for r in w], 0); t, q = t[lib], q[lib]
            z = np.array([-1, 0, 1]) * .6 ** .5 * T / 2; R[g, k] = (t, a3(q)[:, None] + z[None, :, None] * esp, a3(n), a3(tg), esp)
    return R


def ubicar(P, X):
    """Tetraedro que contiene cada punto y coordenadas locales (aristas rectas)."""
    V = X[:, :4]; _, I = cKDTree(V.mean(1)).query(P, k=60); inv = np.linalg.inv(np.stack([V[I][..., j, :] - V[I][..., 0, :] for j in (1, 2, 3)], -1))
    l = np.einsum('pkij,pkj->pki', inv, P[:, None] - V[I][..., 0, :]); m = np.minimum(l.min(-1), 1 - l.sum(-1)); j = m.argmax(1); r = np.arange(len(P))
    assert m[r, j].min() > -.02, m[r, j].min(); return I[r, j], l[r, j]


def main():
    x, con, pz, nom, u, k = cargar(sys.argv[1], sys.argv[2]); nom = [str(n) for n in nom]; SEC = json.load(open(sys.argv[2] + '/secciones.json')); ORD = [g for g in SEC if g != 'RIEL_L']; N = 6 * len(ORD); assert len(u) == N
    pie = {n: np.unique(con[pz == i]) for i, n in enumerate(nom)}; vol = [i for i, n in enumerate(nom) if n.startswith('w_')]; X = x[con]
    zr = x[pie['RIEL']][:, 2].min(); fijo = pie['RIEL'][np.abs(x[pie['RIEL']][:, 2] - zr) < 1e-3]      # plano donde empieza la malla barrida del extremo fijo: ahi se lee la reaccion
    C = cortes(x, con, pz, nom); PT = np.concatenate([c[1].reshape(-1, 3) for c in C.values()]); due = np.concatenate([[g] * c[1].shape[0] * 3 for (g, _), c in C.items()]); el = np.zeros(len(PT), int); lo = np.zeros((len(PT), 3))
    for g in CH: i = np.flatnonzero(due == g); e = np.flatnonzero(pz == nom.index(g)); a, l = ubicar(PT[i], X[e]); el[i] = e[a]; lo[i] = l
    dn = np.array([dN(p) for p in lo]); J = np.einsum('pka,pkb->pab', dn, X[el]); gr = np.einsum('pab,pkb->pka', np.linalg.inv(J), dn)
    IF = {}; RE = np.zeros((6, N)); SG = np.zeros((len(PT), 3, 3, N)); lam, mu = D[0, 1], D[3, 3]
    par = [(i, n, np.intersect1d(pie[nom[i]], pie[n], assume_unique=True)) for i in vol for n in nom if not n.startswith('w_')]; par = [p for p in par if len(p[2]) > 6]
    for c in range(N):
        uc = u[c][k]; f = nodales(X, uc[con]); tot = np.zeros_like(x); np.add.at(tot, con, f); RE[:, c] = [*tot[fijo].sum(0), *np.cross(x[fijo], tot[fijo]).sum(0)]
        for i, n, t in par:
            e = pz == i; fw = np.zeros_like(x); np.add.at(fw, con[e], f[e]); IF.setdefault(nom[i] + '>' + n, np.zeros((6, N)))[:, c] = [*-fw[t].sum(0), *-np.cross(x[t], fw[t]).sum(0)]
        H = np.einsum('pki,pkj->pij', gr, uc[con[el]]); e = (H + H.transpose(0, 2, 1)) / 2; SG[..., c] = 2 * mu * e + lam * np.trace(e, axis1=1, axis2=2)[:, None, None] * np.eye(3)
    P = np.zeros((6, N))
    for a, g in enumerate(ORD): c = np.array(SEC[g]['centro']); P[:3, 6 * a:6 * a + 3] = np.eye(3); P[3:, 6 * a + 3:6 * a + 6] = np.eye(3); P[3:, 6 * a:6 * a + 3] = np.cross(c, np.eye(3)).T
    print('equilibrio con la reaccion: fuerza', np.abs(P + RE)[:3].max(), 'momento/1000 mm', np.abs(P + RE)[3:].max() / 1e3, '| cordones', len(IF), '| puntos', len(PT))
    np.savez_compressed(sys.argv[3], orden=ORD, R=RE, ifn=list(IF), IF=np.array(list(IF.values())), S=SG.astype('f4'), cortes=[f'{g}|{q}' for g, q in C], n=[len(c[0]) for c in C.values()],
                        s=np.concatenate([c[0] for c in C.values()]), ejes=np.array([c[2:] for c in C.values()]), PT=PT)


if __name__ == '__main__': main()
