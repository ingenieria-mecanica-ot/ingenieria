"""Datos del caso para combinar.py: direccion de cada barra en ejes del modelo, diagonales, largo de cordones (mm, de mesh.py) y nudos de RISA."""
DIR = {'RIEL_C': (0, 0, 1), 'RIEL_L': (0, 0, -1), 'COL': (0, -1, 0), 'TRANS': (-1, 0, 0), 'PRATT_P': (0, -.689, .725), 'PRATT_M': (0, -.689, -.725),
       'CRUZV': (-.604, -.797, 0), 'CRUZH_P': (-.59, 0, .807), 'CRUZH_M': (-.59, 0, -.807)}
DIAG = set(DIR) - {'RIEL_C', 'RIEL_L', 'COL', 'TRANS'}
L = dict(w_RALA_riel=500, w_G4_trans=40.4, w_G4_col=70, w_RP_alma=80, w_RP_rala=82, w_RP_ala=47, w_COL_riel=4 * 30.95 + 2 * 3.1416 * 9.525, w_TRANS_RALA=4 * 54.6 + 2 * 3.1416 * 12.7,
         w_CRUZV_p=46.75, w_CRUZV_m=45, w_CRUZH_P_p=63.25, w_CRUZH_P_m=57.25, w_CRUZH_M_p=57.25, w_CRUZH_M_m=63.25)
for s in 'PM': L.update({f'w_G8{s}_riel': 175.5, f'w_G8{s}_col': 133.5, f'w_G5{s}_rala1': 80.5, f'w_G5{s}_rala2': 37.5, f'w_G5{s}_trans': 79, f'w_PRATT_{s}': 79.5})


def es_nudo(p): return 2000 < abs(p[0]) < 8300 and abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1


# para momento_cordon.py: centro, eje de largo (0 X, 1 Y, 2 Z) y largo de cada cordon recto; y anillos: centro, eje, medio lado a media garganta, perimetro
RECTOS = {}
for z, q in ((1, 'a'), (-1, 'b')):
    z *= 3.175; RECTOS.update({f'w_G4_trans_{q}': ((-95.05, -40, z), 0, 40.4), f'w_G4_col_{q}': ((-25, -103.5, z), 1, 70), f'w_RP_rala_{q}': ((-60, 0, z), 1, 82)})
    for n, s in (('P', 1), ('M', -1)):
        RECTOS.update({f'w_G8{n}_riel_{q}': ((z, -60, s * 123.25), 2, 175.5), f'w_G8{n}_col_{q}': ((z, -137.25, s * 25), 1, 133.5), f'w_G5{n}_trans_{q}': ((-116.35, z, s * 40), 0, 79),
                       f'w_G5{n}_rala1_{q}': ((-66.35, z, s * 90.75), 2, 80.5), f'w_G5{n}_rala2_{q}': ((-66.35, z, s * 170.75), 2, 37.5)})
ANILLOS = {'w_COL_riel>RIEL': ((0, -63, 0), 1, 28, 183.6), 'w_TRANS_RALA>RALA': ((-69.35, 0, 0), 0, 43, 298)}
CHAPAS = ('G8P', 'G8M', 'G5P', 'G5M', 'G4', 'RP')

# para imagen.py: rotulos (texto, punto en ejes del modelo), titulo y encuadre
ROT = [('Riel HEB 120', (0, 60, -395)), ('Columna 50×50', (0, -430, 0)), ('Transversal 80×80', (-405, 0, 0)), ('Diagonal Pratt 80×80 (la más cargada)', (0, -295, -310)), ('Diagonal Pratt 80×80', (0, -295, 310)),
       ('Cruz vertical 50×50', (-240, -310, 0)), ('Cruz horizontal 50×50', (-232, 0, -315)), ('Cruz horizontal 50×50 (2)', (-232, 0, 315)), ('Rueda del carro', (0, 60, 0))]
TITULO = 'Nudo superior intermedio (NS-1), completo: nueve barras y la rueda del carro, con los esfuerzos de RISA V23\nTensores, carro en DERECHA, nudo N35, combinación 8 (caso I, con ν); fluencia de las chapas F-24: 235 MPa'
CENTRO, ESCALA = (95, -110, 0.), 470
