"""Pasa upi.json (cargas_ups.py I) al formato de cargas_nudos.py para «UP I». Uso: python upi_a_casos.py <upi.json> <salida.json>"""
import json, sys
from pathlib import Path
o = [dict(nombre=q['nombre'], pos=q['pos'], lc=q['lc'], motivo=q['motivo'], barras=[dict(barra=b, extremo='End', xn=.119 if b[-1] == 'A' else -.119, F=v['F'], M=[0., 0., 0.] if v['diagonal'] else v['M'])
     for b, v in q['barras'].items()]) for q in json.load(open(sys.argv[1])) if not q['solo_M']]      # solo_M: casos que gobiernan solo por el momento de una diagonal
json.dump(o, open(sys.argv[2], 'w'), ensure_ascii=False); print(len(o), 'casos')
