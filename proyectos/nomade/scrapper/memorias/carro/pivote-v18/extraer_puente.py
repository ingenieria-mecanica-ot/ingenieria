"""Esfuerzos del carro dentro del puente (RISA V28 Piston, 7 posiciones, 125 combinaciones) -> esfuerzos_v28.json, con el mismo formato que esfuerzos_v18.json.
Cada letra es una posición; no se mezclan posiciones. Entrada: carro_v28_piston.pkl, que arma ../../_cargas-v27/extracto_carro.py desde los reportes de Drive 10.03-Scrapper/RISA/V_Actual.
Uso: python3 extraer_puente.py carro_v28_piston.pkl"""
import sys, json, pickle
from pathlib import Path
d = pickle.load(open(sys.argv[1], 'rb')); assert len(d) == 7; o = {'posiciones': dict(zip('abcdefg', d))}
for q, p in o['posiciones'].items():
    r = d[p]; n = {l: r['nombres'][l].strip(' "') for l in r['LC']}; b = r['barras']; assert len(set(n.values())) == 125
    o[q] = [[n[l], m, e, *map(float, r['E'][(l, b[m], e)])] for l in r['LC'] for m, e in (('RPD', 'I'), ('RPI', 'I'), ('TP1', 'I'), ('TP1', 'J'))]
    o[q + '_larguero'] = {n[l]: {m: [[float(x) for x in s] for s in r['S'][b[m]][i]] for m in ('M14', 'M16')} for i, l in enumerate(r['LC'])}
(Path(__file__).resolve().parent / 'esfuerzos_v28.json').write_text(json.dumps(o))
