from figuras import *
f, ax = plt.subplots(2, 1, figsize=(17, 11)); f.suptitle('Problema 6: containers y antecámara no entran en la abertura de la carpa', fontsize=14, weight='bold', x=.01, ha='left')
C = CARPA[(CARPA[..., 2].max(1) > 13000) & (CARPA[..., 1].min(1) < 5200)]
for a, u, v, t in ((ax[0], (-21000, 2500), (-300, 6500), 'Lado del container de control, visto de costado'), (ax[1], (-13000, 1500), (-200, 3700), 'Detalle del container')):
    for i in piezas(lambda i: P[i]['s'].startswith(('10.05', '10.10.01', '10.09')) and HI[i, 2] > 12500):
        m = m_(i); m is not None and dibujar(a, m, 'costado', next(COL[k] for k in ('10.05', '10.10', '10.09') if P[i]['s'].startswith(k)))
    a.add_collection(PolyCollection(C[:, :, [0, 1]], facecolors=(.35, .55, .85, .22), edgecolors=(.2, .35, .6, .45), linewidths=.4)); ejes(a, 'costado', u, v, t)
a = ax[0]; cota(a, (-19950, 5900), (-105, 5900), 'Abertura de la carpa: 19 845 mm'); cota(a, (-19985, 5300), (452, 5300), 'Ocupan: 20 437 mm', color='#7a3e00'); [a.plot([q, q], [0, 5900], color='#c00000', lw=1, ls='--') for q in (-19950, -105)]; [a.plot([q, q], [0, 5300], color='#7a3e00', lw=1, ls=':') for q in (-19985, 452)]
a = ax[1]; cota(a, (-105, 3250), (452, 3250), '557 mm', (500, 200)); [a.plot([q, q], [0, 3250], color='#c00000', lw=1, ls='--') for q in (-105, 452)]; a.text(-8200, 1400, '10.10.01 Container control', color='white', fontsize=12, weight='bold')
cota(a, (-6500, 2687), (-6500, 2877), '', color='#c00000'); a.text(-6350, 3250, 'borde de la tela 190 mm por debajo del techo (máximo)', color='#c00000', fontsize=11, weight='bold'); guardar(f, '06-abertura-containers')
