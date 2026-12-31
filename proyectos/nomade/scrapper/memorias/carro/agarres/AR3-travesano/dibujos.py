"""Figuras de AR3. Cotas del CAD (carro/CAMBIOS-CAD.md §2); valores de resultados.json."""
import json, math, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parents[6] / 'plugin/skills/memoria-calculo'))
import esquemas as Z
A = json.loads((AQUI / 'resultados.json').read_text()); g1 = lambda x, d=1: f'{x:.{d}f}'; k = lambda x: f'{abs(x):.1f} kN'

def planta():
    """Vista en planta: los dos largueros (horizontal = ancho del carro) y el travesaño entre ellos, cortado en el medio."""
    e = Z.E(12.5, -330, 330, 'planta')
    for s in (-1, 1):
        x = sorted((s * 180, s * 260)); e.rec(x[0], -150, x[1], 110, f='fill=black!6'); e.zig((x[0] - 6, -150), (x[1] + 6, -150))
        xp = sorted((s * 170.5, s * 180)); e.rec(xp[0], -37.5, xp[1], 37.5, f='fill=orange!45')
        xe = s * 220; e.rec(xe - 6.35, -119, xe + 6.35, 145, f='fill=blue!18'); e.eje((xe, -150), (xe, 165)); e.cir(xe, 70, 3, f='fill=black')
        e.rec(*((-170.5, -25, -25, 25) if s < 0 else (25, -25, 170.5, 25)), f='fill=orange!25'); e.zig((s * 25, -30), (s * 25, 30))
    e.eje((-160, 0), (160, 0)); e.cota((-180, 110), (180, 110), '1145 entre caras', 1.5).cota((-170.5, -37.5), (170.5, -37.5), '1126, largo del tubo', -1.5)
    e.cota((260, 0), (260, 70), '70', -.7).cota((-260, 25), (-260, 110), '85', .7).cota((-260, -119), (-260, 0), '119', 1.4)
    e.ref((-250, -135), (-300, -145), 'larguero').ref((-220, 135), (-300, 150), 'EN1').ref((100, 0), (90, 62), 'travesaño').ref((-175, -30), (-110, -62), 'placa 9.53').ref((220, 70), (300, 140), 'eje del perno')
    return e.out()

def cara():
    """Cara interior del larguero: la placa y el tubo, vistos de frente."""
    e = Z.E(7.6, -150, 135, 'cara'); e.rec(-130, -40, 110, 40, f='fill=black!6').zig((-130, -46), (-130, 46)); e.rec(-37.5, -30, 37.5, 30, f='fill=orange!45').rec(-25, -25, 25, 25, f='fill=orange!20').rec(-20.6, -20.6, 20.6, 20.6, f='fill=white')
    e.eje((-140, 0), (124, 0)).eje((0, -37), (0, 55)); e.cota((-37.5, -40), (37.5, -40), '75', -.55).cota((37.5, 40), (110, 40), '72.5', .5).cota((110, -40), (110, 40), '80', -.6).cota((-130, -30), (-130, 30), '60', .5)
    e.ref((-32, 27), (-75, 62), 'placa').ref((-22.5, 8), (-72, 22), 'tubo'); return e.out()

def corte():
    """Corte vertical por el eje del travesaño: pared del larguero, placa y tubo."""
    e = Z.E(8.6, -110, 135, 'corte'); t = A['L8']['t']
    for r in ((-80, -40, 0, -40 + 6.35), (-80, 40 - 6.35, 0, 40), (-6.35, -40 + 6.35, 0, 40 - 6.35), (-80, -40 + 6.35, -73.65, 40 - 6.35)): e.rer(*r)
    e.rer(0, -30, 9.53, 30, ang=-45).rer(9.53, 20.25, 110, 25).rer(9.53, -25, 110, -20.25).zig((110, -32), (110, 32)); e.eje((-90, 0), (120, 0))
    for s in (1, -1): e.filete(9.53, s * 25, 5, 1, s); e.filete(0, s * 30, 6, 1, s)
    e.iso((13, 27), (45, 52), '5').iso((3, 34), (30, 68), '6'); e.cota((0, -30), (9.53, -30), '9.53', -.95, lado='b').cota((-80, -40), (0, -40), '80', -.45).cota((110, -25), (110, 25), '50', -.7)
    e.ref((-50, 37), (-60, 62), 'larguero').tex(47, 9, 'travesaño'); return e.out()

def libre():
    """Cuerpos libres: punta del tubo, placa y pared del larguero."""
    f, p = A['fil'], A['pla']; e = Z.E(12.5, -20, 330, 'libre')
    e.rec(0, -25, 80, 25, f='fill=orange!20').zig((0, -30), (0, 30)); e.fle((118, 0), (82, 0), ''); e.tex(99, 5, k(f['P']), 'south', 'red'); e.mom(80, 0, 38, -60, 60, '')
    e.tex(98, -34, rf'$M={f["Mi"] / 1e3:.2f}$ kN$\cdot$m', 'north', 'red'); e.tex(40, 34, '1. tubo', 'south')
    e.rec(170, -37.5, 182, 37.5, f='fill=orange!45'); e.fle((138, 0), (168, 0), '')
    for y in (-34, -20, -7, 7, 20, 34): e.fle((208, y), (184, y), '')
    e.tex(176, 44, '2. placa', 'south').tex(196, -46, rf'$q={p["q"]:.0f}$ N/mm', 'north', 'red')
    e.rec(270, -45, 282, 45, f='fill=black!12').zig((270, -45), (282, -45)).zig((270, 45), (282, 45))
    for y in (-34, 34): e.fle((242, y), (268, y), '')
    e.tex(276, 52, '3. pared', 'south'); return e.out() + '% esq:dcl\n'

def cordon():
    """Filete del tubo: largo efectivo de K5."""
    e = Z.E(5.2, -52, 60, 'cordon'); e.rec(-25, -25, 25, 25, e='thin', f='fill=orange!15').rec(-20.6, -20.6, 20.6, 20.6, e='thin', f='fill=white')
    for y in (-28, 28): e.macizo([(-25, y - 2), (-12.5, y - 2), (-12.5, y + 2), (-25, y + 2)]).macizo([(12.5, y - 2), (25, y - 2), (25, y + 2), (12.5, y + 2)])
    for x in (-28, 28): e.macizo([(x - 2, -25), (x + 2, -25), (x + 2, 25), (x - 2, 25)])
    e.cota((-25, 30), (-12.5, 30), '12.5', .45, lado='a').cota((30, -25), (30, 25), '50', -.4); return e.out()

def voladizo():
    e = Z.E(6., -52, 58, 'voladizo'); e.rec(-37.5, 0, 37.5, 9.53, f='fill=orange!45').rec(-25, 9.53, -20.6, 40, f='fill=orange!20').rec(20.6, 9.53, 25, 40, f='fill=orange!20').filete(-25, 9.53, 5, -1, 1).filete(25, 9.53, 5, 1, 1)
    for x in (-33, 33): e.fle((x, -8), (x, -1), '')
    e.tex(0, -13, f'$q={A["pla"]["q"]:.0f}$ N/mm en todo el borde', 'center', 'red').cota((25, 40), (37.5, 40), '12.5', .4, lado='b').cota((-37.5, 0), (-37.5, 9.53), '9.53', .4, lado='a'); return e.out()

def voladizo2():
    e = Z.E(5., -12, 52, 'voladizo2'); e.rec(0, 0, 12.5, 9.53, f='fill=orange!45').zig((0, -4), (0, 14)); e.fle((12.5, -14), (12.5, -1), '').tex(15, -10, rf'$q={A["pico"]["pla"][0] * 9.53 ** 2 / 75:.0f}$ N/mm', 'west', 'red')
    e.cota((0, 9.53), (12.5, 9.53), '12.5', .5, lado='b').ref((0, 8), (-6, 18), r'$\sigma$'); return e.out()

def garganta():
    """Filete de la placa en la esquina redondeada del larguero."""
    e = Z.E(5., -14, 34, 'garganta'); e.rec(-6.35, -14, 0, 20, f='fill=black!12').zig((-6.35, -14), (0, -14)); e.rec(0, -14, 9.53, 14, f='fill=orange!45')
    e.filete(0, 14, 6, 1, 1); e.ref((4.7, 0), (22, -4), 'placa').ref((-3, 2), (-20, 8), 'larguero').ref((2, 16), (20, 24), 'garganta 3.1'); return e.out()

def fluencia():
    """Líneas de fluencia de la cara del larguero alrededor de la placa."""
    e = Z.E(8.4, -110, 110, 'fluencia'); e.rec(-100, -40, 100, 40, f='fill=black!5').rec(-37.5, -30, 37.5, 30, f='fill=orange!45'); a = 40 * math.sqrt(1 - .75) / 1. + 0
    for s in (-1, 1):
        x = s * (37.5 + a); e.linea((x, -40), (x, 40), e='thick,dashed', c='red')
        for t in (-1, 1): e.linea((s * 37.5, t * 30), (x, t * 40), e='thick,dashed', c='red')
    e.pol([(-37.5, -30), (37.5, -30), (37.5, 30), (-37.5, 30)], e='thick,dashed', c='red'); e.linea((-37.5 - a, 40), (37.5 + a, 40), e='very thick,dashed', c='red').linea((-37.5 - a, -40), (37.5 + a, -40), e='very thick,dashed', c='red')
    e.cota((-37.5, -40), (37.5, -40), '$H_b=75$', -.8).cota((100, -30), (100, 30), '$B_b=60$', -.6).tex(0, 0, 'placa', f=True); return e.out()

def barra():
    x = A['bar']['ext']; i, j = x['I'], x['J']
    return Z.diagramas([('N', 'kN', [(0, -i[0]), (1225, -j[0])]), ('M', r'N$\cdot$m', [(0, i[4] * 1e3), (1225, j[4] * 1e3)])], 10.5, 'barra', [(0, 'izquierdo'), (1225, 'derecho')])

def larguero():
    r = A['lar']; a, c = r['s0'], r['j']
    return Z.diagramas([('V', 'kN', [(0, a[2]), (70, a[2])]), ('M_h', r'kN$\cdot$m', [(0, a[4]), (70, c[4])]), ('M_v', r'kN$\cdot$m', [(0, a[5]), (70, c[5])]), ('N', 'kN', [(0, -a[0]), (70, -c[0])])], 10, 'larguero', [(0, 'pivote'), (70, 'travesaño')])

def ranura():
    """Sección del larguero con las ranuras de EN1: las caras de arriba y de abajo llevan el corte."""
    e = Z.E(5.6, -75, 80, 'ranura')
    for s in (-1, 1): e.rer(-40, *sorted((s * 33.65, s * 40))[:1], -6.35, sorted((s * 33.65, s * 40))[1]).rer(6.35, sorted((s * 33.65, s * 40))[0], 40, sorted((s * 33.65, s * 40))[1])
    e.rer(-40, -33.65, -33.65, 33.65).rer(33.65, -33.65, 40, 33.65); e.rec(-6.35, -58, 6.35, 62, e='thin', f='fill=blue!15')
    for s in (-1, 1): e.fle((-34, s * 47), (-12, s * 47), '')
    e.tex(-36, 50, '$V/2$', 'south', 'red').tex(-36, -50, '$V/2$', 'north', 'red').ref((3, 58), (40, 60), 'EN1').cota((40, -40), (40, 40), '80', -.5); return e.out()
def flujos():
    """Cara superior del larguero vista desde arriba: EN1 en la ranura y los flujos que recibe cada cordón."""
    p = A['pfl']; e = Z.E(5.4, -75, 75, 'flujos'); e.rec(-60, -40, 60, 40, f='fill=black!6').zig((-60, -46), (-60, 46)).zig((60, -46), (60, 46)).rec(-47, -6.35, 47, 6.35, f='fill=blue!18')
    for y in (-14, 14): e.fle((-44, y), (-8, y), '').fle((8, y), (44, y), '', c='blue')
    e.tex(-26, 24, rf'$k={p["k"]:.0f}$', 'center', 'red').tex(26, 24, rf'$q_x={p["qx"]:.0f}$', 'center', 'blue').tex(0, 0, 'EN1'); return e.out()
if __name__ == '__main__':
    for f in (planta, cara, corte, libre, cordon, voladizo, fluencia, barra, larguero, ranura, flujos): f()
    print('ok')
