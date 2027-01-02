from figuras import *
f, A = par('07', 'Problema 7: la CT Colectora pisa los durmientes de la vía y la rampa del container de control')
for a, u, v, t in ((A[0], (-10700, -4300), (9700, 14000), 'Planta: cola de la CT Colectora'), (A[1], (-9800, -8500), (10550, 11150), 'Detalle: primer durmiente')):
    for i in piezas(lambda i: (P[i]['s'].startswith(('10.10.01', '10.07.03')) or G[i] == 'via') and LO[i, 0] < -4000 and LO[i, 2] > 5000):
        m = m_(i); m is not None and dibujar(a, m, 'planta', COL['10.03'] if G[i] == 'via' else COL['10.10'] if P[i]['s'].startswith('10.10') else COL['10.07.03'], ((-11000, -100, 9500), (-4000, 260, 14100)), alfa=.65)
    ejes(a, 'planta', u, v, t)
a = A[0]; a.text(-10500, 9950, 'Vía del puente', color=COL['10.03'], fontsize=11, weight='bold'); a.text(-10500, 12600, 'CT Colectora', color=COL['10.07.03'], fontsize=11, weight='bold'); a.text(-6300, 13350, 'Rampa', color='white', fontsize=11, weight='bold'); a.add_patch(plt.Circle((-6490, 11790), 260, fill=False, ec='#c00000', lw=2.5)); a.text(-6100, 12500, 'pata sobre la rampa:\n109.5 x 381 mm, 30.7 mm de alto', color='#c00000', fontsize=11, weight='bold', bbox=dict(fc='white', ec='#c00000'))
a = A[1]; cota(a, (-9100, 10789), (-9100, 10859), '70 mm: el empalme del cabezal entra en el durmiente', (120, 180)); [a.axhline(q, color='#c00000', lw=1, ls='--') for q in (10789, 10859)]; guardar(f, '07-ct-colectora-via-rampa')
