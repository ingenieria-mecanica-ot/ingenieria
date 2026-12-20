"""Lectura de los reportes .txt de RISA-3D V23 (carro V12, puente V20 y V19_Roz).

El .txt no trae títulos: cada tabla empieza cuando la numeración vuelve a 1 y se reconoce por
su cantidad de columnas. Unidades: kN, kN·m, mm, rad. N > 0 es compresión (convención de RISA).
Los esfuerzos ya traen el ν de la ISO 5049-1 que está en las combinaciones.
"""
import csv


def leer(f, barras_esf=None):
    """barras_esf: conjunto de barras cuyos esfuerzos se guardan (None = todas)."""
    R = dict(nodos={}, barras={}, lc={}, reac=[], desp=[], esf=[], ext=[], cc={}, sets={})
    ant, tabla, n9 = 0, None, 0
    lc = m = None
    with open(f, encoding='latin-1', newline='') as g:
        for c in csv.reader(g, quotechar="'"):
            if not c or not c[0].isdigit():
                continue
            i, n = int(c[0]), len(c)
            if i != ant + 1 or i == 1:
                tabla = None
                if n == 7 and c[1][:1] == 'N' and not R['nodos']:
                    tabla = 'nodos'
                elif n == 11 and c[1][:1] == 'M' and c[2][:1] == 'N':
                    tabla = 'barras'
                elif n >= 17 and n % 2 and c[2] in ('No', 'Yes', '') and not R['lc']:
                    tabla = 'lc'
                elif n == 9 and c[1].isdigit() and c[2][:1] == 'N':
                    n9 += 1
                    tabla = {1: 'reac', 2: 'desp'}.get(n9)
                elif n == 10 and c[1].isdigit() and c[3].isdigit() and not R['esf']:   # hay otra tabla igual después
                    tabla = 'esf'
                elif n == 10 and c[1].isdigit() and c[3] in 'IJ' and not R['ext']:
                    tabla = 'ext'
                elif n == 16 and c[1][:1] == 'M':
                    tabla = 'cc'
                elif n == 11 and c[3] in ('Beam', 'Column', 'VBrace', 'HBrace'):
                    tabla = 'sets'
            ant = i
            if tabla == 'nodos':
                R['nodos'][c[1]] = tuple(float(x) for x in c[2:5])
            elif tabla == 'barras':
                R['barras'][c[1]] = (c[2], c[3], c[6])
            elif tabla == 'lc':
                R['lc'][i] = (c[1], tuple((c[k], float(c[k + 1])) for k in range(5, n - 1, 2) if c[k]))
            elif tabla in ('reac', 'desp'):
                if c[2] not in R['nodos']:   # filas de totales y centro de cargas (COG)
                    continue
                R[tabla].append((int(c[1]), c[2], *(float(x) if x not in ('', 'NC') else None for x in c[3:9])))
            elif tabla in ('esf', 'ext'):
                lc, m = int(c[1]) if c[1] else lc, c[2] or m
                if barras_esf is None or m in barras_esf:
                    R[tabla].append((lc, m, c[3] if tabla == 'ext' else int(c[3]), *(float('nan') if 'NC' in x else float(x) for x in c[4:10])))   # NC = no calculado: dato faltante, no cero
            elif tabla == 'cc':
                R['cc'][c[1]] = dict(perfil=c[2], uc=float(c[3]), x=float(c[4]), lc=int(c[5]), ucv=float(c[6]),
                                     xv=float(c[7]), dirv=c[8], lcv=int(c[9]), ec=c[15])
            elif tabla == 'sets':
                R['sets'][c[1]] = c[2]
    return R
