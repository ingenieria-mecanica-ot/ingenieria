# Alma del cajón donde termina el fondo (x = 1150): rango de fatiga por estados, en lugar de sumar los máximos de estados que no conviven.
# Estados del caso I de V28: traslación (LC 14 y 15: par del motor ±TN y empuje en cualquiera de los dos sentidos) y carro frenado (LC 8 a 13, 16 y 17:
# el freno sostiene la fuerza a lo largo y el empuje lleva el signo de RISA). Toda la fuerza en el alma, como en calculo.py. Uso: alma_fondo.py [mu]
import sys, json; from pathlib import Path
A = Path(__file__).resolve().parent; sys.path[:0] = [str(A.parent), str(A)]
import calculo as c; from empuje_ii2 import lateral, OTRA
mu = float(sys.argv[1]) if len(sys.argv) > 1 else .25
d = json.load(open('/mnt/project-files/scrapper/carro/testera-nueva/carro-v28.json'))
XF = 1150.; a_ = [(2112., 110.), (1143., 223.175)]; AR = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / AR; I = 9.6 * 220**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)
sv, st = (1250 - XF) * 1e3 * y0 / I, 2e3 * y0 / I                     # MPa por kN de rueda y por N·m*1e-3... de par (todo el par en el alma de afuera)
sh = c.sh(XF, 0., 100., 1.) / 2                                       # MPa por kN de empuje, un sentido
ax = c.dN / 1.5e-3 / AR; fe = c.fsr("E'")
assert abs(ax + c.DV * sv + 2 * c.TN * st + 2 * c.HL * sh - c.SXF) < .05      # con todo sumado repite la fila de calculo.py
print('kN y N·m: DV %.2f TN %.1f HL %.2f | MPa: axial %.2f rueda %.2f par %.2f empuje %.2f total %.2f' % (c.DV, c.TN, c.HL, ax, c.DV * sv, 2 * c.TN * st, 2 * c.HL * sh, c.SXF))
for m in ('M508', 'M511', 'M509', 'M510'):
    mot = m in ('M508', 'M511'); Q = []
    for p, v in d.items():
        for l in range(8, 18):
            E = v['E']; f = lambda r: [q / 1.5 for q in E[r][str(l)]['I']]; N = f(m)[0]; h = lateral(E, l, m, 1.5, mu)
            if l in (14, 15): hs, ts = (h, -h), (c.TN, -c.TN)
            else:
                z = f(m)[2] + f(OTRA[m])[2]; hs = (h if z > 0 else -h, f(m)[2]); T = 100 * abs(sum(f(r)[1] for r in E if r in OTRA)); ts = (T, -T)      # toda la fuerza a lo largo en un solo freno: lado seguro
            Q += [(N * sv + s * H * sh + (t if mot else 0) * st, p[:10], l, round(N, 1), round(H, 2), round(t, 0)) for H in hs for t in ts for s in (1,)]
    a, b = max(Q), min(Q); r = a[0] - b[0] + ax; print(m, 'rango %.1f MPa, uso %.2f' % (r, r / fe), a[1:], b[1:])
