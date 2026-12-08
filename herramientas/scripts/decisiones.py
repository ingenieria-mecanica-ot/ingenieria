import re, sys
from pathlib import Path
root = Path(sys.argv[1])
MES = {'ene':1,'feb':2,'mar':3,'abr':4,'may':5,'jun':6,'jul':7,'ago':8,'sep':9,'oct':10,'nov':11,'dic':12}
rows = []
for f in ['registro-proyecto-sep-dic-2026.md', 'registro-uniones-dic-2026.md']:
    for n, line in enumerate((root/'memoria-inicial'/f).read_text(encoding='utf-8').splitlines(), 1):
        if not line.startswith('- [stated]'): continue
        txt = line[len('- [stated] '):]
        if not re.search(r'\((?:[^)]*[,–] )?(decisi[oó]n|definido)', txt) and 'decisión' not in txt.split(':')[0]:
            continue
        m = re.match(r'(?:(\d{1,2})(?:[–-]\d{1,2})? )?(\w{3})\w* 2026', txt) or re.match(r'(\d{1,2})?\s*(\w{3})\w* 2026', txt)
        dia, mes = (m.group(1), m.group(2).lower()) if m else (None, None)
        fecha = f"2026-{MES.get(mes,0):02d}-{int(dia):02d}" if dia and mes in MES else (f"2026-{MES[mes]:02d}" if mes in MES else "2026")
        head, _, body = txt.partition(': ')
        tema = re.search(r'\(([^)]*)\)', head)
        tema = tema.group(1) if tema else ''
        tema = re.sub(r'(,\s*)?(decisi[oó]n(es)?( final| posterior)?|definido|reemplaza[^,]*)(,\s*)?', ' ', tema).strip(' ,') or '—'
        reemp = 'reemplaza (ver texto)' if 'reemplaza' in txt else ''
        if tema in ('—',''):
            KW=[('orugas','configuración del puente'),('accionamientos','traslación'),('antivuelco','traslación'),('unión central','unión central'),('grapa','unión cinta–puente'),('cinta','unión cinta–puente'),('vía','vía del puente'),('contrapeso','carro del redler'),('fatiga','fatiga'),('F-24','material'),('F-36','material'),('perfiles','CAD / perfiles'),('envolvente','cargas de uniones'),('RISA','cargas de uniones'),('bridas','bridas'),('placas','bridas'),('testera','testera del puente'),('riel','rieles'),('K3','soldaduras'),('cubrejuntas','unión cinta–puente')]
            tema=next((t for k,t in KW if k in txt),'—')
        rows.append((fecha, tema, (body or txt).replace('|', '/'), reemp, f"memoria-inicial/{f}:{n}"))
rows.sort(key=lambda r: r[0])
out = ["| ID | Fecha | Tema | Decisión | Motivo | Etiqueta | Reemplaza / reemplazada por | Fuente |", "|---|---|---|---|---|---|---|---|"]
for i, (fe, te, de, re_, src) in enumerate(rows, 1):
    out.append(f"| D-{i:03d} | {fe} | {te} | {de} | ver texto | DECIDIDO | {re_} | {src} |")
print('\n'.join(out)); print(len(rows), file=sys.stderr)
