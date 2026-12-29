"""Vistas del cabezal con eje macizo o con eje hueco KL2. Uso: python3 -B vistas_macizo.py <brep> <salida> kl2 <mac|kl2|esc>"""
import sys; from pathlib import Path
R0 = Path(__file__).parent; src = (R0 / 'vistas.py').read_text(); g = {'__file__': str(R0 / 'vistas.py'), '__name__': 'v'}
exec(compile(src[:src.index("prop = {k")], 'v', 'exec'), g)
if sys.argv[4] == 'mac': import cabezal_macizo as k
elif sys.argv[4] == 'esc': import cabezal_escalonado as k
else: import cabezal_opciones as k
import cadquery as cq, pickle
o = sys.argv[4]; s = dict(k.sh); f = g['foto']
f(s, o + '.png', (900, 600, 1500), (1000, 0, 930), 480); f(s, o + '_abajo.png', (-900, -500, 1300), (980, -40, 930), 340)
if o == 'esc':                                                     # colores por función y despiece a lo largo del eje
    PAL = (('Rueda', (.75, .22, .17)), ('Eje', (.56, .64, .71)), ('Rodamiento', (.95, .77, .06)), ('Reten', (.15, .15, .15)), ('Chaveta', (.1, .1, .1)), ('Casquillo', (.4, .7, .85)), ('Placa de la p', (.4, .7, .85)), ('Reductor', (.16, .24, .36)), ('Motor', (.16, .24, .36)))
    v0 = g['color']; g['color'] = lambda n: next((c for p_, c in PAL if n.startswith(p_)), v0(n))
    D = {'Tornillos M10 de la placa': -330, 'Placa de la punta': -280, 'Tapa interior': -400, 'Tornillos M8 tapa interior': -440, 'Casquillo del reductor': 330, 'Tornillos M8 tapa exterior': 270, 'Rodamiento 22215 interior': -235, 'Caja interior': -185, 'Reten rueda interior': -135, 'Casquillo': -100, 'Rueda': -40, 'Chaveta de la rueda': 45, 'Eje': 60, 'Reten rueda exterior': 90, 'Caja exterior': 135, 'Rodamiento 22215 exterior': 190, 'Tapa exterior': 235, 'Reten del reductor': 285}
    desp = {n: [q.translate((0, 90 if 'Chaveta' in n else 0, z)) for q in s[n]] for n, z in D.items()}
    desp['Eje'] = [q.translate((0, -330, 0)) for q in s['Eje']]; desp['Chaveta de la rueda'] = [q.translate((0, -250, 0)) for q in s['Chaveta de la rueda']]; desp['Chaveta del reductor'] = [q.translate((0, -250, 0)) for q in s['Chaveta del reductor']]
    f(desp, 'esc_despiece.png', (1500, 500, 700), (1250, -130, 745), 520)
    car = {n: ([q.translate((420, 0, 0)) for q in v] if n in k.CAR else v) for n, v in s.items() if n not in k.MOT + ['Tornillo M16 del reductor', 'Puerta de punta', 'Bulones de la puerta', 'Barrevias', 'Planchuela', 'Bulones M16 de la planchuela', 'Bulones M12 interior', 'Bulones M12 exterior']}
    f(car, 'esc_sale.png', (900, 600, 1500), (1240, 0, 800), 430)
# sección verdadera por el eje de la rueda (plano x = 1250)
pl = cq.Face.makePlane(900, 900, (1250, 0, 860), (1, 0, 0)); C = {}
for n, v in s.items():
    for q in v:
        try:
            for w in pl.intersect(q).Faces():
                C.setdefault(n, []).append([[(t.z, t.y) for t in c.positions([j / 1500 for j in range(1501)])] for c in [w.outerWire()] + w.innerWires()])
        except Exception as ex: print(n, ex)
pickle.dump(C, open(Path(sys.argv[2]) / (o + '_corte.pkl'), 'wb')); print(sorted(C))
