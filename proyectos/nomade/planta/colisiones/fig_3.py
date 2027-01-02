from figuras import *
f, A = par('03', 'Problema 3: la CT Colectora atraviesa la cabecera cerrada de la carpa')
general(A[0], 'planta', (20300, 11400), 2300, (-22000, 27000), (-19500, 22500), 'Planta')
a = A[1]
for i in piezas(lambda i: 'Colectora' in P[i]['s'] and HI[i, 0] > 17500):
    m = m_(i); m is not None and dibujar(a, m, 'costado', COL['10.07.03'])
C = CARPA[(CARPA[..., 2].max(1) > 10000) & (CARPA[..., 2].min(1) < 12900) & (CARPA[..., 0].min(1) > 18500) & (CARPA[..., 1].min(1) < 4500)]; a.add_collection(PolyCollection(C[:, :, [0, 1]], facecolors=(.35, .55, .85, .25), edgecolors=(.2, .35, .6, .5), linewidths=.4))
cota(a, (19850, 3300), (25708, 3300), '5858 mm afuera de la cara interior'); [a.plot([q, q], [0, 3300], color='#c00000', lw=1, ls='--') for q in (19850, 25708)]
a.text(18000, 3900, 'Carpa (cabecera cerrada)', color='#33558b', fontsize=11, weight='bold'); a.text(22500, 2700, 'CT Colectora', color=COL['10.07.03'], fontsize=11, weight='bold'); ejes(a, 'costado', (17500, 26200), (-100, 4300), 'Detalle de costado'); guardar(f, '03-ct-colectora-carpa')
