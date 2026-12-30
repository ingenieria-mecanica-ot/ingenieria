# planta del carro con la carga de oblicuidad de RISA (BLC 21) y las dos formas de contar el empuje; sin nu, combinación 123, carro a la izquierda
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
G, O, N = '#0a6836', '#d85a30', '#33404a'
f, (a, b) = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw=dict(width_ratios=(1.25, 1)))
for y, n in ((1.5, 'Riel con motores'), (0, 'Riel sin motores')): a.plot((-1.1, 3.6), (y, y), color='#9aa5ab', lw=7, zorder=0); a.text(-1.1, y + (.62 if y else -.72), n, fontsize=12, color=N)
a.add_patch(plt.Rectangle((0, 0), 2.5, 1.5, fill=False, ec=N, lw=1.6))
for x in (0, 2.5):
    for y in (0, 1.5):
        a.add_patch(plt.Rectangle((x - .2, y - .07), .4, .14, fc='#c8d2cd', ec=N, zorder=3)); s = 1 if x else -1; d = 1 if y else -1
        a.annotate('', (x, y + s * .5), (x, y), arrowprops=dict(arrowstyle='-|>', color=O, lw=2.6), zorder=4); a.text(x + .07, y + s * .34 - .05, '2.1', color=O, fontsize=13, weight='bold')
        a.annotate('', (x + d * .75, y), (x + d * .2, y), arrowprops=dict(arrowstyle='-|>', color=G, lw=2.6), zorder=4); a.text(x + d * .5, y + .1, '3.5', color=G, fontsize=13, weight='bold', ha='center')
a.text(1.25, .75, 'Par lateral: 2 × 2.1 × 2.5 m = 10.5 kN·m\nPar a lo largo: 2 × 3.5 × 1.5 m = 10.5 kN·m\nSe equilibran entre sí', ha='center', va='center', fontsize=12, color=N)
a.set_title('Oblicuidad cargada en RISA, vista en planta (kN por rueda)', fontsize=13, weight='bold', color=N); a.set_xlim(-1.3, 3.8); a.set_ylim(-1.1, 2.5); a.set_aspect('equal'); a.axis('off')
P = [('Lo que venía usando', [(2.88, 'Reacción lateral\nde RISA, una rueda', '#9aa5ab'), (1.24, 'Giro por los motores', G), (4.0, 'Oblicuidad contada\notra vez', O)], '8.1 kN'), ('Corregido', [(2.88, 'Reacción lateral\nde RISA, una rueda', '#9aa5ab'), (1.77, 'La otra rueda del eje:\ntodo en una pestaña', '#c8d2cd'), (1.27, 'Giro por los motores', G)], '5.9 kN')]
for i, (t, q, tot) in enumerate(P):
    y = 0
    for h, n, c in q: b.bar(i, h, .62, y, color=c, ec='white'); b.text(i, y + h / 2, f'{n}\n{h:.1f}', ha='center', va='center', fontsize=10.5, color='white' if c in (G, O) else N); y += h
    b.text(i, y + .15, tot, ha='center', fontsize=15, weight='bold', color=N)
b.set_xticks((0, 1), [p[0] for p in P], fontsize=13); b.set_ylim(0, 9.2); b.set_yticks([]); [b.spines[s].set_visible(False) for s in ('top', 'right', 'left')]; b.set_title('Empuje sobre la rueda más cargada de costado', fontsize=13, weight='bold', color=N)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=150)
