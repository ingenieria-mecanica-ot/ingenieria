from figuras import *
f, A = par('01', 'Problema 1: la CT Móvil choca con el arco 1 cuando el puente avanza')
general(A[0], 'planta', (-2500, 10950), 1900, (-22000, 27000), (-19500, 22500), 'Planta')
a = A[1]; cz = ((-10500, 1500, 9600), (1500, 4500, 13300))
for i in piezas(lambda i: G[i] in ('ct movil', 'puente') and HI[i, 2] > 9000 and LO[i, 1] < 4500):
    m = m_(i)
    if m is not None: dibujar(a, m, 'planta', COL['10.07.02'] if G[i] == 'ct movil' else COL['10.03']); G[i] == 'ct movil' and dibujar(a, m, 'planta', '#e9a86a', dx=(5739, 0, 0), alfa=.35)
dibujar(a, np.load(PA + 'arco1-tri.npy').astype(float), 'planta', COL['10.01'], cz)
i = max(piezas(lambda i: 'Motor WEG 20HP M1' in P[i]['r'] and G[i] == 'ct movil'), key=lambda i: HI[i, 0]); x = HI[i, 0]; cota(a, (x, 9850), (x + 5739, 9850), '5739 mm de avance libre'); [a.plot([q, q], [9850, 10500], color='#c00000', lw=1) for q in (x, x + 5739)]
a.text(-9000, 12700, 'CT Móvil hoy', color=COL['10.07.02'], fontsize=11, weight='bold'); a.text(-3300, 12700, 'CT Móvil al tocar', color='#c77d3a', fontsize=11, weight='bold'); a.text(400, 12950, 'Arco 1', color='#444', fontsize=11, weight='bold'); ejes(a, 'planta', (-10500, 1500), (9400, 13300), 'Detalle en planta: el motor del cabezal llega primero')
guardar(f, '01-ct-movil-arco-1')
