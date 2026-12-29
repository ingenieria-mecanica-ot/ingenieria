"""Hoja de lectura de NS-10 superior. Uso: python hoja_lectura.py <malla.npz> <salida.png>"""
import importlib.util as iu, sys
from pathlib import Path
s = iu.spec_from_file_location('figura_hoja', Path(__file__).resolve().parents[1] / 'hoja_lectura.py'); H = iu.module_from_spec(s); s.loader.exec_module(H)

CH = [('G9', (2, 1), (-1, -1), (.725, .689), 'w_PRATT', ('w_G9_riel_a', 'w_G9_col_a'), 'Chapa de la diagonal (G9)', ('riel HEB 120', 'columna 80×80'), (60, 40), 80),
      ('G5', (2, 0), (-1, -1), (.807, .59), 'w_CRUZH', (['w_G5_rala1_a', 'w_G5_rala2_a'], 'w_G5_trans_a'), 'Chapa de la cruz horizontal (G5)', ('chapa lateral del riel (R-ALA)', 'transversal 80×80'), (66.35, 40), 50),
      ('G1', (0, 1), (-1, -1), (.604, .797), 'w_CRUZV', ('w_G1_trans_a', 'w_G1_col_a'), 'Chapa de la cruz vertical (G1)', ('transversal 80×80', 'columna 80×80'), (40, 40), 50)]
H.figura(sys.argv[1], sys.argv[2], CH, lambda n: 4.75 if 'CRUZ' in n else 6.35)
