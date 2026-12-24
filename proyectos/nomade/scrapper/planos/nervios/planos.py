"""Planos de los nervios y refuerzos (PDF A3, DXF 1:1 y STEP). Uso: python3 planos.py"""
import json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon as Poly, box
from lamina import Lamina, dxf, step, n, RO, AZ
H = Path(__file__).resolve().parent; V = '/mnt/project-files/scrapper'; ROJ, CH, TU, MA = '#e6a3a3', '#f3dcae', '#c3cbd3', '#a9c9b4'
PZ = {}


def pieza(cod, P, t, ag=()): PZ[cod] = (P, t); dxf(H / f'{cod}.dxf', P, ag); step(H / f'{cod}.step', P, t)


# 1. BLT-G3 -------------------------------------------------------------------------------------------------------------
P = [(0, -15), (15, 0), (120, 0), (20, -60), (0, -60)]; pieza('BLT-G3', P, 12.7)
L = Lamina('SCR-NR-01', 'Nervio BLT-G3', ('Puente: brida BLT-G a la testera. 8 piezas iguales (2 por brida, 4 bridas)', 'Chapa 12,7 (1/2") F-24, IRAM-IAS U 500-42. Corte láser'))
L.titulo(110, 278, 'Pieza BLT-G3', 'escala 1:1'); v = L.vista(50, 262, 1); v.pol(P, fc=ROJ, ec=RO); v.cota((0, 0), (120, 0), 5); v.cota((0, -60), (0, 0), 8, eje='y'); v.cota((0, -60), (20, -60), -6); v.cota((0, -15), (0, 0), 16, eje='y'); v.cota((0, 0), (15, 0), -20 + 14, eje='x') if 0 else v.nota((7.5, -7.5), (28, -14), 'recorte 15×15'); v.nota((60, 0), (30, -34), 'borde al larguero'); v.nota((0, -40), (22, -36), 'borde a la placa BLT-G')
L.titulo(110, 178, 'Ubicación, vista desde el puente', 'escala 1:3'); v = L.vista(62, 62, 1 / 3); v.rect(0, 0, 300, 325, fc=CH); c = (150, 125); v.rect(90, 65, 210, 185, fc=TU); v.rect(96.35, 71.35, 203.65, 178.65, fc='white', lw=.6); v.rect(143.65, 185, 156.35, 315, fc=MA); v.rect(210, 118.65, 290, 131.35, fc=MA)
v.rect(143.65, 5, 156.35, 65, fc=RO); v.rect(30, 118.65, 90, 131.35, fc=RO); v.cota((0, 0), (143.65, 0), -6); v.cota((156.35, 0), (300, 0), -6); v.cota((0, 0), (0, 118.65), 6, eje='y'); v.cota((0, 125), (30, 125), 72, eje='x'); v.nota((40, 128), (-20, 24), 'BLT-G3', RO, 'right'); v.nota((154, 25), (56, 6), 'BLT-G3', RO); v.nota((250, 125), (30, 12), 'G1'); v.nota((150, 280), (45, 8), 'G2'); a = L.a; a.text(*v.p((150, 125)), 'Larguero\n120×120', size=7, ha='center', va='center')
L.imagen(f'{V}/ua5-nervios/UA5-nervios-HOY-PROPUESTA.png', 200, 160, 205, (.08, .02, .95, .52))
L.notas(205, 150, ['1. El nervio del costado va del lado opuesto a la cartela G1: en las bridas espejadas cambia de mano.', '2. Soldadura: filete de 6 mm a los dos lados, en los dos bordes (placa y larguero), continuo.', '    El recorte de 15×15 libra el filete que ya une el larguero con la placa: no agrandarlo.', '3. Electrodo E70. Inspección visual del 100 %.', '4. Luz medida a la arandela más cercana: 20 mm.', '5. Medidas de la placa sacadas del STEP; la cota se toma desde los bordes de la placa BLT-G.', '6. Verificado en la memoria UA-5: resistencia 0,65 y fatiga 0,51 (filete contra la placa).']); L.guardar(H)

# 2. NS-7 ---------------------------------------------------------------------------------------------------------------
P = [(0, 0), (100, 0), (100, 25), (0, 25)]; pieza('NS7-G6-N', P, 6.35)
L = Lamina('SCR-NR-02', 'Nervio NS7-G6-N', ('Puente: chapa G6 del nudo NS-7. 4 piezas (1 por cara, 2 chapas)', 'Planchuela 25×6,35 F-24, IRAM-IAS U 500-42'))
L.titulo(110, 278, 'Pieza NS7-G6-N', 'escala 1:1'); v = L.vista(60, 236, 1); v.pol(P, fc=ROJ, ec=RO); v.cota((0, 25), (100, 25), 5); v.cota((0, 0), (0, 25), 8, eje='y'); v.nota((0, 6), (-14, -16), 'punta a la columna'); v.nota((60, 0), (14, -16), 'borde a la chapa G6')
L.titulo(110, 206, 'Ubicación, vista de costado', 'escala 1:3'); v = L.vista(75, 70, 1 / 3); G = [(80, 20), (80, 362), (89.5, 371), (110, 371), (210, 151), (210, 40), (94, 8)]
v.rect(-20, 371, 100, 382, fc=TU); v.rect(0, -20, 80, 371, fc=TU); v.pol([(80, 8), (80, 362), (89.5, 371), (110, 371), (208, 152), (208, 40), (94, 8)], fc=CH); y = 371 - 168; v.rect(80, y - 3.2, 180, y + 3.2, fc=RO); v.cota((0, y), (0, 371), 8, '168', 'y'); v.cota((80, y), (180, y), -8, '100', 'x'); v.nota((40, 60), (-22, 0), 'Columna\n80×80', ha='right'); v.nota((150, 90), (30, 0), 'Chapa G6'); v.nota((170, y), (26, 10), 'NS7-G6-N, uno por cara', RO); v.nota((60, 377), (40, 6), 'Riel HEB 120, ala inferior')
L.imagen(f'{V}/nudos-ns7/NS7-chapa-G6.png', 222, 162, 165, (0, .03, .56, .92))
L.notas(205, 150, ['1. Nervio horizontal, perpendicular a la chapa G6, uno en cada cara a la misma altura.', '2. Altura: eje del nervio a 168 mm bajo el ala inferior del riel HEB.', '3. Soldadura: filete de 6 mm a los dos lados contra la chapa G6 y en todo el contorno contra la columna.', '4. Electrodo E70. Inspección visual del 100 %.', '5. Función: apoya la chapa contra el pandeo y parte su tramo libre de 169 mm en dos de 85 mm.', '6. Verificado en la memoria NS-7: con los nervios la chapa queda en 0,83.']); L.guardar(H)

# 3. Pivote del redler: EN1, EN2, EN3 y taco -------------------------------------------------------------------------------
PV = json.loads((H.parents[1] / 'memorias/carro/datos/contornos_pivote.json').read_text()); MC = H.parents[1] / 'memorias/carro/lib'
loc = lambda k: [(a - 750, b - 3100) for a, b in PV[k]['P']]; agj = lambda k: [(a - 750, b - 3100, r) for a, b, r in PV[k]['ag']]
E1, E2 = loc('EN1'), loc('EN2'); E3 = [tuple(q) for q in Poly(loc('EN3')).union(box(-33, 50, 67, 88.6)).exterior.coords[:-1]]      # EN3 sube recta hasta la cara de arriba del taco
TC = [(0, 0), (100, 0), (100, 15.88), (0, 15.88)]
pieza('EN1', E1, 25.4, agj('EN1')); pieza('EN2', E2, 25.4, agj('EN2')); pieza('EN3', E3, 19.05, agj('EN3')); pieza('TACO-EN3', TC, 35.4)
L = Lamina('SCR-NR-03', 'Pivote del redler: EN1, EN2, EN3 y taco', ('Carro del redler, nudo NC-14: un juego por pivote, 2 pivotes (mano derecha e izquierda)', 'EN1 y EN2: chapa 25,4 (1") F-36. EN3: 19,05 (3/4") F-24. Taco: 15,88 (5/8") F-24'))
def ext(P): q = np.array(P); return q.min(0), q.max(0)
for cod, P, ox, oy, e, esc, tt in (('EN1', E1, 97, 214, .25, '1:4', '25,4 F-36'), ('EN2', E2, 180, 176, .25, '1:4', '25,4 F-36'), ('EN3', E3, 268, 200, .5, '1:2', '19,05 F-24')):
    a, b = ext(P); L.titulo(ox + e * (a[0] + b[0]) / 2, 279, cod, f'chapa {tt}, escala {esc}'); v = L.vista(ox, oy, e); v.pol(P, fc=ROJ if cod != 'EN3' else CH, ec=RO if cod != 'EN3' else '#111111')
    for x0, y0, r in agj(cod): v.circ((x0, y0), r, fc='white', z=3)
    v.cota((a[0], a[1]), (b[0], a[1]), -8, eje='x'); v.cota((a[0], a[1]), (a[0], b[1]), 9, eje='y'); v.cota((b[0], 0), (b[0], a[1]), -7, eje='y')
    v.nota((14, 14) if cod == 'EN2' else (14, -14), (24, 4) if cod == 'EN2' else (14, -16) if cod != 'EN1' else (-16, -14), 'Ø' + n(2 * agj(cod)[0][2], 1), ha='left' if cod != 'EN1' else 'right')
    if cod == 'EN2': v.nota(agj('EN2')[2][:2], (-34, -14), '4 × Ø22', ha='right')
    if cod == 'EN3': v.lin((-33, 72.7), (67, 72.7), c=RO, lw=1); v.nota((40, 80), (12, 6), 'apoyo del taco', RO)
L.titulo(362, 279, 'Corte por el pasador', 'escala 1:2'); v = L.vista(362 - 611 / 2, 163, .5); w = lambda Z: Z - 3000
for y0, y1, z0, z1, c, ec in ((571, 590, 3050, 3188.6, CH, '#111111'), (595, 620.4, 3000, 3165, ROJ, RO), (625, 650.4, 3060, 3205, ROJ, RO), (590, 625, 3172.7, 3188.6, '#f0c98a', RO)): v.rect(y0, w(z0), y1, w(z1), fc=c, ec=ec)
v.rect(555, w(3080), 666, w(3120), fc=MA, z=5)
for (a, b, d) in ((571, 590, -8), (590, 595, -18), (595, 620.4, -8), (620.4, 625, -18), (625, 650.4, -8)): v.cota((a, w(3000)), (b, w(3000)), d, eje='x')
v.cota((571, w(3100)), (571, w(3188.6)), 14, eje='y'); v.nota((580, w(3065)), (-12, -10), 'EN3', ha='right'); v.nota((608, w(3025)), (34, 0), 'EN1', RO); v.nota((640, w(3070)), (14, -8), 'EN2', RO); v.nota((612, w(3180)), (28, 4), 'taco', RO); v.nota((660, w(3100)), (6, 12), 'Ø40')
L.imagen(str(MC / 'pivote-hoy-propuesta.png'), 24, 14, 196)
L.notas(232, 140, ['1. Contornos: los del CAD (STEP de V8). Cambian los espesores y la altura de EN3; valen los DXF.', '2. EN1 conserva su lugar en el larguero y en la columna; cara exterior a 4,6 mm de EN2.', '    Las ranuras de los tubos pasan a 26 mm de ancho.', '3. EN2 apoya donde apoya hoy y crece hacia afuera. Salen sus dos nervios actuales.', '4. EN3 se corre 10 mm hacia adentro y sube recta 88,6 mm sobre el eje del pasador.', '5. Taco 15,88 × 100 × 35,4: filete de 8 mm arriba y abajo, contra EN3 y contra EN2.', '6. EN1: filete de 6 mm en todo el contacto con los tubos. E70, inspección visual.', '7. Pasador Ø40: se alarga para tomar 79,4 mm entre caras exteriores, con retención en las puntas.', '8. Los 4 bulones M20 10.9 de cada EN2 cambian de largo por la chapa de 25,4 mm.', '9. El giro de ±15° queda libre: la menor luz es de 3,7 mm, entre EN1 y el taco.', '10. Los agujeros se cortan antes de armar; se alinean con el pasador puesto.'])
L.guardar(H)

# 4. G6 del carro -------------------------------------------------------------------------------------------------------
g = next(x for x in json.loads((H.parents[1] / 'memorias/carro/datos/uniones.json').read_text())['cartelas'] if x['id'] == 'G6|N14|M169'); Q = np.array(g['P'])[:, 1:]; P = [(float(a - 652.5), float(b - 2833.15)) for a, b in Q]; pieza('G6-CARRO', P, 9.53)
L = Lamina('SCR-NR-04', 'Cartela G6 en 9,53 mm', ('Carro del redler: nudos NC-12 y NC-14. 4 piezas. Reemplaza a la G6 de 6,35 mm', 'Chapa 9,53 (3/8") F-24, IRAM-IAS U 500-42. Corte láser'))
L.titulo(130, 278, 'Pieza G6', 'escala 1:1, contorno del CAD sin cambios'); v = L.vista(75, 60, 1); v.pol(P, fc=ROJ, ec=RO)
X1, Y1 = max(p[0] for p in P), max(p[1] for p in P); v.cota((0, Y1), (X1, Y1), 6); v.cota((X1, 0), (X1, Y1), -10, eje='y'); v.cota((0, 0), (0, 116.85), 8, eje='y'); v.cota((0, 136.85), (0, Y1), 8, eje='y'); v.cota((0, 116.85), (0, 136.85), 18, eje='y'); v.cota((0, 0), (P[5][0], 0), -6); v.cota((X1, 0), (X1, P[6][1]), -20, eje='y'); v.nota((10, 126.85), (30, 0), 'muesca 10×45°')
v.nota((0, 50), (24, 8), 'borde a la columna o al larguero'); v.nota((0, 165), (24, 8), 'borde al larguero')
L.titulo(320, 262, 'HOY y PROPUESTA', ''); v = L.vista(265, 170, 1); v.rect(0, 0, 6.35, 80, fc=CH); v.rect(70, 0, 79.53, 80, fc=ROJ, ec=RO); v.cota((0, 80), (6.35, 80), 5); v.cota((70, 80), (79.53, 80), 5); L.a.text(268, 163, 'HOY', size=9, ha='center'); L.a.text(340, 163, 'PROPUESTA', size=9, ha='center', color=RO)
L.notas(235, 150, ['1. Solo cambia el espesor: 6,35 a 9,53 mm. El contorno es el del CAD V8.', '2. Los tubos ranurados que reciben la cartela llevan ranura de 9,53 + 1 mm.', '3. Filetes: 5 mm en tubos de 80×80 y 3 mm en tubos de 50×50.', '4. Motivo: con 6,35 mm la sección de la cartela en la punta del', '    tubo da 1,01 a fatiga. Con 9,53 mm da 0,46.', '5. Verificado en las memorias NC-12 y NC-14.']); L.guardar(H)

# 5. Asiento de 3/8" (M646 y M647) --------------------------------------------------------------------------------------
P = [(0, 0), (200, 0), (200, 150), (0, 150)]; PZ['P1B-38'] = (P, 9.525); dxf(H / 'P1B-38.dxf', P, [(100, 118, 11)]); step(H / 'P1B-38.step', P, 9.525, [(100, 118, 11)])
L = Lamina('SCR-NR-05', 'Asiento P1B en 9,53 mm', ('Unión cinta-puente: postes deslizantes M646 y M647. 2 piezas (1 por poste)', 'Chapa 9,53 (3/8") F-24, IRAM-IAS U 500-42. Corte láser'))
L.titulo(105, 278, 'Pieza P1B-38', 'escala 1:2'); v = L.vista(55, 180, .5); v.pol(P, fc=ROJ, ec=RO); v.circ((100, 118), 11, fc='white'); v.cota((0, 0), (200, 0), -10); v.cota((0, 0), (0, 150), 10, eje='y'); v.cota((0, 150), (100, 150), 8); v.cota((200, 118), (200, 150), -10, eje='y'); v.nota((104, 126), (34, 22), 'Ø22')
for k, (x0, tit, e, c) in enumerate(((95, 'HOY', 6.35, CH), (300, 'PROPUESTA', 9.525, ROJ))):
    L.titulo(x0, 146, tit, 'vista de costado, escala 1:2'); v = L.vista(x0 - 10, 104, .5)
    v.rect(-40, -90, 40, -e, fc=TU); v.rect(-50, -e, 100, 0, fc=c); v.rect(36.5, 0, 100, 19.05, fc=MA); v.rect(20, 19.05, 100, 31.75, fc=MA); v.lin((68, -40), (68, 50), ls='-.', lw=.6)
    v.cota((40, -40), (68, -40), -14, eje='x'); v.nota((-20, -60), (-16, -8), 'Poste 80×80', ha='right'); v.nota((-45, -e / 2), (-10, 12), 'Asiento ' + n(e, 2), ha='right', c=RO if k else '#333333'); v.nota((80, 28), (22, 10), 'Grapa y suplemento')
L.notas(205, 268, ['1. Igual al asiento P1B de los otros deslizantes; solo cambia el espesor, de 6,35 a 9,53 mm.', '2. El poste se corta 3,2 mm más corto para que la cara de arriba quede a la misma altura.', '3. El bulón sigue siendo M20×70: quedan 4,7 mm de rosca fuera de la tuerca.', '4. Mismo filete entre el asiento y el poste que en los otros deslizantes.', '5. Solo en M646 y M647: en los otros 18 deslizantes el asiento de 6,35 verifica (0,70 o menos).', '6. Efecto: la fatiga del asiento volado pasa de 1,96 a 0,90 (ISO 5049-1, caso I, curva K4).']); L.guardar(H)
