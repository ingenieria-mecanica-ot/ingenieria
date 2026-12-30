"""Cuerpo libre del eje motriz, de la rueda y del soporte del motor, con el mayor empuje lateral de cada caso. Servicio, kN y kN·m. Suma de fuerzas y momentos con las reacciones de calculo.rueda(): muestra el cierre, no reemplaza a la cuenta independiente del revisor (30 dic 2026, coincidió)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import calculo as c
import numpy as np
n = c.n; L = n.L / 1e3; out = []
for nu, nom in ((1.33, 'II'), (1.5, 'I')):
    z = max((q for q in c._m if q['nu'] == nu), key=c._H); N, H = z['N'] / nu, z['H'] / nu
    cand = [(c.rueda(z, 1., sg, i, cl, er, u), sg, i) for sg in (1, -1) for i in (0, 1, None) for cl in (.06, .12) for er in (-c.E_ARM, 0., c.E_ARM) for u in (-c.U_AR, c.U_AR)]
    for que, f in (('más al soporte', lambda q: abs(q[0][0])), ('más a un rodamiento', lambda q: max(abs(q[0][1]), abs(q[0][2])))):
        A = max((q for q in cand if q[1] == 1 and q[2] is not None), key=f); B = max(cand, key=f)      # el caso dibujado (empuje hacia el motor, reductor cargando el eje) y, si es otro, el peor de todos los armados
        for (s, am, ap, _, _, vp, vm, lx, b), sg, i in [A] + ([B] if f(B) > f(A) + 5e-3 else []):
          b0, c2, cy = c.RDC[1.][i] if i is not None else (np.zeros(4), 0., 0.)
          red = (b0[0] + b0[1]) / 1e3 + cy * s                               # vertical que el reductor pone sobre el eje: la suma de lo que carga a los dos rodamientos
          rx = sg * H - s - am - ap; ry = N + red - vp - vm
          mz = (vm - vp) * L / 2 - (sg * H * .1 + ((b0[0] - b0[1]) / 1e3 + (2 * c2 - cy) * s) * L / 2)      # momento respecto del centro de la rueda
          out.append((nom, z['lc'], que + (', empuje al revés' if sg < 0 else '') + (', motorreductor sin carga' if i is None else ''), N, sg * H, s, am, ap, red, vp, vm, rx, ry, mz)); assert max(map(abs, (rx, ry, mz))) < .03, out[-1]
if __name__ == '__main__':
    print('caso LC reparto               | N rueda  H | soporte  rod.motor  rod.punta | reductor  V punta  V motor | restos: a lo largo, vertical, momento')
    for o in out: print('%-3s %3d %-20s | %6.2f %5.2f | %6.2f %6.2f %6.2f | %6.2f %6.2f %6.2f | %.3f %.3f %.3f' % o)
