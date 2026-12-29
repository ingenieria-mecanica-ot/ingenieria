"""Vistas del cabezal con eje macizo o con eje hueco KL2. Uso: python3 -B vistas_macizo.py <brep> <salida> kl2 <mac|kl2|tap>"""
import sys; from pathlib import Path
R0 = Path(__file__).parent; src = (R0 / 'vistas.py').read_text(); g = {'__file__': str(R0 / 'vistas.py'), '__name__': 'v'}
exec(compile(src[:src.index("prop = {k")], 'v', 'exec'), g)
if sys.argv[4] == 'mac': import cabezal_macizo as k
elif sys.argv[4] == 'tap': import cabezal_tapas as k
else: import cabezal_opciones as k
import cadquery as cq, pickle
o = sys.argv[4]; s = dict(k.sh); f = g['foto']
f(s, o + '.png', (900, 600, 1500), (1000, 0, 930), 480); f(s, o + '_abajo.png', (-900, -500, 1300), (980, -40, 930), 340)
if o == 'tap':                                                     # colores por función, despiece a lo largo del eje y conjunto cerrado
    PAL = (('Rueda', (.75, .22, .17)), ('Eje', (.56, .64, .71)), ('Rodamiento', (.95, .77, .06)), ('Reten', (.15, .15, .15)), ('Seeger', (.15, .15, .15)), ('Chaveta', (.1, .1, .1)), ('Casquillo', (.4, .7, .85)), ('Bulones', (.45, .45, .45)), ('Reductor', (.16, .24, .36)), ('Motor', (.16, .24, .36)))
    v0 = g['color']; g['color'] = lambda n: next((c for p_, c in PAL if n.startswith(p_)), v0(n))
    f(s, 'tap_cerrada.png', (1500, 500, -1100), (1130, 0, 800), 330); f(s, 'tap_motor.png', (1500, 700, 1500), (1080, 0, 860), 400)
    IN = {'Bulones M12 interior': -330, 'Tapa interior': -280, 'Seeger 75': -235, 'Rodamiento 22215 interior': -200, 'Caja interior': -140, 'Reten rueda interior': -95, 'Casquillo': -70}
    EX = dict.fromkeys(('Eje', 'Chaveta de la rueda', 'Chaveta del reductor', 'Caja exterior', 'Rodamiento 22215 exterior', 'Reten rueda exterior', 'Tapa exterior', 'Reten del reductor', 'Casquillo del reductor', 'Bulones M12 exterior'), 260)
    XX = {'Rueda': (330, 0, 0), 'Puerta de punta': (560, 0, 0), 'Bulones de la puerta': (620, 0, 0), 'Barrevias': (560, 0, 0)}
    f({n: [q.translate((0, 0, IN.get(n, 0) + EX.get(n, 0)) if n not in XX else XX[n]) for q in v] for n, v in s.items() if n not in k.MOT + ['Tornillo M16 del reductor', 'Planchuela', 'Bulones M16 de la planchuela', 'Garra']}, 'tap_armado.png', (1500, 900, 1100), (1330, -10, 760), 420)
# sección verdadera por el eje de la rueda (plano x = 1250)
pl = cq.Face.makePlane(900, 900, (1250, 0, 860), (1, 0, 0)); C = {}
for n, v in s.items():
    for q in v:
        try:
            for w in pl.intersect(q).Faces():
                C.setdefault(n, []).append([[(t.z, t.y) for t in c.positions([j / 1500 for j in range(1501)])] for c in [w.outerWire()] + w.innerWires()])
        except Exception as ex: print(n, ex)
pickle.dump(C, open(Path(sys.argv[2]) / (o + '_corte.pkl'), 'wb')); print(sorted(C))
