from figuras import *
f, A = par('04', 'Problema 4: el cabezal del elevador se pasa del techo de la carpa')
C = CARPA[(CARPA[..., 0].max(1) > -12300) & (CARPA[..., 0].min(1) < -9300)]
for ax, u, v, t in ((A[0], (-17000, 17000), (-300, 16000), 'Corte de frente en el elevador'), (A[1], (-700, 3700), (10700, 13700), 'Detalle del cabezal')):
    for i in piezas(lambda i: P[i]['s'].startswith(('10.08', '10.02')) or 'CT Puente' in P[i]['s'] and HI[i, 0] < -8000):
        m = m_(i); m is not None and dibujar(ax, m, 'frente', COL['10.08'] if P[i]['s'].startswith('10.08') else COL['10.02'] if P[i]['s'].startswith('10.02') else COL['10.07.01'])
    ax.add_collection(PolyCollection(C[:, :, [2, 1]], facecolors=(.35, .55, .85, .18), edgecolors=(.2, .35, .6, .35), linewidths=.4)); ejes(ax, 'frente', u, v, t)
A[0].add_patch(plt.Circle((1500, 12100), 1500, fill=False, ec='#c00000', lw=2.5)); a = A[1]; a.text(0, 11000, 'Elevador', color=COL['10.08'], fontsize=11, weight='bold'); a.text(-500, 13300, 'Carpa inflable', color='#33558b', fontsize=11, weight='bold')
a.plot(1505, 12561, 'o', color='#c00000'); a.annotate('Capota: 333 mm\nmás allá de la cara interior', (1505, 12561), (2300, 13300), color='#c00000', fontsize=11, weight='bold', arrowprops=dict(arrowstyle='->', color='#c00000'), bbox=dict(fc='white', ec='#c00000'))
a.plot(2567, 12099, 'o', color='#c00000'); a.annotate('Motorreductor: 144 mm', (2567, 12099), (2350, 11150), color='#c00000', fontsize=11, weight='bold', arrowprops=dict(arrowstyle='->', color='#c00000'), bbox=dict(fc='white', ec='#c00000')); guardar(f, '04-elevador-carpa')
