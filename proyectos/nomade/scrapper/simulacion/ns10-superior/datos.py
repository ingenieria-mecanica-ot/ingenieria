"""Datos del caso para combinar.py: direccion de cada barra en ejes del modelo, diagonales, largo de cordones (mm, de mesh.py) y nudos de RISA."""
DIR = {'RIEL_C': (0, 0, 1), 'RIEL_L': (0, 0, -1), 'COL': (0, -1, 0), 'TRANS': (-1, 0, 0), 'PRATT': (0, -.689, -.725), 'CRUZV': (-.604, -.797, 0), 'CRUZH': (-.59, 0, -.807)}      # por direccion: en RISA hay barras con el rotulo de otro grupo (M632, M633)
DIAG = {'PRATT', 'CRUZV', 'CRUZH'}
# largo de cada cordon, de mesh.py (mm)
L = dict(w_G9_riel=160.5, w_G9_col=133.5, w_G1_trans=49, w_G1_col=81, w_G5_rala1=80.5, w_G5_rala2=37.5, w_G5_trans=79, w_RALA_riel=300, w_LLAVE_col=380, w_RP_alma=80, w_RP_rala=81, w_RP_ala=47, w_COL_riel=298, w_TRANS_RALA=298,
         w_PRATT=79.5, w_CRUZV=46.5, w_CRUZV_p=47.75, w_CRUZH=59.25, w_CRUZH_m=63.25)


def es_nudo(p): return abs(abs(p[0]) - 63) < 1 and abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1


# para momento_cordon.py: centro, eje de largo (0 X, 1 Y, 2 Z) y largo de cada cordon recto; y anillos: centro, eje, medio lado a media garganta, perimetro
RECTOS = {}
T = 3.175
for z, q in ((1, "a"), (-1, "b")):
    RECTOS[f'w_G5_rala1_{q}']=((-66.35,z*T,-90.75),2,80.5); RECTOS[f'w_G5_rala2_{q}']=((-66.35,z*T,-170.75),2,37.5); RECTOS[f'w_G5_trans_{q}']=((-116.35,z*T,-40),0,79)
    RECTOS[f'w_G1_trans_{q}']=((-99.35,-40,z*T),0,49); RECTOS[f'w_G1_col_{q}']=((-40,-109,z*T),1,81); RECTOS[f'w_G9_riel_{q}']=((z*T,-60,-130.75),2,160.5); RECTOS[f'w_G9_col_{q}']=((z*T,-137.25,-40),1,133.5); RECTOS[f'w_RP_rala_{q}']=((-60,0,-200),1,81)
ANILLOS = {'w_COL_riel>RIEL': ((0, -63, 0), 1, 43, 298), 'w_TRANS_RALA>RALA': ((-69.35, 0, 0), 0, 43, 298)}
CHAPAS = ('G5', 'G1', 'G9', 'RP')

# para imagen.py: rotulos (texto, punto en ejes del modelo), titulo y encuadre
ROT = [('Riel HEB 120, lado del puente', (0, 60, -345)), ('Riel, lado de la unión central', (0, 60, 105)), ('Columna 80×80', (0, -430, 0)), ('Transversal 80×80', (-405, 0, 0)), ('Diagonal Pratt 80×80', (0, -295, -310)),
       ('Cruz vertical 50×50', (-240, -310, 0)), ('Cruz horizontal 50×50', (-232, 0, -315))]
TITULO = 'Nudo superior junto a la unión central (NS-10), completo: siete barras con los esfuerzos de RISA V23\nPistón, carro centrado, combinación 8 (caso I, con ν); fluencia de las chapas F-24: 235 MPa'
CENTRO, ESCALA = (95, -110, -150.), 385
