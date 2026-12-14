"""Genera los modelos de RISA con el rozamiento cinta–puente (BLC 41, D-70) para cada posición de V19_V2, a partir de:
  - el modelo base de la posición (Scrapper_V19_Integrado_<pos>.r3d, sin tocarlo);
  - el modelo de referencia Scrapper_V19_Integrado_CENTRADO_Roz.r3d armado por F. Allegri en RISA (10/12): de él se copian tal
    cual la línea del BLC 41 y el bloque de combinaciones (iguales en las 7 posiciones), y se toma el formato de las cargas;
  - las planillas de rev-5/rozamiento_por_posicion/ (cargas de esa posición, cargas_rozamiento.py).
Formato (leído del CENTRADO_Roz contra el CENTRADO): las cargas nodales y puntuales se refieren a la POSICIÓN (base 1) del nudo
o de la barra en las listas [NODES] y [.MEMBERS_MAIN_DATA] del mismo archivo; dirección 88 = X; nodal "… 76 0 -1 1;" (tipo L);
puntual "<barra> 88 <F> <x> 0 -1 0.000000 2 0.000000 0.000000 1;"; el BLC 41 declara 20 nodales y 20 puntuales.
Los archivos de salida son nuevos (…_Roz.r3d); los originales no se modifican. La clave [DATA_INTEGRITY_KEY] se deja la del
modelo base: si RISA no acepta el archivo, se vuelve a cargar con las planillas.
Uso: python generar_r3d_roz.py CARPETA_MODELOS CARPETA_SALIDA"""
import re, sys
from pathlib import Path
import openpyxl
H = Path(__file__).resolve().parent
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
REF = (SRC / 'Scrapper_V19_Integrado_CENTRADO_Roz.r3d').read_text(encoding='latin-1')
sec = lambda t, a, b: re.search(re.escape(a) + r'.*?' + re.escape(b), t, re.S).group(0)
BLC41 = re.search(r'^41 "Rozamiento.*$', REF, re.M).group(0)
COMB = sec(REF, '[LOAD_COMBINATIONS]', '[END_LOAD_COMBINATIONS]')
POS = {'DERECHA': 'DERECHA', 'DERECHA-CENTRO': 'DERECHA-CENTRO', 'IZQUIERDA': 'IZQUIERDA', 'IZQUIERDA-CENTRO': 'IZQUIERDA-CENTRO',
       'RUEDA DER - CENTRO IZQUIERDO': 'RUEDA-DER_CENTRO-IZQUIERDO', 'RUEDA IZQ - CENTRO DERECHO': 'RUEDA-IZQ_CENTRO-DERECHO',
       'CENTRADO': 'CENTRADO'}
log = []
for pos, tag in POS.items():
    base = (SRC / f'Scrapper_V19_Integrado_{pos}.r3d').read_text(encoding='latin-1')
    nodos = [l.split('"')[1].strip() for l in sec(base, '[NODES]', '[END_NODES]').split('\n')[1:-1] if '"' in l]
    barras = [l.split('"')[1].strip() for l in sec(base, '[.MEMBERS_MAIN_DATA]', '[.END_MEMBERS_MAIN_DATA]').split('\n')[1:-1] if '"' in l]
    nod = {n: i + 1 for i, n in enumerate(nodos)}; bar = {m: i + 1 for i, m in enumerate(barras)}
    pn = H / 'rozamiento_por_posicion' / f'rozamiento_{tag}_nodal.xlsx'; pb = H / 'rozamiento_por_posicion' / f'rozamiento_{tag}_barras.xlsx'
    NL = [r for r in openpyxl.load_workbook(pn).active.iter_rows(min_row=2, values_only=True) if r[0]]
    PL = [r for r in openpyxl.load_workbook(pb).active.iter_rows(min_row=2, values_only=True) if r[0]]
    assert len(NL) == len(PL) == 20, (pos, len(NL), len(PL))
    t = base
    # BLC: 40 -> 41 casos, con la línea del BLC 41 de la referencia
    m = re.search(r'\[BASIC_LOAD_CASES\] <(\d+)>', t); assert m.group(1) == '40', pos
    t = t.replace('[BASIC_LOAD_CASES] <40>', '[BASIC_LOAD_CASES] <41>', 1)
    t = t.replace('\n[END_BASIC_LOAD_CASES]', '\n' + BLC41 + '\n[END_BASIC_LOAD_CASES]', 1)
    # cargas nodales del BLC 41 al final de la lista
    m = re.search(r'\[NODE_LOADS\] <(\d+)>', t); n0 = int(m.group(1))
    t = t.replace(f'[NODE_LOADS] <{n0}>', f'[NODE_LOADS] <{n0 + 20}>', 1)
    lin_n = '\n'.join(f'{nod[r[0]]} 88 {float(r[3]):.6f} 76 0 -1 1;' for r in NL)
    t = t.replace('\n[END_NODE_LOADS]', '\n' + lin_n + '\n[END_NODE_LOADS]', 1)
    # cargas puntuales en las barras de los postes
    assert '[POINT_LOADS]' not in t, pos
    lin_p = '\n'.join(f'{bar[r[0]]} 88 {float(r[2]):.6f} {float(r[3]):.6f} 0 -1 0.000000 2 0.000000 0.000000 1;' for r in PL)
    t = t.replace('[END_NODE_LOADS]\n\n\n', '[END_NODE_LOADS]\n\n\n[POINT_LOADS] <20>\n' + lin_p + '\n[END_POINT_LOADS]\n\n\n', 1)
    # combinaciones: las de la referencia (caso II con el BLC 41 ×1,33 y su inversa)
    t = t.replace(sec(t, '[LOAD_COMBINATIONS]', '[END_LOAD_COMBINATIONS]'), COMB, 1)
    # [EIGENSOLUTION_DATA]: el CENTRADO_Roz guardado por RISA pasa el 4.º campo de 96 a 1 al cambiar las combinaciones; se copia igual
    eig = re.search(r'\[EIGENSOLUTION_DATA\] <1>\n(.*?)\n', t).group(1); eig_ref = re.search(r'\[EIGENSOLUTION_DATA\] <1>\n(.*?)\n', REF).group(1)
    t = t.replace(eig, eig_ref, 1)
    out = OUT / f'Scrapper_V19_Integrado_{pos}_Roz.r3d'
    out.write_text(t, encoding='latin-1', newline='\r\n')                 # los .r3d de RISA son CRLF
    # control: para CENTRADO, el resultado tiene que coincidir con la referencia en BLC, cargas y combinaciones
    if pos == 'CENTRADO':
        for a, b in (('[BASIC_LOAD_CASES]', '[END_BASIC_LOAD_CASES]'), ('[NODE_LOADS]', '[END_NODE_LOADS]'),
                     ('[POINT_LOADS]', '[END_POINT_LOADS]'), ('[LOAD_COMBINATIONS]', '[END_LOAD_COMBINATIONS]')):
            assert sec(t, a, b) == sec(REF, a, b), ('CENTRADO difiere de la referencia en', a)
    log.append((pos, len(NL), round(sum(-float(r[3]) for r in NL), 3), out.name))
for l in log: print(*l)
