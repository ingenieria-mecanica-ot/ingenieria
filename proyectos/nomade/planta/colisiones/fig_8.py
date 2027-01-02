from figuras import *
f, A = par('08', 'Problema 8: el carro en el extremo de su carrera no pasa por debajo de los arcos')
general(A[0], 'planta', (-532, 9300), 2300, (-22000, 27000), (-19500, 22500), 'Planta: zona del cruce con el arco 1'); a = A[1]
for i in piezas(lambda i: G[i] == 'puente' and HI[i, 2] > 5500):
    m = m_(i); m is not None and dibujar(a, m, 'frente', COL['10.03'])
for i in piezas(lambda i: G[i] == 'carro'):
    m = m_(i); m is not None and dibujar(a, m, 'frente', COL['10.04'], dx=(0, 0, 9247 - 2194))
dibujar(a, np.load(PA + 'arco1-tri.npy').astype(float), 'frente', COL['10.01'], alfa=.55)
ejes(a, 'frente', (5500, 13300), (-100, 7200), 'Detalle de frente: centro del carro a 9247 mm del eje'); a.text(5700, 6700, 'Arco 1', color='#444', fontsize=11, weight='bold'); a.text(5700, 3900, 'Carro del redler', color=COL['10.04'], fontsize=11, weight='bold'); a.text(5700, 200, 'Puente', color=COL['10.03'], fontsize=11, weight='bold'); a.annotate('Se superponen 1146 mm\na 4550 mm de altura', (9700, 4570), (10900, 6400), ha='center', color='#c00000', fontsize=11, weight='bold', arrowprops=dict(arrowstyle='->', color='#c00000'), bbox=dict(fc='white', ec='#c00000')); guardar(f, '08-carro-arcos')
