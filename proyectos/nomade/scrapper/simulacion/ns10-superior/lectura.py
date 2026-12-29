"""Lectura de NS-10 superior segun LECTURA.md: las chapas y los catetos de este nudo, con el lector de ../ns2-inferior/lectura.py.
Uso: python lectura.py <carpeta con malla.med y u.rmed> <carpeta con malla.npz y secciones.json> <salida.npz>"""
import importlib.util as iu, sys
from pathlib import Path
AQ = Path(__file__).resolve().parent; p = next(q for q in (AQ / 'lectura_base.py', AQ.parent / 'ns2-inferior/lectura.py') if q.exists())      # lectura_base.py: copia en la PC, todo en una carpeta
sys.path.insert(0, str(AQ)); s = iu.spec_from_file_location('lectura_base', p); L = iu.module_from_spec(s); s.loader.exec_module(L)

cateto = L.cateto = lambda w: 4.75 if 'CRUZ' in w else 6.35                # D-146, igual que en mesh.py
CH = L.CH = {'G9': ((2, 1), (-1, -1), (.725, .689), 40, 'w_PRATT', ('w_G9_riel_a', 'w_G9_col_a'), (60, 40)),
             'G5': ((2, 0), (-1, -1), (.807, .59), 25, 'w_CRUZH', (['w_G5_rala1_a', 'w_G5_rala2_a'], 'w_G5_trans_a'), (66.35, 40)),
             'G1': ((0, 1), (-1, -1), (.604, .797), 25, 'w_CRUZV', ('w_G1_trans_a', 'w_G1_col_a'), (40, 40))}
if __name__ == '__main__': L.main()
