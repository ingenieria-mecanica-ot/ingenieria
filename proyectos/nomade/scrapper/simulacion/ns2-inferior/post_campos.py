"""Combina los desplazamientos unitarios (u.rmed) con los estados de estados_post.py. Uso: python post_campos.py <carpeta de la corrida> <estados.json> <salida.npz>"""
import json, sys
from pathlib import Path
import numpy as np
for p in (Path(__file__).parent, Path(__file__).resolve().parents[1] / 'ns10-superior'): sys.path.insert(0, str(p))
from reducir import cargar
x, con, pz, nom, u, k = cargar(sys.argv[1], sys.argv[1]); E = json.load(open(sys.argv[2]))
np.savez_compressed(sys.argv[3], **{e: sum(q * np.asarray(u[c]) for c, q in enumerate(v['q']) if q)[k].astype('f4') for e, v in E.items()}); print(sys.argv[3], x.shape)
