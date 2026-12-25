"""Datos del caso para combinar.py: direccion de cada barra en ejes del modelo, diagonales, largo de cordones (mm, de mesh.py) y nudos de RISA."""
DIR = {'RIEL_C': (0, 0, 1), 'RIEL_L': (0, 0, -1), 'COL': (0, -1, 0), 'TRANS': (-1, 0, 0), 'PRATT_P': (0, -.689, .725), 'PRATT_M': (0, -.689, -.725),
       'CRUZV': (-.604, -.797, 0), 'CRUZH_P': (-.59, 0, .807), 'CRUZH_M': (-.59, 0, -.807)}
DIAG = set(DIR) - {'RIEL_C', 'RIEL_L', 'COL', 'TRANS'}
L = dict(w_RALA_riel=500, w_G4_trans=40.4, w_G4_col=70, w_RP_alma=80, w_RP_rala=82, w_RP_ala=47, w_COL_riel=4 * 30.95 + 2 * 3.1416 * 9.525, w_TRANS_RALA=4 * 54.6 + 2 * 3.1416 * 12.7,
         w_CRUZV_p=46.75, w_CRUZV_m=45, w_CRUZH_P_p=63.25, w_CRUZH_P_m=57.25, w_CRUZH_M_p=57.25, w_CRUZH_M_m=63.25)
for s in 'PM': L.update({f'w_G8{s}_riel': 175.5, f'w_G8{s}_col': 133.5, f'w_G5{s}_rala1': 80.5, f'w_G5{s}_rala2': 37.5, f'w_G5{s}_trans': 79, f'w_PRATT_{s}': 79.5})


def es_nudo(p): return 2000 < abs(p[0]) < 8300 and abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1
