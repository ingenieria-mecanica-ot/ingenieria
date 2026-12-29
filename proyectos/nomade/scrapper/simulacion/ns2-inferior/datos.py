"""Datos del caso para los scripts de ../ns10-superior: direccion de cada barra en ejes del modelo, diagonales, largo de cordones (mm, de mesh.py) y nudos de RISA."""
DIR = {'RIEL_C': (0, 0, 1), 'RIEL_L': (0, 0, -1), 'COL': (0, 1, 0), 'TRANS': (-1, 0, 0), 'PRATT_P': (0, .689, .725), 'PRATT_M': (0, .689, -.725),
       'CRUZV': (-.61, .793, 0), 'CRUZH_P': (-.59, 0, .807), 'CRUZH_M': (-.59, 0, -.807)}
DIAG = set(DIR) - {'RIEL_C', 'RIEL_L', 'COL', 'TRANS'}
L = dict(w_G4_trans=46, w_G4_col=69, w_COL_riel=183.6, w_TRANS_riel=298, w_CRUZV_p=53.25, w_CRUZV_m=55)
for s in 'PM': L.update({f'w_G8{s}_riel': 175.5, f'w_G8{s}_col': 133.5, f'w_G5{s}_riel': 139, f'w_G5{s}_trans': 79, f'w_PRATT_{s}': 79.5, f'w_CRUZH_{s}': 53.5})


def es_nudo(p): return 2000 < abs(p[0]) < 8300 and abs(p[1] - 250) < 1 and abs(abs(p[2]) - 750) < 1


# para momento_cordon.py: centro, eje de largo (0 X, 1 Y, 2 Z) y largo de cada cordon recto; y anillos: centro, eje, medio lado a media garganta, perimetro
RECTOS = {}
for z, q in ((1, 'a'), (-1, 'b')):
    z *= 3.175; RECTOS.update({f'w_G4_trans_{q}': ((-91.5, 40, z), 0, 46), f'w_G4_col_{q}': ((-25, 103, z), 1, 69)})
    for n, s in (('P', 1), ('M', -1)):
        RECTOS.update({f'w_G8{n}_riel_{q}': ((z, 60, s * 123.25), 2, 175.5), f'w_G8{n}_col_{q}': ((z, 137.25, s * 25), 1, 133.5),
                       f'w_G5{n}_riel_{q}': ((-60, z, s * 120), 2, 139), f'w_G5{n}_trans_{q}': ((-110, z, s * 40), 0, 79)})
ANILLOS = {'w_COL_riel>RIEL': ((0, 63, 0), 1, 28, 183.6), 'w_TRANS_riel>RIEL': ((-63, 0, 0), 0, 43, 298)}
CHAPAS = ('G8P', 'G8M', 'G5P', 'G5M', 'G4')

# para imagen.py: rotulos (texto, punto en ejes del modelo), titulo y encuadre
ROT = [('Larguero 120×120', (0, -60, -395)), ('Columna 50×50', (0, 430, 0)), ('Transversal 80×80', (-405, 0, 0)), ('Diagonal Pratt 80×80', (0, 295, -310)), ('Diagonal Pratt 80×80 (2)', (0, 295, 310)),
       ('Cruz vertical 50×50', (-240, 310, 0)), ('Cruz horizontal 50×50', (-232, 0, -315)), ('Cruz horizontal 50×50 (2)', (-232, 0, 315))]
TITULO = 'Nudo inferior intermedio (NS-2), completo: nueve barras con los esfuerzos de RISA V23'
CENTRO, ESCALA = (95, 110, 0.), 470
