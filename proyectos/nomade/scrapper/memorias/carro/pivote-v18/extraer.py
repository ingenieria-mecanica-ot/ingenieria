"""Esfuerzos de extremo de la RISA V18 (rígida R y articulada A, 74 combinaciones) que usan pivote.py y travesano.py -> esfuerzos_v18.json, tal como salen del reporte.
Reportes: Drive 10.04-Carro Redler/RISA/_Archivo/V18_en_revision. Uso: python3 extraer.py "<rígida>.txt.xz" "<articulada>.txt.xz" """
import sys, json, pickle
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parents[1] / 'puente/lib')); import risa
LC = pickle.load(open(A.parent / 'datos/lc.pkl', 'rb')); o = {}
for k, f in zip('RA', sys.argv[1:3]):
    d = risa._parse(Path(f)); assert len(d['LC']) == 74
    o[k] = [[LC[l].strip(' "'), m, e, *(float(x) for x in d['E'][(l, m, e)])] for l in d['LC'] for m, e in (('RPD', 'I'), ('RPI', 'I'), ('TP1', 'I'), ('TP1', 'J'), ('M131', 'I'), ('M132', 'I'))]
    o[k + '_larguero'] = {LC[l].strip(' "'): {m: [[float(x) for x in s] for s in d['S'][m][i]] for m in ('M14', 'M16')} for i, l in enumerate(d['LC'])}
    o[k + '_bridas'] = [[LC[l].strip(' "'), l, m, e, *(float(x) for x in d['E'][(l, m, e)])] for l in d['LC'] for m in ('M5', 'M6', 'M21', 'M22', 'M120', 'M121', 'M169', 'M170', 'M171', 'M172') for e in 'IJ']
(A / 'esfuerzos_v18.json').write_text(json.dumps(o))
