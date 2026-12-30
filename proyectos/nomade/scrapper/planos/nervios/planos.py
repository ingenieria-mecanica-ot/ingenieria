"""Planos de los nervios y refuerzos (PDF A3, DXF 1:1 y STEP). Uso: python3 planos.py"""
import math, json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon as Poly, box
from lamina import Lamina, dxf, step, eje, n, NE, RO, AZ
H = Path(__file__).resolve().parent; V = '/mnt/project-files/scrapper'; ROJ, CH, TU, MA = '#e6a3a3', '#f3dcae', '#c3cbd3', '#a9c9b4'
PZ = {}


def pieza(cod, P, t, ag=()): PZ[cod] = (P, t); dxf(H / f'{cod}.dxf', P, ag); step(H / f'{cod}.step', P, t)


# 1. BLT-G3 -------------------------------------------------------------------------------------------------------------
P = [(0, -10), (10, 0), (120, 0), (120, -20), (20, -60), (0, -60)]; pieza('BLT-G3', P, 12.7)
L = Lamina('SCR-NR-01', 'Nervio BLT-G3', ('Puente: brida BLT-G a la testera. 8 piezas iguales (2 por brida, 4 bridas)', 'Chapa 12,7 (1/2") F-24, IRAM-IAS U 500-42. Corte láser'), 'Rev. 1   29/12/2026')
L.titulo(110, 278, 'Pieza BLT-G3', 'escala 1:1'); v = L.vista(50, 262, 1); v.pol(P, fc=ROJ, ec=RO); v.cota((0, 0), (120, 0), 5); v.cota((0, -60), (0, 0), 8, eje='y'); v.cota((0, -60), (20, -60), -6); v.cota((0, -10), (0, 0), 16, eje='y'); v.cota((120, -20), (120, 0), -8, eje='y'); v.cota((0, 0), (15, 0), -20 + 14, eje='x') if 0 else v.nota((5, -5), (28, -14), 'chaflán 10×10'); v.nota((60, 0), (30, -34), 'borde al larguero'); v.nota((0, -40), (22, -36), 'borde a la placa BLT-G')
L.titulo(110, 178, 'Ubicación, vista desde el puente', 'escala 1:3'); v = L.vista(62, 62, 1 / 3); v.rect(0, 0, 300, 325, fc=CH); c = (150, 125); v.rect(90, 65, 210, 185, fc=TU); v.rect(96.35, 71.35, 203.65, 178.65, fc='white', lw=.6); v.rect(143.65, 185, 156.35, 315, fc=MA); v.rect(210, 118.65, 290, 131.35, fc=MA)
v.rect(143.65, 5, 156.35, 65, fc=RO); v.rect(30, 118.65, 90, 131.35, fc=RO); v.cota((0, 0), (143.65, 0), -6); v.cota((156.35, 0), (300, 0), -6); v.cota((0, 0), (0, 118.65), 6, eje='y'); v.cota((0, 125), (30, 125), 72, eje='x'); v.nota((40, 128), (-20, 24), 'BLT-G3', RO, 'right'); v.nota((154, 25), (56, 6), 'BLT-G3', RO); v.nota((250, 125), (30, 12), 'G1'); v.nota((150, 280), (45, 8), 'G2'); a = L.a; a.text(*v.p((150, 125)), 'Larguero\n120×120', size=7, ha='center', va='center')
L.imagen(f'{V}/ua5-nervios/UA5-nervios-HOY-PROPUESTA.png', 200, 160, 205, (.08, .02, .95, .52))
L.notas(205, 150, ['1. El nervio del costado va del lado opuesto a la cartela G1: en las bridas espejadas cambia de mano.', '2. Soldadura: filete de 6 mm a los dos lados, en los dos bordes (placa y larguero), continuo.', '    Chaflán de 10×10 en el rincón; salida a 90° de 20 mm en cada extremo.', '3. Electrodo E70. Inspección visual del 100 %.', '4. Luz medida a la arandela más cercana: 20 mm.', '5. Medidas de la placa sacadas del STEP; la cota se toma desde los bordes de la placa BLT-G.', '6. Verificado con RISA V28 (barrido_nervio.py): nervio y placa, resistencia 0.63 y fatiga 0.68.']); L.guardar(H)

# 2. NS-7 ---------------------------------------------------------------------------------------------------------------
P = [(10, 0), (100, 0), (100, 25), (0, 25), (0, 10)]; pieza('NS7-G6-N', P, 6.35)
L = Lamina('SCR-NR-02', 'Nervio NS7-G6-N', ('Puente: chapa G6 del nudo NS-7. 4 piezas (1 por cara, 2 chapas)', 'Planchuela 25×6,35 F-24, IRAM-IAS U 500-42'), 'Rev. 1   29/12/2026')
L.titulo(110, 278, 'Pieza NS7-G6-N', 'escala 1:1'); v = L.vista(60, 236, 1); v.pol(P, fc=ROJ, ec=RO); v.cota((0, 25), (100, 25), 5); v.cota((0, 0), (0, 25), 8, eje='y'); v.nota((0, 17), (-14, -30), 'punta a la columna'); v.nota((5, 5), (14, -24), 'chaflán 10×10'); v.nota((60, 0), (14, -16), 'borde a la chapa G6')
L.titulo(110, 206, 'Ubicación, vista de costado', 'escala 1:3'); v = L.vista(75, 70, 1 / 3); G = [(80, 20), (80, 362), (89.5, 371), (110, 371), (210, 151), (210, 40), (94, 8)]
v.rect(-20, 371, 100, 382, fc=TU); v.rect(0, -20, 80, 371, fc=TU); v.pol([(80, 8), (80, 362), (89.5, 371), (110, 371), (208, 152), (208, 40), (94, 8)], fc=CH); y = 371 - 168; v.rect(80, y - 3.2, 180, y + 3.2, fc=RO); v.cota((0, y), (0, 371), 8, '168', 'y'); v.cota((80, y), (180, y), -8, '100', 'x'); v.nota((40, 60), (-22, 0), 'Columna\n80×80', ha='right'); v.nota((150, 90), (30, 0), 'Chapa G6'); v.nota((170, y), (26, 10), 'NS7-G6-N, uno por cara', RO); v.nota((60, 377), (40, 6), 'Riel HEB 120, ala inferior')
L.imagen(f'{V}/nudos-ns7/NS7-chapa-G6.png', 222, 162, 165, (0, .03, .56, .92))
L.notas(205, 150, ['1. Nervio horizontal, perpendicular a la chapa G6, uno en cada cara a la misma altura.', '2. Altura: eje del nervio a 168 mm bajo el ala inferior del riel HEB.', '3. Soldadura: filete de 6 mm a los dos lados contra la chapa G6 y en todo el contorno contra la columna.', '4. Electrodo E70. Inspección visual del 100 %.', '5. Función: apoya la chapa contra el pandeo y parte su tramo libre de 169 mm en dos de 85 mm.', '6. Verificado en la memoria NS-7: con los nervios la chapa queda en 0,83.']); L.guardar(H)

# 3. Pivote del redler: EN1, EN2 y pasador soldado --------------------------------------------------------------------------
PV = json.loads((H.parents[1] / 'memorias/carro/datos/contornos_pivote.json').read_text()); MC = H.parents[1] / 'memorias/carro/lib'
loc = lambda k: [(a - 750, b - 3100) for a, b in PV[k]['P']]; agj = lambda k: [(a - 750, b - 3100, r if r < 15 else 25.5) for a, b, r in PV[k]['ag']]      # el agujero del pasador pasa a 51
E1, E2 = loc('EN1'), loc('EN2')
pieza('EN1', E1, 25.4, agj('EN1')); pieza('EN2', E2, 25.4, agj('EN2')); pieza('ARANDELA-PIVOTE', [(37.5 * math.cos(k * math.pi / 60), 37.5 * math.sin(k * math.pi / 60)) for k in range(120)], 4.76, [(0, 0, 25.5)])
eje(H / 'PASADOR-PIVOTE.step', ((49.5, 42), (73.3, 50)), (8, 8))
L = Lamina('SCR-NR-03', 'Pivote del redler: EN1, EN2 y pasador', ('Carro del redler, nudo NC-14: un juego por pivote, 2 pivotes (mano derecha e izquierda)', 'EN1 y EN2: chapa 25,4 (1") F-36. Pasador: redondo 50, Fy 225 mín. Arandelas: 4,76 F-24'))
def ext(P): q = np.array(P); return q.min(0), q.max(0)
for cod, P, ox, oy in (('EN1', E1, 97, 214), ('EN2', E2, 180, 176)):
    a, b = ext(P); L.titulo(ox + .25 * (a[0] + b[0]) / 2, 279, cod, 'chapa 25,4 F-36, escala 1:4'); v = L.vista(ox, oy, .25); v.pol(P, fc=ROJ, ec=RO)
    for x0, y0, r in agj(cod): v.circ((x0, y0), r, fc='white', z=3)
    v.cota((a[0], a[1]), (b[0], a[1]), -8, eje='x'); v.cota((a[0], a[1]), (a[0], b[1]), 9, eje='y'); v.cota((b[0], 0), (b[0], a[1]), -7, eje='y')
    if cod == 'EN1': v.nota((-18, -18), (-14, -14), 'Ø51', ha='right')
    else: v.circ((0, 0), 37.5, ls='--', lw=.8, ec=RO, z=3); v.nota((18, -18), (14, -23), 'Ø51, chaflán 12 a 45°'); v.nota(agj('EN2')[2][:2], (-34, -14), '4 × Ø22', ha='right')
L.titulo(262, 279, 'Pasador', 'redondo 50 soldable, escala 1:2'); v = L.vista(262 - 601.4 / 2, 236, .5)
v.rect(540, -21, 589.5, 21, fc=MA); v.rect(589.5, -25, 662.8, 25, fc=MA); v.lin((534, 0), (669, 0), ls='-.', lw=.6); v.lin((540, -18.5), (589.5, -18.5), lw=.5); v.lin((540, 18.5), (589.5, 18.5), lw=.5); v.circ((548, 0), 4, fc='white', z=4)
v.cota((540, -25), (589.5, -25), -9, eje='x'); v.cota((540, -25), (662.8, -25), -18, eje='x'); v.cota((662.8, -25), (662.8, 25), -8, eje='y'); v.nota((584, 21), (8, 9), 'M42×4,5'); v.nota((549, 3), (-3, 20), 'Ø8 a 8 de la punta')
L.titulo(342, 279, 'Corte por el pasador', 'escala 1:2'); v = L.vista(342 - 601.4 / 2, 211, .5); w = lambda Z: Z - 3100
v.rect(595, -90, 620.4, 49.5, fc=ROJ, ec=RO); v.pol([(625.4, -50), (650.8, -50), (650.8, 110), (625.4, 110)], fc=ROJ, ec=RO); v.rect(609.5, 97, 625.4, 110, fc=TU)
v.rect(540, -21, 589.5, 21, fc=MA, z=5); v.rect(589.5, -25, 662.8, 25, fc=MA, z=5); v.rect(555.5, -36, 589.5, 36, fc='#d5d9dc', z=6)
for s in (1, -1):
    v.pol([(625.4, 25 * s), (625.4, 37.5 * s), (637.4, 25.5 * s), (637.4, 25 * s)], fc=NE, z=6); v.pol([(650.8, 25 * s), (650.8, 35 * s), (660.8, 25 * s)], fc=NE, z=6)
    for y0 in (590, 620.5): v.rect(y0, min(25.5 * s, 37.5 * s), y0 + 4.76, max(25.5 * s, 37.5 * s), fc='#f0c98a', z=5)
for (a, b, d) in ((595, 620.4, -8), (620.4, 625.4, -18), (625.4, 650.8, -8)): v.cota((a, -90), (b, -90), d, eje='x')
v.nota((605, -75), (-24, 0), 'EN1', RO, ha='right'); v.nota((640, 95), (18, 4), 'EN2', RO); v.nota((612, 104), (-22, 0), 'placa del redler', ha='right'); v.nota((562, 33), (-3, 11), 'tuerca M42', ha='right'); v.nota((592, -34), (-14, -12), 'arandela', ha='right')
v.filete((655, 30), (14, 13), 'z10', L=22); v.chaflan((630, -30), (17, -24), 's9', L=22); L.a.text(372, 165, 'chaflán 12 a 45°', size=7.5)
L.imagen(str(MC / 'pivote-hoy-propuesta.png'), 24, 14, 196)
L.notas(232, 132, ['1. Contornos: los del CAD (STEP de V8); valen los DXF. Cambian el espesor y el agujero del pasador.', '2. EN1: cara interior a 595 mm del plano medio del carro. Las ranuras de los tubos pasan a 26 mm.', '3. EN1: filete de 6 mm en todo el contacto con los tubos. E70, inspección visual.', '4. EN2 apoya donde apoya hoy y crece hacia afuera. Salen EN3, el taco y los nervios de EN2.', '5. Pasador y chaflán de EN2: mecanizados por un tercero. El DXF de EN2 no trae el chaflán.', '    Se suelda en banco, a escuadra: chaflán con garganta mínima de 9 mm, al ras; después el filete.', '6. Montaje: EN2 con su pasador entra desde afuera por EN1, con una arandela entre las dos chapas.', '    Después se aprietan los bulones de EN2; adentro van la otra arandela, la tuerca y la chaveta.', '7. La tuerca apoya en el escalón del pasador y no aprieta a EN1: el redler gira libre. Engrasar el pasador al montar.', '8. Bulones de EN2: 4 M20×70 10.9 por placa, apretados a 179 kN.'])
L.guardar(H)

# 4. G6 del carro -------------------------------------------------------------------------------------------------------
g = next(x for x in json.loads((H.parents[1] / 'memorias/carro/datos/uniones.json').read_text())['cartelas'] if x['id'] == 'G6|N14|M169'); Q = np.array(g['P'])[:, 1:]; P = [(float(a - 652.5), float(b - 2833.15)) for a, b in Q]; pieza('G6-CARRO', P, 9.53)
L = Lamina('SCR-NR-04', 'Cartela G6 en 9,53 mm', ('Carro del redler: nudos NC-12 y NC-14. 4 piezas. Reemplaza a la G6 de 6,35 mm', 'Chapa 9,53 (3/8") F-24, IRAM-IAS U 500-42. Corte láser'))
L.titulo(130, 278, 'Pieza G6', 'escala 1:1, contorno del CAD sin cambios'); v = L.vista(75, 60, 1); v.pol(P, fc=ROJ, ec=RO)
X1, Y1 = max(p[0] for p in P), max(p[1] for p in P); v.cota((0, Y1), (X1, Y1), 6); v.cota((X1, 0), (X1, Y1), -10, eje='y'); v.cota((0, 0), (0, 116.85), 8, eje='y'); v.cota((0, 136.85), (0, Y1), 8, eje='y'); v.cota((0, 116.85), (0, 136.85), 18, eje='y'); v.cota((0, 0), (P[5][0], 0), -6); v.cota((X1, 0), (X1, P[6][1]), -20, eje='y'); v.nota((10, 126.85), (30, 0), 'muesca 10×45°')
v.nota((0, 50), (24, 8), 'borde a la columna o al larguero'); v.nota((0, 165), (24, 8), 'borde al larguero')
L.titulo(320, 262, 'HOY y PROPUESTA', ''); v = L.vista(265, 170, 1); v.rect(0, 0, 6.35, 80, fc=CH); v.rect(70, 0, 79.53, 80, fc=ROJ, ec=RO); v.cota((0, 80), (6.35, 80), 5); v.cota((70, 80), (79.53, 80), 5); L.a.text(268, 163, 'HOY', size=9, ha='center'); L.a.text(340, 163, 'PROPUESTA', size=9, ha='center', color=RO)
L.notas(235, 150, ['1. Solo cambia el espesor: 6,35 a 9,53 mm. El contorno es el del CAD V8.', '2. Los tubos ranurados que reciben la cartela llevan ranura de 9,53 + 1 mm.', '3. Filetes: 5 mm en tubos de 80×80 y 3 mm en tubos de 50×50.', '4. Motivo: con 6,35 mm la sección de la cartela en la punta del', '    tubo da 1,01 a fatiga. Con 9,53 mm da 0,46.', '5. Verificado en las memorias NC-12 y NC-14.']); L.guardar(H)

# 5. Asiento de 1/2" (M646 y M647) --------------------------------------------------------------------------------------
P = [(0, 0), (200, 0), (200, 150), (0, 150)]; PZ['P1B-12'] = (P, 12.7); dxf(H / 'P1B-12.dxf', P, [(100, 118, 11)]); step(H / 'P1B-12.step', P, 12.7, [(100, 118, 11)])
L = Lamina('SCR-NR-05', 'Asiento P1B en 12,7 mm', ('Unión cinta-puente: postes deslizantes M646 y M647. 2 piezas (1 por poste)', 'Chapa 12,7 (1/2") F-24, IRAM-IAS U 500-42. Corte láser'))
L.titulo(105, 278, 'Pieza P1B-12', 'escala 1:2'); v = L.vista(55, 180, .5); v.pol(P, fc=ROJ, ec=RO); v.circ((100, 118), 11, fc='white'); v.cota((0, 0), (200, 0), -10); v.cota((0, 0), (0, 150), 10, eje='y'); v.cota((0, 150), (100, 150), 8); v.cota((200, 118), (200, 150), -10, eje='y'); v.nota((104, 126), (34, 22), 'Ø22')
for k, (x0, tit, e, c) in enumerate(((95, 'HOY', 6.35, CH), (300, 'PROPUESTA', 12.7, ROJ))):
    L.titulo(x0, 146, tit, 'vista de costado, escala 1:2'); v = L.vista(x0 - 10, 104, .5)
    v.rect(-40, -90, 40, -e, fc=TU); v.rect(-50, -e, 100, 0, fc=c); v.rect(36.5, 0, 100, 19.05, fc=MA); v.rect(20, 19.05, 100, 31.75, fc=MA); v.lin((68, -40), (68, 50), ls='-.', lw=.6)
    v.cota((40, -40), (68, -40), -14, eje='x'); v.nota((-20, -60), (-16, -8), 'Poste 80×80', ha='right'); v.nota((-45, -e / 2), (-10, 12), 'Asiento ' + n(e, 2), ha='right', c=RO if k else '#333333'); v.nota((80, 28), (22, 10), 'Grapa y suplemento')
L.notas(205, 268, ['1. Igual al asiento P1B de los otros deslizantes; solo cambia el espesor, de 6,35 a 12,7 mm.', '2. El poste se corta 6,35 mm más corto para que la cara de arriba quede a la misma altura.', '3. El bulón pasa de M20×70 a M20×75, para dejar la misma rosca fuera de la tuerca.', '4. Mismo filete entre el asiento y el poste que en los otros deslizantes.', '5. Solo en M646 y M647: en los otros 18 deslizantes el asiento de 6,35 verifica (0,77 o menos).', '6. Efecto: la fatiga del asiento volado pasa de 2,51 a 0,65 (ISO 5049-1, caso I, curva K4).']); L.guardar(H)
