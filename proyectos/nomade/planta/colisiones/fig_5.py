from figuras import *
f, A = par('05', 'Problema 5: el tripper y el mando de la CT Puente se pasan del techo de la carpa')
for ax, x0, x1, t, pts in ((A[0], 4700, 6500, 'De frente, en el tripper (X 4700 a 6500)', ((3237, 12378, 'Deflectores del tripper: 261 mm'),)), (A[1], 10600, 12300, 'De frente, en el cabezal motriz (X 10 600 a 12 300)', ((3379, 12269, 'Mando del tripper: 250 mm'),))):
    for i in piezas(lambda i: 'CT Puente' in P[i]['s'] and P[i]['s'].startswith('10.07') and HI[i, 0] > x0 and LO[i, 0] < x1):
        m = m_(i); m is not None and dibujar(ax, m, 'frente', COL['10.07.01'], ((x0, 9000, -9e3), (x1, 14000, 9e3)))
    dibujar(ax, np.load(PA + 'arco2-tri.npy').astype(float), 'frente', COL['10.01'], ((9000, 9000, 0), (12000, 14000, 5000)), alfa=.4) if x0 > 9000 else None
    C = CARPA[(CARPA[..., 0].max(1) > x0) & (CARPA[..., 0].min(1) < x1)]; ax.add_collection(PolyCollection(C[:, :, [2, 1]], facecolors=(.35, .55, .85, .18), edgecolors=(.2, .35, .6, .35), linewidths=.4)); ejes(ax, 'frente', (900, 4900), (10200, 13700), t); ax.text(1000, 13350, 'Carpa inflable', color='#33558b', fontsize=11, weight='bold'); ax.text(1000, 10300, 'CT Puente', color=COL['10.07.01'], fontsize=11, weight='bold')
    for z, y, s in pts: ax.plot(z, y, 'o', color='#c00000'); ax.annotate(s + '\nmás allá de la cara interior', (z, y), (3750, 13250), ha='center', color='#c00000', fontsize=11, weight='bold', arrowprops=dict(arrowstyle='->', color='#c00000'), bbox=dict(fc='white', ec='#c00000'))
guardar(f, '05-ct-puente-carpa')
