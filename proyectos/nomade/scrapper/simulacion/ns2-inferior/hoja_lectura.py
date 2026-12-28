"""Hoja de lectura de NS-2. Uso: python hoja_lectura.py <malla.npz> <salida.png>"""
import importlib.util as iu, sys
from pathlib import Path
s = iu.spec_from_file_location('figura_hoja', Path(__file__).resolve().parents[1] / 'hoja_lectura.py'); H = iu.module_from_spec(s); s.loader.exec_module(H)

CH = [('G8P', (2, 1), (1, 1), (.725, .689), 'w_PRATT_P', ('w_G8P_riel_a', 'w_G8P_col_a'), 'Chapa de la diagonal (G8)', ('larguero 120×120', 'columna 50×50'), (60, 25), 80),
      ('G5P', (2, 0), (1, -1), (.807, .59), 'w_CRUZH_P', ('w_G5P_riel_a', 'w_G5P_trans_a'), 'Chapa de la cruz horizontal (G5)', ('larguero 120×120', 'transversal 80×80'), (60, 40), 50),
      ('G4', (0, 1), (-1, 1), (.61, .793), 'w_CRUZV', ('w_G4_trans_a', 'w_G4_col_a'), 'Chapa de la cruz vertical (G3)', ('transversal 80×80', 'columna 50×50'), (40, 25), 50)]
H.figura(sys.argv[1], sys.argv[2], CH, lambda n: 4.75 if 'col' in n or 'CRUZ' in n else 6.35)
