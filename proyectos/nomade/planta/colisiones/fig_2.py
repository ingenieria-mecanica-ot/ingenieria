from figuras import *
# 2: CT Colectora y arcos (patas) — corte frontal en la pata del arco 2
f, A = par('02', 'Problema 2: la CT Colectora atraviesa la pata de los dos arcos')
general(A[0], 'planta', (5000, 11600), 6900, (-22000, 27000), (-19500, 22500), 'Planta: los dos cruces')
a = A[1]; cz = ((9700, -50, 9800), (11200, 1700, 13100))
for i in piezas(lambda i: 'Colectora' in P[i]['s'] and HI[i, 0] > 9700 and LO[i, 0] < 11200):
    m = m_(i); m is not None and dibujar(a, m, 'frente', COL['10.07.03'], cz)
dibujar(a, np.load(PA + 'arco2-tri.npy').astype(float), 'frente', COL['10.01'], cz, alfa=.75)
cota(a, (11467, 1100), (11969, 1100), '502 mm: lo que entra en el bastidor', (-150, 130)); [a.plot([q, q], [250, 1100], color='#c00000', lw=1, ls='--') for q in (11467, 11969)]
a.text(10000, 1500, 'CT Colectora', color=COL['10.07.03'], fontsize=11, weight='bold'); a.text(12350, 1500, 'Pata del arco 2', color='#444', fontsize=11, weight='bold'); ejes(a, 'frente', (9800, 13100), (-50, 1700), 'Detalle de frente en el arco 2'); guardar(f, '02-ct-colectora-arcos')
