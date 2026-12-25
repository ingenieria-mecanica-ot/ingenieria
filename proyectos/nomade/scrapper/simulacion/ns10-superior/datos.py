"""Datos del caso para combinar.py: direccion de cada barra en ejes del modelo, diagonales, largo de cordones (mm, de mesh.py) y nudos de RISA."""
DIR = {'RIEL_C': (0, 0, 1), 'RIEL_L': (0, 0, -1), 'COL': (0, -1, 0), 'TRANS': (-1, 0, 0), 'PRATT': (0, -.689, -.725), 'CRUZV': (-.604, -.797, 0), 'CRUZH': (-.59, 0, -.807)}      # por direccion: en RISA hay barras con el rotulo de otro grupo (M632, M633)
DIAG = {'PRATT', 'CRUZV', 'CRUZH'}
# largo de cada cordon, de mesh.py (mm)
L = dict(w_G9_riel=160.5, w_G9_col=133.5, w_G1_trans=49, w_G1_col=81, w_G5_rala1=80.5, w_G5_rala2=37.5, w_G5_trans=79, w_RALA_riel=300, w_LLAVE_col=380, w_RP_alma=80, w_RP_rala=82, w_RP_ala=47, w_COL_riel=298, w_TRANS_RALA=298,
         w_PRATT=79.5, w_CRUZV=45, w_CRUZV_p=46.75, w_CRUZH=57.25, w_CRUZH_m=63.25)


def es_nudo(p): return abs(abs(p[0]) - 63) < 1 and abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1
